class Book:
    def __init__(self, book_id, title, author):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.available = True

    def __str__(self):
        status = "available" if self.available else "borrowed"
        return f"[{self.book_id}] {self.title} by {self.author} ({status})"
