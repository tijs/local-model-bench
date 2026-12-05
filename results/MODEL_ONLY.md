# Model-only benchmark

Native HTTP model behavior with mocked tools. No coding-agent, Peixinho application, or historical composite score is claimed.

Hermes-specific workloads are retired. Historical rows remain in log.jsonl and the legacy leaderboard.

| Model | Engine | Config | Runner | Suite | Profile | Passed / rows | Harness errors | Median output tok/s (wall) | Median TTFT s |
|---|---|---|---|---|---|---:|---:|---:|---:|
| OsaurusAI/Flint-40B-A2.5B-JANGH2 | mei | 905cd2922f41 | 679bba5284e1 | model_tools | model_card | 11/24 | 0 | 28.61 | 3.08 |
| OsaurusAI/Flint-40B-A2.5B-JANGH2 | mei | 905cd2922f41 | 679bba5284e1 | sanity | deterministic | 6/6 | 0 | 36.48 | 1.13 |
| Tostibrown/Groot-19B-A3B-261023-rco-role-4.5bpw-textonly | mei | 9d4fc4ed97dd | 60471944bcbe | giraffe_bench | default | 0/1 | 0 | 56.24 | 0.39 |
| Tostibrown/Inkling-2-Mini-Mei-Vocab-Q4 | mei | e4fd4042b2cb | 4098dec89aae | giraffe_bench | default | 0/1 | 0 | 24.12 | 0.88 |
| Tostibrown/Ornith-1.5-35B-A3B-MLX-4bit-aligned | mei | 7168d691049b | 4098dec89aae | giraffe_bench | default | 0/1 | 0 | 79.13 | 0.40 |
| Tostibrown/Qwen3.6-35B-A3B-4bit-textonly | mei | bb2c25b6aa38 | 60471944bcbe | giraffe_bench | default | 1/1 | 0 | 79.23 | 0.39 |
| VisualInference/Inkling-2-Mini-MLX-2bit | mei | 68bbfe5fadb1 | 620e3b6fe3a9 | giraffe_bench | default | 0/1 | 0 | 18.08 | 1.53 |
| mlx-community/Qwen3.6-35B-A3B-4bit | mei | d3a80cfed71f | 4098dec89aae | giraffe_bench | default | 1/1 | 0 | 59.33 | 0.44 |
| mlx-community/gemma-4-e4b-it-4bit | mei | 6377b90d21fa | 3ee89be4cddf | giraffe_bench | default | 0/1 | 0 | 46.18 | 0.48 |
| nativ-community/Inkling-2-Mini-nvfp4 | mei | ba575e6cc89b | 4098dec89aae | giraffe_bench | default | 0/1 | 0 | 21.31 | 0.98 |

Groups retain configuration and runner identity. Sanity is a gate; model_tools uses a neutral prompt and six simulated tools. Output rate divides completion tokens by total task wall time, including prefill and tool turns. Single trials and timing samples do not establish a front-runner.

## GiraffeBench visuals

- mlx-community/Qwen3.6-35B-A3B-4bit · mei · 2026-12-05T16:20:57Z · trial 1 · default · 129.4s · Pass · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261205T162051Z_mlx-community_Qwen3.6-35B-A3B-4bit_7g0a67e1/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261205T162051Z_mlx-community_Qwen3.6-35B-A3B-4bit_7g0a67e1/walk.gif)
- Tostibrown/Inkling-2-Mini-Mei-Vocab-Q4 · mei · 2026-12-05T15:56:00Z · trial 1 · default · 339.7s · Fail · Preview unavailable
- nativ-community/Inkling-2-Mini-nvfp4 · mei · 2026-12-05T15:12:11Z · trial 1 · default · 384.4s · Fail · Preview unavailable
- Tostibrown/Ornith-1.5-35B-A3B-MLX-4bit-aligned · mei · 2026-12-05T14:23:06Z · trial 1 · default · 103.5s · Fail · Preview unavailable
- Tostibrown/Qwen3.6-35B-A3B-4bit-textonly · mei · 2026-12-05T13:59:49Z · trial 1 · default · 96.5s · Pass · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261205T135944Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_9vnnoj42/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261205T135944Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_9vnnoj42/walk.gif)
- Tostibrown/Groot-19B-A3B-261023-rco-role-4.5bpw-textonly · mei · 2026-12-05T13:43:33Z · trial 1 · default · 145.7s · Fail · Preview unavailable
- VisualInference/Inkling-2-Mini-MLX-2bit · mei · 2026-12-05T13:24:41Z · trial 1 · default · 221.7s · Fail · Preview unavailable
- mlx-community/gemma-4-e4b-it-4bit · mei · 2026-12-05T11:55:23Z · trial 1 · default · 47.7s · Fail · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261205T115519Z_mlx-community_gemma-4-e4b-it-4bit_te5iobw9/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261205T115519Z_mlx-community_gemma-4-e4b-it-4bit_te5iobw9/walk.gif)
