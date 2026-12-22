// When the page is opened as a file, talk to the local API server.
const API = window.location.protocol === "file:" ? "http://localhost:8000" : "";

const input = document.getElementById("search-input");
const bookList = document.getElementById("book-results");
const memberList = document.getElementById("member-results");
const messageBox = document.getElementById("message");

let timer = null;
let latest = 0; // number of the newest search

// Put text inside an element and highlight the part that matches.
function addText(element, text, query) {
  const start = text.toLowerCase().indexOf(query.toLowerCase());
  if (!query || start === -1) {
    element.append(text);
    return;
  }
  const mark = document.createElement("mark");
  mark.textContent = text.slice(start, start + query.length);
  element.append(text.slice(0, start), mark, text.slice(start + query.length));
}

function makeLine(tag, text, query) {
  const element = document.createElement(tag);
  addText(element, text, query);
  return element;
}

function renderBooks(books, query) {
  bookList.innerHTML = "";
  document.getElementById("no-books").hidden = books.length > 0;
  books.forEach((book) => {
    const item = document.createElement("li");
    if (!book.available) item.className = "borrowed";
    item.append(
      makeLine("strong", book.title, query),
      makeLine("span", book.author, query),
      makeLine("span", book.available ? "On the shelf" : "On loan", "")
    );
    bookList.appendChild(item);
  });
}

function renderMembers(members, query) {
  memberList.innerHTML = "";
  document.getElementById("no-members").hidden = members.length > 0;
  members.forEach((member) => {
    const item = document.createElement("li");
    item.append(makeLine("strong", member.name, query));
    memberList.appendChild(item);
  });
}

async function getJson(path) {
  const response = await fetch(API + path);
  if (!response.ok) throw new Error("Request failed");
  return response.json();
}

async function search() {
  const query = input.value.trim();
  const number = ++latest;
  const q = encodeURIComponent(query);
  try {
    const [books, members] = await Promise.all([
      getJson("/search/books?q=" + q),
      getJson("/search/members?q=" + q),
    ]);
    if (number !== latest) return; // a newer search has started
    messageBox.hidden = true;
    renderBooks(books, query);
    renderMembers(members, query);
  } catch (error) {
    messageBox.textContent = "Search failed. Is the server running?";
    messageBox.hidden = false;
  }
}

// Wait until the user stops typing before searching.
input.addEventListener("input", () => {
  clearTimeout(timer);
  timer = setTimeout(search, 300);
});

search();