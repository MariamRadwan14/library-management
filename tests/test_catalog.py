import pytest

from library.catalog import Catalog


def test_add_edit_delete_and_list_books():
    catalog = Catalog()
    catalog.add_book(1, "Clean Code", "Robert Martin")
    catalog.edit_book(1, title="Clean Code 2")
    assert catalog.get_book(1).title == "Clean Code 2"
    assert len(catalog.list_books()) == 1
    catalog.delete_book(1)
    assert catalog.list_books() == []


def test_duplicate_book_id_rejected():
    catalog = Catalog()
    catalog.add_book(1, "A", "B")
    with pytest.raises(ValueError):
        catalog.add_book(1, "C", "D")


def test_register_members_get_unique_ids():
    catalog = Catalog()
    first = catalog.register_member("Mariam")
    second = catalog.register_member("Ali")
    assert first is not second
    assert len(catalog.list_members()) == 2
