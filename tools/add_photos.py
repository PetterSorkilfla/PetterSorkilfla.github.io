"""Prepare photos for the Travel page.

Makes smaller copies in images/travel/<folder>/ and leaves out hidden
information such as the GPS position. The originals are not changed.

    pip install pillow
    python tools/add_photos.py lisbon ~/Pictures/lisbon/*.jpg
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

MAX_SIZE = 1600

if len(sys.argv) < 3:
    sys.exit(__doc__)

target = Path(__file__).resolve().parent.parent / "images" / "travel" / sys.argv[1]
target.mkdir(parents=True, exist_ok=True)

for source in map(Path, sys.argv[2:]):
    output = target / f"{source.stem}.jpg"
    if output.exists():
        print(f"Skipped {source.name}: {output.name} is already there")
        continue
    with Image.open(source) as original:
        photo = ImageOps.exif_transpose(original).convert("RGB")
        profile = original.info.get("icc_profile")
    photo.thumbnail((MAX_SIZE, MAX_SIZE))
    photo.info.clear()
    photo.save(output, quality=82, optimize=True, progressive=True, icc_profile=profile, exif=b"")
    print(f"Added {output.name}")
