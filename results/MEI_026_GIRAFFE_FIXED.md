# GiraffeBench without a Three.js URL in the prompt

Eight profiles on the same 32 GiB M1 Max and released Mei 0.26.0 binary. One common default-effort prompt and renderer per profile. The prompt leaves the choice of Three.js URL to the model. The follow-up requested 12,288 generated tokens and set a 16,384-token server context on every profile. It allowed up to 15 minutes for generation. The original requested budget was 8,192 generated tokens and the compact profiles had smaller context ceilings. The original prompt named a specific CDN URL.

Models received no tools, browsing, or render feedback. After generation the isolated renderer could load Three.js scripts from supported jsDelivr, unpkg and cdnjs paths. Dependency receipts include their hashes.
An automated pass requires a visible canvas, visible motion and zero browser errors. The previews show crop, anatomy and other details outside that check.

| Profile | Original verdict | Original tokens | Follow-up verdict | Follow-up tokens | Follow-up time |
|---|---|---:|---|---:|---:|
| Gemma 4 E4B | JavaScript error | 2,204 | Insufficient motion | 2,427 | 52.3 s |
| Inkling 2 Mini 2-bit | Truncated | 4,008 | Pass | 8,523 | 517.6 s |
| Inkling 2 Mini original | Truncated | 8,192 | Truncated | 12,288 | 590.8 s |
| Inkling 2 Mini vocabulary Q4 | Truncated | 8,192 | Truncated | 12,288 | 525.2 s |
| Groot | Truncated | 8,192 | Truncated | 12,288 | 222.6 s |
| Qwen3.6 text | Pass | 7,649 | Pass | 8,408 | 106.4 s |
| Qwen3.6 vision bundle | Pass | 7,680 | Pass | 9,153 | 156.0 s |
| Ornith 1.5 | Truncated | 8,192 | Truncated | 12,288 | 160.1 s |

## Higher-budget trials with the original prompt

- **Gemma 4 E4B** · JavaScript error · 2,204 tokens · 47.6 s
- **Inkling 2 Mini 2-bit** · Pass · 11,523 tokens · 754.7 s
- **Inkling 2 Mini original** · Truncated · 12,288 tokens · 590.9 s
- **Inkling 2 Mini vocabulary Q4** · Truncated · 12,288 tokens · 526.0 s
- **Groot** · Truncated · 12,288 tokens · 221.9 s

## Outputs from the revised prompt

- **Gemma 4 E4B** · default · trial 1 · Insufficient motion · 10 frames, 0 changed pixels, 0 browser errors
  Three.js loaded and rendered an arrangement of detached shapes. The captured frames showed no visible motion.
  ![Gemma 4 E4B preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T204913Z_mlx-community_gemma-4-e4b-it-4bit_hj_v4s0p/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T204913Z_mlx-community_gemma-4-e4b-it-4bit_hj_v4s0p/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T204913Z_mlx-community_gemma-4-e4b-it-4bit_hj_v4s0p/transcript.json)
  Three.js dependency `https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js` · SHA-256 `9274bbcec8d96168626c732b5d31c775aa8cfb7eaa0599bec0c175908a2c1ce2`
  [Supervisor](../artifacts/mei026-giraffe-unhinted-gemma-4-e4b-4bit/outcome.json)

- **Inkling 2 Mini 2-bit** · default · trial 1 · Pass · 10 frames, 43185 changed pixels, 0 browser errors
  The scene moves, with the giraffe's head cut off by the camera in the preview.
  ![Inkling 2 Mini 2-bit preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T204707Z_VisualInference_Inkling-2-Mini-MLX-2bit_l0eno141/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T204707Z_VisualInference_Inkling-2-Mini-MLX-2bit_l0eno141/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T204707Z_VisualInference_Inkling-2-Mini-MLX-2bit_l0eno141/transcript.json)
  Three.js dependency `https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js` · SHA-256 `9274bbcec8d96168626c732b5d31c775aa8cfb7eaa0599bec0c175908a2c1ce2`
  [Supervisor](../artifacts/mei026-giraffe-unhinted-inkling-2-mini-2bit/outcome.json)

- **Inkling 2 Mini original** · default · trial 1 · Truncated · response truncated (finish_reason=length) before a final answer — max_tokens=12288 was likely too low for this turn, not a real answer to grade
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T210210Z_nativ-community_Inkling-2-Mini-nvfp4_s_0bz_2y/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-unhinted-inkling-2-mini/outcome.json)

- **Inkling 2 Mini vocabulary Q4** · default · trial 1 · Truncated · response truncated (finish_reason=length) before a final answer — max_tokens=12288 was likely too low for this turn, not a real answer to grade
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T211339Z_Tostibrown_Inkling-2-Mini-Mei-Vocab-Q4_rp918fbj/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-unhinted-inkling-2-mini-mei-q4/outcome.json)

- **Groot** · default · trial 1 · Truncated · response truncated (finish_reason=length) before a final answer — max_tokens=12288 was likely too low for this turn, not a real answer to grade
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T203650Z_Tostibrown_Groot-19B-A3B-261023-rco-role-4.5bpw-textonly_awl2j3ue/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-unhinted-groot-19b-a3b-text/outcome.json)

- **Qwen3.6 text** · default · trial 1 · Pass · 10 frames, 31130 changed pixels, 0 browser errors
  Three.js and OrbitControls loaded. The scene moves, with detached pieces visible and part of the neck cropped in the preview.
  ![Qwen3.6 text preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T212415Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_xkzkqi4n/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T212415Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_xkzkqi4n/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T212415Z_Tostibrown_Qwen3.6-35B-A3B-4bit-textonly_xkzkqi4n/transcript.json)
  Three.js dependency `https://cdn.jsdelivr.net/npm/three@0.163.0/build/three.module.js` · SHA-256 `ca330dc6b8e6a0a88a0b707e40a5191110c3e86842c7c6431a7a7a2e972f08f5`
  Three.js dependency `https://cdn.jsdelivr.net/npm/three@0.163.0/examples/jsm/controls/OrbitControls.js` · SHA-256 `f260591ef315aa04888152e7f121865214e33fb54727145cf4e4445058db1297`
  [Supervisor](../artifacts/mei026-giraffe-unhinted-qwen3.6-35b-a3b-text/outcome.json)

- **Qwen3.6 vision bundle** · default · trial 1 · Pass · 10 frames, 18143 changed pixels, 0 browser errors
  Three.js loaded from cdnjs. The giraffe moves, with detached markings visible around its body and neck.
  ![Qwen3.6 vision bundle preview](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T213337Z_mlx-community_Qwen3.6-35B-A3B-4bit_pi_5wgrk/preview.png)
  [Animation](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T213337Z_mlx-community_Qwen3.6-35B-A3B-4bit_pi_5wgrk/walk.gif)
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T213337Z_mlx-community_Qwen3.6-35B-A3B-4bit_pi_5wgrk/transcript.json)
  Three.js dependency `https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js` · SHA-256 `9274bbcec8d96168626c732b5d31c775aa8cfb7eaa0599bec0c175908a2c1ce2`
  [Supervisor](../artifacts/mei026-giraffe-unhinted-qwen3.6-35b-a3b-retry/outcome.json)

- **Ornith 1.5** · default · trial 1 · Truncated · response truncated (finish_reason=length) before a final answer — max_tokens=12288 was likely too low for this turn, not a real answer to grade
  [Transcript](../results/prompt_results/giraffe_bench/walking-giraffe/20261205T211918Z_Tostibrown_Ornith-1.5-35B-A3B-MLX-4bit-aligned_vuu9sdz7/transcript.json)
  [Supervisor](../artifacts/mei026-giraffe-unhinted-ornith-1.5-35b-a3b/outcome.json)

[Benchmark release](../docs/releases/benchmark-v9.14.0.md) · [Original Mei 0.26.0 cohort](MEI_026_COHORT.md)
