from datetime import date, timedelta

import pytest

from library.catalog import Catalog
from library.loan import borrow_book, return_book, overdue_loans, load_loans


def make_catalog():
    catalog = Catalog()
    catalog.add_book(1, "Clean Code", "Robert Martin")
    member = catalog.register_member("Mariam")
    return catalog, member


def test_borrow_is_saved_in_database():
    catalog, member = make_catalog()
    book = catalog.get_book(1)
    loan = borrow_book(book, member, catalog.conn)

    saved = load_loans(catalog.conn)
    assert len(saved) == 1
    assert saved[0].loan_id == loan.loan_id
    assert saved[0].due_date == date.today() + timedelta(days=14)
    assert catalog.get_book(1).available is False


def test_cannot_borrow_taken_book_from_database():
    catalog, member = make_catalog()
    borrow_book(catalog.get_book(1), member, catalog.conn)
    with pytest.raises(ValueError):
        borrow_book(catalog.get_book(1), member, catalog.conn)


def test_return_is_saved_in_database():
    catalog, member = make_catalog()
    loan = borrow_book(catalog.get_book(1), member, catalog.conn)
    return_book(loan, catalog.conn)

    saved = load_loans(catalog.conn)
    assert saved[0].is_returned()
    assert catalog.get_book(1).available is True


def test_overdue_report_from_database():
    catalog, member = make_catalog()
    loan = borrow_book(catalog.get_book(1), member, catalog.conn)
    past = (date.today() - timedelta(days=3)).isoformat()
    catalog.conn.execute(
        "UPDATE loans SET due_date = ? WHERE id = ?", (past, loan.loan_id)
    )
    catalog.conn.commit()

    overdue = overdue_loans(load_loans(catalog.conn))
    assert len(overdue) == 1

    return_book(loan, catalog.conn)
    assert overdue_loans(load_loans(catalog.conn)) == []