---
name: openclaw-token-optimizer
description: Safely reduce OpenClaw fixed prompt cost and verify behavior retention. Use only for explicit token-cost, prompt-size, or context-bloat optimization requests. Do not use for general provider troubleshooting, agent debugging, or unrelated config fixes.
disable-model-invocation: true
---

# OpenClaw Token Optimizer

Optimize OpenClaw token cost with minimal behavioral risk.

## Scope

Use this skill only when the user explicitly asks to:
- reduce token cost
- shrink prompt/context size
- trim workspace prompt bloat
- verify that optimization did not erase important memory or safety behavior

Do not use this skill for:
- provider connectivity debugging
- general OpenClaw config troubleshooting
- session repair unless the user explicitly wants prompt-cost cleanup
- unrelated coding or infrastructure work

## Goals

- Reduce fixed prompt size
- Keep core safety and behavior intact
- Avoid breaking the active default agent
- Verify gains with a real run

## Workflow

Read [references/optimization-workflow.md](references/optimization-workflow.md) for the reduction sequence.

## Verification

Read [references/verification.md](references/verification.md) after each optimization round.

Use:
- `scripts/measure_prompt_cost.py` for prompt-cost measurement
- `scripts/run_regression_pack.py` for memory and behavior regression scoring

## Publishing Notes

- Keep this skill generic
- Prefer `~/.openclaw/...` paths in docs
- Avoid machine-specific agent names in published examples
- Measure against the CLI actually used in production
