import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "runner"))

import run_bench
import run_prompt_suite
import supervise_bench
from giraffe_render import three_cdn_url
from test_run_prompt_timeouts import FakeSSEServer, _chunk

SPEC = yaml.safe_load((ROOT / "tasks/giraffe_bench.yaml").read_text())


class GiraffeEffortTests(unittest.TestCase):
    def test_fixed_and_maximum_budgets_resolve_to_distinct_limits(self):
        fixed = {"mode": "fixed", "max_tokens": 12288, "timeout_seconds": 900, "task_timeout_seconds": 960}
        config = {"giraffe_reasoning_efforts": {}, "context_cap": 36864, "giraffe_budget": fixed}
        trial, = run_prompt_suite.suite_tasks("giraffe_bench", SPEC, config, "fixture")
        self.assertEqual(trial["reasoning_budget"]["max_tokens"], 12288)
        config["giraffe_budget"] = {
            "mode": "maximum_verified", "prompt_tokens": 48, "verification": "fixture",
            "timeout_seconds": 14400, "task_timeout_seconds": 14460,
        }
        trial, = run_prompt_suite.suite_tasks("giraffe_bench", SPEC, config, "fixture")
        self.assertEqual(trial["reasoning_budget"]["max_tokens"], 36816)
        config["giraffe_budget"]["prompt_tokens"] = 36864
        with self.assertRaises(ValueError):
            run_prompt_suite.suite_tasks("giraffe_bench", SPEC, config, "fixture")

    def test_renderer_accepts_three_package_scripts_and_rejects_other_destinations(self):
        self.assertTrue(three_cdn_url("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"))
        self.assertTrue(three_cdn_url("https://unpkg.com/three@0.169.0/build/three.module.js"))
        self.assertFalse(three_cdn_url("https://127.0.0.1:19082/v1/models"))
        self.assertFalse(three_cdn_url("https://cdn.jsdelivr.net@127.0.0.1/npm/three/build/three.min.js"))
        self.assertFalse(three_cdn_url("https://cdn.jsdelivr.net/npm/other/build/three.min.js"))

    def test_model_specific_scales_and_unknown_fallback(self):
        scenarios = [
            ("mlx-community/Qwen3.8-27B-4bit", {}, ["low", "medium", "xhigh"]),
            ("bartowski/Muse-Glimmer-30B-GGUF:Q4_K_M", {}, ["low", "medium", "high"]),
            (
                "fixture",
                {
                    "generation_profiles": {
                        "high": {"reasoning_effort": "xhigh"},
                        "practical": {"reasoning_effort": "medium"},
                    }
                },
                ["medium", "xhigh"],
            ),
            (
                "fixture",
                {"generation_profiles": {"a": {"reasoning_effort": "medium"}}},
                [None],
            ),
            (
                "fixture",
                {"giraffe_reasoning_efforts": {"low": "minimal", "high": "max"}},
                ["minimal", "max"],
            ),
        ]
        for model, config, expected in scenarios:
            with self.subTest(model=model, config=config):
                tasks = run_prompt_suite.suite_tasks(
                    "giraffe_bench", SPEC, config, model
                )
                self.assertEqual(
                    [task.get("reasoning_effort") for task in tasks], expected
                )
                self.assertEqual(len({task["id"] for task in tasks}), len(expected))
                self.assertTrue(
                    all(
                        task["prompt_spec"] == SPEC["tasks"][0]["prompt_spec"]
                        for task in tasks
                    )
                )

    def test_supervisor_reserves_time_for_all_effort_trials(self):
        cfg = {"model": "mlx-community/Qwen3.8-27B-4bit"}
        budget = SPEC["reasoning_budget"]["task_timeout_seconds"]
        self.assertGreaterEqual(
            supervise_bench.default_deadline(cfg, 2), 7200 + 6 * budget
        )
        self.assertEqual(
            supervise_bench.default_deadline(cfg | {"resource_probe": True}, 1), 7200
        )

    def test_managed_suite_sends_three_distinct_efforts_and_keeps_rows(self):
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
            config.write_text("{}")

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
            self.assertEqual(
                expected,
                {
                    "walking-giraffe-low",
                    "walking-giraffe-medium",
                    "walking-giraffe-high",
                },
            )
            self.assertEqual(
                [row["generation"]["reasoning_effort"] for row in rows],
                ["low", "medium", "xhigh"],
            )
            self.assertEqual([row["reasoning_tokens"] for row in rows], [8, 8, 8])
            self.assertEqual(
                server.httpd.last_request_body["max_tokens"],
                SPEC["reasoning_budget"]["max_tokens"],
            )
            self.assertEqual(server.httpd.last_request_body["model"], "served-fixture")
            self.assertTrue(
                all(not row["pass"] and not row["harness_error"] for row in rows)
            )
