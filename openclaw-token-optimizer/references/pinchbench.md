# PinchBench Before/After Benchmark

Use PinchBench to answer a different question than prompt-cost measurement:

- `measure_prompt_cost.py` answers: did fixed prompt cost drop?
- `run_regression_pack.py` answers: did important memory and behavior survive?
- PinchBench answers: did real task completion quality or efficiency change?

## Recommended Small Suite

Use `references/pinchbench-small-suite.json`.

Recommended tasks:
- `task_08_memory`
- `task_09_files`
- `task_21_openclaw_comprehension`

These are small enough for repeated before/after runs and cover:
- context retrieval
- file operations
- OpenClaw-specific comprehension

## Isolation Model

Run the same benchmark twice:

1. `before` home/state without `openclaw-token-optimizer`
2. `after` home/state with `openclaw-token-optimizer`

Keep these constant across both runs:
- model
- PinchBench repo version
- suite
- OpenClaw provider config
- environment variables

## What To Compare

Compare both quality and efficiency:

- total score
- per-task score
- total tokens
- total requests
- total execution time
- score per 1K tokens

Interpretation:

- score unchanged and tokens lower: clear win
- score unchanged and tokens higher: no benefit in that benchmark path
- score lower: likely regression
- score higher with similar tokens: possible routing or behavior improvement

## Command

Use:

```bash
python3 scripts/run_pinchbench_before_after.py \
  --pinchbench-dir /path/to/pinchbench-skill \
  --before-home /path/to/before-home \
  --after-home /path/to/after-home \
  --model <provider/model> \
  --suite-file references/pinchbench-small-suite.json \
  --output-dir pinchbench-results
```

## Limits

- Single runs are noisy; repeat if a result is close
- Judge-based tasks add cost and extra model variance
- This benchmark checks impact when the skill is present in the environment
- If `disable-model-invocation: true` is enabled, PinchBench mostly measures passive interference risk, not explicit optimizer execution quality
