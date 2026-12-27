// Shows the books listed in books.json
function starRating(rating) {
    const stars = document.createElement("span");
    stars.className = "stars";
    if (!rating) {
        stars.textContent = "Not rated";
        return stars;
    }
    stars.setAttribute("role", "img");
    stars.setAttribute("aria-label", `${rating} out of 5 stars`);
    stars.style.setProperty("--filled", `${rating * 20}%`);
    stars.classList.add("rated");
    stars.textContent = "★★★★★";
    return stars;
}

function bookItem(book) {
    const item = document.createElement("li");
    const title = document.createElement("h2");
    title.textContent = book.title;
    const author = document.createElement("p");
    author.textContent = book.author;
    item.append(title, author, starRating(book.rating));
    if (book.comment) {
        const comment = document.createElement("p");
        comment.className = "comment";
        comment.textContent = book.comment;
        item.append(comment);
    }
    return item;
}

const list = document.getElementById("books");
fetch("books.json")
    .then((response) => {
        if (!response.ok) throw new Error(`books.json: ${response.status}`);
        return response.json();
    })
    .then((books) => list.replaceChildren(...books.map(bookItem)))
    .catch((error) => {
        console.error(error);
        list.textContent = "Could not load the books right now.";
    });
