# Model-only benchmark

Native HTTP model behavior with mocked tools. No coding-agent, Peixinho application, or historical composite score is claimed.

Hermes-specific workloads are retired. Historical rows remain in log.jsonl and the legacy leaderboard.

| Model | Engine | Config | Runner | Suite | Profile | Passed / rows | Harness errors | Median output tok/s (wall) | Median TTFT s |
|---|---|---|---|---|---|---:|---:|---:|---:|
| OsaurusAI/Flint-40B-A2.5B-JANGH2 | mei | 905cd2922f41 | 679bba5284e1 | model_tools | model_card | 11/24 | 0 | 28.61 | 3.08 |
| OsaurusAI/Flint-40B-A2.5B-JANGH2 | mei | 905cd2922f41 | 679bba5284e1 | sanity | deterministic | 6/6 | 0 | 36.48 | 1.13 |
| Tostibrown/Groot-19B-A3B-261023-rco-role-4.5bpw-textonly | mei | 47cdd597ad4a | e8e494732d0d | giraffe_bench | default | 0/1 | 0 | 10.74 | 0.38 |
| Tostibrown/Inkling-2-Mini-Mei-Vocab-Q4 | mei | 966babf8d790 | e8e494732d0d | giraffe_bench | default | 1/1 | 0 | 6.01 | 1.41 |
| Tostibrown/Ornith-1.5-35B-A3B-MLX-4bit-aligned | mei | 54d8ae7dc51a | e8e494732d0d | giraffe_bench | default | 0/1 | 0 | 7.38 | 0.36 |
| Tostibrown/Qwen3.6-35B-A3B-4bit-textonly | mei | a7a9629632b3 | e8e494732d0d | giraffe_bench | default | 1/1 | 0 | 14.17 | 0.36 |
| VisualInference/Inkling-2-Mini-MLX-2bit | mei | 23c4e502cd65 | e8e494732d0d | giraffe_bench | default | 1/1 | 0 | 16.51 | 1.04 |
| mlx-community/Qwen3.6-35B-A3B-4bit | mei | d0bb45b407fa | e8e494732d0d | giraffe_bench | default | 1/1 | 0 | 8.79 | 0.85 |
| mlx-community/gemma-4-e4b-it-4bit | mei | 1fa0a5cdfc0c | e8e494732d0d | giraffe_bench | default | 0/1 | 0 | 46.35 | 0.46 |
| nativ-community/Inkling-2-Mini-nvfp4 | mei | ff3e689a9a69 | e8e494732d0d | giraffe_bench | default | 1/1 | 0 | 5.27 | 2.46 |

Groups retain configuration and runner identity. Sanity is a gate; model_tools uses a neutral prompt and six simulated tools. Output rate divides completion tokens by total task wall time, including prefill and tool turns. Single trials and timing samples do not establish a front-runner.

## GiraffeBench visuals at verified maximum budgets

- mlx-community/Qwen3.6-35B-A3B-4bit · mei · 2026-12-06T01:33:47Z · trial 1 · default · 28,629-token reply cap · 1063.3s · Pass · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261206T013341Z_mlx-community_Qwen3.6-35B-A3B-4bit_dpfe7h2p/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261206T013341Z_mlx-community_Qwen3.6-35B-A3B-4bit_dpfe7h2p/walk.gif)
- Tostibrown/Qwen3.6-35B-A3B-4bit-textonly · mei · 2026-12-06T01:12:55Z · trial 1 · default · 36,821-token reply cap · 593.2s · Pass · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261206T011250Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_8p1juu1q/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261206T011250Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_8p1juu1q/walk.gif)
- Tostibrown/Ornith-1.5-35B-A3B-MLX-4bit-aligned · mei · 2026-12-06T00:59:58Z · trial 1 · default · 28,629-token reply cap · 3881.0s · Fail · Preview unavailable
- Tostibrown/Inkling-2-Mini-Mei-Vocab-Q4 · mei · 2026-12-05T23:52:25Z · trial 1 · default · 49,101-token reply cap · 2242.2s · Pass · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261205T235219Z_Tostibrown_Inkling-2-Mini-Mei-Vocab-Q4_w968cq_2/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261205T235219Z_Tostibrown_Inkling-2-Mini-Mei-Vocab-Q4_w968cq_2/walk.gif)
- nativ-community/Inkling-2-Mini-nvfp4 · mei · 2026-12-05T23:12:12Z · trial 1 · default · 36,813-token reply cap · 3095.0s · Pass · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261205T231206Z_nativ-community_Inkling-2-Mini-nvfp4_temz_433/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261205T231206Z_nativ-community_Inkling-2-Mini-nvfp4_temz_433/walk.gif)
- mlx-community/gemma-4-e4b-it-4bit · mei · 2026-12-05T22:17:27Z · trial 1 · default · 16,334-token reply cap · 52.4s · Fail · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261205T221724Z_mlx-community_gemma-4-e4b-it-4bit_dt7dtqmb/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261205T221724Z_mlx-community_gemma-4-e4b-it-4bit_dt7dtqmb/walk.gif)
- VisualInference/Inkling-2-Mini-MLX-2bit · mei · 2026-12-05T22:14:52Z · trial 1 · default · 16,333-token reply cap · 516.3s · Pass · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261205T221448Z_VisualInference_Inkling-2-Mini-MLX-2bit_jk2tt099/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261205T221448Z_VisualInference_Inkling-2-Mini-MLX-2bit_jk2tt099/walk.gif)
- Tostibrown/Groot-19B-A3B-261023-rco-role-4.5bpw-textonly · mei · 2026-12-05T21:56:53Z · trial 1 · default · 67,541-token reply cap · 1242.0s · Fail · [Preview](prompt_results/giraffe_bench/walking-giraffe/20261205T215650Z_Tostibrown_Groot-19B-A3B-261023-rco-role-4.5bpw-textonly_dosukv4i/preview.png) · [Animation](prompt_results/giraffe_bench/walking-giraffe/20261205T215650Z_Tostibrown_Groot-19B-A3B-261023-rco-role-4.5bpw-textonly_dosukv4i/walk.gif)
