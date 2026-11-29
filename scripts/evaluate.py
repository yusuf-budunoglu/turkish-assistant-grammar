"""Check LLM paraphrases against a grammar and sort every miss into a category.

usage: python scripts/evaluate.py grammars_v1 [dev|test|all]

Categories
  covered          the grammar accepts the sentence with the seed's intent and slots
  covered_drift    accepted, but with different intent/slots than the seed
                   (the paraphrase changed the meaning, or the grammar is ambiguous)
  new_words        not accepted; contains words the grammar has never seen
  new_structure    not accepted; every word is known, the combination is not
  implausible_seed the seed itself pairs a part of the day with an hour that
                   does not fit it ("akşam saat ikiye"); v1 over-generated
                   these, v2 rejects them on purpose. Left out of coverage.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from tagrammar.jsgf import GrammarSet
from tagrammar.lexicon import PART_HOURS
from tagrammar.normalize import normalize

ROOT = Path(__file__).resolve().parents[1]


def index(folder):
    idx = defaultdict(list)
    vocab = set()
    for _, _, text, intent, slots in GrammarSet(ROOT / folder).sentences():
        if intent is None:
            continue
        n = normalize(text)
        idx[n].append((intent, slots))
        vocab.update(n.split())
    return idx, vocab


PART_KEY = {"morning": "m", "noon": "n", "evening": "e"}


def implausible(slots):
    part, hour = slots.get("part"), slots.get("hour")
    if not part or not hour:
        return False
    return int(hour.split(":")[0]) not in PART_HOURS[PART_KEY[part]]


def evaluate(folder, split="all"):
    idx, vocab = index(folder)
    rows = [json.loads(l) for l in open(ROOT / "data" / "paraphrases.jsonl", encoding="utf-8")]
    if split != "all":
        rows = [r for r in rows if r["split"] == split]
    results, unknown = [], Counter()
    for r in rows:
        n = normalize(r["text"])
        hits = idx.get(n)
        if implausible(r["slots"]):
            results.append({**r, "norm": n, "category": "implausible_seed", "parsed": hits[0] if hits else None})
            continue
        if hits:
            ok = any(i == r["intent"] and s == r["slots"] for i, s in hits)
            cat = "covered" if ok else "covered_drift"
            got = hits[0]
        else:
            new = [w for w in n.split() if w not in vocab]
            unknown.update(new)
            cat = "new_words" if new else "new_structure"
            got = None
        results.append({**r, "norm": n, "category": cat, "parsed": got})
    return results, unknown


def summary(results):
    c = Counter(r["category"] for r in results)
    scored = [r for r in results if r["category"] != "implausible_seed"]
    total = len(scored)
    by_intent = defaultdict(Counter)
    for r in scored:
        by_intent[r["intent"]][r["category"] == "covered"] += 1
    return {
        "total": len(results),
        "scored": total,
        "categories": dict(c),
        "coverage": round(c["covered"] / total, 3) if total else 0.0,
        "coverage_by_intent": {k: round(v[True] / (v[True] + v[False]), 3) for k, v in sorted(by_intent.items())},
    }


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "grammars"
    split = sys.argv[2] if len(sys.argv) > 2 else "all"
    results, unknown = evaluate(folder, split)
    s = summary(results)
    s["grammar"], s["split"] = folder, split
    s["top_unknown_words"] = unknown.most_common(40)
    out = ROOT / "results" / f"eval_{Path(folder).name}_{split}.json"
    out.write_text(json.dumps({"summary": s, "results": results}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in s.items() if k != "top_unknown_words"}, ensure_ascii=False, indent=1))
    print("top unknown words:", ", ".join(f"{w}({n})" for w, n in unknown.most_common(25)))
    print(f"-> {out.relative_to(ROOT)}")
