"""Build results/summary.md from the eval_*.json files."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATS = ["covered", "covered_drift", "new_words", "new_structure", "implausible_seed"]


def load(g, s):
    return json.loads((ROOT / "results" / f"eval_{g}_{s}.json").read_text(encoding="utf-8"))


lines = ["# Results", "",
         "Coverage = share of paraphrases the grammar accepts with the seed's exact intent and slots,",
         "over paraphrases of plausible seeds. Paraphrases: 354 from 59 seeds (gemini-3.8-flash-high).", "",
         "| grammar | split | scored | coverage | " + " | ".join(CATS) + " | implausible accepted |",
         "|---|---|---|---|" + "---|" * (len(CATS) + 1)]
for g, name in [("grammars_v1", "v1"), ("grammars", "v2")]:
    for s in ["dev", "test"]:
        d = load(g, s)
        c = Counter(r["category"] for r in d["results"])
        acc = sum(1 for r in d["results"] if r["category"] == "implausible_seed" and r["parsed"])
        sm = d["summary"]
        lines.append(f"| {name} | {s} | {sm['scored']} | **{sm['coverage']:.1%}** | "
                     + " | ".join(str(c[k]) for k in CATS) + f" | {acc} / {c['implausible_seed']} |")
lines += ["", "## v2 coverage by intent (test split)", "", "| intent | coverage |", "|---|---|"]
for k, v in load("grammars", "test")["summary"]["coverage_by_intent"].items():
    lines.append(f"| {k} | {v:.0%} |")
(ROOT / "results" / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
