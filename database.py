"""SQLite knowledge-base operations for FindIt AI.

Automatically creates the SQLite database and schema on first launch and
provides simple CRUD and query helpers for lost and found item reports.
"""

from contextlib import contextmanager
from datetime import datetime
import sqlite3
from typing import Iterator

from config import DATA_DIR, DATABASE_PATH


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection, commit on success, and always close it."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database() -> None:
    """Create the items table if it does not already exist."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_type TEXT NOT NULL CHECK(report_type IN ('lost', 'found')),
                item_name TEXT NOT NULL,
                category TEXT NOT NULL,
                color TEXT NOT NULL,
                brand TEXT DEFAULT '',
                location TEXT NOT NULL,
                item_date TEXT NOT NULL,
                description TEXT NOT NULL,
                reporter_name TEXT NOT NULL,
                contact_info TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def insert_item(item_data: dict) -> tuple[bool, int | None, str]:
    """Validate and insert a new lost or found report, avoiding duplicates.

    Returns:
        (success, item_id, message)
    """
    required_fields = [
        "report_type",
        "item_name",
        "category",
        "color",
        "location",
        "item_date",
        "description",
        "reporter_name",
        "contact_info",
    ]
    for field in required_fields:
        value = str(item_data.get(field, "")).strip()
        if not value:
            return False, None, f"Missing required field: {field.replace('_', ' ')}."

    report_type = item_data["report_type"].strip().lower()
    if report_type not in ("lost", "found"):
        return False, None, "Report type must be either 'lost' or 'found'."

    item_name = item_data["item_name"].strip()
    category = item_data["category"].strip()
    color = item_data["color"].strip()
    brand = str(item_data.get("brand", "")).strip()
    location = item_data["location"].strip()
    item_date = str(item_data["item_date"]).strip()
    description = item_data["description"].strip()
    reporter_name = item_data["reporter_name"].strip()
    contact_info = item_data["contact_info"].strip()
    created_at = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        # Check for an existing duplicate submission with the same core details
        duplicate = conn.execute(
            """
            SELECT id FROM items
            WHERE report_type = ?
              AND LOWER(TRIM(item_name)) = LOWER(?)
              AND category = ?
              AND LOWER(TRIM(color)) = LOWER(?)
              AND LOWER(TRIM(location)) = LOWER(?)
              AND item_date = ?
              AND LOWER(TRIM(reporter_name)) = LOWER(?)
            LIMIT 1
            """,
            (
                report_type,
                item_name,
                category,
                color,
                location,
                item_date,
                reporter_name,
            ),
        ).fetchone()

        if duplicate is not None:
            return (
                False,
                int(duplicate["id"]),
                "A similar report already exists in the system (duplicate prevented).",
            )

        cursor = conn.execute(
            """
            INSERT INTO items (
                report_type, item_name, category, color, brand,
                location, item_date, description, reporter_name,
                contact_info, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                report_type,
                item_name,
                category,
                color,
                brand,
                location,
                item_date,
                description,
                reporter_name,
                contact_info,
                created_at,
            ),
        )
        conn.commit()
        return True, int(cursor.lastrowid), "Report submitted successfully!"


def get_all_items(
    report_type: str | None = None,
    category: str | None = None,
    search_query: str | None = None,
    limit: int | None = None,
) -> list[dict]:
    """Fetch lost and/or found items with optional type, category, and name filters."""
    query = "SELECT * FROM items WHERE 1=1"
    params: list = []

    if report_type in ("lost", "found"):
        query += " AND report_type = ?"
        params.append(report_type)

    if category and category != "All":
        query += " AND category = ?"
        params.append(category)

    if search_query and search_query.strip():
        like_term = f"%{search_query.strip()}%"
        query += " AND (LOWER(item_name) LIKE LOWER(?) OR LOWER(brand) LIKE LOWER(?))"
        params.extend([like_term, like_term])

    query += " ORDER BY id DESC"

    if limit is not None and limit > 0:
        query += " LIMIT ?"
        params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def get_item_by_id(item_id: int) -> dict | None:
    """Return a single item record by ID, or None if not found."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        return dict(row) if row is not None else None


def get_opposite_items(report_type: str) -> list[dict]:
    """Return all items of the opposite type (lost vs. found)."""
    opposite = "found" if report_type == "lost" else "lost"
    return get_all_items(report_type=opposite)


def get_dashboard_counts() -> dict:
    """Return summary counts of total, lost, and found items."""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_items,
                SUM(CASE WHEN report_type = 'lost' THEN 1 ELSE 0 END) AS lost_items,
                SUM(CASE WHEN report_type = 'found' THEN 1 ELSE 0 END) AS found_items
            FROM items
            """
        ).fetchone()

    return {
        "total_items": int(row["total_items"] or 0),
        "lost_items": int(row["lost_items"] or 0),
        "found_items": int(row["found_items"] or 0),
    }
