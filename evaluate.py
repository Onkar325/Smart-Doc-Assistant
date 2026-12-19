"""Measure retrieval and answer accuracy, and compare chunk sizes.

Usage:
  python evaluate.py --docs docs --questions eval_questions.json --chunk-sizes 400 800 1200

eval_questions.json: [{"question": "...", "expected": ["keyword or fact", ...]}, ...]
A question counts as correct if ALL expected strings appear in the answer (case-insensitive).
Retrieval hit = ALL expected strings appear somewhere in the retrieved chunks.
"""
import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from rag import RAGIndex

load_dotenv()


def run(docs_dir: str, questions: list[dict], chunk_size: int, overlap: int, k: int):
    files = {p.name: p.read_bytes() for p in Path(docs_dir).iterdir()
             if p.suffix.lower() in {".pdf", ".docx", ".txt"}}
    rag = RAGIndex()
    n = rag.build(files, chunk_size, overlap)
    ret_hits = correct = 0
    for item in questions:
        expected = [e.lower() for e in item["expected"]]
        ans, hits = rag.answer(item["question"], k)
        retrieved = " ".join(c.text for c, _ in hits).lower()
        ret_ok = all(e in retrieved for e in expected)
        ans_ok = all(e in ans.lower() for e in expected)
        ret_hits += ret_ok
        correct += ans_ok
        print(f"  [{'OK ' if ans_ok else 'MISS'}] retrieval={'Y' if ret_ok else 'N'}  {item['question']}")
    t = len(questions)
    print(f"chunk_size={chunk_size}: {n} chunks | retrieval {ret_hits}/{t} ({ret_hits/t:.0%}) "
          f"| answer accuracy {correct}/{t} ({correct/t:.0%})\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", default="docs")
    ap.add_argument("--questions", default="eval_questions.json")
    ap.add_argument("--chunk-sizes", type=int, nargs="+", default=[800])
    ap.add_argument("--overlap", type=int, default=150)
    ap.add_argument("--k", type=int, default=4)
    a = ap.parse_args()
    qs = json.loads(Path(a.questions).read_text())
    for cs in a.chunk_sizes:
        print(f"Running chunk_size={cs}")
        run(a.docs, qs, cs, a.overlap, a.k)
