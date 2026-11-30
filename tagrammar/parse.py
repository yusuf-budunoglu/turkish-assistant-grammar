"""Parse a Turkish command with the grammar.

    python -m tagrammar.parse "Yarın sabah saat 7'ye alarm kurar mısın?"
    python -m tagrammar.parse            # interactive

Prints the intent and slots, or, when the grammar does not accept the
sentence, the closest sentences it does accept and the words it has never seen.
"""
from __future__ import annotations

import difflib
import json
import sys
from collections import defaultdict
from pathlib import Path

from .jsgf import GrammarSet
from .normalize import normalize

ROOT = Path(__file__).resolve().parents[1]


class Parser:
    def __init__(self, folder: str | Path = ROOT / "grammars"):
        self.index = {}
        self.by_first = defaultdict(list)
        self.vocab = set()
        for _, _, text, intent, slots in GrammarSet(folder).sentences():
            if not intent:
                continue
            n = normalize(text)
            if n not in self.index:
                self.index[n] = (intent, slots)
                self.by_first[n.split()[0]].append(n)
                self.vocab.update(n.split())

    def parse(self, text: str) -> dict:
        n = normalize(text)
        if n in self.index:
            intent, slots = self.index[n]
            return {"input": text, "normalized": n, "accepted": True, "intent": intent, "slots": slots}
        words = n.split()
        unknown = [w for w in words if w not in self.vocab]
        # compare against sentences that share a word, to keep the search small
        pool = {s for w in words for s in self.by_first.get(w, [])} or set(self.index)
        close = difflib.get_close_matches(n, list(pool), n=3, cutoff=0.6)
        return {"input": text, "normalized": n, "accepted": False,
                "unknown_words": unknown,
                "closest": [{"sentence": c, "intent": self.index[c][0], "slots": self.index[c][1]} for c in close]}


def main():
    p = Parser()
    lines = sys.argv[1:] or iter(lambda: input("> "), "")
    try:
        for line in lines:
            print(json.dumps(p.parse(line), ensure_ascii=False, indent=2))
    except (EOFError, KeyboardInterrupt):
        pass


if __name__ == "__main__":
    main()
