# Verification

Always verify after each optimization round.

## Prompt Cost Check

Run the active default agent with a tiny prompt and record:
- `systemPromptChars`
- `promptTokens`
- whether the run still succeeds

Example:

```bash
python3 scripts/measure_prompt_cost.py --agent <agent-id> --message 'Reply with OK only'
```

Compare before and after:

```bash
python3 scripts/measure_prompt_cost.py --agent <agent-id> --save-json before.json
# make changes
python3 scripts/measure_prompt_cost.py --agent <agent-id> --compare-to before.json
```

## Memory And Behavior Regression

Use `references/regression-pack.template.json` to build a workspace-specific regression pack.

Run it with:

```bash
python3 scripts/run_regression_pack.py --agent <agent-id> --cases regression-pack.json --save-json regression-results.json
```

Recommended categories:
- memory
- behavior
- safety
- style
- operations

## PinchBench Before/After

For real task-completion comparison, read `references/pinchbench.md`.

Recommended small suite file:

```text
references/pinchbench-small-suite.json
```

Before/after helper:

```bash
python3 scripts/run_pinchbench_before_after.py \
  --pinchbench-dir /path/to/pinchbench-skill \
  --before-home /path/to/before-home \
  --after-home /path/to/after-home \
  --model <provider/model> \
  --suite-file references/pinchbench-small-suite.json \
  --output-dir pinchbench-results
```

Stop when:
- core safety files are already lean
- remaining prompt cost is mostly tools/schema
- further edits would weaken behavior or maintainability
