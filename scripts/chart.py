"""Draw results/coverage.png: v1 vs v2 coverage and what the misses were."""
import json
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
CATS = [("covered", "covered", "#2f7d4f"), ("new_words", "unknown words", "#d08a2b"),
        ("new_structure", "known words, new structure", "#c4553a"),
        ("implausible_seed", "implausible seed (excluded)", "#9aa3ad")]

fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
labels, rows = [], []
for g, name in [("grammars_v1", "v1"), ("grammars", "v2")]:
    for s in ["dev", "test"]:
        res = json.loads((ROOT / "results" / f"eval_{g}_{s}.json").read_text(encoding="utf-8"))["results"]
        c = Counter(r["category"] for r in res)
        labels.append(f"{name} {s}")
        rows.append([c[k] for k, _, _ in CATS])
for i in range(len(rows) - 1, -1, -1):
    left = 0
    for (key, lab, col), v in zip(CATS, rows[i]):
        ax.barh(len(rows) - 1 - i, v, left=left, color=col, label=lab if i == 0 else None, height=0.6)
        if key == "covered" and v:
            ax.text(left + v / 2, len(rows) - 1 - i, str(v), ha="center", va="center", color="white", fontsize=8)
        left += v
ax.set_yticks(range(len(labels)), labels[::-1])
ax.set_xlabel("paraphrases")
ax.set_title("Grammar coverage of LLM paraphrases (dev: used to revise v2, test: held out)", fontsize=9)
ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=4, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
out = ROOT / "results" / "coverage.png"
fig.savefig(out)
print(out)
