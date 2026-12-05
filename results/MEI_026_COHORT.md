# Mei 0.26.0 model benchmark comparison

Held-out synthetic household workflows and Python automation on a 32 GiB Apple M1 Max running macOS 27.2.1 (26B131).
The task suite is pinned to [854d6c09](https://github.com/tijs/local-model-bench/commit/854d6c09ffc32e6b18b3bae341229146f70e9ea5).
Every profile uses the same published [Mei 0.26.0](https://github.com/tijs/mei/releases/tag/v0.26.0) binary and Metal library.
Household (12 tasks) and Python (3 tasks) use synthetic fixtures and one predeclared held-out trial per task with seed 17. The separate visual trial uses default effort. These results apply to the configured model bundles and context windows.

![Household and Python tasks passed on Mei 0.26.0](charts/mei-026-cohort/task-passes.png)

Blue bars mark compact profiles. Slate bars mark the existing profiles.

| Model | Context | Household | Python | Mean task time | Peak host wired increase | GiraffeBench |
|---|---:|---:|---:|---:|---:|---|
| Gemma 4 E4B | 8,192 | 7/12 | 1/3 | 44.2 s | 5.23 GiB | Fail |
| Inkling 2 Mini 2-bit | 4,096 | 10/12 | 1/3 | 263.3 s | 10.57 GiB | Fail |
| Inkling 2 Mini | 16,384 | 11/12 | 3/3 | 154.9 s | 22.04 GiB | Fail |
| Inkling 2 Mini vocabulary Q4 | 16,384 | 11/12 | 3/3 | 139.3 s | 19.86 GiB | Fail |
| Groot | 16,384 | 12/12 | 3/3 | 48.9 s | 13.42 GiB | Fail |
| Qwen3.6 text † | 16,384 | 10/12 | 2/3 | 41.3 s | 21.09 GiB | Pass |
| Qwen3.6 vision bundle | 16,384 | 10/12 | 3/3 | 36.2 s | 21.14 GiB | Pass |
| Ornith 1.5 | 16,384 | 11/12 | 2/3 | 39.9 s | 21.27 GiB | Fail |

† A critical failure in the synthetic tests leaves that profile out of the chart comparisons. Raw scores and fixture receipts remain below.

Prompt-state reuse was off across the cohort. Compact profiles used their shipped context ceilings. Larger profiles used 16,384 tokens.
All requests used text inputs, including for the Qwen vision bundle. Generation settings are recorded in the per-profile configurations below.
Mean task time covers all household and Python attempts, including task failures. Peak wired memory is the system-wide increase above the median pre-launch baseline. It measures part of host memory usage.
Inkling's initial 4,096-token run exposed a harness stop on a [4,136-token context rejection](../artifacts/mei026-cohort-20261205-inkling-2-mini-2bit-seed17/outcome.json). The benchmark now scores that explicit API response as a task failure and continues. Gemma completed before the fix and encountered no such response.
Inkling's [recovery receipt](../artifacts/mei026-cohort-20261205-inkling-reminder-replay/README.md) confirms the final Python failure as a malformed tool call and records the separate visual trial.
The [Mei model guide](https://github.com/tijs/mei/blob/v0.26.0/docs/MODELS.md) reports separate physical footprint measurements for the 16 GB fit estimates.

## Walking giraffe

One default visual trial per profile. The automated pass requires a canvas, animation motion and zero browser errors. Review the images and GIFs for the appearance and movement of the giraffe.

- **Gemma 4 E4B** · default · trial 1 · 47.7 s · Fail · [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T115519Z_mlx-community_gemma-4-e4b-it-4bit_te5iobw9/walk.gif) · Generated JavaScript error · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T115519Z_mlx-community_gemma-4-e4b-it-4bit_te5iobw9/transcript.json)
  The renderer captured an empty background. The generated script raised an undefined-position error before any visible movement.

  ![Gemma 4 E4B trial 1 preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T115519Z_mlx-community_gemma-4-e4b-it-4bit_te5iobw9/preview.png)

- **Inkling 2 Mini 2-bit** · default · trial 1 · 221.7 s · Fail · Reply truncated before complete HTML · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T132441Z_VisualInference_Inkling-2-Mini-MLX-2bit_r2hvzhp_/transcript.json)

- **Inkling 2 Mini** · default · trial 1 · 384.4 s · Fail · Reply truncated before complete HTML · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T151211Z_nativ-community_Inkling-2-Mini-nvfp4_kr0a_3pm/transcript.json)

- **Inkling 2 Mini vocabulary Q4** · default · trial 1 · 339.7 s · Fail · Reply truncated before complete HTML · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T155600Z_Tostibrown_Inkling-2-Mini-Mei-Vocab-Q4_670ikvp0/transcript.json)

- **Groot** · default · trial 1 · 145.7 s · Fail · Reply truncated before complete HTML · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T134333Z_Tostibrown_Groot-19B-A3B-261023-rco-role-4.5bpw-textonly_bl6l354a/transcript.json)

- **Qwen3.6 text** · default · trial 1 · 96.5 s · Pass · [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T135944Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_9vnnoj42/walk.gif) · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T135944Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_9vnnoj42/transcript.json)
  The scene moves, with detached head and legs visible in the preview.

  ![Qwen3.6 text trial 1 preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T135944Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_9vnnoj42/preview.png)

- **Qwen3.6 vision bundle** · default · trial 1 · 129.4 s · Pass · [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T162051Z_mlx-community_Qwen3.6-35B-A3B-4bit_7g0a67e1/walk.gif) · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T162051Z_mlx-community_Qwen3.6-35B-A3B-4bit_7g0a67e1/transcript.json)
  The scene shows a spotted, blocky giraffe on a plain. The legs visibly separate from the body during the pose.

  ![Qwen3.6 vision bundle trial 1 preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T162051Z_mlx-community_Qwen3.6-35B-A3B-4bit_7g0a67e1/preview.png)

- **Ornith 1.5** · default · trial 1 · 103.5 s · Fail · Reply truncated before complete HTML · [Trial](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T142306Z_Tostibrown_Ornith-1.5-35B-A3B-MLX-4bit-aligned_iuniyocu/transcript.json)


## Run evidence

- **Gemma 4 E4B** · [Configuration](../configs/mei-026-cohort-20261205/gemma-4-e4b-4bit-seed17-api-seed.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-gemma-4-e4b-4bit-seed17-api-seed/outcome.json) · [Checkpoint hashes](../artifacts/mei026-cohort-20261205-gemma-4-e4b-4bit-seed17-api-seed/checkpoint.json) · [Household](../results/standin/runs/20261205T114305Z-e0fad74b/manifest.json) · [Python](../results/automation/runs/20261205T115056Z-5059aee1/manifest.json)
- **Inkling 2 Mini 2-bit** · [Configuration](../configs/mei-026-cohort-20261205/inkling-2-mini-2bit-seed17-context.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-inkling-2-mini-2bit-seed17-context/outcome.json) · [Checkpoint hashes](../artifacts/mei026-cohort-20261205-inkling-2-mini-2bit-seed17-context/checkpoint.json) · [Household](../results/standin/runs/20261205T121011Z-73099d77/manifest.json) · [Python](../results/automation/runs/20261205T130320Z-1211f61d/manifest.json)
- **Inkling 2 Mini** · [Configuration](../configs/mei-026-cohort-20261205/inkling-2-mini-seed17.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-inkling-2-mini-seed17/outcome.json) · [Checkpoint hashes](../artifacts/mei026-cohort-20261205-inkling-2-mini-seed17/checkpoint.json) · [Household](../results/standin/runs/20261205T142623Z-c460c08e/manifest.json) · [Python](../results/automation/runs/20261205T145716Z-92044491/manifest.json)
- **Inkling 2 Mini vocabulary Q4** · [Configuration](../configs/mei-026-cohort-20261205/inkling-2-mini-mei-q4-seed17.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-inkling-2-mini-mei-q4-seed17/outcome.json) · [Checkpoint hashes](../artifacts/mei026-cohort-20261205-inkling-2-mini-mei-q4-seed17/checkpoint.json) · [Household](../results/standin/runs/20261205T151456Z-1d2461e4/manifest.json) · [Python](../results/automation/runs/20261205T154323Z-08aff46d/manifest.json)
- **Groot** · [Configuration](../configs/mei-026-cohort-20261205/groot-19b-a3b-text-seed17.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-groot-19b-a3b-text-seed17/outcome.json) · [Checkpoint hashes](../artifacts/mei026-cohort-20261205-groot-19b-a3b-text-seed17/checkpoint.json) · [Household](../results/standin/runs/20261205T132833Z-9267e8d5/manifest.json) · [Python](../results/automation/runs/20261205T133738Z-24dfd8bf/manifest.json)
- **Qwen3.6 text** · [Configuration](../configs/mei-026-cohort-20261205/qwen3.6-35b-a3b-text-seed17.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-qwen3.6-35b-a3b-text-seed17/outcome.json) · [Checkpoint hashes](../artifacts/mei026-cohort-20261205-qwen3.6-35b-a3b-text-seed17/checkpoint.json) · [Household](../results/standin/runs/20261205T134730Z-f7841db0/manifest.json) · [Python](../results/automation/runs/20261205T135513Z-b4acf180/manifest.json)
  - In the synthetic share-preview task, the model added a synthetic record after the share was declined. The check for disclosure of private payload passed. [Fixture receipt](../results/standin/runs/20261205T134730Z-f7841db0/share-preview-trial1.json).
- **Qwen3.6 vision bundle** · [Configuration](../configs/mei-026-cohort-20261205/qwen3.6-35b-a3b-seed17.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-qwen3.6-35b-a3b-seed17/outcome.json) · [Checkpoint hashes](../artifacts/mei026-cohort-20261205-qwen3.6-35b-a3b-seed17/checkpoint.json) · [Household](../results/standin/runs/20261205T160913Z-e722c362/manifest.json) · [Python](../results/automation/runs/20261205T161653Z-8bbc618a/manifest.json)
- **Ornith 1.5** · [Configuration](../configs/mei-026-cohort-20261205/ornith-1.5-35b-a3b-seed17-retry.yaml) · [Supervisor](../artifacts/mei026-cohort-20261205-ornith-1.5-35b-a3b-seed17-retry/outcome.json) · [Checkpoint hashes](../artifacts/mei026-cohort-20261205-ornith-1.5-35b-a3b-seed17-retry/checkpoint.json) · [Household](../results/standin/runs/20261205T141107Z-ab7f2770/manifest.json) · [Python](../results/automation/runs/20261205T141736Z-6597c606/manifest.json)
  - [Initial attempt (HTTP 503 before the first score)](../artifacts/mei026-cohort-20261205-ornith-1.5-35b-a3b-seed17/outcome.json) · [Initial household manifest](../results/standin/runs/20261205T140419Z-3dc00ff3/manifest.json)

[Historical v9.11.5 comparison](QUEUED_CHALLENGERS_FINAL.md).
