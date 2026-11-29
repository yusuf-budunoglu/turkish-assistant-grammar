"""A small JSGF reader and expander.

Supports what the grammars in this repo use: header, `grammar` and `import`
lines, public and private rules, alternatives `|`, groups `( )`, optional
items `[ ]`, rule references `<name>` (also `<grammar.name>`) and tags
`{key=value}` attached to the item before them. Repeats `*` and `+` are
rejected on purpose so every grammar stays finite and can be expanded.

Expanding a grammar gives every sentence it accepts together with the tags
collected on the way, which become the intent and slot annotation.
"""
from __future__ import annotations

import itertools
import re
from dataclasses import dataclass, field
from pathlib import Path

TOKEN = re.compile(r"""
    (?P<ref><[^<>\s]+>) |
    (?P<tag>\{[^{}]*\}) |
    (?P<sym>[|()\[\]*+]) |
    (?P<word>[^\s|()\[\]{}<>;*+]+)
""", re.X)


class JSGFError(ValueError):
    pass


@dataclass
class Grammar:
    name: str
    rules: dict[str, list] = field(default_factory=dict)  # name -> parsed expansion
    public: set[str] = field(default_factory=set)
    imports: list[str] = field(default_factory=list)


def _strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    return re.sub(r"//[^\n]*", " ", text)


def _parse_expansion(tokens: list[tuple[str, str]]):
    """Recursive descent. Node shapes:
    ("alt", [seq...]) ("seq", [item...]) ("word", w) ("ref", name)
    ("opt", node) ("tagged", node, tag)
    """
    pos = 0

    def alt():
        nonlocal pos
        seqs = [seq()]
        while pos < len(tokens) and tokens[pos] == ("sym", "|"):
            pos += 1
            seqs.append(seq())
        return ("alt", seqs) if len(seqs) > 1 else seqs[0]

    def seq():
        nonlocal pos
        items = []
        while pos < len(tokens) and tokens[pos] not in (("sym", "|"), ("sym", ")"), ("sym", "]")):
            items.append(item())
        return ("seq", items)

    def item():
        nonlocal pos
        kind, val = tokens[pos]
        pos += 1
        if kind == "word":
            node = ("word", val)
        elif kind == "ref":
            node = ("ref", val[1:-1])
        elif kind == "tag":
            node = ("seq", [])  # a tag with nothing before it tags the empty string
            pos -= 1
        elif (kind, val) == ("sym", "("):
            node = alt()
            _expect(")")
        elif (kind, val) == ("sym", "["):
            node = ("opt", alt())
            _expect("]")
        elif val in "*+":
            raise JSGFError("repeat operators are not supported; keep grammars finite")
        else:
            raise JSGFError(f"unexpected {val!r}")
        while pos < len(tokens) and tokens[pos][0] == "tag":
            node = ("tagged", node, tokens[pos][1][1:-1].strip())
            pos += 1
        return node

    def _expect(sym):
        nonlocal pos
        if pos >= len(tokens) or tokens[pos] != ("sym", sym):
            raise JSGFError(f"expected {sym!r}")
        pos += 1

    tree = alt()
    if pos != len(tokens):
        raise JSGFError(f"trailing tokens: {tokens[pos:]}")
    return tree


def parse(text: str) -> Grammar:
    text = _strip_comments(text)
    stmts = [s.strip() for s in text.split(";") if s.strip()]
    if not stmts or not stmts[0].startswith("#JSGF"):
        raise JSGFError("missing #JSGF header")
    g = None
    for st in stmts[1:]:
        if st.startswith("grammar "):
            g = Grammar(st.split(None, 1)[1].strip())
        elif st.startswith("import "):
            g.imports.append(st.split(None, 1)[1].strip()[1:-1])
        else:
            m = re.match(r"(public\s+)?<([^<>\s]+)>\s*=\s*(.*)$", st, re.S)
            if not m or g is None:
                raise JSGFError(f"bad statement: {st[:60]!r}")
            toks = [(mm.lastgroup, mm.group()) for mm in TOKEN.finditer(m.group(3))]
            g.rules[m.group(2)] = _parse_expansion(toks)
            if m.group(1):
                g.public.add(m.group(2))
    if g is None:
        raise JSGFError("missing grammar declaration")
    return g


class GrammarSet:
    """Grammars loaded from a folder, with imports resolved by name."""

    def __init__(self, folder: str | Path, max_sentences: int = 500_000):
        self.grammars = {}
        for p in sorted(Path(folder).glob("*.jsgf")):
            g = parse(p.read_text(encoding="utf-8"))
            self.grammars[g.name] = g
        self.max = max_sentences
        self._memo = {}

    def _lookup(self, gname: str, ref: str):
        if "." in ref:
            other, rname = ref.rsplit(".", 1)
            return other, self.grammars[other].rules[rname]
        g = self.grammars[gname]
        if ref in g.rules:
            return gname, g.rules[ref]
        for imp in g.imports:
            other, rname = imp.rsplit(".", 1)
            if rname in ("*", ref) and ref in self.grammars[other].rules:
                return other, self.grammars[other].rules[ref]
        raise JSGFError(f"unknown rule <{ref}> in grammar {gname}")

    def expand_rule(self, gname: str, rname: str):
        key = (gname, rname)
        if key not in self._memo:
            self._memo[key] = None  # recursion guard
            self._memo[key] = self._expand(gname, self.grammars[gname].rules[rname])
        if self._memo[key] is None:
            raise JSGFError(f"recursive rule <{rname}>")
        return self._memo[key]

    def _expand(self, gname, node):
        kind = node[0]
        if kind == "word":
            return [((node[1],), ())]
        if kind == "ref":
            other, _ = self._lookup(gname, node[1])
            return self.expand_rule(other, node[1].rsplit(".", 1)[-1])
        if kind == "opt":
            return [((), ())] + self._expand(gname, node[1])
        if kind == "tagged":
            return [(w, t + (node[2],)) for w, t in self._expand(gname, node[1])]
        if kind == "alt":
            out = []
            for s in node[1]:
                out.extend(self._expand(gname, s))
            return out
        if kind == "seq":
            parts = [self._expand(gname, it) for it in node[1]]
            total = 1
            for p in parts:
                total *= len(p)
            if total > self.max:
                raise JSGFError(f"expansion too large ({total})")
            out = []
            for combo in itertools.product(*parts):
                out.append((tuple(w for c in combo for w in c[0]), tuple(t for c in combo for t in c[1])))
            return out
        raise JSGFError(kind)

    def sentences(self):
        """Yield (grammar, rule, text, intent, slots) for every public rule."""
        for gname, g in self.grammars.items():
            for rname in sorted(g.public):
                for words, tags in self.expand_rule(gname, rname):
                    intent, slots = None, {}
                    for t in tags:
                        k, _, v = t.partition("=")
                        if k == "intent":
                            intent = v
                        else:
                            slots[k] = v
                    yield gname, rname, " ".join(words), intent, slots
