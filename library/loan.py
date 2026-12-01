from datetime import date, timedelta


class Loan:
    LOAN_DAYS = 14

    def __init__(self, book, member):
        self.book = book
        self.member = member
        self.borrow_date = date.today()
        self.due_date = self.borrow_date + timedelta(days=self.LOAN_DAYS)


def borrow_book(book, member):
    """Borrow a book and return a Loan with a due date."""
    if not book.available:
        raise ValueError("Book is not available")
    book.available = False
    return Loan(book, member)
