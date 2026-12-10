import math
import os
import shutil
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

DATETIME_FIELDS = {
    "createdAt",
    "updatedAt",
    "timestamp",
    "date",
    "dueDate",
    "paidAt",
    "startDate",
    "endDate",
    "orderDate",
    "purchaseDate",
    "checkoutDate",
    "returnDate",
    "dateEarned",
    "completionDate",
}

BOOLEAN_FIELDS = {
    "isRead",
    "isInstalled",
    "canRead",
    "canWrite",
}

_RESOLVED_DB_PATH: Optional[str] = None


def resolve_db_path() -> str:
    global _RESOLVED_DB_PATH
    if _RESOLVED_DB_PATH and os.path.exists(_RESOLVED_DB_PATH):
        return _RESOLVED_DB_PATH

    here = Path(__file__).resolve().parent
    backend_root = here.parent
    cwd = Path.cwd()

    candidates = [
        backend_root / "prisma" / "dev.db",
        backend_root / "data" / "dev.db",
        cwd / "prisma" / "dev.db",
        cwd / "data" / "dev.db",
        cwd / "apps" / "backend" / "prisma" / "dev.db",
        Path("/var/task/prisma/dev.db"),
        Path("/var/task/data/dev.db"),
        Path("/var/task/apps/backend/prisma/dev.db"),
    ]

    found: Optional[str] = None
    for p in candidates:
        if p.exists():
            found = str(p)
            break

    if not found:
        found = str(backend_root / "prisma" / "dev.db")

    # Vercel serverless filesystem (/var/task) is read-only; copy SQLite DB to /tmp so writes work
    if os.environ.get("VERCEL") or found.startswith("/var/task"):
        tmp_db = "/tmp/dev.db"
        if not os.path.exists(tmp_db) and os.path.exists(found):
            shutil.copy2(found, tmp_db)
        if os.path.exists(tmp_db):
            found = tmp_db

    _RESOLVED_DB_PATH = found
    return found


@contextmanager
def get_db():
    conn = sqlite3.connect(resolve_db_path(), timeout=15.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def gen_id() -> str:
    return str(uuid.uuid4())


def now_ms() -> int:
    return int(datetime.now(timezone.utc).timestamp() * 1000)


def ms_to_iso(val: Any) -> Any:
    if val is None or isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        if not math.isfinite(val):
            return None
        try:
            dt = datetime.fromtimestamp(val / 1000.0, tz=timezone.utc)
            return dt.isoformat().replace("+00:00", "Z")
        except (OverflowError, OSError, ValueError):
            return None
    return val


def parse_date_to_ms(value: Any) -> int:
    if value is None or isinstance(value, bool):
        return now_ms()
    if isinstance(value, (int, float)):
        return int(value) if math.isfinite(value) else now_ms()
    s = str(value).strip()
    if not s:
        return now_ms()
    try:
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp() * 1000)
    except ValueError:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%m/%d/%Y"):
            try:
                dt = datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
                return int(dt.timestamp() * 1000)
            except ValueError:
                continue
        return now_ms()


def row_to_dict(row: Optional[sqlite3.Row]) -> Optional[Dict[str, Any]]:
    if row is None:
        return None
    d: Dict[str, Any] = {}
    for key in row.keys():
        val = row[key]
        if key in DATETIME_FIELDS and val is not None:
            d[key] = ms_to_iso(val)
        elif key in BOOLEAN_FIELDS and val is not None:
            d[key] = bool(val)
        else:
            d[key] = val
    return d


def rows_to_dicts(rows: Iterable[sqlite3.Row]) -> List[Dict[str, Any]]:
    return [row_to_dict(r) for r in rows if r is not None]  # type: ignore


def fetch_one(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
    row = conn.execute(sql, params).fetchone()
    return row_to_dict(row)


def fetch_all(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
    rows = conn.execute(sql, params).fetchall()
    return rows_to_dicts(rows)


def log_audit(conn: sqlite3.Connection, action: str, performed_by: str, details: str) -> None:
    conn.execute(
        'INSERT INTO "AuditLog" ("id", "action", "performedBy", "details", "timestamp") VALUES (?, ?, ?, ?, ?)',
        (gen_id(), action, performed_by, details, now_ms()),
    )


def create_notification(conn: sqlite3.Connection, user_id: str, title: str, message: str) -> None:
    conn.execute(
        'INSERT INTO "Notification" ("id", "userId", "title", "message", "isRead", "createdAt") VALUES (?, ?, ?, ?, 0, ?)',
        (gen_id(), user_id, title, message, now_ms()),
    )


SAFE_USER_FIELDS = '"id", "email", "name", "role"'


def attach_user(conn: sqlite3.Connection, record: Optional[Dict[str, Any]], fields: str = SAFE_USER_FIELDS) -> Optional[Dict[str, Any]]:
    if not record or not record.get("userId"):
        return record
    user = fetch_one(conn, f'SELECT {fields} FROM "User" WHERE "id" = ?', (record["userId"],))
    if user is not None:
        user.pop("passwordHash", None)
    record["user"] = user
    return record


def get_student_with_user(conn: sqlite3.Connection, student_id: str) -> Optional[Dict[str, Any]]:
    student = fetch_one(conn, 'SELECT * FROM "StudentProfile" WHERE "id" = ?', (student_id,))
    return attach_user(conn, student)


def get_teacher_with_user(conn: sqlite3.Connection, teacher_id: str) -> Optional[Dict[str, Any]]:
    teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "id" = ?', (teacher_id,))
    return attach_user(conn, teacher)


def get_parent_with_user(conn: sqlite3.Connection, parent_id: str) -> Optional[Dict[str, Any]]:
    parent = fetch_one(conn, 'SELECT * FROM "ParentProfile" WHERE "id" = ?', (parent_id,))
    return attach_user(conn, parent)
