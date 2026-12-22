import os
from datetime import date

from library.loan import load_loans

FINE_PER_DAY = int(os.environ.get("FINE_PER_DAY", "2"))

FINES_SCHEMA = """
CREATE TABLE IF NOT EXISTS fines (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    loan_id INTEGER NOT NULL UNIQUE REFERENCES loans(id),
    amount  INTEGER NOT NULL,
    paid    INTEGER NOT NULL DEFAULT 0
);
"""


def init_fines(conn):
    conn.executescript(FINES_SCHEMA)
    conn.commit()


def days_overdue(loan, today=None):
    """Days between the due date and the return date (or today if not returned)."""
    today = today or date.today()
    end = loan.return_date or today
    return max(0, (end - loan.due_date).days)


def calculate_fine(loan, today=None, rate=None):
    rate = FINE_PER_DAY if rate is None else rate
    return days_overdue(loan, today) * rate


def sync_fines(conn, today=None):
    """Create or update one fine for every late loan. Paid fines never change."""
    init_fines(conn)
    for loan in load_loans(conn):
        amount = calculate_fine(loan, today)
        if amount == 0:
            continue
        row = conn.execute(
            "SELECT id, paid FROM fines WHERE loan_id = ?", (loan.loan_id,)
        ).fetchone()
        if row is None:
            conn.execute(
                "INSERT INTO fines (loan_id, amount) VALUES (?, ?)",
                (loan.loan_id, amount),
            )
        elif not row["paid"]:
            conn.execute(
                "UPDATE fines SET amount = ? WHERE id = ?", (amount, row["id"])
            )
    conn.commit()


def _to_dict(row):
    return {
        "id": row["id"],
        "loan_id": row["loan_id"],
        "member_id": row["member_id"],
        "amount": row["amount"],
        "paid": bool(row["paid"]),
    }


FINE_SELECT = (
    "SELECT f.id, f.loan_id, l.member_id, f.amount, f.paid "
    "FROM fines f JOIN loans l ON l.id = f.loan_id"
)


def list_fines(conn, member_id=None, today=None):
    sync_fines(conn, today)
    query = FINE_SELECT
    params = ()
    if member_id is not None:
        query += " WHERE l.member_id = ?"
        params = (member_id,)
    query += " ORDER BY f.id"
    return [_to_dict(row) for row in conn.execute(query, params).fetchall()]


def pay_fine(conn, fine_id):
    init_fines(conn)
    row = conn.execute(FINE_SELECT + " WHERE f.id = ?", (fine_id,)).fetchone()
    if row is None:
        raise KeyError("Fine not found")
    if row["paid"]:
        raise ValueError("Fine is already paid")
    conn.execute("UPDATE fines SET paid = 1 WHERE id = ?", (fine_id,))
    conn.commit()
    return {**_to_dict(row), "paid": True}