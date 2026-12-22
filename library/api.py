import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from library.fines import list_fines, pay_fine
from library import catalog
from library.catalog import Catalog
from library.database import get_connection
from library.loan import borrow_book, return_book, overdue_loans, load_loans
from library.reservation import reserve_book, cancel_reservation, list_reservations
from library.search import search_books, search_members



class BookIn(BaseModel):
    id: int
    title: str
    author: str


class BookUpdate(BaseModel):
    title: str | None = None
    author: str | None = None


class MemberIn(BaseModel):
    name: str


class LoanIn(BaseModel):
    book_id: int
    member_id: int


class ReservationIn(BaseModel):
    book_id: int
    member_id: int


def book_to_dict(book):
    return {
        "id": book.book_id,
        "title": book.title,
        "author": book.author,
        "available": book.available,
    }


def member_to_dict(member):
    return {"id": member.member_id, "name": member.name}


def loan_to_dict(loan):
    return {
        "id": loan.loan_id,
        "book_id": loan.book.book_id,
        "member_id": loan.member.member_id,
        "loan_date": loan.borrow_date.isoformat(),
        "due_date": loan.due_date.isoformat(),
        "return_date": loan.return_date.isoformat() if loan.return_date else None,
    }

def seed_demo_data(catalog):
    """Fill an empty database so the live demo is never empty."""
    catalog.add_book(1, "Clean Code", "Robert Martin")
    catalog.add_book(2, "Software Engineering", "Ian Sommerville")
    catalog.add_book(3, "Refactoring", "Martin Fowler")
    catalog.register_member("Mariam")
    catalog.register_member("Mohamed")


def create_app(db_path=None):
    app = FastAPI(title="Library Management API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    on_vercel = bool(os.environ.get("VERCEL"))
    default_db = "/tmp/library.db" if on_vercel else "library.db"
    path = db_path or os.environ.get("LIBRARY_DB") or default_db
    # FastAPI handles requests in different threads, so the check is turned off
    conn = get_connection(path, check_same_thread=False)
    app.state.conn = conn
    catalog = Catalog(conn)
    if (os.environ.get("SEED_DEMO_DATA") == "1" or on_vercel) and not catalog.list_books():
        seed_demo_data(catalog)

    # ---------- Fines ----------
    @app.get("/fines")
    def get_fines():
        return list_fines(catalog.conn)

    @app.get("/members/{member_id}/fines")
    def get_member_fines(member_id: int):
        if not any(m.member_id == member_id for m in catalog.list_members()):
            raise HTTPException(status_code=404, detail="Member not found")
        return list_fines(catalog.conn, member_id)

    @app.post("/fines/{fine_id}/pay")
    def pay(fine_id: int):
        try:
            return pay_fine(catalog.conn, fine_id)
        except KeyError:
            raise HTTPException(status_code=404, detail="Fine not found")
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error))


    # ---------- Books ----------
    @app.get("/")
    def home():
        return {"message": "Library Management API", "docs": "/docs"}

    
    
    @app.get("/books")
    def list_books():
        return [book_to_dict(b) for b in catalog.list_books()]

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/books", status_code=201)
    def add_book(body: BookIn):
        try:
            book = catalog.add_book(body.id, body.title, body.author)
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error))
        return book_to_dict(book)

    @app.put("/books/{book_id}")
    def edit_book(book_id: int, body: BookUpdate):
        try:
            book = catalog.edit_book(book_id, body.title, body.author)
        except KeyError:
            raise HTTPException(status_code=404, detail="Book not found")
        return book_to_dict(book)

    @app.delete("/books/{book_id}", status_code=204)
    def delete_book(book_id: int):
        try:
            catalog.delete_book(book_id)
        except KeyError:
            raise HTTPException(status_code=404, detail="Book not found")

    # ---------- Members ----------
    @app.get("/members")
    def list_members():
        return [member_to_dict(m) for m in catalog.list_members()]

    @app.post("/members", status_code=201)
    def register_member(body: MemberIn):
        if not body.name.strip():
            raise HTTPException(status_code=400, detail="Name is required")
        return member_to_dict(catalog.register_member(body.name.strip()))
    @app.delete("/members/{member_id}", status_code=204)
    def delete_member(member_id: int):
        try:
            catalog.delete_member(member_id)
        except KeyError:
            raise HTTPException(status_code=404, detail="Member not found")
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error))

    # ---------- Search ----------
    @app.get("/search/books")
    def find_books(q: str = ""):
        return [book_to_dict(b) for b in search_books(catalog.list_books(), q)]

    @app.get("/search/members")
    def find_members(q: str = ""):
        return [member_to_dict(m) for m in search_members(catalog.list_members(), q)]

    # ---------- Loans ----------
    @app.post("/loans", status_code=201)
    def borrow(body: LoanIn):
        try:
            book = catalog.get_book(body.book_id)
        except KeyError:
            raise HTTPException(status_code=404, detail="Book not found")
        members = [m for m in catalog.list_members() if m.member_id == body.member_id]
        if not members:
            raise HTTPException(status_code=404, detail="Member not found")
        try:
            loan = borrow_book(book, members[0], catalog.conn)
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error))
        return loan_to_dict(loan)

    @app.post("/loans/{loan_id}/return")
    def give_back(loan_id: int):
        loans = [l for l in load_loans(catalog.conn) if l.loan_id == loan_id]
        if not loans:
            raise HTTPException(status_code=404, detail="Loan not found")
        try:
            loan = return_book(loans[0], catalog.conn)
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error))
        return loan_to_dict(loan)

    @app.get("/loans/overdue")
    def overdue():
        return [loan_to_dict(l) for l in overdue_loans(load_loans(catalog.conn))]

    @app.get("/loans")
    def list_loans():
        return [loan_to_dict(l) for l in load_loans(catalog.conn)]

    # ---------- Reservations ----------
    @app.post("/reservations", status_code=201)
    def reserve(body: ReservationIn):
        try:
            return reserve_book(catalog.conn, body.book_id, body.member_id)
        except KeyError as error:
            raise HTTPException(status_code=404, detail=error.args[0])
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error))

    @app.get("/reservations")
    def reservations(book_id: int | None = None, active_only: bool = False):
        return list_reservations(catalog.conn, book_id, active_only)

    @app.post("/reservations/{reservation_id}/cancel")
    def cancel(reservation_id: int):
        try:
            return cancel_reservation(catalog.conn, reservation_id)
        except KeyError as error:
            raise HTTPException(status_code=404, detail=error.args[0])
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error))

    # ---------- Web UI ----------
    # Must be added last so it does not hide the API routes above.
    web_dir = Path(__file__).resolve().parent.parent / "web"
    if web_dir.is_dir():
        app.mount("/", StaticFiles(directory=web_dir, html=True), name="web")

    return app


app = create_app()