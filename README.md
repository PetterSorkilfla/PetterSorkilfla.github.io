# My website

Live at https://pettersorkilfla.github.io. GitHub Pages builds it with Jekyll when `main` changes.

## Add a memory to the timeline

1. If you have a photo, upload it to `images/`.
2. Add a file in `_posts/` named `YYYY-MM-DD-short-name.md`, using the date it happened. You can do this on github.com with **Add file → Create new file**.
3. Paste this, change the text and commit to `main`:

```markdown
---
title: "A weekend in the mountains"
tags: [travel]
image: /images/mountains.jpg
image_alt: View from the top
---
The first paragraph is shown on the timeline.

Anything after that is shown when you open the memory.
```

`image`, `image_alt` and `tags` are optional. Entries with a date in the future are not shown.
The whole site is public, so don't put anything private here.

## Add photos to the Travel page

1. In `Documents/Travel gallery`, make a folder named with the place, month and year, such as `Lisbon, Portugal July 2025`.
2. Put the photos in it.
3. Run this in the folder with the website:

```bash
python tools/sync_travel.py --publish
```

It makes smaller copies without the hidden information (GPS position, time and camera), adds the place to the page and pushes to `main`.
Your originals are not changed. Leave out `--publish` to look at the result first.

The first time, run `pip install pillow pillow-heif`. The script makes the `Travel gallery` folder if it is missing.
To add a text or captions, edit `_data/travel.yml`. To remove a photo, delete it from `images/travel/` and from `Travel gallery`.

## Change the menu

The menu is in `_includes/nav.html`, and the shared page frame is in `_layouts/default.html`.
`CV.html`, `books.html` and `book.html` have their own frame but use the same menu.
