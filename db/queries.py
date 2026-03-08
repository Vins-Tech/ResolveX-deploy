import os
import sys
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from db.init_db import get_connection


def get_user_by_id(user_id: str) -> dict | None:
    conn = get_connection()
    cursor = conn.cursor()
    row = cursor.execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_ride_by_id(ride_id: str, user_id: str) -> dict | None:
    conn = get_connection()
    cursor = conn.cursor()
    row = cursor.execute("""
        SELECT r.*,
               d.name as driver_name,
               d.rating as driver_rating,
               d.status as driver_status,
               d.warnings as driver_warnings,
               d.phone as driver_phone,
               d.total_rides as driver_total_rides
        FROM rides r
        JOIN drivers d ON r.driver_id = d.id
        WHERE r.id = ? AND r.user_id = ?
    """, (ride_id, user_id)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_driver_by_id(driver_id: str) -> dict | None:
    conn = get_connection()
    cursor = conn.cursor()
    row = cursor.execute(
        "SELECT * FROM drivers WHERE id = ?", (driver_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_available_officer() -> dict | None:
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    row = cursor.execute("""
        SELECT * FROM support_officers
        WHERE last_call_time IS NULL
        OR datetime(last_call_time, '+30 minutes') < datetime(?)
        LIMIT 1
    """, (now,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_next_available_slot() -> str:
    now = datetime.now()
    if now.minute < 30:
        next_slot = now.replace(minute=30, second=0, microsecond=0)
    else:
        next_slot = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    return next_slot.strftime("%Y-%m-%d %H:%M:%S")


def book_call(user_id: str, officer_id: str, scheduled_at: str, call_type: str) -> str:
    conn = get_connection()
    cursor = conn.cursor()
    import uuid
    call_id = f"call_{uuid.uuid4().hex[:8]}"
    cursor.execute("""
        INSERT INTO scheduled_calls (id, user_id, officer_id, scheduled_at, call_type, status)
        VALUES (?, ?, ?, ?, ?, 'pending')
    """, (call_id, user_id, officer_id, scheduled_at, call_type))
    cursor.execute("""
        UPDATE support_officers SET last_call_time = ? WHERE id = ?
    """, (scheduled_at, officer_id))
    conn.commit()
    conn.close()
    return call_id


def add_driver_warning(driver_id: str) -> int:
    """Add a warning to driver and return total warnings count."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE drivers SET warnings = warnings + 1 WHERE id = ?", (driver_id,)
    )
    row = cursor.execute(
        "SELECT warnings FROM drivers WHERE id = ?", (driver_id,)
    ).fetchone()
    conn.commit()
    conn.close()
    return row["warnings"] if row else 0


def suspend_driver(driver_id: str) -> bool:
    """Suspend a driver."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE drivers SET status = 'suspended' WHERE id = ?", (driver_id,)
    )
    conn.commit()
    conn.close()
    return True


if __name__ == "__main__":
    print("\n── get_user_by_id ──")
    print(get_user_by_id("user_1"))

    print("\n── get_ride_by_id ──")
    print(get_ride_by_id("ride_124", "user_1"))

    print("\n── get_driver_by_id ──")
    print(get_driver_by_id("driver_2"))

    print("\n── get_available_officer ──")
    print(get_available_officer())

    print("\n── get_next_available_slot ──")
    print(get_next_available_slot())

    print("\n── get_ride_by_id (cancelled) ──")
    print(get_ride_by_id("ride_200", "user_1"))