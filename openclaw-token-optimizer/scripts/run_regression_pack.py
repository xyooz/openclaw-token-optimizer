#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
import sys
import uuid
from pathlib import Path


def normalize(text: str) -> str:
    lowered = text.lower()
    cleaned = re.sub(r"[^0-9a-z\u4e00-\u9fff/._-]+", " ", lowered)
    return " ".join(cleaned.split())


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


def load_pack(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate_case(reply: str, case: dict) -> dict:
    normalized_reply = normalize(reply)
    exact = case.get("exact")
    expect_all = case.get("expect_all", [])
    expect_any = case.get("expect_any", [])
    forbid_any = case.get("forbid_any", [])
    checks: list[dict] = []

    if exact is not None:
      exact_ok = normalized_reply == normalize(str(exact))
      checks.append({"type": "exact", "ok": exact_ok, "value": exact})

    for value in expect_all:
        ok = normalize(str(value)) in normalized_reply
        checks.append({"type": "expect_all", "ok": ok, "value": value})

    if expect_any:
        ok = any(normalize(str(value)) in normalized_reply for value in expect_any)
        checks.append({"type": "expect_any", "ok": ok, "value": expect_any})

    for value in forbid_any:
        ok = normalize(str(value)) not in normalized_reply
        checks.append({"type": "forbid_any", "ok": ok, "value": value})

    passed = all(check["ok"] for check in checks) if checks else False
    return {"passed": passed, "checks": checks}


def run_case(openclaw_bin: str, agent: str, timeout: int, thinking: str, case: dict) -> dict:
    session_id = f"regression-{uuid.uuid4()}"
    cmd = [
        openclaw_bin,
        "agent",
        "--local",
        "--agent",
        agent,
        "--session-id",
        session_id,
        "--message",
        case["prompt"],
        "--json",
        "--timeout",
        str(timeout),
        "--thinking",
        thinking,
    ]
    payload = run_command(cmd)
    meta = payload.get("meta", {})
    reply = payload.get("payloads", [{}])[0].get("text", "")
    evaluation = evaluate_case(reply, case)
    return {
        "id": case["id"],
        "category": case.get("category", "uncategorized"),
        "prompt": case["prompt"],
        "reply": reply,
        "notes": case.get("notes"),
        "passed": evaluation["passed"],
        "checks": evaluation["checks"],
        "durationMs": meta.get("durationMs"),
        "promptTokens": (meta.get("agentMeta") or {}).get("promptTokens"),
        "sessionId": session_id,
    }


def build_summary(results: list[dict]) -> dict:
    total = len(results)
    passed = sum(1 for result in results if result["passed"])
    categories: dict[str, dict] = {}
    for result in results:
        bucket = categories.setdefault(result["category"], {"total": 0, "passed": 0})
        bucket["total"] += 1
        if result["passed"]:
            bucket["passed"] += 1
    for bucket in categories.values():
        bucket["score"] = round(bucket["passed"] / bucket["total"], 4) if bucket["total"] else 0.0
    return {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "score": round(passed / total, 4) if total else 0.0,
        "categories": categories,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run an isolated OpenClaw regression pack and score memory/behavior preservation."
    )
    parser.add_argument("--agent", required=True, help="Agent id to test")
    parser.add_argument("--cases", required=True, help="Path to a regression pack JSON file")
    parser.add_argument(
        "--openclaw-bin",
        default="openclaw",
        help="OpenClaw CLI binary or absolute path",
    )
    parser.add_argument("--timeout", type=int, default=30, help="Timeout seconds per case")
    parser.add_argument(
        "--thinking",
        default="off",
        choices=["off", "minimal", "low", "medium", "high", "xhigh"],
        help="Thinking level for regression runs",
    )
    parser.add_argument(
        "--save-json",
        help="Optional path to write the full regression result JSON",
    )
    parser.add_argument(
        "--fail-on-score-below",
        type=float,
        help="Exit with code 1 when the overall score is below this threshold",
    )
    args = parser.parse_args()

    pack = load_pack(args.cases)
    cases = pack.get("cases", [])
    if not cases:
        raise SystemExit("Regression pack has no cases.")

    results = [run_case(args.openclaw_bin, args.agent, args.timeout, args.thinking, case) for case in cases]
    summary = build_summary(results)
    output = {
        "agent": args.agent,
        "packName": pack.get("name"),
        "packVersion": pack.get("version"),
        "summary": summary,
        "results": results,
    }

    if args.save_json:
        Path(args.save_json).write_text(
            json.dumps(output, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(json.dumps(output, ensure_ascii=False, indent=2))

    if args.fail_on_score_below is not None and summary["score"] < args.fail_on_score_below:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
