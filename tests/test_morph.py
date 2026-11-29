import pytest

from tagrammar.morph import inflect, tr_lower


@pytest.mark.parametrize("city,loc,abl", [
    ("İstanbul", "İstanbul'da", "İstanbul'dan"),
    ("Ankara", "Ankara'da", "Ankara'dan"),
    ("İzmir", "İzmir'de", "İzmir'den"),
    ("Kars", "Kars'ta", "Kars'tan"),
    ("Muş", "Muş'ta", "Muş'tan"),
    ("Gaziantep", "Gaziantep'te", "Gaziantep'ten"),
    ("Sivas", "Sivas'ta", "Sivas'tan"),
    ("Rize", "Rize'de", "Rize'den"),
    ("Bodrum", "Bodrum'da", "Bodrum'dan"),
    ("Varşova", "Varşova'da", "Varşova'dan"),
])
def test_city_locative_ablative(city, loc, abl):
    assert inflect(city, "loc", proper=True) == loc
    assert inflect(city, "abl", proper=True) == abl


@pytest.mark.parametrize("name,acc,dat", [
    ("Ayşe", "Ayşe'yi", "Ayşe'ye"),
    ("Mehmet", "Mehmet'i", "Mehmet'e"),   # proper noun: no t -> d in spelling
    ("Can", "Can'ı", "Can'a"),
    ("Burak", "Burak'ı", "Burak'a"),      # proper noun: no k -> ğ in spelling
    ("Zeynep", "Zeynep'i", "Zeynep'e"),
    ("Murat", "Murat'ı", "Murat'a"),
    ("Selin", "Selin'i", "Selin'e"),
    ("Elif", "Elif'i", "Elif'e"),
    ("Ömür", "Ömür'ü", "Ömür'e"),
    ("Okan", "Okan'ı", "Okan'a"),
])
def test_contact_acc_dat(name, acc, dat):
    assert inflect(name, "acc", proper=True) == acc
    assert inflect(name, "dat", proper=True) == dat


@pytest.mark.parametrize("word,acc,dat", [
    ("annem", "annemi", "anneme"),
    ("babam", "babamı", "babama"),
    ("kardeşim", "kardeşimi", "kardeşime"),
])
def test_possessed_kin_terms(word, acc, dat):
    assert inflect(word, "acc") == acc
    assert inflect(word, "dat") == dat


@pytest.mark.parametrize("artist,abl", [
    ("Tarkan", "Tarkan'dan"),
    ("Sezen Aksu", "Sezen Aksu'dan"),
    ("Barış Manço", "Barış Manço'dan"),
    ("Sertab Erener", "Sertab Erener'den"),
    ("Müslüm Gürses", "Müslüm Gürses'ten"),
    ("Kenan Doğulu", "Kenan Doğulu'dan"),
])
def test_artist_ablative(artist, abl):
    assert inflect(artist, "abl", proper=True) == abl


@pytest.mark.parametrize("num,dat,loc", [
    ("bir", "bire", "birde"),
    ("iki", "ikiye", "ikide"),
    ("üç", "üçe", "üçte"),          # monosyllable, no softening; ç is voiceless
    ("dört", "dörde", "dörtte"),    # softens before a vowel, not before -DA
    ("beş", "beşe", "beşte"),
    ("altı", "altıya", "altıda"),
    ("yedi", "yediye", "yedide"),
    ("sekiz", "sekize", "sekizde"),
    ("dokuz", "dokuza", "dokuzda"),
    ("on", "ona", "onda"),
    ("on bir", "on bire", "on birde"),
    ("on iki", "on ikiye", "on ikide"),
])
def test_hours(num, dat, loc):
    soft = num == "dört"
    assert inflect(num, "dat", soften=soft) == dat
    assert inflect(num, "loc", soften=soft) == loc


def test_buçuk_softens():
    assert inflect("yedi buçuk", "dat", soften=True) == "yedi buçuğa"
    assert inflect("yedi buçuk", "loc", soften=True) == "yedi buçukta"


def test_loanword_front_harmony():
    assert inflect("saat", "dat", front=True) == "saate"
    assert inflect("saat", "loc", front=True) == "saatte"
    assert inflect("saat", "acc", front=True) == "saati"


def test_tr_lower():
    assert tr_lower("İSTANBUL IŞIK") == "istanbul ışık"


@pytest.mark.parametrize("word,gen", [
    ("Varşova", "Varşova'nın"), ("Muş", "Muş'un"), ("İzmir", "İzmir'in"),
    ("Rize", "Rize'nin"), ("Bursa", "Bursa'nın"), ("Kenan Doğulu", "Kenan Doğulu'nun"),
    ("Ömür", "Ömür'ün"),
])
def test_genitive(word, gen):
    assert inflect(word, "gen", proper=True) == gen


@pytest.mark.parametrize("verb,aor", [
    ("kur", "kurar"), ("aç", "açar"), ("at", "atar"), ("yaz", "yazar"), ("sil", "siler"),
    ("ver", "verir"), ("al", "alır"), ("gel", "gelir"),           # -Ir exceptions
    ("et", "eder"), ("iptal et", "iptal eder"),                   # t -> d
    ("ara", "arar"), ("ayarla", "ayarlar"), ("söyle", "söyler"),
    ("gönder", "gönderir"), ("kapat", "kapatır"), ("durdur", "durdurur"),
    ("düşür", "düşürür"), ("yükselt", "yükseltir"), ("uyandır", "uyandırır"),
])
def test_aorist(verb, aor):
    from tagrammar.morph import aorist
    assert aorist(verb) == aor


@pytest.mark.parametrize("verb,forms", [
    ("kur", ["kur", "kurar mısın", "kurabilir misin"]),
    ("ara", ["ara", "arar mısın", "arayabilir misin"]),
    ("gönder", ["gönder", "gönderir misin", "gönderebilir misin"]),
    ("telefon et", ["telefon et", "telefon eder misin", "telefon edebilir misin"]),
    ("düşür", ["düşür", "düşürür müsün", "düşürebilir misin"]),
    ("durdur", ["durdur", "durdurur musun", "durdurabilir misin"]),
])
def test_request_forms(verb, forms):
    from tagrammar.morph import request_forms
    assert request_forms(verb) == forms


def test_ki():
    from tagrammar.morph import with_ki
    assert with_ki("yarın") == "yarınki"
    assert with_ki("bugün") == "bugünkü"
