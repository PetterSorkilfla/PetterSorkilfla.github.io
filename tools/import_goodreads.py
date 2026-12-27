"""Update books.json from a Goodreads library export.

Usage: python3 tools/import_goodreads.py path/to/goodreads_library_export.csv

Adds books on the "read" shelf and refreshes their ratings. Comments already in
books.json are never overwritten, and no book is ever removed. Don't commit the
export itself: it can contain private notes.
"""
import csv
import html
import json
import re
import sys
from pathlib import Path

BOOKS = Path(__file__).resolve().parent.parent / "books.json"


def clean(text):
    return " ".join(text.split())


def review_text(text):
    text = re.sub(r"<br\s*/?>", "\n", text)
    return html.unescape(re.sub(r"<[^>]+>", "", text)).strip()


def main(export):
    books = json.loads(BOOKS.read_text(encoding="utf-8")) if BOOKS.exists() else []
    by_id = {b["id"]: b for b in books if "id" in b}
    added = 0
    with open(export, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["Exclusive Shelf"] != "read":
                continue
            book = by_id.get(row["Book Id"])
            if book is None:
                book = {
                    "id": row["Book Id"],
                    "title": clean(row["Title"]),
                    "author": clean(row["Author"]),
                    "rating": 0,
                    "comment": "",
                }
                books.append(book)
                by_id[book["id"]] = book
                added += 1
            book["rating"] = float(row["My Rating"] or 0)
            if not book.get("comment"):
                book["comment"] = review_text(row["My Review"])
    # Best rated first, then alphabetical
    books.sort(key=lambda b: (-b.get("rating", 0), b["title"].lower()))
    BOOKS.write_text(
        json.dumps(books, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{added} added, {len(books)} books in total")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
