// Fills in the grid on books.html and the single book on book.html,
// both from books.json
function element(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text) el.textContent = text;
    return el;
}

function starRating(rating) {
    if (!rating) return element("span", "stars", "Not rated");
    const stars = element("span", "stars rated", "★★★★★");
    stars.setAttribute("role", "img");
    stars.setAttribute("aria-label", `${rating} out of 5 stars`);
    stars.style.setProperty("--filled", `${rating * 20}%`);
    return stars;
}

function shortTitle(title) {
    return title.split(/: | \(/)[0];
}

function cover(book) {
    // The title stands in when there is no cover
    if (!book.cover) return element("div", "cover", shortTitle(book.title));
    const image = element("img", "cover");
    image.src = book.cover;
    image.alt = "";
    return image;
}

// Books added by hand may not have an id
function bookKey(book) {
    return String(book.id ?? book.title);
}

function gridItem(book) {
    const item = element("li");
    const link = element("a");
    link.href = `book.html?id=${encodeURIComponent(bookKey(book))}`;
    link.append(cover(book), element("h2", "", shortTitle(book.title)), starRating(book.rating));
    item.append(link);
    return item;
}

function finishedDate(date) {
    if (!date) return "Date not recorded";
    // "2026-06" means only the month is known
    const [year, month, day] = date.split("-").map(Number);
    return new Date(year, month - 1, day || 1).toLocaleDateString("en-GB", {
        day: day ? "numeric" : undefined, month: "long", year: "numeric",
    });
}

function fact(name, ...values) {
    const row = element("div");
    const value = element("dd");
    value.append(...values);
    row.append(element("dt", "", name), value);
    return row;
}

function bookDetails(book) {
    const top = element("div", "book-top");
    const info = element("div", "book-info");
    const facts = element("dl");
    facts.append(
        fact("Finished reading", finishedDate(book.finished)),
        fact("My rating", starRating(book.rating)),
    );
    if (book.goodreadsRating) {
        facts.append(fact("Average rating on Goodreads",
            starRating(book.goodreadsRating), ` ${book.goodreadsRating.toFixed(2)}`));
    }
    info.append(element("h1", "", book.title), element("p", "", book.author), facts);
    top.append(cover(book), info);
    return [
        top,
        element("h2", "", "My review"),
        element("p", "review", book.comment || "No review yet."),
    ];
}

const grid = document.getElementById("books");
const page = document.getElementById("book");
fetch("books.json")
    .then((response) => {
        if (!response.ok) throw new Error(`books.json: ${response.status}`);
        return response.json();
    })
    .then((books) => {
        if (grid) {
            grid.replaceChildren(...books.map(gridItem));
            return;
        }
        const id = new URLSearchParams(location.search).get("id");
        const book = books.find((b) => bookKey(b) === id);
        if (!book) {
            page.textContent = "Could not find that book.";
            return;
        }
        document.title = shortTitle(book.title);
        page.replaceChildren(...bookDetails(book));
    })
    .catch((error) => {
        console.error(error);
        (grid || page).textContent = "Could not load the books right now.";
    });
