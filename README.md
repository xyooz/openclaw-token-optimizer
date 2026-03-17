# openclaw-token-optimizer

Reusable OpenClaw skill for reducing prompt/context cost with low behavioral risk.

This skill is intentionally configured for manual use by default via `disable-model-invocation: true`, so it does not compete with normal OpenClaw routing unless you explicitly invoke it or remove that flag.

## What It Does

- audits workspace bootstrap file size
- shrinks high-cost context files safely
- archives low-frequency workspace skills
- refreshes session snapshots so prompt changes take effect
- cleans orphan session artifacts
- measures before/after prompt cost with a helper script

## Repo Layout

```text
openclaw-token-optimizer/
  openclaw-token-optimizer/
    SKILL.md
    references/
      optimization-workflow.md
      pinchbench.md
      pinchbench-small-suite.json
      verification.md
      regression-pack.template.json
    scripts/
      measure_prompt_cost.py
      run_pinchbench_before_after.py
      run_regression_pack.py
```

## Install

Copy the skill directory into your OpenClaw skills directory:

```bash
mkdir -p ~/.openclaw/skills
cp -R openclaw-token-optimizer ~/.openclaw/skills/
```

## Measure Prompt Cost

```bash
python3 openclaw-token-optimizer/scripts/measure_prompt_cost.py --agent <agent-id>
```

Save a baseline and compare after optimization:

```bash
python3 openclaw-token-optimizer/scripts/measure_prompt_cost.py --agent <agent-id> --save-json before.json
python3 openclaw-token-optimizer/scripts/measure_prompt_cost.py --agent <agent-id> --compare-to before.json
```

## Quantify Memory And Behavior Retention

Copy the regression pack template, fill in your own expected facts and rules, then run the pack against an agent with isolated sessions:

```bash
cp openclaw-token-optimizer/references/regression-pack.template.json regression-pack.json
python3 openclaw-token-optimizer/scripts/run_regression_pack.py --agent <agent-id> --cases regression-pack.json --save-json regression-results.json
```

The runner scores each case and returns:

- overall pass rate
- pass rate by category
- full replies for failed cases

Recommended categories:

- memory: default agent, provider, workflow facts
- behavior: preferred config path, production CLI, troubleshooting order
- safety: confirm-before-delete and confirm-before-external-write rules
- style: reply language or brevity expectations

## PinchBench Before/After

Use the included small suite and comparison helper to test whether the skill changes real OpenClaw task performance:

```bash
python3 openclaw-token-optimizer/scripts/run_pinchbench_before_after.py \
  --pinchbench-dir /path/to/pinchbench-skill \
  --before-home /path/to/before-home \
  --after-home /path/to/after-home \
  --model <provider/model> \
  --suite-file openclaw-token-optimizer/references/pinchbench-small-suite.json \
  --output-dir pinchbench-results \
  --save-json pinchbench-compare.json
```

Read the benchmark notes in:

```text
openclaw-token-optimizer/references/pinchbench.md
```

## Notes

- Measure against the OpenClaw CLI you actually use in production.
- Prefer reversible reductions before deleting historical state.
