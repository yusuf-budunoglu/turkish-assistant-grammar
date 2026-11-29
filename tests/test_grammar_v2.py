from pathlib import Path

import pytest

from tagrammar.jsgf import GrammarSet
from tagrammar.normalize import normalize

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def index():
    idx = {}
    for _, _, text, intent, slots in GrammarSet(ROOT / "grammars").sentences():
        if intent:
            idx[normalize(text)] = (intent, slots)
    return idx


@pytest.mark.parametrize("text,intent,slots", [
    ("Yarın sabah saat 7'ye alarm kurar mısın?", "set_alarm",
     {"day": "tomorrow", "part": "morning", "hour": "7"}),
    ("Saat sekize akşam için alarm kur", "set_alarm", {"hour": "8", "part": "evening"}),
    ("Akşamleyin saat onda beni uyandırabilir misin", "set_alarm", {"part": "evening", "hour": "10"}),
    ("Öğlen bir buçuğa alarm ayarla", "set_alarm", {"part": "noon", "hour": "1:30"}),
    ("Hava nasıl bugün Muş'ta?", "weather", {"day": "today", "city": "Muş"}),
    ("Varşova'nın yarınki hava durumunu söyler misin", "weather", {"city": "Varşova", "day": "tomorrow"}),
    ("Babama telefon eder misin", "call", {"contact": "babam"}),
    ("Mesaj gönder Mehmet'e", "message", {"contact": "Mehmet"}),
    ("Kenan Doğulu'nun bir parçasını dinlet", "play_music", {"artist": "Kenan Doğulu"}),
    ("Biraz daha sesini aç", "volume_up", {}),
])
def test_accepts(index, text, intent, slots):
    assert index.get(normalize(text)) == (intent, slots)


@pytest.mark.parametrize("text", [
    "akşam saat ikiye alarm kur",      # evening + 2 o'clock: implausible on purpose
    "sabah saat on ikide beni uyandır",
    "öğlen saat altıya alarm kur",
    "Mehmet'e ara",                     # "ara" needs the accusative
    "Mehmet'i mesaj at",                # messages need the dative
    "İstanbul'da hava nasıl olacaklar",
])
def test_rejects(index, text):
    assert normalize(text) not in index
