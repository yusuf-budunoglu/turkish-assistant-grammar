"""Expand every domain grammar into annotated sentences.

Writes data/grammar_sentences.jsonl (every sentence the grammar accepts,
normalized, with intent and slots) and prints counts per intent.
"""
import json
import sys
from collections import Counter
from pathlib import Path

from tagrammar.jsgf import GrammarSet
from tagrammar.normalize import normalize

ROOT = Path(__file__).resolve().parents[1]


def load(folder="grammars"):
    gs = GrammarSet(ROOT / folder)
    rows = []
    for gname, rule, text, intent, slots in gs.sentences():
        if intent is None:  # lexicon rules
            continue
        rows.append({"grammar": gname, "rule": rule, "text": text,
                     "norm": normalize(text), "intent": intent, "slots": slots})
    return rows


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "grammars"
    rows = load(folder)
    out = ROOT / "data" / f"{Path(folder).name}_sentences.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(rows)} sentences -> {out.relative_to(ROOT)}")
    for k, v in Counter(r["intent"] for r in rows).most_common():
        print(f"  {k:14} {v}")
