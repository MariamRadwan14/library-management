import pytest
from fastapi.testclient import TestClient

from library.api import create_app


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "test.db")))


def test_loans_page_is_served(client):
    response = client.get("/loans.html")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_loans_page_has_forms_and_tables(client):
    html = client.get("/loans.html").text
    for element_id in ["borrow-form", "loans-body", "reserve-form", "reservations-body"]:
        assert f'id="{element_id}"' in html


def test_loans_page_files_are_served(client):
    assert client.get("/loans.js").status_code == 200
    assert client.get("/loans.css").status_code == 200
