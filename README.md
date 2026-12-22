# Library Management System

A web application to manage books, members, borrowing, reservations and fines.

**Live application:** https://library-management-seven-beta.vercel.app

The live demo stores its data in temporary storage, so added data can reset.

## Features
- Add, edit, delete and list books
- Register, list and delete members
- Search books by title or author, and members by name
- Borrow and return books (14-day loans) and list overdue loans
- Reserve borrowed books in a queue
- Calculate and pay fines for late returns

## Built with
Python, FastAPI, SQLite, HTML, CSS and JavaScript. Tested with pytest.
GitHub Actions runs the tests and deploys to Vercel.

## Local setup
You need Python 3.12 or newer.

```bash
git clone https://github.com/MariamRadwan14/library-management
cd library-management
pip install -r requirements.txt
uvicorn library.api:app --reload
```

Then open:

| Page | Address |
|------|---------|
| Books | http://localhost:8000 |
| Search | http://localhost:8000/search.html |
| Loans and reservations | http://localhost:8000/loans.html |
| API documentation | http://localhost:8000/docs |

## Tests
```bash
python -m pytest
```

## Project structure
| Folder | Contents |
|--------|----------|
| `library/` | API and library logic |
| `web/` | Web pages |
| `tests/` | Automated tests |
| `docs/` | SRS, Scrum notes and UML diagrams |

## Documentation
- [Software requirements (SRS)](docs/SRS.md)
- [Use case diagram](docs/uml/use-case.md)
- [Class diagram](docs/uml/class-diagram.md)
- [Sequence diagrams](docs/uml/sequence-diagrams.md)
- [Architecture and data model](docs/uml/architecture.md)
- [Product backlog](docs/scrum/product-backlog.md)

## Team
- Mariam Radwan (@MariamRadwan14): Books, borrowing (loans), setup, tests and CI
- Mohamed Sherif (@muhamedsherif10): Members, search and reports, web UI for books and search, UML and README
- Aly Mahdy (@Alymahdy): Loan pages, reservations, SRS, Scrum notes and tests

## Workflow
- Each feature or bug fix is developed on its own branch (e.g. `feature/search-page`).
- Changes are merged into `main` through Pull Requests after CI passes.
- Tasks are tracked with GitHub Issues and the GitHub Project board.
