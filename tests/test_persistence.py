from library.catalog import Catalog
from library.database import get_connection, init_db


def test_init_db_creates_tables():
    conn = get_connection(":memory:")
    init_db(conn)
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    names = {row["name"] for row in rows}
    assert {"books", "members", "loans"} <= names


def test_data_survives_reconnect(tmp_path):
    db_file = str(tmp_path / "test.db")
    catalog = Catalog(get_connection(db_file))
    catalog.add_book(1, "Clean Code", "Robert Martin")
    catalog.register_member("Mariam")
    catalog.conn.close()

    reopened = Catalog(get_connection(db_file))
    assert reopened.get_book(1).title == "Clean Code"
    assert [m.name for m in reopened.list_members()] == ["Mariam"]