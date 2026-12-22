from datetime import date, timedelta

from fastapi.testclient import TestClient

from library.api import create_app
from library.fines import FINE_PER_DAY

def make_client():
    return TestClient(create_app(":memory:"))


def add_sample(client):
    client.post("/books", json={"id": 1, "title": "Clean Code", "author": "Robert Martin"})
    client.post("/members", json={"name": "Mariam"})


def test_add_and_list_books():
    client = make_client()
    response = client.post(
        "/books", json={"id": 1, "title": "Clean Code", "author": "Robert Martin"}
    )
    assert response.status_code == 201
    assert len(client.get("/books").json()) == 1


def test_duplicate_book_returns_409():
    client = make_client()
    add_sample(client)
    response = client.post("/books", json={"id": 1, "title": "X", "author": "Y"})
    assert response.status_code == 409


def test_edit_and_delete_book():
    client = make_client()
    add_sample(client)
    edited = client.put("/books/1", json={"title": "Clean Code 2"})
    assert edited.json()["title"] == "Clean Code 2"
    assert client.delete("/books/1").status_code == 204
    assert client.get("/books").json() == []


def test_missing_book_returns_404():
    client = make_client()
    assert client.put("/books/99", json={"title": "X"}).status_code == 404
    assert client.delete("/books/99").status_code == 404


def test_register_member_and_empty_name_rejected():
    client = make_client()
    assert client.post("/members", json={"name": "Ali"}).status_code == 201
    assert client.post("/members", json={"name": "  "}).status_code == 400
    assert len(client.get("/members").json()) == 1


def test_search_books_and_members():
    client = make_client()
    add_sample(client)
    assert len(client.get("/search/books", params={"q": "clean"}).json()) == 1
    assert client.get("/search/books", params={"q": "zzz"}).json() == []
    assert len(client.get("/search/members", params={"q": "mar"}).json()) == 1


def test_borrow_and_return_flow():
    client = make_client()
    add_sample(client)
    loan = client.post("/loans", json={"book_id": 1, "member_id": 1})
    assert loan.status_code == 201
    assert loan.json()["due_date"] == (date.today() + timedelta(days=14)).isoformat()
    assert client.get("/books").json()[0]["available"] is False

    returned = client.post(f"/loans/{loan.json()['id']}/return")
    assert returned.status_code == 200
    assert returned.json()["return_date"] is not None
    assert client.get("/books").json()[0]["available"] is True


def test_cannot_borrow_taken_book():
    client = make_client()
    add_sample(client)
    client.post("/loans", json={"book_id": 1, "member_id": 1})
    response = client.post("/loans", json={"book_id": 1, "member_id": 1})
    assert response.status_code == 409


def test_loan_with_unknown_book_or_member_returns_404():
    client = make_client()
    add_sample(client)
    assert client.post("/loans", json={"book_id": 9, "member_id": 1}).status_code == 404
    assert client.post("/loans", json={"book_id": 1, "member_id": 9}).status_code == 404


def test_return_unknown_loan_returns_404():
    client = make_client()
    assert client.post("/loans/99/return").status_code == 404


def test_overdue_report():
    client = make_client()
    add_sample(client)
    loan = client.post("/loans", json={"book_id": 1, "member_id": 1}).json()
    assert client.get("/loans/overdue").json() == []
    assert len(client.get("/loans").json()) == 1


def test_health_check():
    client = make_client()
    assert client.get("/health").json() == {"status": "ok"}


def test_home_page_serves_the_web_ui():
    client = make_client()
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_demo_data_is_loaded_when_enabled(monkeypatch):
    monkeypatch.setenv("SEED_DEMO_DATA", "1")
    client = make_client()
    assert len(client.get("/books").json()) == 3
    assert len(client.get("/members").json()) == 2


def test_demo_data_is_loaded_on_vercel(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    client = make_client()
    assert len(client.get("/books").json()) == 3

def test_delete_member():
    client = make_client()
    client.post("/members", json={"name": "Ali"})
    assert client.delete("/members/1").status_code == 204
    assert client.get("/members").json() == []


def test_delete_missing_member_returns_404():
    client = make_client()
    assert client.delete("/members/99").status_code == 404


def test_cannot_delete_member_with_loans():
    client = make_client()
    add_sample(client)
    client.post("/loans", json={"book_id": 1, "member_id": 1})
    assert client.delete("/members/1").status_code == 409

def test_fines_not_found_cases():
    client = make_client()
    assert client.get("/fines").json() == []
    assert client.get("/members/99/fines").status_code == 404
    assert client.post("/fines/99/pay").status_code == 404


def test_fine_flow_through_api():
    client = make_client()
    add_sample(client)
    loan = client.post("/loans", json={"book_id": 1, "member_id": 1}).json()

    past = (date.today() - timedelta(days=4)).isoformat()
    conn = client.app.state.conn
    conn.execute("UPDATE loans SET due_date = ? WHERE id = ?", (past, loan["id"]))
    conn.commit()

    fines = client.get("/fines").json()
    assert len(fines) == 1
    assert fines[0]["amount"] == 4 * FINE_PER_DAY
    assert client.get("/members/1/fines").json()[0]["paid"] is False

    fine_id = fines[0]["id"]
    paid = client.post(f"/fines/{fine_id}/pay")
    assert paid.status_code == 200
    assert paid.json()["paid"] is True
    assert client.post(f"/fines/{fine_id}/pay").status_code == 409