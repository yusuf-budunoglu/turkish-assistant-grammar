# Annotation guidelines: Turkish assistant commands

These are the rules used to label the commands in this repository (`data/seeds.jsonl`, `data/paraphrases.jsonl`) with an intent and slots, and to judge whether a paraphrase is natural. They are written so that a second annotator can apply them and reach the same labels.

## 1. What gets labelled

Each command gets:

- **one intent** (section 2),
- **zero or more slots** (section 3), each with a normalized value, not the inflected word,
- in the review sheet, a **naturalness** judgement (section 6).

The unit is the whole utterance as a user would say it to a phone. Punctuation, capitalization and apostrophes do not affect the label.

## 2. Intents

| Intent | Meaning | Examples |
|---|---|---|
| `set_alarm` | Create an alarm or a wake-up | *yarın sabah yediye alarm kur*, *beni saat altıda uyandır* |
| `cancel_alarm` | Remove an existing alarm | *alarmı iptal et*, *kurulu alarmı kapat* |
| `weather` | General weather question | *yarın Kars'ta hava nasıl?* |
| `rain_check` | Question specifically about rain | *bugün İzmir'de yağmur yağacak mı?* |
| `call` | Start a phone call | *Mehmet'i ara*, *anneme telefon et* |
| `message` | Send a text message | *Ayşe'ye mesaj at* |
| `play_music` | Start music, optionally by an artist | *Tarkan'dan bir şarkı çal* |
| `pause_music` | Stop or pause playback | *müziği durdur* |
| `volume_up` / `volume_down` | Change the volume | *sesi aç*, *sesi kıs* |

**Rules:**

1. **Label the request, not the surface form.** *Kurar mısın?*, *kurabilir misin?*, *kur* and *kur lütfen* are all requests, not questions about ability. They get the same intent.
2. **`rain_check` over `weather`** when the user names rain (*yağmur*, *yağış*). A general question that mentions rain as one of several things (*hava nasıl, yağmur var mı?*) is `rain_check`, since that is what the user asks about.
3. **Ambiguous verbs: label by the object.** *Aç* and *kapat* belong to several intents:

   | Utterance | Intent | Why |
   |---|---|---|
   | *sesi aç* | `volume_up` | object *ses* 'sound' |
   | *Tarkan aç* | `play_music` | object is an artist |
   | *alarmı kapat* | `cancel_alarm` | object *alarm* |
   | *müziği kapat* | `pause_music` | object *müzik* |
   | *Mehmet'i aç* (colloquial 'call Mehmet') | `call` | object is a contact. Not covered by the grammar yet; label it, do not drop it |

4. **No intent fits:** label `out_of_scope`. Do not force the closest intent.

## 3. Slots

| Slot | Values | Notes |
|---|---|---|
| `day` | `today`, `tomorrow` | *bugün*, *yarın*. *Bu akşam* 'this evening' gives `day=today` and `part=evening` |
| `part` | `morning`, `noon`, `evening` | *sabah, sabahleyin*, *öğlen*, *akşam, akşamleyin* |
| `hour` | `1`–`12`, with `:30` for half past | Clock hour as said, 12-hour (section 4) |
| `city` | City name in the nominative, Turkish spelling | *Kars'ta* → `Kars`, *Varşova'nın* → `Varşova` |
| `contact` | Contact name in the nominative | *Mehmet'e* → `Mehmet`. Kin terms keep the possessive: *anneme* → `annem` |
| `artist` | Artist name as written | *Kenan Doğulu'nun* → `Kenan Doğulu`, *bir Tarkan şarkısı* → `Tarkan` |

**Rules:**

1. **The value is the lemma, not the inflected word.** Strip the case suffix and the apostrophe. Do not restore softening that spelling does not show (*Mehmet'e* → `Mehmet`, not *Mehmed*).
2. **Kin terms keep the possessive** (`annem`, `babam`, `kardeşim`). The possessive is part of the reference: *anne* without it does not identify a contact in the phone book.
3. **The three music constructions are the same slot.** Genitive (*Tarkan'ın bir şarkısı*), compound (*bir Tarkan şarkısı*) and ablative (*Tarkan'dan bir şarkı*) all give `artist=Tarkan`.
4. **Do not annotate what was not said.** *Alarm kur* without a time has no `hour`. Do not fill in a default.

## 4. Time expressions

Turkish speakers use a 12-hour clock with a part of the day. The annotation keeps what was said and leaves conversion to 24-hour time to the system.

| Utterance | Slots |
|---|---|
| *sabah yedide* | `part=morning`, `hour=7` |
| *akşam yedi için* | `part=evening`, `hour=7` (not `19`) |
| *saat yedi buçukta* | `hour=7:30` |
| *dörde* | `hour=4` (the *t* softens before the vowel; the value does not change) |

**Rules:**

1. **Case does not change the value.** *Yediye* (dative), *yedide* (locative) and *yedi için* (postposition) all give `hour=7`. The case belongs to the verb, not to the time.
2. **Implausible combinations get a flag, not a correction.** *Akşam saat iki* 'two in the evening' is not something people say. Label what was said (`part=evening`, `hour=2`) and mark the item `implausible` in the review sheet. Do not change it to `part=noon`. The evaluation reports these items separately (`implausible_seed`).
3. **Not covered yet:** *çeyrek geçe / kala* (quarter past / to), minutes, *gece* 'night', *öğleden sonra* 'afternoon', *yarım* 'half past twelve'. Label them with the closest exact value (`hour=7:15`) and a note. They are listed as known gaps in [linguistics.md](linguistics.md).

## 5. Paraphrases

A paraphrase must keep the seed's intent and every slot value. Check each one:

| Case | Decision |
|---|---|
| Same intent and slots, different words | Keep, same labels as the seed |
| A slot was dropped (*yarın* missing) | Relabel with the slots it actually has |
| A slot changed (*sabah* became *erken*) | Relabel; if the new value is outside the slot set, note it |
| The meaning changed (*alarm kur* became *hatırlatıcı kur* 'set a reminder') | Label `out_of_scope` |

The evaluation counts a paraphrase as covered only if the grammar returns exactly the labels of this step.

## 6. Naturalness

In `data/review.csv`, the column `natural (y/n)` is `y` or `n`. The question is: **would a native speaker say this to a phone?** Not: is it grammatical?

Mark `n` when:

- **the word order is unusual** for speech, beyond normal right dislocation (*mesaj gönder Can'a* is natural; *Can'a bir şey yazmam lazım mesaj ilet* is not);
- **the register is wrong**: written or official Turkish nobody speaks to a device (*hava durumu bilgisini tarafıma iletiniz*);
- **the sentence is translated**: a calque from English (*bir alarm yaratır mısın* 'create an alarm');
- **politeness is doubled** (*lütfen ... lütfen*);
- **the meaning is implausible** (section 4, rule 2).

Write the reason in `note` with one of these short tags: `order`, `register`, `calque`, `double_polite`, `implausible`, `other: …`. The tags make it possible to count why paraphrases fail, not only how many.

Mark `y` for colloquial forms that are natural even if they are not standard spelling (*kurar mısın*, *Muş'ta bugün hava nasıl*).

## 7. Checking agreement

So far the data has one annotator. When a second one labels the same items, compare intent and each slot separately, and report Cohen's kappa for intent and the exact-match rate for slots. Disagreements go into a list that updates these rules. The rules on ambiguous verbs and on implausible times came from cases in the paraphrase data where the first label was not obvious.
