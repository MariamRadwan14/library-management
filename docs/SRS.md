# Software Requirements Specification: Library Management System

## 1. Introduction
**Purpose.** This document describes what the Library Management System must do. It is written for the team, the instructor and future maintainers.

**Scope.** A web application and REST API that lets library staff manage books and members, lend books, take returns, track due dates and reserve books that are already borrowed.

**Definitions.** *Loan*: a book lent to a member for 14 days. *Overdue*: a loan that is not returned and is past its due date. *Reservation*: a place in the queue for a book that is currently borrowed.

## 2. Overall description
- **Users:** library staff (admin) and members (planned login and roles).
- **Environment:** Python 3.12, FastAPI, SQLite, browser UI (HTML, CSS, JavaScript).
- **Constraints:** one SQLite database. On Vercel the database is stored in `/tmp`, so demo data is re-created on restart.
- **Assumptions:** a book has one copy; the loan period is fixed at 14 days; every member is registered by staff.

## 3. Functional requirements
| ID | Requirement | Status |
|----|-------------|--------|
| FR-1 | The system shall add, edit, delete and list books. | Done (API and web page) |
| FR-2 | The system shall register, list and delete members. | Done (API) |
| FR-3 | The system shall search books by title or author and members by name. | Done (API and web page) |
| FR-4 | The system shall lend an available book to a member and set the due date to 14 days later. | Done |
| FR-5 | The system shall refuse to lend a book that is already borrowed. | Done |
| FR-6 | The system shall record a return and make the book available again. | Done |
| FR-7 | The system shall list overdue loans. | Done |
| FR-8 | The system shall show loans, due dates and overdue status on a web page. | Done |
| FR-9 | The system shall let a member reserve a book that is borrowed or held for another member. | Done |
| FR-10 | The system shall refuse a second active reservation of the same book by the same member, and a reservation by the member who holds the book. | Done |
| FR-11 | When a reserved book is returned, only the first member in the queue shall be able to borrow it. | Done |
| FR-12 | The system shall let a member cancel an active reservation. | Done |
| FR-13 | The system shall calculate fines for overdue loans. | Done (API) |overdue loans. | Planned |
| FR-14 | The system shall require login and separate admin and member roles. | Planned |

## 4. Non-functional requirements
- **Persistence:** data survives a restart (SQLite).
- **Reliability:** every feature has automated tests; CI runs them on each push and pull request.
- **Usability:** errors are shown in plain language (for example "Book is not available").
- **Portability:** runs locally with `uvicorn library.api:app` and online on Vercel.
- **Maintainability:** one branch per feature, merged through pull requests with green CI.

## 5. Use cases
| Use case | Actor | Main flow |
|----------|-------|-----------|
| Borrow a book | Staff | Choose member and available book, press Borrow, system shows the due date. |
| Return a book | Staff | Press Return on an active loan, book becomes available. |
| Reserve a book | Staff | Choose member and borrowed book, press Reserve, system shows the place in the queue. |
| Search | Staff | Type a title, author or member name, system shows the matches. |

## 6. Interfaces (REST API)
| Method and path | Purpose |
|-----------------|---------|
| `GET/POST /books`, `PUT/DELETE /books/{id}` | Manage books |
| `GET/POST /members`, `DELETE /members/{id}` | Manage members |
| `GET /search/books?q=`, `GET /search/members?q=` | Search |
| `POST /loans`, `POST /loans/{id}/return`, `GET /loans`, `GET /loans/overdue` | Loans |
| `POST /reservations`, `GET /reservations`, `POST /reservations/{id}/cancel` | Reservations |
| `GET /fines`, `GET /members/{id}/fines`, `POST /fines/{id}/pay` | Fines |