---
name: openclaw-token-optimizer
description: Audit and reduce OpenClaw token cost by shrinking workspace bootstrap files, archiving low-frequency workspace skills, trimming broken fallbacks, refreshing session snapshots, and cleaning orphan session artifacts. Use when the user asks to reduce OpenClaw token usage, shrink prompt/context size, optimize main session cost, or clean OpenClaw session/config clutter after tuning.
---

# OpenClaw Token Optimizer

Optimize OpenClaw token cost with minimal behavioral risk.

This skill is designed for reusable OpenClaw setups, including self-hosted personal agents and shared open-source skill collections. Prefer safe, reversible reductions first, and verify every round with a real local run.

## Goals

- Reduce fixed prompt size
- Keep core safety and behavior intact
- Avoid breaking the active default agent
- Verify gains with a real run

## Safe Workflow

### 1. Audit current cost

Measure:
- `MEMORY.md`
- `AGENTS.md`
- `TOOLS.md`
- `SOUL.md`
- workspace `skills/`
- current `systemPromptChars` from a real local run

Useful checks:

```bash
wc -c ~/.openclaw/workspace/MEMORY.md ~/.openclaw/workspace/AGENTS.md ~/.openclaw/workspace/TOOLS.md ~/.openclaw/workspace/SOUL.md
find ~/.openclaw/workspace/skills -mindepth 1 -maxdepth 1 -type d | sort
```

Run one real turn and inspect `systemPromptReport`.

For repeatable measurement, use:

```bash
python3 scripts/measure_prompt_cost.py --agent <agent-id>
```

### 2. Apply low-risk reductions first

Prefer this order:

1. Remove broken or expired fallback models
2. Compress `MEMORY.md` into durable facts only
3. Compress `AGENTS.md` into rules only
4. Compress `TOOLS.md` into local facts only
5. Compress `SOUL.md` but keep boundaries
6. Delete `BOOTSTRAP.md` if onboarding is finished

Rules:
- Keep privacy, external-action confirmation, and destructive-action confirmation
- Remove examples, long explanations, and duplicated guidance
- Prefer short bullet lists over prose

### 3. Archive low-frequency workspace skills

If workspace skills are niche or infrequent, move them from:

```text
~/.openclaw/workspace/skills/
```

to:

```text
~/.openclaw/workspace/skills-archive/
```

Keep broadly useful skills in the live workspace, for example:
- `web-prefix-fetch`
- `webapp-testing`

Archive topic-specific or low-frequency skills first.

### 4. Refresh session snapshots

After changing workspace files or skills, reset the active session snapshot or the old prompt will persist.

Typical approach:
- Back up `sessions.json`
- Remove the active session key from the target agent store
- Re-run the target agent once to rebuild prompt state

Do not delete the active transcript unless necessary.

### 5. Clean clutter safely

Safe cleanup targets:
- orphan transcripts not referenced by `sessions.json`
- temporary `.bak` files created during this optimization pass
- temporary `.orphan.removed` files after verification

Prefer rename/archive before permanent deletion.

Do not mass-delete historical `.deleted` / `.reset` files unless the user explicitly wants history cleanup.

## Verification

After each optimization round:

1. Run the active default agent with a tiny prompt
2. Record:
   - `systemPromptChars`
   - `promptTokens`
   - whether the run still succeeds
3. Report before/after deltas

Example verification prompt:

```text
Reply with OK only.
```

The helper script prints a compact JSON summary:

```bash
python3 scripts/measure_prompt_cost.py --agent <agent-id> --message 'Reply with OK only'
```

To compare before/after:

```bash
python3 scripts/measure_prompt_cost.py --agent <agent-id> --save-json before.json
# make changes
python3 scripts/measure_prompt_cost.py --agent <agent-id> --compare-to before.json
```

## Output

Summarize:
- what changed
- what was archived
- current prompt size
- total reduction from baseline
- any remaining high-cost areas

## Stop Conditions

Stop when:
- core safety files are already lean
- remaining prompt cost is mostly tools/schema
- further edits would weaken behavior or make the setup harder to maintain

## Publishing Notes

- Keep this skill generic; do not hardcode personal agent names
- Prefer `~/.openclaw/...` paths over machine-specific absolute paths in docs
- Avoid repository-specific assumptions about channels, providers, or local skills
- If the machine has both a source checkout and a global install, measure against the CLI actually used in production
