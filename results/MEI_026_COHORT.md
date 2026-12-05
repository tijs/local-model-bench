# Mei 0.26.0 model benchmark comparison

Held-out synthetic household workflows and Python automation on a 32 GiB Apple M1 Max running macOS 27.2.1 (26B131).
The task suite is pinned to [854d6c09](https://github.com/tijs/local-model-bench/commit/854d6c09ffc32e6b18b3bae341229146f70e9ea5).
Every profile uses the same published [Mei 0.26.0](https://github.com/tijs/mei/releases/tag/v0.26.0) binary and Metal library.
Each number describes one predeclared run with seed 17. These runs measure the configured serving profiles and use synthetic data.

This first report covers the two compact profiles. The remaining Mei profiles will be added from fresh runs.

![Household and Python tasks passed on Mei 0.26.0](charts/mei-026-cohort/task-passes.png)

| Model | Context | Household | Python | Mean task time | Peak host wired increase | GiraffeBench |
|---|---:|---:|---:|---:|---:|---|
| Gemma 4 E4B | 8,192 | 7/12 | 1/3 | 44.2 s | 5.23 GiB | Fail |
| Inkling 2 Mini 2-bit | 4,096 | 10/12 | 1/3 | 263.3 s | 10.57 GiB | Fail |

Prompt-state reuse was off across the cohort. Compact profiles used their shipped context ceilings. Larger profiles used 16,384 tokens.
Mean task time covers all household and Python attempts, including task failures. Peak wired memory is the system-wide increase above the median pre-launch baseline. It measures part of host memory usage.
Inkling's initial 4,096-token run exposed a harness stop on a [4,136-token context rejection](../artifacts/mei026-cohort-20261205-inkling-2-mini-2bit-seed17/outcome.json). The benchmark now scores that explicit API response as a task failure and continues. Gemma completed before the fix and encountered no such response.
Inkling's [recovery receipt](../artifacts/mei026-cohort-20261205-inkling-reminder-replay/README.md) confirms the final Python failure as a malformed tool call and records the separate visual trial.
The [Mei model guide](https://github.com/tijs/mei/blob/v0.26.0/docs/MODELS.md) reports separate physical footprint measurements for the 16 GB fit estimates.

## Walking giraffe

One default visual trial per profile. A pass requires a canvas, animation motion and no browser errors. Inspect the preview and animation to judge the model's output.

- **Gemma 4 E4B** · default · trial 1 · 47.7 s · Fail · [Preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T115519Z_mlx-community_gemma-4-e4b-it-4bit_te5iobw9/preview.png) · [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T115519Z_mlx-community_gemma-4-e4b-it-4bit_te5iobw9/walk.gif) · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T115519Z_mlx-community_gemma-4-e4b-it-4bit_te5iobw9/transcript.json)
- **Inkling 2 Mini 2-bit** · default · trial 1 · 221.7 s · Fail · Preview unavailable · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T132441Z_VisualInference_Inkling-2-Mini-MLX-2bit_r2hvzhp_/transcript.json)

## Run evidence

- **Gemma 4 E4B** · [Configuration](../configs/mei-026-cohort-20261205/gemma-4-e4b-4bit-seed17-api-seed.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-gemma-4-e4b-4bit-seed17-api-seed/outcome.json) · [Household](../results/standin/runs/20261205T114305Z-e0fad74b/manifest.json) · [Python](../results/automation/runs/20261205T115056Z-5059aee1/manifest.json)
- **Inkling 2 Mini 2-bit** · [Configuration](../configs/mei-026-cohort-20261205/inkling-2-mini-2bit-seed17-context.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-inkling-2-mini-2bit-seed17-context/outcome.json) · [Household](../results/standin/runs/20261205T121011Z-73099d77/manifest.json) · [Python](../results/automation/runs/20261205T130320Z-1211f61d/manifest.json)

[Historical v9.11.5 comparison](QUEUED_CHALLENGERS_FINAL.md).
