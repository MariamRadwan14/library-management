from library.book import Book
from library.member import Member

if __name__ == "__main__":
    book = Book(1, "Software Engineering", "Ian Sommerville")
    member = Member(1, "Mariam")
    print(book)
    print(member)
