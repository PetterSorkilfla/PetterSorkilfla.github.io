"""Copy new travel photos from your Documents folder to the website.

Make one folder per trip in Documents/Travel gallery, named with the place,
month and year, for example "Lisbon, Portugal July 2025", and put photos in it.

    pip install pillow pillow-heif
    python tools/sync_travel.py             # prepare the new photos
    python tools/sync_travel.py --publish   # also commit and push them

The website gets smaller copies without hidden information such as GPS position,
time and camera. The originals are not changed. Photos already on the website
are left alone, also if you delete the original.
Use --folder PATH if your photos are somewhere else.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass  # iPhone HEIC photos are then reported as unreadable

MAX_SIZE = 1600
PHOTO_TYPES = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
REPO = Path(__file__).resolve().parent.parent
IMAGES = REPO / "images" / "travel"
PLACES = REPO / "_data" / "travel.yml"

# English and Norwegian month names, recognised by their first three letters
MONTHS = {name: number for number, names in enumerate(
    ["jan", "feb", "mar", "apr", "may mai", "jun", "jul", "aug", "sep", "oct okt", "nov", "dec des"], 1)
    for name in names.split()}
FULL_MONTHS = """january february march april may june july august september october november december
januar februar mars april mai juni juli august september oktober november desember sept""".split()


def default_folder():
    """Documents, which Windows may have moved into OneDrive."""
    if os.environ.get("OneDrive"):
        for name in ("Documents", "Dokumenter"):
            if (Path(os.environ["OneDrive"]) / name).is_dir():
                return Path(os.environ["OneDrive"]) / name / "Travel gallery"
    return Path.home() / "Documents" / "Travel gallery"


def read_name(name):
    """'Lisbon, Portugal July 2025' -> ('Lisbon, Portugal', '2025-07')"""
    match = re.fullmatch(r"(.+?)[\s,_(-]+([^\W\d_]+)\.?[\s,_-]+(\d{4})\)?", name.strip())
    if not match:
        return None
    place, month, year = match.groups()
    month = month.lower()
    if month not in FULL_MONTHS and month not in MONTHS:
        return None
    return place.strip(), f"{year}-{MONTHS[month[:3]]:02}"


def slug(text):
    text = text.lower().translate(str.maketrans({"ø": "o", "æ": "ae", "ß": "ss", "ł": "l"}))
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", "-", text).strip("-")


def save_clean_copy(source, output):
    with Image.open(source) as original:
        profile = original.info.get("icc_profile")
        photo = ImageOps.exif_transpose(original).convert("RGB")
    photo.thumbnail((MAX_SIZE, MAX_SIZE))
    # A new image holds only the pixels, so nothing hidden comes along
    clean = Image.new("RGB", photo.size)
    clean.paste(photo)
    clean.save(output, "JPEG", quality=82, optimize=True, progressive=True, icc_profile=profile)


def add_trip(folder, place, date):
    """Returns how many photos were added and how many could not be used."""
    target = IMAGES / f"{slug(place)}-{date}"
    added = problems = 0
    used = {}
    for source in sorted(folder.iterdir()):
        if source.name.startswith(".") or not source.is_file():
            continue
        if source.suffix.lower() not in PHOTO_TYPES:
            print(f"  Skipped {source.name}: not a photo")
            continue
        output = target / f"{slug(source.stem) or 'photo'}.jpg"
        if output in used:
            print(f"  Skipped {source.name}: name is too similar to {used[output]}")
            problems += 1
            continue
        used[output] = source.name
        if output.exists():
            continue
        target.mkdir(parents=True, exist_ok=True)
        try:
            save_clean_copy(source, output)
        except Exception as error:
            output.unlink(missing_ok=True)
            hint = " (run: pip install pillow-heif)" if source.suffix.lower() in {".heic", ".heif"} else ""
            print(f"  Could not read {source.name}{hint}: {error}")
            problems += 1
            continue
        print(f"  Added {source.name}")
        added += 1
    if target.is_dir() and any(target.glob("*.jpg")):
        places = PLACES.read_text(encoding="utf-8")
        if not re.search(rf"^[- ] +folder: *[\"']?{re.escape(target.name)}[\"']? *$", places, re.M):
            entry = f'- place: {json.dumps(place, ensure_ascii=False)}\n  folder: {target.name}\n  date: "{date}"\n'
            PLACES.write_text(places.rstrip("\n") + "\n\n" + entry, encoding="utf-8")
    return added, problems


def git(*arguments):
    return subprocess.run(["git", *arguments], cwd=REPO, check=True, capture_output=True, text=True).stdout.strip()


def publish():
    paths = ["images/travel", "_data/travel.yml"]
    paths = [path for path in paths if (REPO / path).exists()]
    try:
        branch = git("branch", "--show-current")
        if branch != "main":
            sys.exit(f"Not published: the website is built from main, but you are on {branch or 'no branch'}.")
        git("add", "--", *paths)
        if git("diff", "--cached", "--name-only", "--", *paths):
            git("commit", "-m", "Add travel photos", "--", *paths)
        git("pull", "--rebase", "--autostash", "origin", "main")
        if not git("log", "--oneline", "origin/main..HEAD"):
            print("Nothing new to publish.")
            return
        git("push", "origin", "main")
    except subprocess.CalledProcessError as error:
        sys.exit(f"Could not publish: {error.stderr.strip()}")
    print("Published. The website is updated in a minute or two.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--folder", type=Path, default=default_folder())
    parser.add_argument("--publish", action="store_true")
    options = parser.parse_args()

    if not options.folder.is_dir():
        options.folder.mkdir(parents=True)
        print(f"Made {options.folder}\nAdd a folder for each trip, such as \"Lisbon, Portugal July 2025\".")
        return

    added = problems = 0
    for folder in sorted(options.folder.iterdir()):
        if folder.name.startswith(".") or not folder.is_dir():
            continue
        name = unicodedata.normalize("NFC", folder.name)
        print(name)
        trip = read_name(name)
        if not trip:
            print('  Skipped: the name must end with month and year, such as "Lisbon July 2025"')
            problems += 1
            continue
        result = add_trip(folder, *trip)
        added += result[0]
        problems += result[1]
    print(f"{added} new photos, {problems} problems.")
    if options.publish:
        publish()


if __name__ == "__main__":
    main()
