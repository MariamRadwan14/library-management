# Use case diagram

Actor: **Librarian** (library staff). Login and member accounts are not built yet.

```mermaid
flowchart LR
    librarian["Actor: Librarian"]
    subgraph system["Library Management System"]
        books(["Manage books: add, edit, delete, list"])
        members(["Manage members: register, list, delete"])
        search(["Search books and members"])
        borrow(["Borrow a book"])
        giveback(["Return a book"])
        reserve(["Reserve a book"])
        cancel(["Cancel a reservation"])
        overdue(["View overdue loans"])
        fines(["View and pay fines"])
    end
    librarian --- books
    librarian --- members
    librarian --- search
    librarian --- borrow
    librarian --- giveback
    librarian --- reserve
    librarian --- cancel
    librarian --- overdue
    librarian --- fines
```