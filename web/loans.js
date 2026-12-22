// When the page is opened as a file, talk to the local API server.
const API = window.location.protocol === "file:" ? "http://localhost:8000" : "";
const $ = (id) => document.getElementById(id);

let books = [];
let members = [];

function showMessage(text, type) {
  const box = $("message");
  box.textContent = text;
  box.className = "message " + type;
  box.hidden = false;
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

function post(path, body) {
  return request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
}

const bookTitle = (id) => (books.find((b) => b.id === id) || {}).title || "Book #" + id;
const memberName = (id) => (members.find((m) => m.id === id) || {}).name || "Member #" + id;
const today = () => new Date().toLocaleDateString("en-CA"); // YYYY-MM-DD

function fillSelect(select, items, label) {
  select.innerHTML = "";
  if (items.length === 0) {
    select.appendChild(new Option("Nothing to choose", ""));
    return;
  }
  items.forEach((item) => select.appendChild(new Option(label(item), item.id)));
}

function addCell(row, text, className) {
  const cell = document.createElement("td");
  cell.textContent = text;
  if (className) cell.className = className;
  row.appendChild(cell);
}

function addButton(row, text, onClick) {
  const cell = document.createElement("td");
  const button = document.createElement("button");
  button.textContent = text;
  button.addEventListener("click", onClick);
  cell.appendChild(button);
  row.appendChild(cell);
}

function renderLoans(loans) {
  const body = $("loans-body");
  body.innerHTML = "";
  $("loans-empty").hidden = loans.length > 0;
  loans.slice().reverse().forEach((loan) => {
    const row = document.createElement("tr");
    const returned = loan.return_date !== null;
    const late = !returned && loan.due_date < today();
    addCell(row, bookTitle(loan.book_id));
    addCell(row, memberName(loan.member_id));
    addCell(row, loan.loan_date);
    addCell(row, loan.due_date);
    if (returned) addCell(row, "Returned on " + loan.return_date, "status-done");
    else if (late) addCell(row, "Overdue", "status-late");
    else addCell(row, "On loan", "status-ok");
    if (returned) addCell(row, "");
    else addButton(row, "Return", () => act(() => post("/loans/" + loan.id + "/return"), "Book returned"));
    body.appendChild(row);
  });
}

function renderReservations(reservations) {
  const body = $("reservations-body");
  body.innerHTML = "";
  $("reservations-empty").hidden = reservations.length > 0;
  reservations.slice().reverse().forEach((item) => {
    const row = document.createElement("tr");
    addCell(row, bookTitle(item.book_id));
    addCell(row, memberName(item.member_id));
    addCell(row, item.reserved_date);
    addCell(row, item.position === null ? "-" : item.position);
    addCell(row, item.status, item.status === "active" ? "status-ok" : "status-done");
    if (item.status === "active") {
      addButton(row, "Cancel", () => act(() => post("/reservations/" + item.id + "/cancel"), "Reservation cancelled"));
    } else {
      addCell(row, "");
    }
    body.appendChild(row);
  });
}

async function refresh() {
  try {
    let loans, reservations;
    [books, members, loans, reservations] = await Promise.all([
      request("/books"), request("/members"), request("/loans"), request("/reservations"),
    ]);
    const queued = new Set(reservations.filter((r) => r.status === "active").map((r) => r.book_id));
    fillSelect($("borrow-member"), members, (m) => m.name);
    fillSelect($("reserve-member"), members, (m) => m.name);
    fillSelect($("borrow-book"), books.filter((b) => b.available), (b) => b.title);
    fillSelect($("reserve-book"), books.filter((b) => !b.available || queued.has(b.id)), (b) => b.title);
    renderLoans(loans);
    renderReservations(reservations);
  } catch (error) {
    showMessage(error.message, "error");
  }
}

// Run an API action, show the result and reload the page data.
async function act(action, successText) {
  try {
    const result = await action();
    showMessage(typeof successText === "function" ? successText(result) : successText, "success");
  } catch (error) {
    showMessage(error.message, "error");
  }
  refresh();
}

$("borrow-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const body = { book_id: Number($("borrow-book").value), member_id: Number($("borrow-member").value) };
  act(() => post("/loans", body), (loan) => "Borrowed. Due date: " + loan.due_date);
});

$("reserve-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const body = { book_id: Number($("reserve-book").value), member_id: Number($("reserve-member").value) };
  act(() => post("/reservations", body), (item) => "Reserved. Place in queue: " + item.position);
});

refresh();
