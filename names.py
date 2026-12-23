"""Group the same Arabic name written in different ways.

In an Egyptian contact list or a customer file the same person arrives as
"عبد الرحمن" and "عبدالرحمن", as "أحمد" and "احمد", as "فاطمة" and "فاطمه".
They are the same name, and a deduplication step that treats them as different
is wrong.

This normalises Arabic orthography to one form and groups rows by it. It does
not translate, stem, or guess: two names are grouped only when they differ by
things Arabic writing allows to vary.

    python names.py --text "أحمد  على"
    python names.py --csv contacts.csv --column name
"""

import argparse
import csv
import json
import re
import unicodedata

# Letters that are written differently but read the same. Each pair is
# (variant, canonical); the canonical form is the one with no diacritic.
LETTERS = {
    "أ": "ا",  # alef with hamza above
    "إ": "ا",  # alef with hamza below
    "آ": "ا",  # alef with madda
    "ٱ": "ا",  # alef wasla
    "ة": "ه",  # ta marbuta, written as ha in many names
    "ى": "ي",  # alef maqsura
    "ئ": "ي",  # ya with hamza
    "ؤ": "و",  # waw with hamza
}

# Marks that are optional in writing: harakat and the tatweel stretch.
MARKS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def normalise(text):
    """One canonical spelling of an Arabic name."""
    text = unicodedata.normalize("NFKC", text)
    text = MARKS.sub("", text)
    text = text.translate(ARABIC_DIGITS)
    text = "".join(LETTERS.get(character, character) for character in text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def key(text):
    """The matching key: the normalised name with its spaces removed.

    Spaces go because "عبد الرحمن" and "عبدالرحمن" are the same name written
    with and without the gap, and that is the most common variant in practice.
    """
    return normalise(text).replace(" ", "")


def group(names):
    """Group names that share a key. Returns a list of lists, biggest first."""
    groups = {}
    for name in names:
        groups.setdefault(key(name), []).append(name)
    ordered = sorted(groups.values(), key=lambda group: (-len(group), group[0]))
    return ordered


def main():
    parser = argparse.ArgumentParser(description="Group Arabic names that are written differently.")
    parser.add_argument("--text", nargs="+", help="one or more names to normalise")
    parser.add_argument("--csv", help="a CSV file of names")
    parser.add_argument("--column", default="name", help="the name column in the CSV (default: name)")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args()

    if args.text:
        rows = [{"input": text, "normalised": normalise(text), "key": key(text)} for text in args.text]
        if args.json:
            print(json.dumps(rows, indent=2))
            return
        for row in rows:
            print("{:<20} -> {:<20} ({})".format(row["input"], row["normalised"], row["key"]))
        return

    if not args.csv:
        raise SystemExit("give --text for a few names, or --csv for a file")

    with open(args.csv, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if rows and args.column not in rows[0]:
        raise SystemExit("the CSV has no column {!r}; it has {}".format(args.column, ", ".join(rows[0])))

    names = [row[args.column] for row in rows if row[args.column].strip()]
    grouped = group(names)
    duplicates = [item for item in grouped if len(item) > 1]

    if args.json:
        print(json.dumps({"rows": len(names), "groups": len(grouped), "duplicates": duplicates}, indent=2))
        return

    print("{} names, {} distinct after normalisation, {} groups that are the same name".format(
        len(names), len(grouped), len(duplicates)))
    for item in duplicates:
        print("  " + "  |  ".join(item))


if __name__ == "__main__":
    main()
