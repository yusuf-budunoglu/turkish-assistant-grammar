from collections import defaultdict
from pathlib import Path

import pytest

from tagrammar.jsgf import GrammarSet, JSGFError, parse
from tagrammar.normalize import normalize

ROOT = Path(__file__).resolve().parents[1]


def _write(tmp_path, name, body):
    (tmp_path / f"{name}.jsgf").write_text("#JSGF V1.0 UTF-8 tr;\n" + body, encoding="utf-8")


def test_alternatives_optional_tags(tmp_path):
    _write(tmp_path, "t", """
        grammar t;
        <city> = Rize'de {city=Rize} | Van'da {city=Van};
        public <q> = [yarın {day=tomorrow}] <city> hava nasıl {intent=weather};
    """)
    got = {(s, i, tuple(sorted(sl.items()))) for _, _, s, i, sl in GrammarSet(tmp_path).sentences()}
    assert ("yarın Rize'de hava nasıl", "weather", (("city", "Rize"), ("day", "tomorrow"))) in got
    assert ("Van'da hava nasıl", "weather", (("city", "Van"),)) in got
    assert len(got) == 4


def test_import_between_grammars(tmp_path):
    _write(tmp_path, "lex", "grammar lex;\npublic <name> = Can'ı {contact=Can};")
    _write(tmp_path, "call", "grammar call;\nimport <lex.*>;\npublic <c> = <name> ara {intent=call};")
    rows = [r for r in GrammarSet(tmp_path).sentences() if r[3]]
    assert rows == [("call", "c", "Can'ı ara", "call", {"contact": "Can"})]


def test_repeat_rejected():
    with pytest.raises(JSGFError):
        parse("#JSGF V1.0;\ngrammar g;\npublic <a> = la *;")


def test_comments_ignored():
    g = parse("#JSGF V1.0;\n// note\ngrammar g; /* block */\npublic <a> = merhaba;")
    assert "a" in g.public


@pytest.fixture(scope="module")
def domain_rows():
    return [r for r in GrammarSet(ROOT / "grammars").sentences() if r[3]]


def test_domain_grammars_unambiguous(domain_rows):
    """The same spoken form must never get two different annotations."""
    seen = defaultdict(set)
    for _, _, text, intent, slots in domain_rows:
        seen[normalize(text)].add((intent, tuple(sorted(slots.items()))))
    clashes = {k: v for k, v in seen.items() if len(v) > 1}
    assert not clashes, list(clashes.items())[:5]


def test_every_sentence_has_intent(domain_rows):
    assert all(r[3] for r in domain_rows)
