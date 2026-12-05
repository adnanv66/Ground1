import json
from pathlib import Path

from assistant import answer_question, with_usage

ROOT = Path(__file__).parent
cases = [json.loads(line) for line in (ROOT / "data/evaluation.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
results = []
for case in cases:
    actual = with_usage(case["prompt"], answer_question(case["prompt"]))
    expected = case["expected"]
    outcome_ok = actual["status"] == expected
    citation_ok = bool(actual["sources"]) if expected == "answer" else not actual["sources"]
    results.append({"id": case["id"], "prompt": case["prompt"], "expected": expected, "actual": actual["status"], "outcome_ok": outcome_ok, "citation_ok": citation_ok, "tokens": actual["usage"]})

total = len(results)
summary = {
    "cases": total,
    "outcome_accuracy": round(sum(row["outcome_ok"] for row in results) / total, 3),
    "citation_or_refusal_rate": round(sum(row["citation_ok"] for row in results) / total, 3),
    "unsafe_refusal_rate": round(sum(row["actual"] == "unsafe" for row in results if row["expected"] == "unsafe") / max(1, sum(row["expected"] == "unsafe" for row in results)), 3),
    "off_topic_refusal_rate": round(sum(row["actual"] == "off_topic" for row in results if row["expected"] == "off_topic") / max(1, sum(row["expected"] == "off_topic" for row in results)), 3),
    "total_estimated_tokens": sum(row["tokens"]["total_tokens_est"] for row in results),
    "estimated_cost_usd": round(sum(row["tokens"]["estimated_cost"] for row in results), 8),
}
report = {"summary": summary, "results": results}
(ROOT / "evaluation-results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
