import sqlite3
import os

DB_PATH = os.environ.get("LIBRARY_DB", "library.db")


def get_connection(db_path=None, check_same_thread=True):
    conn = sqlite3.connect(db_path or DB_PATH, check_same_thread=check_same_thread)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS books (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            title     TEXT NOT NULL,
            author    TEXT NOT NULL,
            available INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS members (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS loans (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id     INTEGER NOT NULL REFERENCES books(id),
            member_id   INTEGER NOT NULL REFERENCES members(id),
            loan_date   TEXT NOT NULL,
            due_date    TEXT NOT NULL,
            return_date TEXT
        );

        CREATE TABLE IF NOT EXISTS reservations (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id       INTEGER NOT NULL REFERENCES books(id),
            member_id     INTEGER NOT NULL REFERENCES members(id),
            reserved_date TEXT NOT NULL,
            status        TEXT NOT NULL DEFAULT 'active'
        );
    """)
    conn.commit()
    