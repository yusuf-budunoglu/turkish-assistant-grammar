import pytest

from tagrammar.normalize import normalize, number_words


@pytest.mark.parametrize("raw,norm", [
    ("Yarın İstanbul'da hava nasıl?", "yarın istanbulda hava nasıl"),
    ("Saat 7'de uyandır.", "saat yedide uyandır"),
    ("saat 4'e alarm kur", "saat dörde alarm kur"),        # dört -> dörde
    ("saat 4'te", "saat dörtte"),                           # no softening before -DA
    ("saat 11'e kur", "saat on bire kur"),
    ("7:30'a alarm kur", "yedi buçuğa alarm kur"),
    ("Ayşe’yi ara!", "ayşeyi ara"),
])
def test_normalize(raw, norm):
    assert normalize(raw) == norm


def test_number_words():
    assert number_words(12) == "on iki"
    assert number_words(40) == "kırk"
