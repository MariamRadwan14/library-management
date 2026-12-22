import pytest
from fastapi.testclient import TestClient

from library.api import create_app


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "test.db")))


def test_search_page_has_its_elements(client):
    html = client.get("/search.html").text
    for element_id in ["search-input", "book-results", "member-results"]:
        assert f'id="{element_id}"' in html


def test_search_files_are_served(client):
    assert client.get("/search.js").status_code == 200
    assert client.get("/search.css").status_code == 200


def test_search_finds_book_by_author_and_member_by_name(client):
    client.post("/books", json={"id": 1, "title": "Clean Code", "author": "Robert Martin"})
    client.post("/members", json={"name": "Mariam"})
    assert client.get("/search/books?q=martin").json()[0]["title"] == "Clean Code"
    assert client.get("/search/members?q=mar").json()[0]["name"] == "Mariam"