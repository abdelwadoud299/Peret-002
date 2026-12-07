import os
import sqlite3
from contextlib import contextmanager
from typing import Any

DEFAULT_DB_PATH = os.environ.get(
    "PERET_DB_PATH",
    os.path.join(os.path.dirname(__file__), "..", "p002.db"),
)


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    """Initialize SQLite database in WAL mode with core P002 tables."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS interventions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                class_name TEXT NOT NULL,
                confidence REAL NOT NULL,
                pan_deg REAL NOT NULL,
                tilt_deg REAL NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS telemetry_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                fsm_state TEXT NOT NULL,
                v REAL NOT NULL,
                omega REAL NOT NULL,
                yaw REAL NOT NULL,
                fl INTEGER NOT NULL,
                fr INTEGER NOT NULL,
                rl INTEGER NOT NULL,
                rr INTEGER NOT NULL,
                batt_v REAL NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS fault_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                fault_code INTEGER NOT NULL,
                detail TEXT NOT NULL
            );
            """
        )
        conn.commit()


@contextmanager
def get_conn(db_path: str = DEFAULT_DB_PATH):
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def insert_intervention(
    ts: str,
    class_name: str,
    confidence: float,
    pan_deg: float,
    tilt_deg: float,
    db_path: str = DEFAULT_DB_PATH,
) -> int:
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO interventions (ts, class_name, confidence, pan_deg, tilt_deg)
            VALUES (?, ?, ?, ?, ?)
            """,
            (ts, class_name, confidence, pan_deg, tilt_deg),
        )
        conn.commit()
        return int(cur.lastrowid)


def insert_telemetry_snapshot(
    ts: str,
    fsm_state: str,
    v: float,
    omega: float,
    yaw: float,
    fl: int,
    fr: int,
    rl: int,
    rr: int,
    batt_v: float,
    db_path: str = DEFAULT_DB_PATH,
) -> int:
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO telemetry_snapshots (ts, fsm_state, v, omega, yaw, fl, fr, rl, rr, batt_v)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (ts, fsm_state, v, omega, yaw, fl, fr, rl, rr, batt_v),
        )
        conn.commit()
        return int(cur.lastrowid)


def insert_fault_event(
    ts: str,
    fault_code: int,
    detail: str,
    db_path: str = DEFAULT_DB_PATH,
) -> int:
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO fault_events (ts, fault_code, detail) VALUES (?, ?, ?)",
            (ts, fault_code, detail),
        )
        conn.commit()
        return int(cur.lastrowid)


def sync_since(
    after_int_id: int = 0,
    after_tel_id: int = 0,
    after_fault_id: int = 0,
    limit: int = 200,
    db_path: str = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Return missed rows across all 3 tables using independent per-table cursors."""
    with get_conn(db_path) as conn:
        interventions = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM interventions WHERE id > ? ORDER BY id ASC LIMIT ?",
                (after_int_id, limit),
            ).fetchall()
        ]
        telemetry = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM telemetry_snapshots WHERE id > ? ORDER BY id ASC LIMIT ?",
                (after_tel_id, limit),
            ).fetchall()
        ]
        faults = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM fault_events WHERE id > ? ORDER BY id ASC LIMIT ?",
                (after_fault_id, limit),
            ).fetchall()
        ]
    return {
        "interventions": interventions,
        "telemetry_snapshots": telemetry,
        "fault_events": faults,
        "cursors": {
            "after_int_id": interventions[-1]["id"] if interventions else after_int_id,
            "after_tel_id": telemetry[-1]["id"] if telemetry else after_tel_id,
            "after_fault_id": faults[-1]["id"] if faults else after_fault_id,
        },
    }
