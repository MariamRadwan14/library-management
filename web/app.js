// When the page is opened as a file, talk to the local API server.
const API = window.location.protocol === "file:" ? "http://localhost:8000" : "";

const form = document.getElementById("book-form");
const idInput = document.getElementById("book-id");
const titleInput = document.getElementById("book-title");
const authorInput = document.getElementById("book-author");
const saveBtn = document.getElementById("save-btn");
const cancelBtn = document.getElementById("cancel-btn");
const formTitle = document.getElementById("form-title");
const tableBody = document.getElementById("books-body");
const emptyMsg = document.getElementById("empty-msg");
const messageBox = document.getElementById("message");

let editingId = null; // null means we are adding a new book

function showMessage(text, type) {
  messageBox.textContent = text;
  messageBox.className = "message " + type;
  messageBox.hidden = false;
}

function clearMessage() {
  messageBox.hidden = true;
}

// Send a request to the API and return the parsed JSON (or null).
async function request(path, options) {
  let response;
  try {
    response = await fetch(API + path, options);
  } catch (error) {
    throw new Error("Cannot reach the server");
  }
  if (!response.ok) {
    let detail = "Request failed";
    try {
      const data = await response.json();
      detail = typeof data.detail === "string" ? data.detail : detail;
    } catch (error) {
      // the response had no JSON body
    }
    throw new Error(detail);
  }
  return response.status === 204 ? null : response.json();
}

function makeButton(text, className, onClick) {
  const button = document.createElement("button");
  button.textContent = text;
  if (className) button.className = className;
  button.addEventListener("click", onClick);
  return button;
}

function renderBooks(books) {
  tableBody.innerHTML = "";
  emptyMsg.hidden = books.length > 0;

  books.forEach((book) => {
    const row = document.createElement("tr");

    [book.id, book.title, book.author].forEach((value) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      row.appendChild(cell);
    });

    const statusCell = document.createElement("td");
    statusCell.textContent = book.available ? "Available" : "Borrowed";
    statusCell.className = book.available ? "status-available" : "status-borrowed";
    row.appendChild(statusCell);

    const actionsCell = document.createElement("td");
    actionsCell.className = "actions";
    actionsCell.appendChild(makeButton("Edit", "", () => startEdit(book)));
    actionsCell.appendChild(makeButton("Delete", "danger", () => removeBook(book)));
    row.appendChild(actionsCell);

    tableBody.appendChild(row);
  });
}

async function loadBooks() {
  try {
    renderBooks(await request("/books"));
  } catch (error) {
    showMessage(error.message, "error");
  }
}

function startEdit(book) {
  editingId = book.id;
  idInput.value = book.id;
  idInput.disabled = true;
  titleInput.value = book.title;
  authorInput.value = book.author;
  formTitle.textContent = "Edit book #" + book.id;
  saveBtn.textContent = "Save changes";
  cancelBtn.hidden = false;
  clearMessage();
  titleInput.focus();
}

function resetForm() {
  editingId = null;
  form.reset();
  idInput.disabled = false;
  formTitle.textContent = "Add a book";
  saveBtn.textContent = "Add book";
  cancelBtn.hidden = true;
}

async function removeBook(book) {
  if (!window.confirm('Delete "' + book.title + '"?')) return;
  try {
    await request("/books/" + book.id, { method: "DELETE" });
    showMessage("Book deleted", "success");
    if (editingId === book.id) resetForm();
    loadBooks();
  } catch (error) {
    showMessage(error.message, "error");
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = titleInput.value.trim();
  const author = authorInput.value.trim();
  if (!title || !author) {
    showMessage("Title and author are required", "error");
    return;
  }

  const headers = { "Content-Type": "application/json" };
  try {
    if (editingId === null) {
      await request("/books", {
        method: "POST",
        headers,
        body: JSON.stringify({ id: Number(idInput.value), title, author }),
      });
      showMessage("Book added", "success");
    } else {
      await request("/books/" + editingId, {
        method: "PUT",
        headers,
        body: JSON.stringify({ title, author }),
      });
      showMessage("Book updated", "success");
    }
    resetForm();
    loadBooks();
  } catch (error) {
    showMessage(error.message, "error");
  }
});

cancelBtn.addEventListener("click", () => {
  resetForm();
  clearMessage();
});

loadBooks();
