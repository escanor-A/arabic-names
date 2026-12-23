# arabic-names

Group the same Arabic name written in different ways, so a contact list stops holding the same person four times.

```bash
python names.py --csv example-contacts.csv --column name
```

```
9 names, 5 distinct after normalisation, 4 groups that are the same name
  أحمد علي  |  احمد على
  عبد الرحمن حمدي  |  عبدالرحمن حمدي
  فاطمة السيد  |  فاطمه السيد
  مصطفى كامل  |  مصطفي كامل
```

## The problem

Arabic gives a writer several legal ways to spell the same name. The hamza on the alef is often dropped (`أحمد` / `احمد`), the ta marbuta is often written as a ha (`فاطمة` / `فاطمه`), the alef maqsura is written as a ya (`مصطفى` / `مصطفي`), and `عبد الرحمن` is written `عبدالرحمن` just as often. Add optional harakat, a tatweel someone used to stretch a word, and Arabic-Indic digits, and one person becomes four rows in a customer file.

A deduplication step that compares the strings exactly will miss all of them. This tool normalises the writing to one form and groups rows by it, so the duplicates become visible.

## What it does

- **Normalises**: unifies the alef forms, ta marbuta to ha, alef maqsura to ya, the hamza carriers, removes harakat and tatweel, converts Arabic-Indic digits, and collapses whitespace.
- **Keys**: the normalised name with spaces removed, so `عبد الرحمن` and `عبدالرحمن` land on the same key.
- **Groups**: takes a CSV and prints the groups that are the same name, biggest first.
- Works on one or two names with `--text`, and `--json` for use from another program.

## The rules, and where they come from

The normalisation is orthographic, not phonetic and not a stemmer. Every rule is a choice that Arabic writing permits:

| Rule | Example | Why |
|---|---|---|
| alef variants to bare alef | `أ إ آ ٱ` → `ا` | the hamza is frequently omitted in names |
| ta marbuta to ha | `فاطمة` → `فاطمه` | both spellings are common in Egypt |
| alef maqsura to ya | `مصطفى` → `مصطفي` | same, in the other direction |
| hamza carriers | `ئ` → `ي`, `ؤ` → `و` | the carrier letter is what people type |
| harakat removed | `مُحَمَّد` → `محمد` | they are optional marks, not letters |
| tatweel removed | `محـــمد` → `محمد` | decoration, carries no meaning |
| Arabic-Indic digits | `٠١٠` → `010` | both are typed on Egyptian keyboards |

The character ranges come from the Unicode Arabic block (U+0600 to U+06FF), and the normalisation starts with `unicodedata.normalize("NFKC", ...)` so that presentation forms and full-width characters are reduced first.

## What this does not do

- **It does not decide that two people are the same person.** It shows names that are the same name. Two different people can share a name, and the tool cannot tell.
- **It does not merge different letters.** `حسن` and `حسين` stay apart, because they are different names, not different spellings.
- **It is not transliteration.** `Ahmed` and `أحمد` will not be grouped; Latin and Arabic are kept separate on purpose, since mapping between them is guesswork.
- **It does not clean the data for you.** It prints groups; deciding what to keep is a human decision.

## Run it

Python 3.8 or newer, no packages, no network.

```bash
git clone https://github.com/escanor-A/arabic-names.git
cd arabic-names
python names.py --text "أحمد  على" "عبد الرحمن حمدي" "مُحَمَّد"
python names.py --csv example-contacts.csv --column name
python names.py --csv example-contacts.csv --column name --json
```

`example-contacts.csv` is a made-up file with fake phone numbers, built to show the four common variants.

## Tests

```bash
python -m unittest -v test_names
```

The tests cover each normalisation rule, the space-insensitive key, two names that must stay apart, the grouping, and the ordering. They need no network.

## Layout

```
names.py             the rules, the key, the grouping, the CLI
test_names.py        unit tests for all of it
example-contacts.csv a fake contact list with the common variants
```

## Licence

MIT.
