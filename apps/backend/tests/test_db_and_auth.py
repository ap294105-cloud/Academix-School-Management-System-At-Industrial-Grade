import math
import os
import sqlite3
import sys
import types
import unittest
from types import SimpleNamespace

from fastapi import HTTPException

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Provide lightweight stubs only if PyJWT/bcrypt are unavailable in minimal test environments
if "jwt" not in sys.modules:
    jwt_stub = types.ModuleType("jwt")
    jwt_stub.encode = lambda payload, secret, algorithm="HS256": f"stub.{payload.get('id', '')}"
    jwt_stub.decode = lambda token, secret, algorithms=None: (
        {"id": token.split(".", 1)[1], "role": "ADMIN"}
        if isinstance(token, str) and token.startswith("stub.") and token.split(".", 1)[1]
        else (_ for _ in ()).throw(ValueError("invalid token"))
    )
    sys.modules["jwt"] = jwt_stub

if "bcrypt" not in sys.modules:
    bcrypt_stub = types.ModuleType("bcrypt")
    bcrypt_stub.checkpw = lambda plain, hashed: plain == hashed
    sys.modules["bcrypt"] = bcrypt_stub

from app import auth, db  # noqa: E402


class DbHelpersTests(unittest.TestCase):
    def test_ms_to_iso_handles_valid_bool_nan_and_overflow(self):
        self.assertEqual(db.ms_to_iso(0), "1970-01-01T00:00:00Z")
        self.assertIs(db.ms_to_iso(True), True)
        self.assertIsNone(db.ms_to_iso(float("nan")))
        self.assertIsNone(db.ms_to_iso(float("inf")))
        self.assertIsNone(db.ms_to_iso(10**20))

    def test_parse_date_to_ms_guards_bool_and_non_finite(self):
        parsed = db.parse_date_to_ms("2026-01-15T12:00:00Z")
        self.assertEqual(db.ms_to_iso(parsed), "2026-01-15T12:00:00Z")
        self.assertGreater(db.parse_date_to_ms(True), 1_000_000_000_000)
        self.assertGreater(db.parse_date_to_ms(math.nan), 1_000_000_000_000)
        self.assertGreater(db.parse_date_to_ms(math.inf), 1_000_000_000_000)

    def test_attach_user_redacts_password_hash(self):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute(
            'CREATE TABLE "User" ("id" TEXT PRIMARY KEY, "email" TEXT, "name" TEXT, "role" TEXT, "passwordHash" TEXT)'
        )
        conn.execute(
            'INSERT INTO "User" VALUES (?, ?, ?, ?, ?)',
            ("u1", "alice@school.edu", "Alice", "STUDENT", "$2b$12$secret"),
        )

        rec_default = db.attach_user(conn, {"userId": "u1"})
        self.assertNotIn("passwordHash", rec_default["user"])
        self.assertEqual(rec_default["user"]["email"], "alice@school.edu")

        rec_star = db.attach_user(conn, {"userId": "u1"}, fields="*")
        self.assertNotIn("passwordHash", rec_star["user"])
        conn.close()


class AuthHelpersTests(unittest.TestCase):
    def test_verify_password_rejects_empty_and_non_string(self):
        self.assertFalse(auth.verify_password("", "hash"))
        self.assertFalse(auth.verify_password("secret", ""))
        self.assertFalse(auth.verify_password(None, "hash"))  # type: ignore[arg-type]

    def test_create_access_token_rejects_non_positive_expiry(self):
        with self.assertRaises(ValueError):
            auth.create_access_token({"id": "u1"}, expires_days=0)

    def test_get_current_user_parses_case_insensitive_bearer_and_rejects_blank(self):
        req_missing = SimpleNamespace(headers={})
        with self.assertRaises(HTTPException) as ctx:
            auth.get_current_user(req_missing)
        self.assertEqual(ctx.exception.status_code, 401)

        req_blank = SimpleNamespace(headers={"Authorization": "Bearer   "})
        with self.assertRaises(HTTPException) as ctx:
            auth.get_current_user(req_blank)
        self.assertEqual(ctx.exception.status_code, 401)

        token = auth.create_access_token({"id": "user-99", "role": "ADMIN"})
        req_lower = SimpleNamespace(headers={"authorization": f"bearer {token}"})
        user = auth.get_current_user(req_lower)
        self.assertEqual(user["id"], "user-99")


if __name__ == "__main__":
    unittest.main()
