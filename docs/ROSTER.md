# Active model roster

The active lineup follows the [Mei website](https://mei.computer/#models),
checked 29 November 2026. All four use Mei.

| Model | Mei profile | Published weight bundle |
|---|---|---|
| Groot | `groot-19b-a3b-text` | `Tostibrown/Groot-19B-A3B-261023-rco-role-4.5bpw-textonly` |
| Base Qwen3.6 | `qwen3.6-35b-a3b-text` | `Tostibrown/Qwen3.6-35B-A3B-4bit-textonly` |
| Ornith 1.5 | `ornith-1.5-35b-a3b` | `Tostibrown/Ornith-1.5-35B-A3B-MLX-4bit-aligned` |
| Inkling 2 Mini | `inkling-2-mini` | `nativ-community/Inkling-2-Mini-nvfp4` |

The [machine-readable roster](../configs/active_roster.json) records the website
revisions and links to completed runs. Select a committed profile explicitly
when benchmarking. `--all` discovers historical configs too.

## Evidence

- [November 7 comparison](../results/FOUR_MODEL_MEI011_FINAL.md). Base Qwen3.6,
  Ornith 1.5, and Groot on Mei 0.11.0 and Logics-SWE on its pinned llama.cpp
  build completed both seeds on frozen benchmark-v9.11.5. The report retains
  the original Qwen revision and Ornith bundle. Logics-SWE is a historical
  reference.
- [Inkling 2 Mini qualification](https://github.com/tijs/mei/blob/v0.19.0/docs/INKLING.md).
  Mei documents the default NVFP4 bundle and the optional vocabulary Q4 variant.
  The [Pi coding comparison](../results/pi-coding-v2/high-budget-2026-11-26/README.md)
  in this repo uses the vocabulary Q4 variant. The current lineup has no
  matched four-model result here.

[ToolSpace IQ4_XS and Gemma RAM13GB](../results/QUEUED_CHALLENGERS_FINAL.md)
are tested alternatives. MiniCPM is an unranked alternative after a critical
safety failure in its [earlier two-seed result](../results/MINICPM_MEI010.md).
ThinkingCap appears in the [historical v9.5 report](../results/AGENT_V9.md).
Clover remains an experimental native Kapitsa/Metal diffusion profile.
Flint/JANGH2 is retired.
