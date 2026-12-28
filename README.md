# My website

Live at https://pettersorkilfla.github.io. GitHub Pages builds it with Jekyll when `main` changes.

The whole site is public, so don't put anything private here.

## Add a brew to the brewery

Add a file in `_brews/`, for example `xx1-turbulent-gull.md`, and put the logo in `images/brews/`. Only `title`, `code` and `order` are required; leave out what you don't know. Use titles in `brewers`, not names. `order` sorts the brewery page by date, so newer brews need a higher number. Start `rating` with the number, like `7.5/10`, so the page can sort by it.

```markdown
---
title: Turbulent Gull
code: XX1
order: 1
image: /images/brews/xx1.jpg
image_alt: What the logo shows
style: Golden Ale
date_text: Sent i november 2022 en gang
rating: 9/10
abv: 4%
og: "1.040"
fg: "1.005"
volume: 50 L
price: ish 800 kr
recipe: Surfer Golden Ale (pakke)
brewers: Øl-kaiser
---
## Kommentar
...
```

The statistics page counts new brews by itself. To put a brew in the hall of shame, add a line like `shame: "What went wrong"`. It also needs a rating.

To show something else than the rating in the brewery list, add a line like `list_rating: CAM ON/10`. The brew's own page, the sorting and the statistics still use `rating`.

## Change the menu

The menu is in `_includes/nav.html`, and the shared page frame is in `_layouts/default.html`.
`books.html` and `book.html` have their own frame but use the same menu, styles and footer.

## Serious and unserious mode

The button at the bottom of the front page opens the unserious version, which has its own address: the same page with `?unserious` at the end. `mode.js` does the switching. Nothing is saved in the browser, so a normal link is always serious.

`style.css` is always used. Unserious mode adds `unserious/style.css` on top, so new pages work in both. The scenery and fonts are in `unserious/` too.
