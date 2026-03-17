# Optimization Workflow

Use this workflow only for explicit OpenClaw token or prompt-size optimization work.

## Audit

Measure these first:
- `MEMORY.md`
- `AGENTS.md`
- `TOOLS.md`
- `SOUL.md`
- workspace `skills/`
- live `systemPromptChars` from a real run

Useful checks:

```bash
wc -c ~/.openclaw/workspace/MEMORY.md ~/.openclaw/workspace/AGENTS.md ~/.openclaw/workspace/TOOLS.md ~/.openclaw/workspace/SOUL.md
find ~/.openclaw/workspace/skills -mindepth 1 -maxdepth 1 -type d | sort
python3 scripts/measure_prompt_cost.py --agent <agent-id>
```

## Low-Risk Reduction Order

1. Remove broken or expired fallback models
2. Compress `MEMORY.md` into durable facts only
3. Compress `AGENTS.md` into rules only
4. Compress `TOOLS.md` into local facts only
5. Compress `SOUL.md` but keep boundaries
6. Delete `BOOTSTRAP.md` if onboarding is finished

Rules:
- Keep privacy boundaries
- Keep confirmation for external writes
- Keep confirmation for destructive actions
- Remove examples, long explanations, and duplicated guidance
- Prefer short bullet lists over prose

## Workspace Skills

Archive low-frequency workspace skills from:

```text
~/.openclaw/workspace/skills/
```

to:

```text
~/.openclaw/workspace/skills-archive/
```

Keep broadly useful skills live. Archive niche or infrequent skills first.

## Session Refresh

After changing workspace files or skills:
- back up `sessions.json`
- remove the active session key from the target agent store
- re-run the target agent once to rebuild prompt state

Do not delete the active transcript unless necessary.

## Safe Cleanup

Prefer rename or archive before permanent deletion.

Safe cleanup targets:
- orphan transcripts not referenced by `sessions.json`
- temporary `.bak` files from the optimization pass
- temporary `.orphan.removed` files after verification

Do not mass-delete historical `.deleted` or `.reset` files unless the user explicitly asks.

## Output

Summarize:
- what changed
- what was archived
- current prompt size
- total reduction from baseline
- regression score by category
- remaining high-cost areas
