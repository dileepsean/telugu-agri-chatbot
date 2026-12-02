"""Report top-1 and top-3 retrieval hit rate for the fixed question set."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from foodguide.answer import answer_question
from foodguide.knowledge import load_knowledge
from foodguide.retrieve import Retriever

ROOT = Path(__file__).resolve().parent
QUESTIONS = ROOT / "questions.json"
PASS_TOP3 = 0.90


def load_questions(path: Path | None = None) -> list[dict]:
    raw = json.loads((path or QUESTIONS).read_text(encoding="utf-8"))
    if len(raw) != 20:
        raise ValueError(f"Expected 20 questions, found {len(raw)}")
    return raw


def evaluate(retriever: Retriever | None = None, k: int = 3) -> dict:
    retriever = retriever or Retriever(load_knowledge())
    rows = []
    top1 = 0
    top3 = 0
    for item in load_questions():
        hits = retriever.search(item["question"], item["lang"], k=k)
        ids = [hit.chunk.id for hit in hits]
        hit1 = bool(ids) and ids[0] == item["expect"]
        hitk = item["expect"] in ids
        top1 += int(hit1)
        top3 += int(hitk)
        rows.append(
            {
                "id": item["id"],
                "lang": item["lang"],
                "expect": item["expect"],
                "got": ids,
                "top1": hit1,
                "top3": hitk,
                "score": hits[0].score if hits else 0.0,
            }
        )
    n = len(rows)
    return {
        "n": n,
        "top1": top1,
        "top3": top3,
        "top1_rate": top1 / n,
        "top3_rate": top3 / n,
        "rows": rows,
    }


def format_report(result: dict) -> str:
    lines = [
        "Retrieval eval",
        "--------------",
        f"n = {result['n']}",
        f"top1 = {result['top1']}/{result['n']} ({result['top1_rate']:.1%})",
        f"top3 = {result['top3']}/{result['n']} ({result['top3_rate']:.1%})",
        "",
        "Misses (top-3):",
    ]
    misses = [row for row in result["rows"] if not row["top3"]]
    if not misses:
        lines.append("none")
    for row in misses:
        lines.append(
            f"- {row['id']} expected {row['expect']} got {row['got']} score {row['score']:.3f}"
        )
    weak = [row for row in result["rows"] if row["top3"] and not row["top1"]]
    if weak:
        lines.append("")
        lines.append("Top-3 only (not top-1):")
        for row in weak:
            lines.append(f"- {row['id']} expected {row['expect']} got {row['got']}")
    return "\n".join(lines)


def main() -> int:
    result = evaluate()
    print(format_report(result))
    probe = answer_question("What is the capital of France?", Retriever(load_knowledge()), ui_lang="en")
    print()
    print(f"off-topic confident = {probe['confident']}")
    if result["top3_rate"] < PASS_TOP3:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
