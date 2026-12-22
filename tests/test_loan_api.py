import sqlite3
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from library.api import create_app


@pytest.fixture
def db_file(tmp_path):
    return str(tmp_path / "test.db")


@pytest.fixture
def client(db_file):
    client = TestClient(create_app(db_file))
    client.post("/books", json={"id": 1, "title": "Clean Code", "author": "Robert Martin"})
    for name in ["Owner", "First", "Second"]:
        client.post("/members", json={"name": name})
    return client


def test_return_twice_is_rejected(client):
    loan = client.post("/loans", json={"book_id": 1, "member_id": 1}).json()
    assert client.post(f"/loans/{loan['id']}/return").status_code == 200
    assert client.post(f"/loans/{loan['id']}/return").status_code == 409


def test_overdue_loan_is_reported_until_returned(client, db_file):
    loan = client.post("/loans", json={"book_id": 1, "member_id": 1}).json()
    past = (date.today() - timedelta(days=2)).isoformat()
    with sqlite3.connect(db_file) as conn:
        conn.execute("UPDATE loans SET due_date = ? WHERE id = ?", (past, loan["id"]))
    assert [l["id"] for l in client.get("/loans/overdue").json()] == [loan["id"]]
    client.post(f"/loans/{loan['id']}/return")
    assert client.get("/loans/overdue").json() == []


def test_reserve_endpoint_flow(client):
    assert client.post("/reservations", json={"book_id": 1, "member_id": 2}).status_code == 409  # available
    client.post("/loans", json={"book_id": 1, "member_id": 1})
    created = client.post("/reservations", json={"book_id": 1, "member_id": 2})
    assert created.status_code == 201
    assert created.json()["position"] == 1
    assert client.post("/reservations", json={"book_id": 1, "member_id": 2}).status_code == 409
    assert len(client.get("/reservations", params={"active_only": True}).json()) == 1


def test_reserve_unknown_book_or_member(client):
    assert client.post("/reservations", json={"book_id": 9, "member_id": 1}).status_code == 404
    assert client.post("/reservations", json={"book_id": 1, "member_id": 9}).status_code == 404


def test_reserved_book_goes_to_first_member(client):
    loan = client.post("/loans", json={"book_id": 1, "member_id": 1}).json()
    client.post("/reservations", json={"book_id": 1, "member_id": 2})
    client.post("/reservations", json={"book_id": 1, "member_id": 3})
    client.post(f"/loans/{loan['id']}/return")

    assert client.post("/loans", json={"book_id": 1, "member_id": 3}).status_code == 409
    assert client.post("/loans", json={"book_id": 1, "member_id": 2}).status_code == 201
    statuses = [r["status"] for r in client.get("/reservations").json()]
    assert statuses == ["fulfilled", "active"]


def test_cancel_endpoint(client):
    client.post("/loans", json={"book_id": 1, "member_id": 1})
    reservation = client.post("/reservations", json={"book_id": 1, "member_id": 2}).json()
    assert client.post(f"/reservations/{reservation['id']}/cancel").json()["status"] == "cancelled"
    assert client.post(f"/reservations/{reservation['id']}/cancel").status_code == 409
    assert client.post("/reservations/99/cancel").status_code == 404
