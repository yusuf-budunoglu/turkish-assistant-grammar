# Turkish suffixes in localized strings with placeholders

A localized UI string often contains a value that is only known at run time: a name, a city, a number, a price. In English the value sits in the sentence unchanged. In Turkish the word after it, or the suffix on it, depends on that value. A translator who writes one fixed suffix gets the sentence right for some values and wrong for the rest.

This note describes the problem, the strategies a translator can use, and an audit of a real product's Turkish strings. `tagrammar/fill.py` implements the inflecting strategy.

## 1. Why one fixed suffix fails

The suffix on a proper name follows vowel harmony, voicing assimilation and buffer consonants (see [linguistics.md](linguistics.md), section 2). For a dative "send a message to {name}":

| Value | Correct | With a fixed `'e` |
|---|---|---|
| Mehmet | Mehmet'**e** | Mehmet'e |
| Ayşe | Ayşe'**ye** | \*Ayşe'e |
| Burak | Burak'**a** | \*Burak'e |
| Onur | Onur'**a** | \*Onur'e |

A fixed suffix is right for about a third of names. The same holds for the locative (Kars'**ta**, İzmir'**de**, Varşova'**da**) and the accusative (Can'**ı**, Ayşe'**yi**, Ömür'**ü**).

Two cases are easy to miss:

- **The question particle is a separate word that still harmonizes.** "Size {name} mi yardımcı oldu?" ('Was it {name} who helped you?') is right for *Ayşe mi* and wrong for \**Burak mi*, \**Onur mi*: it must be *Burak mı*, *Onur mu*.
- **Numbers inflect by how they are read aloud.** *4'te* (dört-te), but *6'da* (altı-da). *40'tan* (kırk-tan) but *50'den* (elli-den). Currency symbols move the problem to the currency word: *9 $'dan* (dolar-dan) but *9 €'dan* (avro-dan) and *9 zł'den* (zloti-den).

## 2. Strategies

| Strategy | Example | When to use |
|---|---|---|
| **A. Carrier noun.** Put a common noun after the value and inflect the noun instead | {date} **tarihinde**, {email} **adresine**, {name} **adlı** çalışanı, {name} **planına** | Default. Always correct, slightly formal |
| **B. Postposition.** Use a separate word that does not harmonize | {name} **için**, {name} **ile** | When the meaning allows it |
| **C. Rephrase.** Move the value to a position where it takes no suffix | "{name} eklendi", "Fiyat: ayda {price}" | Short UI text, labels |
| **D. Inflect at fill time.** The template asks for a case, code picks the suffix | `{name:dat} mesaj gönder` → Burak'a mesaj gönder | Conversational text (voice assistants, notifications) where A sounds stiff |

Strategy D needs support in the code, not only in the translation file. It also needs a known reading for every value, which fails for abbreviations and foreign names (*Jacques'a* or *Jacques'e*?). For those, fall back to A.

```python
>>> from tagrammar.fill import fill
>>> fill("{name:dat} mesaj gönder", name="Burak")
"Burak'a mesaj gönder"
>>> fill("Size {name:q} yardımcı oldu?", name="Onur")
'Size Onur mu yardımcı oldu?'
>>> fill("Alarm {n:loc} çalacak", n=4)
"Alarm 4'te çalacak"
```

`tests/test_fill.py` checks the dative, accusative, locative, ablative and question particle with names, cities and numbers.

## 3. Audit of a real product

I applied this to the Turkish strings of [StaffBravo](https://staffbravo.com), a web app I localized into ten languages with an LLM translation pipeline. The Turkish files have 335 strings with 438 placeholders.

**What the translation already did well.** Almost every placeholder uses strategy A or B: *için* (14 times), *adresine* (12), *tarihinde* (11), *tarihine* (10), *üzerinden* (8), *ile* (8), *adlı* (6), *planına* (4). These are correct for any value.

**What needs fixing:**

| String | Problem | Fix |
|---|---|---|
| ayda {price}**'den** başlayan fiyatlarla (6 strings) | Suffix fixed to *-den*. Right for *zloti*, wrong for *dolar* or *avro* | Strategy C: "fiyatlar ayda {price} ile başlıyor" or "ayda {price} başlangıç fiyatıyla" |
| Size {name} **mi** yardımcı oldu? | Particle fixed to *mi*. Wrong for every name whose last vowel is a, ı, o, u, ö, ü | Strategy D (`{name:q}`), since the card is printed for one known name; or A: "Size {name} adlı çalışanımız mı yardımcı oldu?" |
| {percent}**%** | Turkish puts the percent sign first: *%40*, not *40%* | Translate the template as `%{percent}` |

The first two are the kind of error a reviewer misses when reading strings one by one, because each one is correct for the example value the reviewer has in mind. They only show up when the string is tested with values of different shapes.

## 4. A checklist for reviewing Turkish strings with placeholders

1. Is there an apostrophe or a suffix directly after `{…}`? It is only correct if the value's shape is fixed.
2. Is *mi / mı / mu / mü* right after a placeholder? Same problem.
3. Is the value a number or a price? Check the reading, including the currency word.
4. Percent sign before the number, decimal comma, and a space before the currency symbol (*39,99 zł*).
5. Fill each string with at least one value per harmony class (Ayşe, Burak, Onur, Ömür, Kars) before signing it off.
