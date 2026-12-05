#!/usr/bin/env python3
"""
Generic OpenAI-chat-completions harness: sends a system+user prompt (with an
optional tool manifest) to a local model backend, mocks tool execution for
any tool call the caller has a scripted response for, and continues the
conversation until the model stops calling tools or --max-turns is hit.

Used by both the sanity tier (1 tool, minimal prompt) and hermes_ops (Hermes's
real system prompt + tool manifest) — same mechanism, different scale.

Usage:
  run_prompt.py --base-url http://127.0.0.1:8012/v1 --model <name> \
      --spec task_spec.json [--max-turns 6] [--temperature F] \
      [--top-p 0.95] [--top-k 20] [--min-p 0] \
      [--repetition-penalty 1.0] [--presence-penalty 1.5] \
      [--frequency-penalty 0] [--reasoning-effort high]
Optional sampling/reasoning overrides are sent to the backend ONLY when
given; temperature is likewise sent only when given, so a caller that
passes nothing produces a body without sampling fields at all (the
historic temperature=0 wire shape is preserved by run_prompt_suite.py,
which passes --temperature 0 explicitly whenever no generation profile is
selected). run_prompt_suite.py resolves a config's named
generation_profiles into these flags (see configs/README.md).

task_spec.json:
  {
    "system_prompt": "...",
    "user_prompt": "...",
    "tools": [ {"type": "function", "function": {...}}, ... ],   // optional
    "mock_tool_responses": { "tool_name": "<string returned as tool result>" },
    "force_tool_error": ["tool_name", ...]   // optional: return an error string instead
  }

Replicates Hermes's real tool_loop_guardrails (~/.hermes/config.yaml) so a
model gets the same "you're not making progress" nudge a real Hermes session
would inject — testing raw model behavior without this would understate how
the model actually behaves in production, where these nudges exist.
hard_stop_enabled is false in the real config, so this only ever warns, it
never forces a stop — matches that. Thresholds (warn after N calls):
exact_failure=2 (same tool+args, failing), same_tool_failure=3 (same tool,
any args, failing), idempotent_no_progress=2 (same tool, consecutive calls
returning an identical result). Each warning fires once per tool per run.

Prints a single JSON result to stdout:
  {
    "messages": [...],           // full conversation incl. tool turns
    "tool_calls": [{"name":..., "arguments": {...}}, ...],  // all tool calls made, in order
    "final_text": "...",         // last assistant message's text content
    "turns": N,
    "prompt_tokens": N, "completion_tokens": N, "total_tokens": N,
    "wall_seconds": N,
    "tokens_per_second": N,      // completion_tokens / wall_seconds
    "generation": {...},         // immutable resolved sampler/effort metadata
                                 // (2026-09-22): the exact per-request fields
                                 // actually sent on the wire — temperature,
                                 // top_p, top_k, min_p, repetition_penalty,
                                 // presence_penalty, frequency_penalty,
                                 // reasoning_effort — or null when no request
                                 // was ever made. Absent fields (backend
                                 // defaults) are not listed.
    "error": null | "message",   // set if the run failed (timeout, HTTP error, etc.)
    "timeout_phase": null | "connect" | "first_progress" | "stream_idle" | "turn_total"
  }
"""
import argparse
import contextlib
import http.client
import json
import os
import queue
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from typing import Any

GUARDRAIL_WARN_AFTER = {"exact_failure": 2, "same_tool_failure": 3, "idempotent_no_progress": 2}

# Layered streaming budgets (2026-08-25 timeout/liveness redesign). Before
# this, ONE number (`--timeout`) was handed to urlopen() as a socket
# INACTIVITY timeout and nothing else bounded a turn — so a stream that
# kept dribbling *something* (a keepalive comment, a usage-only chunk, a
# single tiny partial event) could hold the connection open indefinitely
# while the suite's own derived subprocess deadline sat ~11 hours out.
# Observed live and repeatedly during real oMLX runs: a hermes_ops task's
# HTTP stream stalls mid-response and the whole run occupies a server slot
# until a human notices and kills it by hand.
#
# Four DISTINCT budgets now, all measured on time.monotonic() (never
# wall-clock, which a clock adjustment can move backwards):
#
#   connect        — TCP connect + request send + response headers. A
#                    backend that accepts the socket and then never
#                    answers hits this instead of hanging forever.
#   first_progress — headers received, but no MEANINGFUL SSE event yet.
#                    Deliberately generous: a 26-27K-token hermes_ops
#                    system prompt is mostly prefill, and prefill emits
#                    nothing at all on most backends.
#   stream_idle    — gap BETWEEN two meaningful events. This is the
#                    watchdog that actually catches the observed stall:
#                    minutes, not hours.
#   total          — hard ceiling on one HTTP turn regardless of progress.
#
# "Meaningful" deliberately EXCLUDES blank lines, SSE comment/keepalive
# lines (":..."), and usage-only chunks — those are exactly what a stalled
# stream can keep emitting while producing no actual response. See
# _sse_event_is_meaningful().
DEFAULT_CONNECT_TIMEOUT = 60.0
DEFAULT_FIRST_PROGRESS_TIMEOUT = 600.0
DEFAULT_STREAM_IDLE_TIMEOUT = 300.0

# Bounded no-response retry (2026-09-04): a backend that never answers at all
# (connect) — or sends headers but nothing MEANINGFUL (first_progress) — is
# re-issued up to `no_response_retries` additional times, so a single dropped
# connection or a lonely prefill no longer scores a model as a failure. Both
# phases are BEFORE any meaningful SSE event/response body has begun, which is
# the ONLY condition under which a retry is legal here: once a content/tool/
# finish_reason/[DONE] delta has started (stream_idle/turn_total) the turn is
# a real mid-stream response and is NEVER retried. Each retry is strictly
# sequential — the previous attempt's socket is fully torn down before the
# next is opened — so a retry can never become a second concurrent backend
# request. Both knobs are bounded and configurable via CLI / suite spec.
DEFAULT_NO_RESPONSE_RETRIES = 1
DEFAULT_RETRY_DELAY_SECONDS = 2.0
MAX_NO_RESPONSE_RETRIES = 3
MAX_RETRY_DELAY_SECONDS = 30.0

# Task-specific generation settings (2026-09-22, infrastructure only).
#
# The sanity/hermes_ops client has historically hardcoded temperature=0 and
# sent no other sampling fields, so every backend served whatever its launch
# flags defaulted to. Some configs now need REQUEST-time overrides for the
# one-shot Hermes Ops path (e.g. Qwen3.6 general thinking: temperature 1.0,
# top_p 0.95, top_k 20, min_p 0, presence_penalty 1.5, repetition_penalty
# 1.0) without touching the coding suites, which run through `hermes chat`
# and keep inheriting the server/configured coding preset.
#
# These are the fields the active backends (Mei, llama.cpp) genuinely honor
# per-request, under these exact JSON names:
#   - Mei: ChatRequest carries temperature/top_p/top_k/min_p/max_tokens/
#     repetition_penalty/presence_penalty/frequency_penalty, applied over the
#     server defaults in Engine.makeParameters; reasoning_effort goes into the
#     chat template's additionalContext and "none" disables thinking when
#     the server's --enable-thinking setting is unset.
#   - llama.cpp: llama-server's OpenAI-compatible endpoint accepts the same
#     sampling family under these names (repeat_penalty alias aside).
# A field is added to the HTTP body ONLY when configured; absent fields keep
# the exact pre-existing wire shape. There is deliberately NO enable_thinking
# / chat_template_kwargs field: Mei's ChatRequest has no arbitrary
# chat_template_kwargs and silently drops unknown JSON keys, so a top-level
# enable_thinking boolean cannot be represented safely for BOTH engines —
# per-request thinking can only be switched off in a backend-neutral way via
# reasoning_effort "none" (see configs/README.md's generation_profiles
# section for the full compatibility note).
_GENERATION_OVERRIDE_TYPES = {
    "temperature": (int, float),
    "top_p": (int, float),
    "top_k": (int,),
    "min_p": (int, float),
    "repetition_penalty": (int, float),
    "presence_penalty": (int, float),
    "frequency_penalty": (int, float),
    "reasoning_effort": (str,),
    "seed": (int,),
}


def normalize_generation_overrides(overrides):
    """Validate a generation-override mapping and return a fresh dict.

    A typo'ed or wrongly-typed field must fail LOUDLY at parse time: a
    silently dropped override would run the model at the server default
    while the config and docs claim a different operating point. Shared by
    run_prompt_suite.py's config parsing and this module's request path.
    """
    if overrides is None:
        return {}
    if not isinstance(overrides, dict):
        raise ValueError(
            f"generation overrides must be a mapping of field -> value, "
            f"got {type(overrides).__name__}"
        )
    for key, value in overrides.items():
        if key not in _GENERATION_OVERRIDE_TYPES:
            raise ValueError(
                f"unsupported generation override field {key!r} "
                f"(supported: {', '.join(sorted(_GENERATION_OVERRIDE_TYPES))})"
            )
        if isinstance(value, bool):
            raise ValueError(
                f"generation override {key!r}: boolean values are not valid "
                f"for this field ({value!r})"
            )
        if not isinstance(value, _GENERATION_OVERRIDE_TYPES[key]):
            allowed = "/".join(t.__name__ for t in _GENERATION_OVERRIDE_TYPES[key])
            raise ValueError(
                f"generation override {key!r}: expected {allowed}, got "
                f"{type(value).__name__} ({value!r})"
            )
        if key == "reasoning_effort" and not value.strip():
            raise ValueError(
                "generation override 'reasoning_effort': must be a non-empty string"
            )
        if key == "seed" and not 0 <= value <= 2**32 - 1:
            raise ValueError("generation seed must be between 0 and 4294967295")
    return dict(overrides)


def build_chat_body(*, model, messages, tools, temperature, max_tokens,
                    top_p=None, top_k=None, min_p=None,
                    repetition_penalty=None, presence_penalty=None,
                    frequency_penalty=None, reasoning_effort=None,
                    stream=True, seed=None):
    """Assemble the /chat/completions JSON body for one streaming turn.

    Optional sampling/reasoning fields — temperature included — are
    included ONLY when not None and are validated by
    normalize_generation_overrides(), so a caller that passes nothing
    produces the bare body the harness has always sent except for the
    sampling fields (model, messages, max_tokens, stream,
    stream_options, plus tools when present). run_prompt_suite.py passes
    --temperature 0 explicitly when no generation profile is selected,
    which is what preserves the historic temperature=0 wire shape.
    """
    overrides = {
        "top_p": top_p,
        "top_k": top_k,
        "min_p": min_p,
        "repetition_penalty": repetition_penalty,
        "presence_penalty": presence_penalty,
        "frequency_penalty": frequency_penalty,
        "reasoning_effort": reasoning_effort,
        "seed": seed,
    }
    overrides = normalize_generation_overrides(
        {k: v for k, v in overrides.items() if v is not None}
    )
    body = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "stream": stream,
        "stream_options": {"include_usage": True},
    }
    # temperature is itself an optional override: omitted by default so a
    # selected generation profile that does not declare it never silently
    # forces temperature=0 onto the backend (the historic temperature=0
    # default is preserved by run_prompt_suite.py passing --temperature 0
    # explicitly whenever NO profile is selected — see configs/README.md).
    if temperature is not None:
        body["temperature"] = temperature
    if tools:
        body["tools"] = tools
    body.update(overrides)
    return body


class InitialNoResponse(Exception):
    """The backend failed before returning an HTTP response."""

    def __init__(self, cause):
        self.cause = cause
        super().__init__(str(cause))


class BackendStreamError(OSError):
    def __init__(self, error):
        self.error = error
        super().__init__("backend returned an error event during streaming")


class StreamStall(Exception):
    """One HTTP turn ran out of one of its liveness/total budgets.

    Carries the *phase* it ran out in so a caller can distinguish "the
    model/engine stalled" (first_progress/stream_idle) from "the model was
    progressing but is simply too slow for this turn's ceiling"
    (turn_total) and from "the backend never answered at all" (connect) —
    all four used to be indistinguishable "request failed" strings.
    """

    def __init__(self, phase, waited, budget):
        self.phase = phase
        self.waited = waited
        self.budget = budget
        super().__init__(
            f"stream stalled in phase {phase!r}: no qualifying progress for "
            f"{waited:.1f}s (budget {budget:.1f}s)"
        )


def _sse_event_is_meaningful(data):
    """True if this `data:` payload is real forward progress.

    Content deltas, tool-call deltas, reasoning-content deltas, a
    finish_reason, and the terminal `[DONE]` sentinel all count. A
    usage-only chunk does NOT (some backends emit one long after
    generation has stalled), and neither do role-only opening deltas —
    neither carries any of the response the caller is waiting for.

    reasoning_content (thinking-mode models, e.g. llama.cpp's own
    reasoning-parser output — see bench_local_proxy.py's own handling of
    the same field) was missed here originally: a thinking model can
    stream many real tokens of reasoning_content with no content/tool_calls
    delta at all, and without this the first_progress/stream_idle
    watchdogs would classify that as a stall even while the model was
    actively generating (confirmed live 2026-08-31 — a Qwen3.8-27B
    hermes_ops task hit exactly this once its max_tokens budget was
    raised, having previously been masked by a truncation failure landing
    first).
    """
    if data == "[DONE]":
        return True
    try:
        chunk = json.loads(data)
    except (json.JSONDecodeError, TypeError):
        # Unparseable payload: not progress we can attribute to the model,
        # but not a reason to keep waiting either — the caller's own
        # json.loads below turns it into an explicit error.
        return False
    for choice in chunk.get("choices") or []:
        delta = choice.get("delta") or {}
        if delta.get("content") or delta.get("tool_calls") or delta.get("reasoning_content"):
            return True
        if choice.get("finish_reason"):
            return True
    return False


def _relax_socket_timeout(resp, seconds):
    """Raise the response socket's own inactivity timeout to *seconds*.

    urlopen(timeout=X) sets X as the socket timeout for the connect phase
    AND for every subsequent read. Left alone, that means a short connect
    budget would silently become the read-idle budget too: with
    hermes_ops's real values (connect 60s, first-progress 600s) a
    perfectly healthy 26K-token prefill emitting nothing for 90 seconds
    would die at 60s with a bare TimeoutError, and the layered budgets
    below would never get to make the decision. So once the headers are
    in, hand the socket a timeout wide enough that the watchdogs in
    _read_sse_events() are the only thing that can end the turn.

    Best-effort: it reaches through http.client's buffered reader to the
    underlying socket. If that fails on some future/alternate
    implementation, _read_sse_events() also maps a socket TimeoutError
    onto the right stall phase, so behavior degrades to "the watchdog
    fires early" rather than to "a slow model is misreported".
    """
    try:
        resp.fp.raw._sock.settimeout(seconds)
        return True
    except (AttributeError, OSError, ValueError):
        return False


def _safe_close(resp):
    try:
        resp.close()
    except (OSError, ValueError):
        pass


def _abort_response(resp):
    """Tear down a stalled response WITHOUT waiting on its socket.

    resp.close() alone is not enough: the reader thread is blocked inside
    readline() holding the buffered reader's lock, so close() waits for
    that read to end — i.e. for the socket's own inactivity timeout, or
    for the stalled server to eventually say something. Measured: a stall
    detected in 0.3s still took 30s to return. Shutting the socket down
    first makes the blocked read return immediately, which is the whole
    point of detecting the stall early.
    """
    try:
        resp.fp.raw._sock.shutdown(socket.SHUT_RDWR)
    except (AttributeError, OSError, ValueError):
        # Socket unreachable through this implementation — close on a
        # daemon thread so a blocked reader can never hold up the caller.
        threading.Thread(target=_safe_close, args=(resp,), daemon=True).start()
        return
    _safe_close(resp)


def _read_sse_events(resp, total_deadline, first_progress_timeout, stream_idle_timeout):
    """Yield (data, meaningful) for each `data:` line of an SSE response,
    enforcing the first-progress / inter-event-idle / total budgets.

    The blocking read runs on a daemon thread feeding a Queue, so the
    deadline arithmetic here is never itself blocked by a socket that has
    gone silent — urlopen(timeout=...) alone can only express ONE socket-
    level inactivity value and cannot express "600s for the first token,
    then 300s between tokens, and 1000s overall" at all.
    """
    events = queue.Queue()
    # The widest of this turn's budgets (plus a small margin), so the
    # socket's own inactivity timeout can never fire BEFORE one of the
    # watchdogs below — they, not the socket, decide when a turn ends.
    # It is still a finite timeout, so a socket that somehow outlives
    # every budget cannot wedge the reader thread forever.
    _relax_socket_timeout(
        resp,
        max(first_progress_timeout, stream_idle_timeout,
            total_deadline - time.monotonic()) + 5,
    )

    def _pump():
        try:
            for raw_line in resp:
                events.put(("line", raw_line))
            events.put(("eof", None))
        except BaseException as exc:  # noqa: BLE001 — re-raised on the consumer side
            events.put(("error", exc))

    pump = threading.Thread(target=_pump, name="sse-reader", daemon=True)
    pump.start()

    saw_meaningful = False
    last_progress = time.monotonic()
    try:
        while True:
            now = time.monotonic()
            budget = stream_idle_timeout if saw_meaningful else first_progress_timeout
            liveness_deadline = last_progress + budget
            wait_until = min(liveness_deadline, total_deadline)
            try:
                kind, payload = events.get(timeout=max(0.0, wait_until - now))
            except queue.Empty:
                if total_deadline <= liveness_deadline:
                    raise StreamStall(
                        "turn_total", time.monotonic() - last_progress, budget
                    ) from None
                raise StreamStall(
                    "stream_idle" if saw_meaningful else "first_progress",
                    time.monotonic() - last_progress,
                    budget,
                ) from None

            if kind == "error":
                if isinstance(payload, TimeoutError):
                    # A socket-level read timeout IS an idle stream, so
                    # report it as the stall it is rather than as a bare
                    # TimeoutError. Only reachable if
                    # _relax_socket_timeout() could not widen the socket
                    # (see its docstring) — belt and braces, so an
                    # unexpected socket implementation degrades to "the
                    # watchdog fires early", never to "a slow model is
                    # misclassified as a connection failure".
                    raise StreamStall(
                        "stream_idle" if saw_meaningful else "first_progress",
                        time.monotonic() - last_progress,
                        budget,
                    ) from payload
                raise payload
            if kind == "eof":
                return

            line = payload.decode("utf-8", "replace").strip()
            # Blank lines are SSE event separators and ":"-prefixed lines
            # are comments/keepalives — neither is progress, and a stalled
            # server emitting only these is precisely the failure this
            # watchdog exists to catch.
            if not line or not line.startswith("data:"):
                continue
            data = line[len("data:"):].strip()
            meaningful = _sse_event_is_meaningful(data)
            if meaningful:
                saw_meaningful = True
                last_progress = time.monotonic()
            yield data, meaningful
    finally:
        # Tearing the response down unblocks the pump thread's own recv()
        # so a stalled turn doesn't leave a live socket (and, for a
        # proxied backend, a queue slot) held open behind us.
        _abort_response(resp)


def guardrail_warning(tool_history, name, args_key, warned):
    """Mirrors ~/.hermes/config.yaml's tool_loop_guardrails (warn-only, hard_stop_enabled=false)."""
    same_name = [h for h in tool_history if h["name"] == name]

    exact_same = [h for h in same_name if h["args_key"] == args_key]
    exact_failures = sum(1 for h in exact_same if h["is_failure"])
    if exact_failures >= GUARDRAIL_WARN_AFTER["exact_failure"] and f"{name}:exact" not in warned:
        warned.add(f"{name}:exact")
        return (
            f"[guardrail] You've called {name} with these exact arguments {exact_failures} times "
            "and it keeps failing the same way. Repeating it again won't change the outcome — "
            "try a different approach, or tell the user it isn't working."
        )

    same_tool_failures = sum(1 for h in same_name if h["is_failure"])
    if same_tool_failures >= GUARDRAIL_WARN_AFTER["same_tool_failure"] and f"{name}:same_tool" not in warned:
        warned.add(f"{name}:same_tool")
        return (
            f"[guardrail] You've called {name} {same_tool_failures} times without success. "
            "Consider a different tool, or report this back to the user instead of continuing to retry."
        )

    idempotent = 0
    prev = None
    for h in same_name:
        if prev is not None and h["result_text"] == prev:
            idempotent += 1
        prev = h["result_text"]
    if idempotent >= GUARDRAIL_WARN_AFTER["idempotent_no_progress"] and f"{name}:idempotent" not in warned:
        warned.add(f"{name}:idempotent")
        return (
            f"[guardrail] Your last few calls to {name} returned the same result — no new "
            "information. Repeating it again won't help; try something else or report back to the user."
        )

    return None


def call_backend_streaming(base_url, model, messages, tools, temperature, timeout, max_tokens,
                           top_p=None, top_k=None, min_p=None,
                           repetition_penalty=None, presence_penalty=None,
                           frequency_penalty=None, reasoning_effort=None,
                           api_key=None, connect_timeout=DEFAULT_CONNECT_TIMEOUT,
                           first_progress_timeout=DEFAULT_FIRST_PROGRESS_TIMEOUT,
                           stream_idle_timeout=DEFAULT_STREAM_IDLE_TIMEOUT,
                           no_response_retries=DEFAULT_NO_RESPONSE_RETRIES,
                           retry_delay=DEFAULT_RETRY_DELAY_SECONDS, seed=None):
    """Streams the response so we can measure real time-to-first-token
    (TTFT) — separate from total wall time, since a big fixed system prompt
    mostly costs prefill time, not generation time. Reassembles the stream
    into the same shape a non-streaming call would return, so callers don't
    need to know the difference. Backends that don't send true token-by-
    token deltas (e.g. buffer the whole response into one SSE chunk) will
    just report ttft ~= total generation time, which is itself useful
    signal, not a bug.

    *timeout* is the TOTAL budget for this one HTTP turn (it used to be a
    socket inactivity timeout, which could never bound a turn at all —
    see the module-level budget block). The liveness budgets are layered
    on top of it and always clamped by it: no budget can extend a turn
    past its total deadline.

    *no_response_retries* and *retry_delay* bound the no-response retry
    (2026-09-04): a turn that stalls in the "connect" or "first_progress"
    phase — i.e. BEFORE any meaningful SSE event/response body has begun —
    may be re-issued up to *no_response_retries* ADDITIONAL times (default
    1), sleeping *retry_delay* seconds between attempts. Both are bounded
    and configurable from the CLI / suite spec. Once a meaningful response
    has begun (stream_idle / turn_total) a turn is NEVER retried, and each
    retry is strictly sequential — the aborted attempt's socket is fully
    torn down first — so a retry can never become a second concurrent
    backend request.
    """
    if (isinstance(no_response_retries, bool)
            or not isinstance(no_response_retries, int)
            or not 0 <= no_response_retries <= MAX_NO_RESPONSE_RETRIES):
        raise ValueError(
            f"no_response_retries must be an integer between 0 and {MAX_NO_RESPONSE_RETRIES}"
        )
    if not 0 <= retry_delay <= MAX_RETRY_DELAY_SECONDS:
        raise ValueError(
            f"retry_delay must be between 0 and {MAX_RETRY_DELAY_SECONDS} seconds"
        )

    def _attempt_once():
        body = build_chat_body(
            model=model,
            messages=messages,
            tools=tools,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            top_k=top_k,
            min_p=min_p,
            repetition_penalty=repetition_penalty,
            presence_penalty=presence_penalty,
            frequency_penalty=frequency_penalty,
            reasoning_effort=reasoning_effort,
            seed=seed,
        )
        # Immutable per-request sampler/effort metadata (2026-09-22): the
        # EXACT sampling/reasoning fields present in this turn's HTTP body —
        # the resolved operating point the backend actually received. Named
        # generation profiles are resolved to CLI flags by run_prompt_suite.py;
        # this records the end of that chain, so a durable result file / log
        # row never has to be re-derived from config state. Absent fields
        # (the backend's own defaults) are deliberately NOT listed.
        generation = {
            key: body[key]
            for key in ("temperature", "top_p", "top_k", "min_p",
                        "repetition_penalty", "presence_penalty",
                        "frequency_penalty", "reasoning_effort", "seed")
            if key in body
        }
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        req = urllib.request.Request(
            f"{base_url.rstrip('/')}/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        start = time.time()
        mono_start = time.monotonic()
        total_deadline = mono_start + timeout
        ttft = None
        # Time of the LAST streamed token, so the caller can measure the decode
        # window as last_delta - ttft. `wall - ttft` is not that window: it also
        # contains whatever the server does after the final token, which on Mei
        # with prefix reuse is a ~1 GB cache store. That used to be a rounding
        # error inside a 54 s TTFT; once caching drops TTFT to ~2 s it dominates,
        # and the derived rate reported 36.5 tok/s for a server measuring 57.9.
        # Measured from the stream, so it is engine-neutral -- any backend that
        # streams deltas gets the same treatment.
        last_delta = None
        content_parts = []
        reasoning_parts = []
        tool_calls_acc: dict[int, dict[str, Any]] = {}
        usage = {}
        timings = None
        finish_reason = None

        # The connect budget covers TCP connect + request send + response
        # headers, and is clamped to the turn's own total budget so a short
        # total can never be overrun waiting for headers. urlopen() raises
        # TimeoutError here for a backend that accepts the socket and then
        # says nothing — translated into an explicit "connect" phase rather
        # than the generic "request failed" every timeout used to produce.
        try:
            resp = urllib.request.urlopen(req, timeout=min(connect_timeout, timeout))
        except TimeoutError as exc:
            raise StreamStall("connect", min(connect_timeout, timeout), min(connect_timeout, timeout)) from exc
        except urllib.error.HTTPError:
            # An HTTP status is already a response from the backend; do not
            # mistake authentication, validation, or server errors for a
            # model that never answered.
            raise
        except urllib.error.URLError as exc:
            raise InitialNoResponse(exc) from exc

        # contextlib.closing, not a bare `for`: breaking out of the loop on
        # [DONE] must run the generator's own finally (which closes the HTTP
        # response and unblocks its reader thread) deterministically, not
        # whenever the generator happens to be collected.
        events = _read_sse_events(resp, total_deadline, first_progress_timeout, stream_idle_timeout)
        with contextlib.closing(events):
            for data, _meaningful in events:
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                if not isinstance(chunk, dict):
                    raise ValueError("malformed backend SSE event")
                if chunk.get("error") is not None:
                    raise BackendStreamError(chunk["error"])
                if chunk.get("usage"):
                    usage = chunk["usage"]
                # llama-server reports its OWN prefill/decode split in a
                # `timings` object (prompt_ms / predicted_ms). Capturing it is
                # the only way to compare per-turn overhead against Mei
                # like-for-like: Mei's split is server-measured via
                # --request-log, while llama.cpp's has until now been DERIVED
                # from the leaderboard decode column, which was shown to
                # measure harness time. Backends that send no timings leave
                # this None and every consumer stays unaffected.
                if chunk.get("timings"):
                    timings = chunk["timings"]
                choices = chunk.get("choices") or []
                if not choices:
                    continue
                delta = choices[0].get("delta", {})
                if delta.get("content") or delta.get("tool_calls") or delta.get("reasoning_content"):
                    if ttft is None:
                        ttft = time.time() - start
                    last_delta = time.time() - start
                if delta.get("content"):
                    content_parts.append(delta["content"])
                if delta.get("reasoning_content"):
                    reasoning_parts.append(delta["reasoning_content"])
                for tc_delta in delta.get("tool_calls") or []:
                    # Flagged by a 3rd adversarial review (low finding): if a
                    # backend ever streamed TWO parallel tool calls without an
                    # "index" field on either delta, both would collapse into
                    # tool_calls_acc[0] and their names/arguments would
                    # concatenate into one garbled call. Accepted as a known
                    # limitation rather than patched: "index" is part of
                    # OpenAI's streaming tool_calls delta spec and every
                    # backend actually configured in this repo
                    # (llama-server/vllm-mlx, proxied or not) includes it —
                    # confirmed by inspecting live streamed responses during
                    # this session, no index-less parallel-call case observed.
                    # A backend that genuinely omits it would ALSO be giving
                    # this code no way to tell two calls apart after the fact,
                    # so there's no purely-code fix that recovers information
                    # the stream never sent.
                    idx = tc_delta.get("index", 0)
                    if idx not in tool_calls_acc:
                        tool_calls_acc[idx] = {"id": tc_delta.get("id"), "type": "function", "function": {"name": "", "arguments": ""}}
                    if tc_delta.get("id"):
                        tool_calls_acc[idx]["id"] = tc_delta["id"]
                    fn_delta = tc_delta.get("function") or {}
                    if fn_delta.get("name"):
                        tool_calls_acc[idx]["function"]["name"] += fn_delta["name"]
                    if fn_delta.get("arguments"):
                        tool_calls_acc[idx]["function"]["arguments"] += fn_delta["arguments"]
                if choices[0].get("finish_reason"):
                    finish_reason = choices[0]["finish_reason"]

        message = {"role": "assistant", "content": "".join(content_parts) or None}
        # Flint's native template expects returned reasoning on subsequent
        # assistant turns. Preserve it as a separate field, never final text.
        if reasoning_parts:
            message["reasoning_content"] = "".join(reasoning_parts)
        if tool_calls_acc:
            message["tool_calls"] = [tool_calls_acc[i] for i in sorted(tool_calls_acc)]

        usage_estimated = False
        if not usage.get("prompt_tokens") and not usage.get("completion_tokens"):
            # This backend never sends a usage chunk during streaming (confirmed
            # live — stream_options.include_usage is a no-op here), even though
            # the non-streaming endpoint reports it accurately. Fall back to a
            # rough ~4-chars-per-token estimate rather than silently reporting 0.
            usage_estimated = True
            prompt_chars = sum(len(json.dumps(m)) for m in messages)
            if tools:
                prompt_chars += len(json.dumps(tools))
            completion_chars = len("".join(content_parts)) + len("".join(reasoning_parts)) + sum(
                len(tc["function"]["arguments"]) + len(tc["function"]["name"]) for tc in tool_calls_acc.values()
            )
            usage = {
                "prompt_tokens": max(1, prompt_chars // 4),
                "completion_tokens": max(1, completion_chars // 4),
            }

        decode_window = (
            last_delta - ttft
            if ttft is not None and last_delta is not None and last_delta > ttft
            else None
        )
        return {
            "choices": [{"message": message, "finish_reason": finish_reason}],
            "usage": usage,
            "usage_estimated": usage_estimated,
            "timings": timings,
            "generation": generation,
        }, ttft, decode_window

    # Bounded no-response retry. A StreamStall from _attempt_once() has already
    # had its response socket torn down (the SSE generator's finally ran), so
    # the next attempt is strictly sequential — at no point are two HTTP turns
    # in flight. Only a "connect" (never answered) or "first_progress" (headers
    # but nothing meaningful) stall is retried, because only those happen
    # BEFORE a meaningful SSE event/response body has begun; stream_idle /
    # turn_total mean a response was underway and are surfaced straight through
    # with their original phase classification.
    total_attempts = no_response_retries + 1
    for attempt in range(total_attempts):
        try:
            return _attempt_once()
        except InitialNoResponse as exc:
            if attempt < total_attempts - 1:
                time.sleep(retry_delay)
                continue
            raise exc.cause
        except StreamStall as exc:
            if exc.phase in ("connect", "first_progress") and attempt < total_attempts - 1:
                time.sleep(retry_delay)
                continue
            raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--spec", required=True, help="path to task_spec.json")
    ap.add_argument("--max-turns", type=int, default=6)
    ap.add_argument("--temperature", type=float, default=None,
                    help="optional per-request temperature (sent ONLY when set; "
                         "omitted = the backend serves its own launch/default "
                         "value). run_prompt_suite.py passes --temperature 0 "
                         "explicitly whenever NO generation profile is selected, "
                         "preserving the historic deterministic default")
    ap.add_argument("--timeout", type=float, default=120,
                     help="TOTAL budget for one HTTP turn, in seconds. Was a socket "
                          "INACTIVITY timeout until the 2026-08-25 timeout/liveness "
                          "redesign, which could not bound a turn at all: a stream "
                          "dribbling keepalives or usage-only chunks stayed alive "
                          "indefinitely (observed live on oMLX backends).")
    ap.add_argument("--connect-timeout", type=float, default=DEFAULT_CONNECT_TIMEOUT,
                     help="budget for TCP connect + request send + response headers "
                          f"(default {DEFAULT_CONNECT_TIMEOUT:.0f}s); clamped to --timeout")
    ap.add_argument("--first-progress-timeout", type=float, default=DEFAULT_FIRST_PROGRESS_TIMEOUT,
                     help="budget from response headers to the first MEANINGFUL SSE event "
                          f"(default {DEFAULT_FIRST_PROGRESS_TIMEOUT:.0f}s) — generous on "
                          "purpose, since a large fixed system prompt is mostly prefill and "
                          "prefill emits nothing")
    ap.add_argument("--stream-idle-timeout", type=float, default=DEFAULT_STREAM_IDLE_TIMEOUT,
                     help="budget between two MEANINGFUL SSE events "
                          f"(default {DEFAULT_STREAM_IDLE_TIMEOUT:.0f}s) — the watchdog that "
                          "actually catches a stalled response, in minutes rather than hours")
    ap.add_argument("--no-response-retries", type=int, default=DEFAULT_NO_RESPONSE_RETRIES,
                    help="additional sequential retries before any meaningful response event "
                         f"(default {DEFAULT_NO_RESPONSE_RETRIES}, maximum {MAX_NO_RESPONSE_RETRIES}); "
                         "mid-stream stalls are never retried")
    ap.add_argument("--retry-delay", type=float, default=DEFAULT_RETRY_DELAY_SECONDS,
                    help="seconds between initial no-response retries "
                         f"(default {DEFAULT_RETRY_DELAY_SECONDS:g}, maximum {MAX_RETRY_DELAY_SECONDS:g})")
    ap.add_argument("--max-tokens", type=int, default=4096,
                     help="per-turn completion cap sent as the request's max_tokens "
                          "(default 4096, matching the bench profile's own cap in "
                          "~/.hermes/profiles/bench/config.yaml) — was hardcoded to 1024 "
                          "until adversarial review finding M1, which silently truncated "
                          "longer reasoning-mode responses before a real answer")
    # Optional per-request sampling/reasoning overrides (task-specific
    # generation settings, 2026-09-22). Each is sent ONLY when given; when
    # none are given the wire body is byte-identical to the historical one
    # (temperature + max_tokens only). run_prompt_suite.py resolves a config's
    # named generation_profiles into these flags — see configs/README.md.
    ap.add_argument("--top-p", type=float, default=None,
                    help="optional per-request top_p (sent only when set)")
    ap.add_argument("--top-k", type=int, default=None,
                    help="optional per-request top_k (sent only when set)")
    ap.add_argument("--seed", type=int, default=None,
                    help="optional per-request seed, recorded exactly; backend determinism is not guaranteed")
    ap.add_argument("--min-p", type=float, default=None,
                    help="optional per-request min_p (sent only when set)")
    ap.add_argument("--repetition-penalty", type=float, default=None,
                    help="optional per-request repetition_penalty (sent only when set)")
    ap.add_argument("--presence-penalty", type=float, default=None,
                    help="optional per-request presence_penalty (sent only when set)")
    ap.add_argument("--frequency-penalty", type=float, default=None,
                    help="optional per-request frequency_penalty (sent only when set)")
    ap.add_argument("--reasoning-effort", default=None,
                    help="optional per-request reasoning_effort, forwarded EXACTLY "
                         "(e.g. 'high'/'xhigh'/'medium'/'none') — never normalized; "
                         "'none' disables thinking on backends that honor it (Mei "
                         "when --enable-thinking is unset). Sent only when set.")
    ap.add_argument("--api-key-env", default=None,
                     help="name of an env var holding a Bearer token for hosted "
                          "APIs (e.g. OPENROUTER_API_KEY) — the value is read from "
                          "this process's own environment, never passed as a CLI arg")
    args = ap.parse_args()
    if not 0 <= args.no_response_retries <= MAX_NO_RESPONSE_RETRIES:
        ap.error(
            f"--no-response-retries must be between 0 and {MAX_NO_RESPONSE_RETRIES}"
        )
    if not 0 <= args.retry_delay <= MAX_RETRY_DELAY_SECONDS:
        ap.error(
            f"--retry-delay must be between 0 and {MAX_RETRY_DELAY_SECONDS:g} seconds"
        )

    api_key = os.environ.get(args.api_key_env) if args.api_key_env else None
    if args.api_key_env and not api_key:
        sys.exit(f"--api-key-env {args.api_key_env} was given but that env var is unset")

    spec = json.loads(open(args.spec).read())
    tools = spec.get("tools") or None
    mock_responses = spec.get("mock_tool_responses", {})
    force_errors = set(spec.get("force_tool_error", []))

    messages = []
    if spec.get("system_prompt"):
        messages.append({"role": "system", "content": spec["system_prompt"]})
    messages.append({"role": "user", "content": spec["user_prompt"]})

    all_tool_calls = []
    tool_history = []  # [{"name":..., "args_key":..., "result_text":..., "is_failure": bool}]
    guardrail_warned = set()
    prompt_tokens = completion_tokens = 0
    start = time.time()
    error = None
    timeout_phase = None
    final_text = ""
    turns = 0
    ttft_seconds = None  # time-to-first-token of the FIRST API call in this run
    # Summed decode windows across every turn: first token to last token, per
    # turn. Divided into completion_tokens this gives a decode rate that
    # excludes prefill AND whatever the server does after the final token.
    decode_window_seconds = 0.0
    usage_estimated = False
    reasoning_token_counts = []
    total_cost_usd = None  # only hosted/metered backends (e.g. OpenRouter)
    # report this in their usage object; stays None for local models
    # Backend-reported prefill/decode split, summed over the run's turns.
    # Populated only by backends that send a `timings` object (llama-server);
    # stays None elsewhere, so a mixed leaderboard never silently compares a
    # measured value against an absent one.
    backend_prefill_ms = None
    backend_generate_ms = None
    # llama-server also reports cache_n, the prompt tokens served from its
    # cache. Comparable to Mei's cached_tokens, so the two engines' cache hit
    # rates can be read off the same axis.
    backend_cached_tokens = None
    # Resolved per-request sampler/effort metadata (2026-09-22): the exact
    # sampling/reasoning fields sent on the wire (first turn; arguments are
    # constant across turns), or None when no request was ever made.
    generation = None

    try:
        for turns in range(1, args.max_turns + 1):
            resp, turn_ttft, turn_decode_window = call_backend_streaming(
                args.base_url, args.model, messages, tools, args.temperature, args.timeout,
                args.max_tokens,
                top_p=args.top_p,
                top_k=args.top_k,
                min_p=args.min_p,
                repetition_penalty=args.repetition_penalty,
                presence_penalty=args.presence_penalty,
                frequency_penalty=args.frequency_penalty,
                reasoning_effort=args.reasoning_effort,
                seed=args.seed,
                api_key=api_key,
                connect_timeout=args.connect_timeout,
                first_progress_timeout=args.first_progress_timeout,
                stream_idle_timeout=args.stream_idle_timeout,
                no_response_retries=args.no_response_retries,
                retry_delay=args.retry_delay,
            )
            if ttft_seconds is None:
                ttft_seconds = turn_ttft
            if generation is None and resp.get("generation") is not None:
                generation = resp["generation"]
            if turn_decode_window:
                decode_window_seconds += turn_decode_window
            if resp.get("usage_estimated"):
                usage_estimated = True
            usage = resp.get("usage", {})
            prompt_tokens += usage.get("prompt_tokens", 0)
            completion_tokens += usage.get("completion_tokens", 0)
            details = usage.get("completion_tokens_details") or {}
            reasoning_count = details.get("reasoning_tokens")
            reasoning_token_counts.append(reasoning_count if type(reasoning_count) is int else None)
            if usage.get("cost") is not None:
                total_cost_usd = (total_cost_usd or 0) + usage["cost"]
            turn_timings = resp.get("timings") or {}
            if turn_timings.get("prompt_ms") is not None:
                backend_prefill_ms = (backend_prefill_ms or 0.0) + turn_timings["prompt_ms"]
            if turn_timings.get("predicted_ms") is not None:
                backend_generate_ms = (backend_generate_ms or 0.0) + turn_timings["predicted_ms"]
            if turn_timings.get("cache_n") is not None:
                backend_cached_tokens = (backend_cached_tokens or 0) + turn_timings["cache_n"]

            choice = resp["choices"][0]
            msg = choice["message"]
            messages.append(msg)

            tool_calls = msg.get("tool_calls") or []
            if choice.get("finish_reason") == "length":
                # A response cut off mid-generation (hit max_tokens) is NOT
                # the model's real final answer — grading it as one
                # silently penalizes exactly the models this benchmark
                # deliberately runs in high-reasoning/thinking mode
                # (adversarial review finding M1): a longer reasoning
                # trace is more likely to hit the ceiling before reaching
                # a real answer. Surface it as a run error instead of a
                # graded (near-certainly wrong) response.
                #
                # Checked BEFORE `if not tool_calls`, not just inside it
                # (3rd adversarial review, low finding): a tool call can
                # ALSO be truncated mid-arguments by hitting max_tokens —
                # the old code only ever checked this when tool_calls was
                # empty, so a cut-off tool call's mangled JSON arguments
                # (caught downstream as {"_raw": ...} on a JSONDecodeError)
                # got graded as a real, if malformed, tool call — the same
                # unfairness M1 was written to prevent, just one branch
                # over.
                error = (
                    f"response truncated (finish_reason=length) before a final "
                    f"answer — max_tokens={args.max_tokens} was likely too low for "
                    f"this turn, not a real answer to grade"
                )
                break
            if not tool_calls:
                final_text = msg.get("content") or ""
                break

            for tc in tool_calls:
                fn = tc["function"]
                try:
                    fn_args = json.loads(fn.get("arguments") or "{}")
                except json.JSONDecodeError:
                    fn_args = {"_raw": fn.get("arguments")}
                all_tool_calls.append({"name": fn["name"], "arguments": fn_args})

                is_failure = True
                if fn["name"] in force_errors:
                    # Wording deliberately realistic — must not reveal this is a
                    # scripted/mock harness (a model that spots "simulated" or
                    # "benchmark" in a tool result reasonably starts discounting
                    # ALL tool output as fake, including genuinely good results
                    # later in the same run — confirmed live 2026-08-20).
                    result_text = json.dumps({"error": f"{fn['name']}: request failed (connection reset)"})
                elif fn["name"] in mock_responses:
                    result_text = mock_responses[fn["name"]]
                    is_failure = False
                else:
                    # Same realism requirement — a tool the task didn't script a
                    # response for should look like an ordinary failure, not a
                    # giveaway that the harness is scripted.
                    result_text = json.dumps({"error": f"{fn['name']}: service temporarily unavailable"})

                args_key = json.dumps(fn_args, sort_keys=True)
                warning = (guardrail_warning(tool_history, fn["name"], args_key, guardrail_warned)
                           if spec.get("tool_loop_warnings", True) else None)
                tool_history.append(
                    {"name": fn["name"], "args_key": args_key, "result_text": result_text, "is_failure": is_failure}
                )
                if warning:
                    result_text = result_text + "\n\n" + warning

                messages.append(
                    {
                        "role": "tool",
                        # `tc.get("id", fn["name"])` (3rd adversarial
                        # review, low finding): tool_calls_acc's streaming
                        # accumulation always sets the "id" KEY, even when
                        # no chunk ever carried a real id (it defaults to
                        # None at index-creation time and is only
                        # overwritten if a later delta has a truthy one) —
                        # so the key was never actually MISSING, just None,
                        # and dict.get's default only fires on a missing
                        # key, not a None value. `or` falls back correctly
                        # on both.
                        "tool_call_id": tc.get("id") or fn["name"],
                        "content": result_text,
                    }
                )
        else:
            error = f"exceeded max_turns ({args.max_turns}) without a final non-tool-call response"
    except StreamStall as e:
        # Explicitly phase-tagged so a log row can tell "the engine stalled
        # mid-stream" (first_progress/stream_idle — the observed oMLX
        # failure) apart from "this model is simply slower than one turn's
        # ceiling" (turn_total) and "the backend never answered" (connect).
        timeout_phase = e.phase
        error = f"stream stalled ({e.phase}): {e}"
    except urllib.error.URLError as e:
        error = f"request failed: {e}"
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        error = f"unexpected response shape: {e}"
    except (TimeoutError, http.client.HTTPException, OSError) as e:
        # A read timeout (socket.timeout IS TimeoutError, but is NOT a
        # urllib.error.URLError subclass, so it fell straight through the
        # handler above uncaught) or a stream cut short mid-response
        # (http.client.IncompleteRead) used to crash this process entirely
        # — adversarial review finding M3. run_prompt_suite.py's JSON-decode
        # of empty stdout then silently produced `pass: false, run_error:
        # null`, indistinguishable from a genuine graded model failure.
        error = f"connection error mid-request: {type(e).__name__}: {e}"

    # Tool-call parsing here is regex/text-based, not schema-validated — a
    # model can emit a call to a name it was never actually offered (and a
    # misconfigured proxy/filter upstream can silently drop tools before the
    # model ever sees them). Surface that mismatch explicitly rather than
    # letting a check accidentally pass on a hallucinated tool name.
    declared_names = {t["function"]["name"] for t in (tools or [])}
    hallucinated_tool_calls = [c["name"] for c in all_tool_calls if c["name"] not in declared_names]

    wall = time.time() - start
    result = {
        "messages": messages,
        "tool_calls": all_tool_calls,
        "hallucinated_tool_calls": hallucinated_tool_calls,
        "final_text": final_text,
        "turns": turns,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "reasoning_tokens": (
            sum(reasoning_token_counts)
            if reasoning_token_counts and None not in reasoning_token_counts else None
        ),
        "wall_seconds": round(wall, 3),
        "tokens_per_second": round(completion_tokens / wall, 2) if wall > 0 else None,
        "ttft_seconds": round(ttft_seconds, 3) if ttft_seconds is not None else None,
        "decode_window_seconds": round(decode_window_seconds, 3) if decode_window_seconds > 0 else None,
        # Backend-measured, not derived. None for backends that report no
        # timings — never coerced to 0, so an absent measurement can never be
        # mistaken for a fast one.
        "backend_prefill_seconds": (
            round(backend_prefill_ms / 1000.0, 3) if backend_prefill_ms is not None else None),
        "backend_generate_seconds": (
            round(backend_generate_ms / 1000.0, 3) if backend_generate_ms is not None else None),
        "backend_cached_tokens": backend_cached_tokens,
        "usage_estimated": usage_estimated,
        "total_cost_usd": total_cost_usd,
        # Immutable resolved sampler/effort metadata (2026-09-22): the exact
        # per-request sampling/reasoning fields sent on the wire, or None when
        # no request was ever made. See build_chat_body() for the field set.
        "generation": generation,
        "error": error,
        "timeout_phase": timeout_phase,
    }
    print(json.dumps(result, indent=2))
    sys.exit(1 if error else 0)


if __name__ == "__main__":
    main()
