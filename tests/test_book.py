import unittest
from library.book import Book


class TestBook(unittest.TestCase):
    def test_new_book_is_available(self):
        book = Book(1, "Clean Code", "Robert Martin")
        self.assertTrue(book.available)

    def test_book_fields(self):
        book = Book(2, "Refactoring", "Martin Fowler")
        self.assertEqual(book.title, "Refactoring")
        self.assertEqual(book.author, "Martin Fowler")

    def test_str_shows_status(self):
        book = Book(3, "Python", "Guido")
        self.assertIn("available", str(book))
        book.available = False
        self.assertIn("borrowed", str(book))


if __name__ == "__main__":
    unittest.main()
