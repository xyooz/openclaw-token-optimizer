#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_suite(args: argparse.Namespace) -> str:
    if args.suite:
        return args.suite
    if not args.suite_file:
        raise SystemExit("Provide --suite or --suite-file.")
    data = load_json(Path(args.suite_file))
    suite = data.get("suite")
    if not suite:
        raise SystemExit("Suite file missing 'suite'.")
    return str(suite)


def run_benchmark(
    *,
    home: Path,
    pinchbench_dir: Path,
    model: str,
    suite: str,
    output_dir: Path,
    runs: int,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        str(pinchbench_dir / "scripts" / "benchmark.py"),
        "--model",
        model,
        "--suite",
        suite,
        "--output-dir",
        str(output_dir),
        "--no-upload",
        "--runs",
        str(runs),
    ]
    env = os.environ.copy()
    env["HOME"] = str(home)
    proc = subprocess.run(cmd, cwd=str(pinchbench_dir), env=env)
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)

    result_files = sorted(output_dir.glob("*.json"), key=lambda p: p.stat().st_mtime)
    if not result_files:
        raise SystemExit(f"No benchmark result JSON found in {output_dir}")
    return result_files[-1]


def summarize(label: str, payload: dict) -> dict:
    task_rows = []
    for task in payload.get("tasks", []):
        task_rows.append(
            {
                "task_id": task["task_id"],
                "score": task["grading"]["mean"],
                "tokens": task.get("usage", {}).get("total_tokens", 0),
                "requests": task.get("usage", {}).get("request_count", 0),
                "execution_time": task.get("execution_time", 0.0),
            }
        )
    return {
        "label": label,
        "suite": payload.get("suite"),
        "model": payload.get("model"),
        "benchmark_version": payload.get("benchmark_version"),
        "total_score": round(sum(row["score"] for row in task_rows), 4),
        "task_count": len(task_rows),
        "efficiency": payload.get("efficiency", {}),
        "tasks": task_rows,
    }


def compare(before: dict, after: dict) -> dict:
    before_tasks = {task["task_id"]: task for task in before["tasks"]}
    after_tasks = {task["task_id"]: task for task in after["tasks"]}
    task_ids = sorted(set(before_tasks) | set(after_tasks))
    task_deltas = []
    for task_id in task_ids:
        left = before_tasks.get(task_id, {})
        right = after_tasks.get(task_id, {})
        task_deltas.append(
            {
                "task_id": task_id,
                "score_delta": round(right.get("score", 0.0) - left.get("score", 0.0), 4),
                "token_delta": right.get("tokens", 0) - left.get("tokens", 0),
                "request_delta": right.get("requests", 0) - left.get("requests", 0),
                "time_delta_seconds": round(
                    right.get("execution_time", 0.0) - left.get("execution_time", 0.0), 2
                ),
            }
        )

    before_eff = before.get("efficiency", {})
    after_eff = after.get("efficiency", {})
    return {
        "score_delta": round(after["total_score"] - before["total_score"], 4),
        "total_tokens_delta": after_eff.get("total_tokens", 0) - before_eff.get("total_tokens", 0),
        "total_requests_delta": after_eff.get("total_requests", 0)
        - before_eff.get("total_requests", 0),
        "execution_time_delta_seconds": round(
            after_eff.get("total_execution_time_seconds", 0.0)
            - before_eff.get("total_execution_time_seconds", 0.0),
            2,
        ),
        "score_per_1k_tokens_delta": round(
            (after_eff.get("score_per_1k_tokens") or 0.0)
            - (before_eff.get("score_per_1k_tokens") or 0.0),
            6,
        ),
        "task_deltas": task_deltas,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the same PinchBench suite against before/after OpenClaw homes and compare results."
    )
    parser.add_argument("--pinchbench-dir", required=True, help="Path to the pinchbench skill repo")
    parser.add_argument("--before-home", required=True, help="Isolated HOME path for the before run")
    parser.add_argument("--after-home", required=True, help="Isolated HOME path for the after run")
    parser.add_argument("--model", required=True, help="Model id, e.g. novacode/gpt-5.4")
    parser.add_argument("--suite", help="Comma-separated PinchBench task ids")
    parser.add_argument("--suite-file", help="JSON file containing a 'suite' field")
    parser.add_argument("--output-dir", required=True, help="Directory for result files")
    parser.add_argument("--runs", type=int, default=1, help="Runs per task")
    parser.add_argument("--save-json", help="Optional path to save combined comparison JSON")
    args = parser.parse_args()

    suite = resolve_suite(args)
    pinchbench_dir = Path(args.pinchbench_dir).resolve()
    before_home = Path(args.before_home).resolve()
    after_home = Path(args.after_home).resolve()
    output_dir = Path(args.output_dir).resolve()

    before_result = run_benchmark(
        home=before_home,
        pinchbench_dir=pinchbench_dir,
        model=args.model,
        suite=suite,
        output_dir=output_dir / "before",
        runs=args.runs,
    )
    after_result = run_benchmark(
        home=after_home,
        pinchbench_dir=pinchbench_dir,
        model=args.model,
        suite=suite,
        output_dir=output_dir / "after",
        runs=args.runs,
    )

    before_summary = summarize("before", load_json(before_result))
    after_summary = summarize("after", load_json(after_result))
    comparison = compare(before_summary, after_summary)
    payload = {
        "suite": suite,
        "before_result": str(before_result),
        "after_result": str(after_result),
        "before": before_summary,
        "after": after_summary,
        "comparison": comparison,
    }

    if args.save_json:
        Path(args.save_json).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
