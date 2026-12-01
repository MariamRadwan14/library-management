from datetime import date, timedelta


class Loan:
    LOAN_DAYS = 14

    def __init__(self, book, member):
        self.book = book
        self.member = member
        self.borrow_date = date.today()
        self.due_date = self.borrow_date + timedelta(days=self.LOAN_DAYS)
        self.return_date = None

    def is_returned(self):
        return self.return_date is not None


def borrow_book(book, member):
    """Borrow a book and return a Loan with a due date."""
    if not book.available:
        raise ValueError("Book is not available")
    book.available = False
    return Loan(book, member)


def return_book(loan):
    """Return a borrowed book and mark it available again."""
    if loan.is_returned():
        raise ValueError("Book was already returned")
    loan.return_date = date.today()
    loan.book.available = True
    return loan


def overdue_loans(loans, today=None):
    """Return loans that are not returned and past their due date."""
    today = today or date.today()
    return [
        loan for loan in loans
        if not loan.is_returned() and loan.due_date < today
    ]
