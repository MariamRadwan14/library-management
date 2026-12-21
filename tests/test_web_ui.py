import pytest
from fastapi.testclient import TestClient

from library.api import create_app


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "test.db")))


def test_home_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_page_has_book_form_and_table(client):
    html = client.get("/").text
    for element_id in ["book-form", "book-id", "book-title", "book-author", "books-body"]:
        assert f'id="{element_id}"' in html


def test_static_files_are_served(client):
    assert client.get("/app.js").status_code == 200
    assert client.get("/style.css").status_code == 200


def test_api_still_works_next_to_web_ui(client):
    created = client.post("/books", json={"id": 1, "title": "Clean Code", "author": "Robert Martin"})
    assert created.status_code == 201
    books = client.get("/books").json()
    assert [b["title"] for b in books] == ["Clean Code"]
