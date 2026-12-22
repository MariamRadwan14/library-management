# Class diagram

`Book`, `Member`, `Loan` and `Catalog` are Python classes. The boxes marked
`module` are files of functions.

```mermaid
classDiagram
    class Book {
        +int book_id
        +str title
        +str author
        +bool available
    }
    class Member {
        +int member_id
        +str name
    }
    class Loan {
        +int LOAN_DAYS = 14
        +int loan_id
        +date borrow_date
        +date due_date
        +date return_date
        +is_returned() bool
    }
    class Catalog {
        +conn
        +add_book(book_id, title, author) Book
        +get_book(book_id) Book
        +edit_book(book_id, title, author) Book
        +delete_book(book_id)
        +list_books() list
        +register_member(name) Member
        +list_members() list
        +delete_member(member_id)
    }
    class LoanService {
        <<module>>
        +borrow_book(book, member, conn) Loan
        +return_book(loan, conn) Loan
        +overdue_loans(loans, today) list
        +load_loans(conn) list
    }
    class Search {
        <<module>>
        +search_books(books, query) list
        +search_members(members, name) list
    }
    class Reservation {
        <<module>>
        +reserve_book(conn, book_id, member_id)
        +cancel_reservation(conn, reservation_id)
        +list_reservations(conn, book_id, active_only) list
    }
    class Fines {
        <<module>>
        +calculate_fine(loan, today, rate) int
        +list_fines(conn, member_id, today) list
        +pay_fine(conn, fine_id)
    }

    Loan "0..*" --> "1" Book
    Loan "0..*" --> "1" Member
    Catalog ..> Book : creates
    Catalog ..> Member : creates
    LoanService ..> Loan : creates
    LoanService ..> Reservation : checks queue
    Fines ..> LoanService : loads loans
    Search ..> Book : filters
    Search ..> Member : filters
```