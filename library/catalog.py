from library.book import Book
from library.member import Member


class Catalog:
    """Keeps the books and members of the library."""

    def __init__(self):
        self.books = {}
        self.members = {}
        self._next_member_id = 1

    # Books (#2, #3)
    def add_book(self, book_id, title, author):
        if book_id in self.books:
            raise ValueError("Book id already exists")
        book = Book(book_id, title, author)
        self.books[book_id] = book
        return book

    def get_book(self, book_id):
        if book_id not in self.books:
            raise KeyError("Book not found")
        return self.books[book_id]

    def edit_book(self, book_id, title=None, author=None):
        book = self.get_book(book_id)
        if title is not None:
            book.title = title
        if author is not None:
            book.author = author
        return book

    def delete_book(self, book_id):
        self.get_book(book_id)
        del self.books[book_id]

    def list_books(self):
        return list(self.books.values())

    # Members (#5)
    def register_member(self, name):
        member = Member(self._next_member_id, name)
        self.members[self._next_member_id] = member
        self._next_member_id += 1
        return member

    def list_members(self):
        return list(self.members.values())
