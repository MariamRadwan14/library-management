def search_books(books, query):
    """Return books whose title or author contains the query (case-insensitive)."""
    query = query.strip().lower()
    return [
        book for book in books
        if query in book.title.lower() or query in book.author.lower()
    ]


def search_members(members, name):
    """Return members whose name contains the given text (case-insensitive)."""
    name = name.strip().lower()
    return [
        member for member in members
        if name in str(getattr(member, "name", "")).lower()
    ]
