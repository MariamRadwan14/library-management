from library.catalog import Catalog
from library.loan import borrow_book, overdue_loans, return_book
from library.search import search_books


def main():
    catalog = Catalog()
    catalog.add_book(1, "Software Engineering", "Ian Sommerville")
    catalog.add_book(2, "Clean Code", "Robert Martin")
    member = catalog.register_member("Mariam")

    print("Books:")
    for book in catalog.list_books():
        print(" ", book)

    results = search_books(catalog.list_books(), "clean")
    print("\nSearch 'clean':", [str(book) for book in results])

    book = catalog.get_book(1)
    loan = borrow_book(book, member)
    print("\nBorrowed:", book)
    print("Due date:", loan.due_date)

    try:
        borrow_book(book, member)
    except ValueError as error:
        print("Cannot borrow again:", error)

    print("Overdue loans:", len(overdue_loans([loan])))

    return_book(loan)
    print("Returned:", book)


if __name__ == "__main__":
    main()
