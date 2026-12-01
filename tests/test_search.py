from types import SimpleNamespace

from library.book import Book
from library.search import search_books, search_members


def test_search_books_by_title_and_author():
    books = [
        Book(1, "Clean Code", "Robert Martin"),
        Book(2, "Refactoring", "Martin Fowler"),
    ]
    assert search_books(books, "clean") == [books[0]]
    assert len(search_books(books, "martin")) == 2


def test_search_members_by_name():
    members = [SimpleNamespace(name="Mariam"), SimpleNamespace(name="Ali")]
    assert search_members(members, "mar") == [members[0]]
