# benchmark-v9.14.0

GiraffeBench now asks the model to choose how to load Three.js. It still
requires a single HTML file that can open directly in a browser. The model
receives a text prompt and generates once. The isolated renderer allows
Three.js scripts from package paths on jsDelivr, unpkg and cdnjs, and records
the resolved URLs and SHA-256 digests. The grader still checks for a visible
canvas, motion and zero browser errors.

The fixed default-effort comparison requests 12,288 generated tokens per
profile. The generation timer is 900 seconds, with a 960-second task deadline
to allow the runner to retain evidence. The report includes the mode, limit,
tokens generated and elapsed time. Pre-generation HTTP 503 responses leave the
visual trial unscored and available for investigation.

For a separate maximum-budget comparison, use a committed profile containing
the verified exact bundle, host, runtime and combined context cap. Measure the
formatted prompt using the fixed run. This example uses a 36,864-token verified
context and a 48-token prompt, which gives a 36,816-token reply budget.

```yaml
benchmark_scope: model-only-v1
giraffe_only: true
giraffe_reasoning_efforts: {}
context_cap: 36864
giraffe_budget:
  mode: maximum_verified
  prompt_tokens: 48
  timeout_seconds: 14400
  task_timeout_seconds: 14460
  verification: "Identify the exact checkpoint, host and capacity receipt here"
```

For a custom equal-budget series, set `mode: fixed` and `max_tokens` instead
of supplying a measured prompt count. Set the same cap across those profiles.
Run visual-only profiles through the resource supervisor. The fixed and
maximum-verified modes answer different questions and have separate results.
