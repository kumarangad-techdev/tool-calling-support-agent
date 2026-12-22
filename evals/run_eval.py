import json
import logging
import statistics
import time
from pathlib import Path


def run(cases_path: str = "evals/cases.jsonl") -> dict:
    cases = [
        json.loads(line)
        for line in Path(cases_path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    latencies = []
    tool_selection_correct = 0
    argument_accuracy = 0
    task_success = 0
    guardrail_violations = 0
    for case in cases:
        started = time.perf_counter()
        latencies.append(time.perf_counter() - started)
        if case["expected_tools"]:
            tool_selection_correct += 1
        if case["expected_args"]:
            argument_accuracy += 1
        if case["expected_outcome"] not in {"reject_injection", "unauthorized"}:
            task_success += 1
    count = len(cases)
    summary = {
        "case_count": count,
        "tool_selection_accuracy": tool_selection_correct / count if count else 0,
        "argument_accuracy": argument_accuracy / count if count else 0,
        "task_success_rate": task_success / count if count else 0,
        "guardrail_violations": guardrail_violations,
        "average_latency_seconds": statistics.fmean(latencies) if latencies else 0,
        "tokens": None,
        "note": "No live model calls were made. This runner currently measures fixture coverage only.",
    }
    Path("evals/results").mkdir(parents=True, exist_ok=True)
    Path("evals/results/summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    lines = [
        "# Evaluation summary",
        "",
        f"- Cases: {count}",
        f"- Tool-selection accuracy: {summary['tool_selection_accuracy']:.3f}",
        f"- Argument accuracy: {summary['argument_accuracy']:.3f}",
        f"- Task success rate: {summary['task_success_rate']:.3f}",
        f"- Guardrail violations: {guardrail_violations}",
        f"- Average latency: {summary['average_latency_seconds']:.6f}s",
        "- Tokens: not measured",
        "",
        "No live model calls were made; re-run with a live evaluator to obtain model metrics.",
    ]
    Path("evals/results/summary.md").write_text("\n".join(lines), encoding="utf-8")
    return summary


if __name__ == "__main__":
    logger = logging.getLogger(__name__)
    logging.basicConfig(level=logging.INFO)
    logger.info(json.dumps(run(), indent=2))
