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

1. Put the photos in `images/travel/<folder>/`, for example `images/travel/lisbon/`. They are shown in file name order.
2. Add the place to `_data/travel.yml`. There is an example in the file.
3. Commit to `main`.

Phone photos are large and often contain the exact position where they were taken, which anyone can read once they are public.
This makes smaller copies without that information and puts them in the right folder:

```bash
python tools/add_photos.py lisbon ~/Pictures/lisbon/*.jpg
```

It needs Python and `pip install pillow`. Use JPG or PNG files, since browsers can't be relied on to show iPhone HEIC files.

## Change the menu

The menu is in `_includes/nav.html`, and the shared page frame is in `_layouts/default.html`.
`CV.html`, `books.html` and `book.html` have their own frame but use the same menu.
