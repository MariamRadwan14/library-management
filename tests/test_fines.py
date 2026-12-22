from datetime import date, timedelta

import pytest

from library.catalog import Catalog
from library.fines import FINE_PER_DAY, calculate_fine, list_fines, pay_fine
from library.loan import borrow_book, load_loans, return_book


def make_catalog():
    catalog = Catalog()
    catalog.add_book(1, "Clean Code", "Robert Martin")
    member = catalog.register_member("Mariam")
    return catalog, member


def make_late_loan(catalog, member, days_late):
    loan = borrow_book(catalog.get_book(1), member, catalog.conn)
    past = (date.today() - timedelta(days=days_late)).isoformat()
    catalog.conn.execute(
        "UPDATE loans SET due_date = ? WHERE id = ?", (past, loan.loan_id)
    )
    catalog.conn.commit()
    return loan


def test_on_time_loan_has_no_fine():
    catalog, member = make_catalog()
    borrow_book(catalog.get_book(1), member, catalog.conn)
    assert list_fines(catalog.conn) == []


def test_calculate_fine_for_unreturned_late_loan():
    catalog, member = make_catalog()
    make_late_loan(catalog, member, 3)
    loan = load_loans(catalog.conn)[0]
    assert calculate_fine(loan, rate=2) == 6


def test_list_fines_creates_fine_for_overdue_loan():
    catalog, member = make_catalog()
    make_late_loan(catalog, member, 3)
    fines = list_fines(catalog.conn)
    assert len(fines) == 1
    assert fines[0]["amount"] == 3 * FINE_PER_DAY
    assert fines[0]["paid"] is False


def test_returned_late_loan_gets_fine():
    catalog, member = make_catalog()
    loan = make_late_loan(catalog, member, 5)
    return_book(loan, catalog.conn)
    fines = list_fines(catalog.conn)
    assert fines[0]["amount"] == 5 * FINE_PER_DAY


def test_list_fines_for_one_member():
    catalog, member = make_catalog()
    other = catalog.register_member("Ali")
    make_late_loan(catalog, member, 2)
    assert len(list_fines(catalog.conn, member.member_id)) == 1
    assert list_fines(catalog.conn, other.member_id) == []


def test_pay_fine_and_cannot_pay_twice():
    catalog, member = make_catalog()
    make_late_loan(catalog, member, 2)
    fine_id = list_fines(catalog.conn)[0]["id"]
    assert pay_fine(catalog.conn, fine_id)["paid"] is True
    with pytest.raises(ValueError):
        pay_fine(catalog.conn, fine_id)


def test_pay_missing_fine():
    catalog, _ = make_catalog()
    with pytest.raises(KeyError):
        pay_fine(catalog.conn, 99)