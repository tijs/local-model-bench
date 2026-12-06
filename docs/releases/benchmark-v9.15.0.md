# benchmark-v9.15.0

GiraffeBench uses only each profile's verified maximum reply budget at default
reasoning effort. That budget is the verified combined context cap minus the
measured token count of the formatted prompt. The model still chooses how to
load Three.js.

Profiles without a verified maximum skip GiraffeBench during broader
benchmark runs. A visual-only invocation requires a verified profile.
Run a qualified profile on its test host with the resource supervisor:

```sh
uv run --locked python runner/supervise_bench.py \
  --config configs/mei-026-giraffe-max/groot-19b-a3b-text.yaml \
  --output artifacts/groot-giraffe-max
```

The eight-profile Mei run reached five automated passes at verified maximums.
The [maximum-budget results](https://github.com/tijs/local-model-bench/blob/benchmark-v9.15.0/results/MEI_026_GIRAFFE_BUDGETS.md) include
the HTML transcripts, animations, and resource receipts. The
[fixed-budget trials](https://github.com/tijs/local-model-bench/blob/benchmark-v9.15.0/results/MEI_026_GIRAFFE_FIXED.md) are historical
evidence from benchmark-v9.14.0.
