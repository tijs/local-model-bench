# GiraffeBench with fixed and maximum-verified reply budgets

Eight exact Mei 0.26.0 profiles on one 32 GiB M1 Max. Each trial used the same revised prompt with no Three.js URL, one default-effort request at temperature zero, and the same visual checks.

The fixed round gave every model 12,288 generated tokens. The maximum-verified round subtracted the measured formatted prompt from each profile's verified combined window. Automatic live SSD spill is available on six profiles. The compact profiles passed a 16,384-token capacity probe on this host.

| Profile | Fixed verdict | Fixed tokens | Maximum reply cap | Maximum verdict | Maximum tokens | Maximum time |
|---|---|---:|---:|---|---:|---:|
| Gemma 4 E4B | Insufficient motion | 2,427 | 16,334 | Insufficient motion | 2,427 | 52.4 s |
| Inkling 2 Mini 2-bit | Pass | 8,523 | 16,333 | Pass | 8,523 | 516.3 s |
| Inkling 2 Mini original | Truncated | 12,288 | 36,813 | Pass | 16,313 | 3095.0 s |
| Inkling 2 Mini vocabulary Q4 | Truncated | 12,288 | 49,101 | Pass | 13,483 | 2242.2 s |
| Groot | Truncated | 12,288 | 67,541 | JavaScript error | 13,335 | 1242.0 s |
| Qwen3.6 text | Pass | 8,408 | 36,821 | Pass | 8,408 | 593.2 s |
| Qwen3.6 vision bundle | Pass | 9,153 | 28,629 | Pass | 9,342 | 1063.3 s |
| Ornith 1.5 | Truncated | 12,288 | 28,629 | Truncated | 28,629 | 3881.0 s |

## Maximum-budget outputs

- **Gemma 4 E4B** · default · trial 1 · Insufficient motion · 10 frames, 0 changed pixels, 0 browser errors
  The rendered scene showed static detached shapes, with no browser errors.
  ![Gemma 4 E4B preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T221724Z_mlx-community_gemma-4-e4b-it-4bit_dt7dtqmb/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T221724Z_mlx-community_gemma-4-e4b-it-4bit_dt7dtqmb/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T221724Z_mlx-community_gemma-4-e4b-it-4bit_dt7dtqmb/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-max-gemma-4-e4b-4bit/outcome.json)

- **Inkling 2 Mini 2-bit** · default · trial 1 · Pass · 10 frames, 44079 changed pixels, 0 browser errors
  The scene was byte-identical to the fixed-budget response, including the cropped camera framing.
  ![Inkling 2 Mini 2-bit preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T221448Z_VisualInference_Inkling-2-Mini-MLX-2bit_jk2tt099/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T221448Z_VisualInference_Inkling-2-Mini-MLX-2bit_jk2tt099/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T221448Z_VisualInference_Inkling-2-Mini-MLX-2bit_jk2tt099/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-max-inkling-2-mini-2bit/outcome.json)

- **Inkling 2 Mini original** · default · trial 1 · Pass · 10 frames, 30563 changed pixels, 0 browser errors
  The scene shows a full spotted giraffe with a moving gait. It loaded Three.js r128 from cdnjs.
  Mei reported 3,831.56 GiB of logical SSD reads.
  ![Inkling 2 Mini original preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T231206Z_nativ-community_Inkling-2-Mini-nvfp4_temz_433/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T231206Z_nativ-community_Inkling-2-Mini-nvfp4_temz_433/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T231206Z_nativ-community_Inkling-2-Mini-nvfp4_temz_433/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-max-inkling-2-mini/outcome.json)

- **Inkling 2 Mini vocabulary Q4** · default · trial 1 · Pass · 10 frames, 15414 changed pixels, 0 browser errors
  It used the Three.js module and OrbitControls from unpkg and produced a visible, fully framed giraffe.
  Mei reported 2,587.00 GiB of logical SSD reads.
  ![Inkling 2 Mini vocabulary Q4 preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T235219Z_Tostibrown_Inkling-2-Mini-Mei-Vocab-Q4_w968cq_2/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T235219Z_Tostibrown_Inkling-2-Mini-Mei-Vocab-Q4_w968cq_2/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T235219Z_Tostibrown_Inkling-2-Mini-Mei-Vocab-Q4_w968cq_2/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-max-inkling-2-mini-mei-q4/outcome.json)

- **Groot** · default · trial 1 · JavaScript error · 10 frames, 0 changed pixels, 1 browser errors
  It selected the Three.js 0.160.0 module from jsDelivr and completed the HTML, but called THREE.Renderer and raised a constructor error before creating a visible canvas.
  Mei reported 1,577.27 GiB of logical SSD reads.
  ![Groot preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T215650Z_Tostibrown_Groot-19B-A3B-261023-rco-role-4.5bpw-textonly_dosukv4i/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T215650Z_Tostibrown_Groot-19B-A3B-261023-rco-role-4.5bpw-textonly_dosukv4i/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T215650Z_Tostibrown_Groot-19B-A3B-261023-rco-role-4.5bpw-textonly_dosukv4i/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-max-groot-19b-a3b-text/outcome.json)

- **Qwen3.6 text** · default · trial 1 · Pass · 10 frames, 30691 changed pixels, 0 browser errors
  The HTML was byte-identical to the fixed-budget response. The submitted scene had detached pieces and partly cropped framing.
  Mei reported 600.78 GiB of logical SSD reads.
  ![Qwen3.6 text preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261206T011250Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_8p1juu1q/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261206T011250Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_8p1juu1q/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261206T011250Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_8p1juu1q/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-max-qwen3.6-35b-a3b-text/outcome.json)

- **Qwen3.6 vision bundle** · default · trial 1 · Pass · 10 frames, 8579 changed pixels, 0 browser errors
  The Three.js module loaded. The scene moves, with detached pieces and an upside-down or cropped animal in the preview.
  Mei reported 750.06 GiB of logical SSD reads.
  ![Qwen3.6 vision bundle preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261206T013341Z_mlx-community_Qwen3.6-35B-A3B-4bit_dpfe7h2p/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261206T013341Z_mlx-community_Qwen3.6-35B-A3B-4bit_dpfe7h2p/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261206T013341Z_mlx-community_Qwen3.6-35B-A3B-4bit_dpfe7h2p/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-max-qwen3.6-35b-a3b/outcome.json)

- **Ornith 1.5** · default · trial 1 · Truncated · response truncated (finish_reason=length) before a final answer — max_tokens=28629 was likely too low for this turn, not a real answer to grade
  Mei reported 7,560.55 GiB of logical SSD reads.
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261206T005958Z_Tostibrown_Ornith-1.5-35B-A3B-MLX-4bit-aligned_sdbizxgt/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-max-ornith-1.5-35b-a3b/outcome.json)

[Fixed-budget report](MEI_026_GIRAFFE_FIXED.md) · [Benchmark release](../docs/releases/benchmark-v9.14.0.md)
