from library.book import Book
from library.member import Member
from library.database import get_connection, init_db
import sqlite3

class Catalog:
    """Keeps the books and members of the library (stored in SQLite)."""

    def __init__(self, conn=None):
        # No connection given -> a private in-memory database (used by tests)
        self.conn = conn if conn is not None else get_connection(":memory:")
        init_db(self.conn)

    @staticmethod
    def _to_book(row):
        book = Book(row["id"], row["title"], row["author"])
        book.available = bool(row["available"])
        return book

    # Books (#2, #3)
    def add_book(self, book_id, title, author):
        exists = self.conn.execute(
            "SELECT 1 FROM books WHERE id = ?", (book_id,)
        ).fetchone()
        if exists:
            raise ValueError("Book id already exists")
        self.conn.execute(
            "INSERT INTO books (id, title, author, available) VALUES (?, ?, ?, 1)",
            (book_id, title, author),
        )
        self.conn.commit()
        return Book(book_id, title, author)

    def get_book(self, book_id):
        row = self.conn.execute(
            "SELECT * FROM books WHERE id = ?", (book_id,)
        ).fetchone()
        if row is None:
            raise KeyError("Book not found")
        return self._to_book(row)

    def edit_book(self, book_id, title=None, author=None):
        book = self.get_book(book_id)
        if title is not None:
            book.title = title
        if author is not None:
            book.author = author
        self.conn.execute(
            "UPDATE books SET title = ?, author = ? WHERE id = ?",
            (book.title, book.author, book_id),
        )
        self.conn.commit()
        return book

    def delete_book(self, book_id):
        self.get_book(book_id)
        self.conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        self.conn.commit()

    def list_books(self):
        rows = self.conn.execute("SELECT * FROM books ORDER BY id").fetchall()
        return [self._to_book(row) for row in rows]

    # Members (#5)
    def register_member(self, name):
        cursor = self.conn.execute(
            "INSERT INTO members (name) VALUES (?)", (name,)
        )
        self.conn.commit()
        return Member(cursor.lastrowid, name)

    def list_members(self):
        rows = self.conn.execute("SELECT * FROM members ORDER BY id").fetchall()
        return [Member(row["id"], row["name"]) for row in rows]

    def delete_member(self, member_id):
        found = self.conn.execute(
            "SELECT 1 FROM members WHERE id = ?", (member_id,)
        ).fetchone()
        if found is None:
            raise KeyError("Member not found")
        try:
            self.conn.execute("DELETE FROM members WHERE id = ?", (member_id,))
            self.conn.commit()
        except sqlite3.IntegrityError:
            self.conn.rollback()
            raise ValueError("Member has loans or reservations and cannot be deleted")