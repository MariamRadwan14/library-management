from datetime import date, timedelta

import pytest

from library.book import Book
from library.loan import borrow_book, overdue_loans, return_book
from library.member import Member


def make():
    return Book(1, "Clean Code", "Robert Martin"), Member(1, "Mariam")


def test_borrow_sets_due_date_and_marks_unavailable():
    book, member = make()
    loan = borrow_book(book, member)
    assert book.available is False
    assert loan.due_date == date.today() + timedelta(days=14)


def test_cannot_borrow_unavailable_book():
    book, member = make()
    borrow_book(book, member)
    with pytest.raises(ValueError):
        borrow_book(book, member)


def test_return_makes_book_available():
    book, member = make()
    loan = borrow_book(book, member)
    return_book(loan)
    assert book.available is True
    assert loan.is_returned()


def test_overdue_loans_report():
    book, member = make()
    loan = borrow_book(book, member)
    loan.due_date = date.today() - timedelta(days=1)
    assert overdue_loans([loan]) == [loan]
    return_book(loan)
    assert overdue_loans([loan]) == []
