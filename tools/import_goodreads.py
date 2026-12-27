"""Update books.json and covers/ from a Goodreads library export.

Usage: python3 tools/import_goodreads.py path/to/goodreads_library_export.csv

Adds books on the "read" shelf, refreshes ratings and fills in missing finish
dates (YYYY-MM-DD, or YYYY-MM when only the month is known). Average
ratings and covers are looked up on goodreads.com, because the export has
neither. Comments already in books.json are never overwritten, and no book is
ever removed. Don't commit the export itself: it can contain private notes.
"""
import csv
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = ROOT / "books.json"
COVERS = ROOT / "covers"
SEARCH = "https://www.goodreads.com/book/auto_complete?format=json&q="


def clean(text):
    return " ".join(text.split())


def review_text(text):
    text = re.sub(r"<br\s*/?>", "\n", text)
    return html.unescape(re.sub(r"<[^>]+>", "", text)).strip()


def get(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        return response.read()


def find_on_goodreads(book, isbn):
    """Return the search hit for exactly this edition, or None."""
    short = re.split(r"[:(]", book["title"])[0].strip()
    for query in (isbn, book["title"], f"{short} {book['author']}", short):
        if not query:
            continue
        for hit in json.loads(get(SEARCH + urllib.parse.quote(query))):
            if hit["bookId"] == book["id"]:
                return hit
    return None


def add_goodreads_details(book, isbn):
    """Fill in average rating and cover; keep the old values on failure."""
    try:
        hit = find_on_goodreads(book, isbn)
        if hit is None:
            print(f"Not found on Goodreads: {book['title']}")
            return
        book["goodreadsRating"] = float(hit["avgRating"])
        path = COVERS / f"{book['id']}.jpg"
        if not path.exists() and "/nophoto/" not in hit["imageUrl"]:
            # Ask for a 475px high image instead of the thumbnail
            image = get(re.sub(r"\._S[XY]\d+_\.", "._SY475_.", hit["imageUrl"]))
            if not image.startswith(b"\xff\xd8"):
                raise ValueError("cover is not a JPEG")
            COVERS.mkdir(exist_ok=True)
            path.write_bytes(image)
        if path.exists():
            book["cover"] = f"covers/{path.name}"
    except (OSError, ValueError) as error:
        print(f"Lookup failed for {book['title']}: {error}")


def main(export):
    books = json.loads(BOOKS.read_text(encoding="utf-8")) if BOOKS.exists() else []
    by_id = {b["id"]: b for b in books if "id" in b}
    added = 0
    lookups = []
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
            # Ratings and dates set by hand survive a later import
            book["rating"] = float(row["My Rating"] or 0) or book["rating"]
            book["finished"] = book.get("finished") or row["Date Read"].replace("/", "-")
            if not book.get("comment"):
                book["comment"] = review_text(row["My Review"])
            lookups.append((book, re.sub(r"[^0-9]", "", row["ISBN13"])))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda args: add_goodreads_details(*args), lookups))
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
