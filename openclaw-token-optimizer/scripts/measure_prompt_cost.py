#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import subprocess
import sys


def run_command(cmd: list[str]) -> dict:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr or proc.stdout)
        raise SystemExit(proc.returncode)

    text = proc.stdout
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        sys.stderr.write(text)
        raise SystemExit("Failed to locate JSON payload in OpenClaw output.")

    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        sys.stderr.write(text)
        raise


def load_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_delta(current: dict, previous: dict) -> dict:
    keys = [
        "systemPromptChars",
        "projectContextChars",
        "nonProjectContextChars",
        "skillsPromptChars",
        "toolsSchemaChars",
        "promptTokens",
    ]
    delta = {}
    for key in keys:
        cur = current.get(key)
        prev = previous.get(key)
        if isinstance(cur, (int, float)) and isinstance(prev, (int, float)):
            delta[key] = cur - prev
    return delta


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Measure OpenClaw prompt cost for a small verification turn."
    )
    parser.add_argument("--agent", required=True, help="Agent id to run")
    parser.add_argument(
        "--message", default="只回复 OK", help="Verification prompt to send"
    )
    parser.add_argument(
        "--openclaw-bin",
        default="openclaw",
        help="OpenClaw CLI binary or absolute path",
    )
    parser.add_argument(
        "--timeout", type=int, default=20, help="Timeout seconds for the local run"
    )
    parser.add_argument(
        "--save-json",
        help="Optional path to write the compact measurement JSON",
    )
    parser.add_argument(
        "--compare-to",
        help="Optional path to a previous measurement JSON for delta output",
    )
    args = parser.parse_args()

    cmd = [
        args.openclaw_bin,
        "agent",
        "--local",
        "--agent",
        args.agent,
        "--message",
        args.message,
        "--json",
        "--timeout",
        str(args.timeout),
        "--thinking",
        "off",
        "--log-level",
        "trace",
    ]

    payload = run_command(cmd)
    meta = payload.get("meta", {})
    report = meta.get("systemPromptReport", {})
    agent_meta = meta.get("agentMeta", {})
    result = {
        "agent": args.agent,
        "provider": agent_meta.get("provider"),
        "model": agent_meta.get("model"),
        "success": not meta.get("aborted", False)
        and any(p.get("text") != "Connection error." for p in payload.get("payloads", [])),
        "durationMs": meta.get("durationMs"),
        "systemPromptChars": report.get("systemPrompt", {}).get("chars"),
        "projectContextChars": report.get("systemPrompt", {}).get("projectContextChars"),
        "nonProjectContextChars": report.get("systemPrompt", {}).get(
            "nonProjectContextChars"
        ),
        "skillsPromptChars": report.get("skills", {}).get("promptChars"),
        "toolsSchemaChars": report.get("tools", {}).get("schemaChars"),
        "promptTokens": agent_meta.get("promptTokens"),
        "usage": agent_meta.get("lastCallUsage") or agent_meta.get("usage"),
        "workspaceDir": report.get("workspaceDir"),
        "reply": payload.get("payloads", [{}])[0].get("text"),
    }

    if args.compare_to:
        previous = load_json(args.compare_to)
        result["deltaFromBaseline"] = build_delta(result, previous)

    if args.save_json:
        Path(args.save_json).write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
