# Inkling 2 Mini 2-bit benchmark recovery

The 4,096-token profile finished the 12 household tasks and attempted all
three Python tasks. The managed runner stopped after the last Python task
because it treated an error event as an infrastructure failure.
The [original transcript](../../results/automation/runs/20261205T130320Z-1211f61d/reminder-repair-trial1.json)
and [supervisor outcome](../mei026-cohort-20261205-inkling-2-mini-2bit-seed17-context/outcome.json)
retain their original classifications.

A fresh isolated Mei 0.26.0 process loaded the same pinned VisualInference
checkpoint, with the same 4,096-token context cap and prompt reuse off. We
replayed the exact recorded messages and Python tool schemas at seed 17,
temperature 1.0, top-p 0.95 and top-k 64. The final request returned
[a structured streaming error](reminder-replay.json) reporting a malformed
model tool-call envelope. The comparison counts the task as a model
protocol failure and retains the original raw attempt unchanged.

The same process then ran the harness's default
[GiraffeBench trial](visual-summary.json) for the same configuration. It hit
the profile's reply limit before completing HTML, so the renderer had no
preview to show. The resource samples stayed at normal memory pressure and
flat swap during both checks.
