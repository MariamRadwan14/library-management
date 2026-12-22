from datetime import date

ACTIVE = "active"
FULFILLED = "fulfilled"
CANCELLED = "cancelled"


def first_in_queue(conn, book_id):
    """Return the oldest active reservation of a book (or None)."""
    return conn.execute(
        "SELECT * FROM reservations WHERE book_id = ? AND status = ? ORDER BY id LIMIT 1",
        (book_id, ACTIVE),
    ).fetchone()


def mark_fulfilled(conn, reservation_id):
    """Called when the member who reserved the book borrows it. The caller commits."""
    conn.execute(
        "UPDATE reservations SET status = ? WHERE id = ?", (FULFILLED, reservation_id)
    )


def list_reservations(conn, book_id=None, active_only=False):
    """All reservations as dicts. Active ones get their place in the queue."""
    rows = conn.execute("SELECT * FROM reservations ORDER BY id").fetchall()
    place = {}
    result = []
    for row in rows:
        position = None
        if row["status"] == ACTIVE:
            place[row["book_id"]] = place.get(row["book_id"], 0) + 1
            position = place[row["book_id"]]
        if book_id is not None and row["book_id"] != book_id:
            continue
        if active_only and row["status"] != ACTIVE:
            continue
        result.append({
            "id": row["id"],
            "book_id": row["book_id"],
            "member_id": row["member_id"],
            "reserved_date": row["reserved_date"],
            "status": row["status"],
            "position": position,
        })
    return result


def _get(conn, reservation_id):
    for item in list_reservations(conn):
        if item["id"] == reservation_id:
            return item
    raise KeyError("Reservation not found")


def reserve_book(conn, book_id, member_id):
    """Put a member in the queue of a book that cannot be borrowed right now."""
    book = conn.execute(
        "SELECT available FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    if book is None:
        raise KeyError("Book not found")
    if conn.execute("SELECT 1 FROM members WHERE id = ?", (member_id,)).fetchone() is None:
        raise KeyError("Member not found")

    if book["available"] and first_in_queue(conn, book_id) is None:
        raise ValueError("Book is available, borrow it instead")
    if conn.execute(
        "SELECT 1 FROM loans WHERE book_id = ? AND member_id = ? AND return_date IS NULL",
        (book_id, member_id),
    ).fetchone():
        raise ValueError("Member already has this book")
    if conn.execute(
        "SELECT 1 FROM reservations WHERE book_id = ? AND member_id = ? AND status = ?",
        (book_id, member_id, ACTIVE),
    ).fetchone():
        raise ValueError("Member already reserved this book")

    cursor = conn.execute(
        "INSERT INTO reservations (book_id, member_id, reserved_date, status) "
        "VALUES (?, ?, ?, ?)",
        (book_id, member_id, date.today().isoformat(), ACTIVE),
    )
    conn.commit()
    return _get(conn, cursor.lastrowid)


def cancel_reservation(conn, reservation_id):
    reservation = _get(conn, reservation_id)
    if reservation["status"] != ACTIVE:
        raise ValueError("Reservation is not active")
    conn.execute(
        "UPDATE reservations SET status = ? WHERE id = ?", (CANCELLED, reservation_id)
    )
    conn.commit()
    return _get(conn, reservation_id)
