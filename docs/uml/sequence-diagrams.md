# Sequence diagrams

## Borrow a book

```mermaid
sequenceDiagram
    actor L as Librarian
    participant UI as Loans page
    participant API as FastAPI
    participant S as loan.py
    participant DB as SQLite

    L->>UI: Choose member and book, press Borrow
    UI->>API: POST /loans
    API->>DB: Find the book and the member
    alt book or member not found
        API-->>UI: 404 error
    else both found
        API->>S: borrow_book(book, member, conn)
        S->>DB: Check availability and reservation queue
        alt not available or reserved for another member
            S-->>API: ValueError
            API-->>UI: 409 error
        else allowed
            S->>DB: Save loan, mark book as borrowed
            S-->>API: Loan with due date (14 days)
            API-->>UI: 201 and the loan
        end
    end
    UI-->>L: Show the result
```

## Search

```mermaid
sequenceDiagram
    actor L as Librarian
    participant UI as Search page
    participant API as FastAPI
    participant S as search.py
    participant DB as SQLite

    L->>UI: Type a word
    Note over UI: Wait 300 ms after the last key
    par books
        UI->>API: GET /search/books?q=word
        API->>DB: Read all books
        API->>S: search_books(books, word)
        API-->>UI: Matching books
    and members
        UI->>API: GET /search/members?q=word
        API->>DB: Read all members
        API->>S: search_members(members, word)
        API-->>UI: Matching members
    end
    UI-->>L: Show results with highlights
```