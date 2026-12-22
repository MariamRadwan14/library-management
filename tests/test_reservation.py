import pytest

from library.catalog import Catalog
from library.loan import borrow_book, return_book
from library.reservation import cancel_reservation, list_reservations, reserve_book


def make():
    """A catalog with one borrowed book (id 1) and three members."""
    catalog = Catalog()
    catalog.add_book(1, "Clean Code", "Robert Martin")
    owner = catalog.register_member("Owner")
    first = catalog.register_member("First")
    second = catalog.register_member("Second")
    loan = borrow_book(catalog.get_book(1), owner, catalog.conn)
    return catalog, owner, first, second, loan


def test_reserve_borrowed_book():
    catalog, _, first, _, _ = make()
    reservation = reserve_book(catalog.conn, 1, first.member_id)
    assert reservation["status"] == "active"
    assert reservation["position"] == 1


def test_cannot_reserve_available_book():
    catalog = Catalog()
    catalog.add_book(1, "A", "B")
    member = catalog.register_member("Ali")
    with pytest.raises(ValueError):
        reserve_book(catalog.conn, 1, member.member_id)


def test_cannot_reserve_twice_or_own_loan():
    catalog, owner, first, _, _ = make()
    reserve_book(catalog.conn, 1, first.member_id)
    with pytest.raises(ValueError):
        reserve_book(catalog.conn, 1, first.member_id)
    with pytest.raises(ValueError):
        reserve_book(catalog.conn, 1, owner.member_id)


def test_unknown_book_or_member():
    catalog, _, first, _, _ = make()
    with pytest.raises(KeyError):
        reserve_book(catalog.conn, 99, first.member_id)
    with pytest.raises(KeyError):
        reserve_book(catalog.conn, 1, 99)


def test_queue_positions_follow_order():
    catalog, _, first, second, _ = make()
    reserve_book(catalog.conn, 1, first.member_id)
    reserve_book(catalog.conn, 1, second.member_id)
    positions = [r["position"] for r in list_reservations(catalog.conn, active_only=True)]
    assert positions == [1, 2]


def test_only_first_in_queue_can_borrow_after_return():
    catalog, _, first, second, loan = make()
    reserve_book(catalog.conn, 1, first.member_id)
    reserve_book(catalog.conn, 1, second.member_id)
    return_book(loan, catalog.conn)

    with pytest.raises(ValueError):
        borrow_book(catalog.get_book(1), second, catalog.conn)
    borrow_book(catalog.get_book(1), first, catalog.conn)

    statuses = [r["status"] for r in list_reservations(catalog.conn)]
    assert statuses == ["fulfilled", "active"]


def test_cancel_reservation_frees_the_queue():
    catalog, _, first, second, loan = make()
    reservation = reserve_book(catalog.conn, 1, first.member_id)
    cancelled = cancel_reservation(catalog.conn, reservation["id"])
    assert cancelled["status"] == "cancelled"
    return_book(loan, catalog.conn)
    borrow_book(catalog.get_book(1), second, catalog.conn)  # nobody is waiting now


def test_cancel_unknown_or_inactive_reservation():
    catalog, _, first, _, _ = make()
    with pytest.raises(KeyError):
        cancel_reservation(catalog.conn, 99)
    reservation = reserve_book(catalog.conn, 1, first.member_id)
    cancel_reservation(catalog.conn, reservation["id"])
    with pytest.raises(ValueError):
        cancel_reservation(catalog.conn, reservation["id"])
