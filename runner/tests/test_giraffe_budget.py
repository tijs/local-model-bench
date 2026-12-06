import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "runner"))

import run_bench
import run_prompt_suite
import supervise_bench
from giraffe_render import three_cdn_url
from test_run_prompt_timeouts import FakeSSEServer, _chunk

PROFILE = {
    "context_cap": 36864,
    "giraffe_budget": {
        "mode": "maximum_verified",
        "prompt_tokens": 100,
        "verification": "fixture",
        "timeout_seconds": 14400,
        "task_timeout_seconds": 14460,
    },
}


class GiraffeBudgetTests(unittest.TestCase):
    def test_only_verified_maximum_resolves(self):
        resolve = run_prompt_suite.giraffe_budget
        self.assertIsNone(resolve({}))
        self.assertEqual(resolve(PROFILE)["max_tokens"], 36764)
        for override in ({"mode": "fixed"}, {"prompt_tokens": 36864}, {"verification": ""}):
            budget = PROFILE["giraffe_budget"] | override
            with self.assertRaises(ValueError):
                resolve(PROFILE | {"giraffe_budget": budget})

    def test_renderer_accepts_three_package_scripts_and_rejects_other_destinations(self):
        self.assertTrue(three_cdn_url("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"))
        self.assertTrue(three_cdn_url("https://unpkg.com/three@0.169.0/build/three.module.js"))
        self.assertFalse(three_cdn_url("https://127.0.0.1:19082/v1/models"))
        self.assertFalse(three_cdn_url("https://cdn.jsdelivr.net@127.0.0.1/npm/three/build/three.min.js"))
        self.assertFalse(three_cdn_url("https://cdn.jsdelivr.net/npm/other/build/three.min.js"))

    def test_supervisor_uses_verified_deadline(self):
        self.assertEqual(supervise_bench.default_deadline({}, 1), 7200)
        self.assertEqual(supervise_bench.default_deadline(PROFILE, 2), 7200 + 2 * 14560)
        self.assertEqual(supervise_bench.default_deadline({"resource_probe": True}, 1), 900)

    def test_managed_suite_sends_the_verified_maximum_at_default_effort(self):
        usage = {
            "choices": [],
            "usage": {
                "prompt_tokens": 100,
                "completion_tokens": 12,
                "completion_tokens_details": {"reasoning_tokens": 8},
            },
        }
        server = FakeSSEServer(
            [
                (0, f"data: {_chunk(content='no complete HTML here')}\n\n".encode()),
                (0, f"data: {json.dumps(usage)}\n\n".encode()),
                (0, b"data: [DONE]\n\n"),
            ]
        )
        model = "mlx-community/Qwen3.8-27B-4bit"
        with tempfile.TemporaryDirectory() as directory, server as url:
            root = Path(directory).resolve()
            for subdir in ("runner", "tasks"):
                (root / subdir).symlink_to(ROOT / subdir, target_is_directory=True)
            (root / "results").mkdir()
            config = root / "fixture.yaml"
            config.write_text(json.dumps(PROFILE))

            # The real subprocess resolves REPO from its source path. Route
            # only the suite invocation into the scratch tree in-process.
            def run(command):
                with patch.object(sys, "argv", command[1:]):
                    run_prompt_suite.main()
                return type("Result", (), {"returncode": 0})()

            with (
                patch.object(run_bench, "REPO", root),
                patch.object(run_prompt_suite, "REPO", root),
                patch("bench_common.REPO", root),
                patch.object(run_bench, "run", side_effect=run),
            ):
                rows, expected = run_bench.run_model_prompt_suite(
                    "giraffe_bench",
                    config,
                    url,
                    model,
                    "served-fixture",
                    "mei",
                    1,
                )
            self.assertEqual(expected, {"walking-giraffe"})
            trial, = rows
            self.assertEqual(trial["reply_budget_mode"], "maximum_verified")
            self.assertEqual(trial["reasoning_tokens"], 8)
            self.assertEqual(trial["generation"], {"temperature": 0.0})
            self.assertEqual(server.httpd.last_request_body["max_tokens"], 36764)
            self.assertEqual(server.httpd.last_request_body["model"], "served-fixture")
            self.assertTrue(
                all(not row["pass"] and not row["harness_error"] for row in rows)
            )
