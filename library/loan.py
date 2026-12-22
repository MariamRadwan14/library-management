from datetime import date, timedelta

from library.book import Book
from library.member import Member
from library.reservation import first_in_queue, mark_fulfilled


class Loan:
    LOAN_DAYS = 14

    def __init__(self, book, member):
        self.book = book
        self.member = member
        self.borrow_date = date.today()
        self.due_date = self.borrow_date + timedelta(days=self.LOAN_DAYS)
        self.return_date: date | None = None
        self.loan_id: int | None = None  # set when the loan is saved in the database

    def is_returned(self):
        return self.return_date is not None


def borrow_book(book, member, conn=None):
    """Borrow a book and return a Loan with a due date.

    If conn is given, the loan is also saved in the database.
    """
    if conn is not None:
        row = conn.execute(
            "SELECT available FROM books WHERE id = ?", (book.book_id,)
        ).fetchone()
        if row is None:
            raise KeyError("Book not found")
        if not row["available"]:
            raise ValueError("Book is not available")
    if not book.available:
        raise ValueError("Book is not available")

    waiting = first_in_queue(conn, book.book_id) if conn is not None else None
    if waiting is not None and waiting["member_id"] != member.member_id:
        raise ValueError("Book is reserved for another member")

    book.available = False
    loan = Loan(book, member)

    if conn is not None:
        cursor = conn.execute(
            "INSERT INTO loans (book_id, member_id, loan_date, due_date) "
            "VALUES (?, ?, ?, ?)",
            (
                book.book_id,
                member.member_id,
                loan.borrow_date.isoformat(),
                loan.due_date.isoformat(),
            ),
        )
        conn.execute("UPDATE books SET available = 0 WHERE id = ?", (book.book_id,))
        if waiting is not None:
            mark_fulfilled(conn, waiting["id"])
        conn.commit()
        loan.loan_id = cursor.lastrowid
    return loan


def return_book(loan, conn=None):
    """Return a borrowed book and mark it available again.

    If conn is given, the return is also saved in the database.
    """
    if loan.is_returned():
        raise ValueError("Book was already returned")
    loan.return_date = date.today()
    loan.book.available = True

    if conn is not None and loan.loan_id is not None:
        conn.execute(
            "UPDATE loans SET return_date = ? WHERE id = ?",
            (loan.return_date.isoformat(), loan.loan_id),
        )
        conn.execute(
            "UPDATE books SET available = 1 WHERE id = ?", (loan.book.book_id,)
        )
        conn.commit()
    return loan


def overdue_loans(loans, today=None):
    """Return loans that are not returned and past their due date."""
    today = today or date.today()
    return [
        loan
        for loan in loans
        if not loan.is_returned() and loan.due_date < today
    ]


def load_loans(conn):
    """Load all loans from the database as Loan objects."""
    rows = conn.execute(
        """
        SELECT l.id AS loan_id, l.loan_date, l.due_date, l.return_date,
               b.id AS book_id, b.title, b.author, b.available,
               m.id AS member_id, m.name
        FROM loans l
        JOIN books b ON b.id = l.book_id
        JOIN members m ON m.id = l.member_id
        ORDER BY l.id
        """
    ).fetchall()

    loans = []
    for row in rows:
        book = Book(row["book_id"], row["title"], row["author"])
        book.available = bool(row["available"])
        member = Member(row["member_id"], row["name"])
        loan = Loan(book, member)
        loan.loan_id = row["loan_id"]
        loan.borrow_date = date.fromisoformat(row["loan_date"])
        loan.due_date = date.fromisoformat(row["due_date"])
        if row["return_date"]:
            loan.return_date = date.fromisoformat(row["return_date"])
        loans.append(loan)
    return loans