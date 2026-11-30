import pytest

from tagrammar.fill import fill


@pytest.mark.parametrize("name, expected", [
    ("Ayşe", "Ayşe'ye mesaj gönder"),
    ("Burak", "Burak'a mesaj gönder"),
    ("Ömür", "Ömür'e mesaj gönder"),
    ("Mehmet", "Mehmet'e mesaj gönder"),
])
def test_dative_name(name, expected):
    assert fill("{name:dat} mesaj gönder", name=name) == expected


@pytest.mark.parametrize("name, expected", [
    ("Ayşe", "Ayşe'yi ara"),
    ("Can", "Can'ı ara"),
    ("Okan", "Okan'ı ara"),
    ("Ömür", "Ömür'ü ara"),
    ("Mehmet", "Mehmet'i ara"),
])
def test_accusative_name(name, expected):
    assert fill("{name:acc} ara", name=name) == expected


@pytest.mark.parametrize("city, expected", [
    ("Kars", "Kars'ta"), ("İzmir", "İzmir'de"), ("Gaziantep", "Gaziantep'te"),
    ("Varşova", "Varşova'da"), ("Muş", "Muş'ta"),
])
def test_locative_city(city, expected):
    assert fill("{city:loc}", city=city) == expected


@pytest.mark.parametrize("name, particle", [
    ("Ayşe", "mi"), ("Burak", "mı"), ("Onur", "mu"), ("Ömür", "mü"),
])
def test_question_particle(name, particle):
    assert fill("Size {name:q} yardımcı oldu?", name=name) == f"Size {name} {particle} yardımcı oldu?"


@pytest.mark.parametrize("n, expected", [
    (3, "3'te"), (4, "4'te"), (5, "5'te"), (6, "6'da"), (7, "7'de"), (9, "9'da"), (10, "10'da"),
])
def test_numbers_follow_their_spoken_form(n, expected):
    assert fill("{n:loc}", n=n) == expected


def test_numbers_dative():
    assert fill("{n:dat}", n=4) == "4'e"
    assert fill("{n:dat}", n=6) == "6'ya"
    assert fill("{n:abl}", n=40) == "40'tan"


def test_plain_and_unknown():
    assert fill("{name} eklendi", name="Burak") == "Burak eklendi"
    with pytest.raises(KeyError):
        fill("{name}")
    with pytest.raises(ValueError):
        fill("{name:xyz}", name="Can")
