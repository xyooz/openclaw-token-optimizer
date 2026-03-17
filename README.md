# openclaw-token-optimizer

Reusable OpenClaw skill for reducing prompt/context cost with low behavioral risk.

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
  SKILL.md
  scripts/
    measure_prompt_cost.py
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

## Notes

- Measure against the OpenClaw CLI you actually use in production.
- Prefer reversible reductions before deleting historical state.
