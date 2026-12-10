import os
import sqlite3
import sys
import tempfile
import types
import unittest
from contextlib import contextmanager
from unittest.mock import patch

from fastapi import HTTPException

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

if "jwt" not in sys.modules:
    jwt_stub = types.ModuleType("jwt")
    jwt_stub.encode = lambda payload, secret, algorithm="HS256": f"stub.{payload.get('id', '')}"
    jwt_stub.decode = lambda token, secret, algorithms=None: {"id": "u1", "role": "ADMIN"}
    sys.modules["jwt"] = jwt_stub

if "bcrypt" not in sys.modules:
    bcrypt_stub = types.ModuleType("bcrypt")
    bcrypt_stub.checkpw = lambda plain, hashed: plain == hashed
    sys.modules["bcrypt"] = bcrypt_stub

from app import db  # noqa: E402
from app.routers import academic, auth as auth_router, ecosystem, enterprise, finance, phases  # noqa: E402


class RouterGuardsTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test_academix.db")
        conn = sqlite3.connect(self.db_path)
        conn.executescript(
            """
            CREATE TABLE "Notification" ("id" TEXT PRIMARY KEY, "userId" TEXT, "title" TEXT, "message" TEXT, "isRead" INTEGER, "createdAt" INTEGER);
            CREATE TABLE "StudentProfile" ("id" TEXT PRIMARY KEY, "userId" TEXT, "parentId" TEXT, "classId" TEXT, "admissionNo" TEXT);
            CREATE TABLE "Book" ("id" TEXT PRIMARY KEY, "title" TEXT, "author" TEXT, "barcode" TEXT, "quantity" INTEGER, "pdfUrl" TEXT);
            CREATE TABLE "BookCheckout" ("id" TEXT PRIMARY KEY, "bookId" TEXT, "studentId" TEXT, "checkoutDate" INTEGER, "returnDate" INTEGER, "status" TEXT);
            CREATE TABLE "FeeInvoice" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "amount" REAL, "dueDate" INTEGER, "status" TEXT, "description" TEXT, "paidAt" INTEGER, "transactionId" TEXT);
            INSERT INTO "Notification" VALUES ('n1', 'owner-1', 'Alert', 'Hello', 0, 1700000000000);
            INSERT INTO "StudentProfile" VALUES ('s1', 'stu-u1', 'p1', 'c1', 'ADM-1');
            INSERT INTO "StudentProfile" VALUES ('s2', 'stu-u2', 'p2', 'c1', 'ADM-2');
            INSERT INTO "Book" VALUES ('b1', 'Clean Code', 'Martin', 'LIB-1', 1, '');
            INSERT INTO "BookCheckout" VALUES ('chk1', 'b1', 's1', 1700000000000, NULL, 'ACTIVE');
            INSERT INTO "FeeInvoice" VALUES ('inv1', 's1', 500.0, 1700000000000, 'UNPAID', 'Tuition', NULL, NULL);
            """
        )
        conn.commit()
        conn.close()

        @contextmanager
        def fake_get_db():
            c = sqlite3.connect(self.db_path)
            c.row_factory = sqlite3.Row
            try:
                yield c
                c.commit()
            except Exception:
                c.rollback()
                raise
            finally:
                c.close()

        self.patchers = [
            patch.object(db, "get_db", side_effect=fake_get_db),
            patch.object(auth_router, "get_db", side_effect=fake_get_db),
            patch.object(academic, "get_db", side_effect=fake_get_db),
            patch.object(finance, "get_db", side_effect=fake_get_db),
            patch.object(enterprise, "get_db", side_effect=fake_get_db),
            patch.object(phases, "get_db", side_effect=fake_get_db),
            patch.object(ecosystem, "get_db", side_effect=fake_get_db),
        ]
        for p in self.patchers:
            p.start()

    def tearDown(self):
        for p in self.patchers:
            p.stop()
        self.tmpdir.cleanup()

    def test_notification_read_blocks_cross_user_idor_and_allows_owner(self):
        with self.assertRaises(HTTPException) as ctx:
            auth_router.mark_notification_read("n1", current_user={"id": "other-user", "role": "STUDENT"})
        self.assertEqual(ctx.exception.status_code, 404)

        res = auth_router.mark_notification_read("n1", current_user={"id": "owner-1", "role": "STUDENT"})
        self.assertTrue(res["isRead"])

    def test_academic_mark_and_attendance_validation(self):
        teacher = {"id": "t1", "role": "TEACHER", "email": "t@school.edu"}
        with self.assertRaises(HTTPException) as ctx:
            academic.submit_mark(
                {"studentId": "s1", "subjectId": "sub1", "examType": "MID", "score": 110, "maxScore": 100},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            academic.mark_attendance(
                {"classId": "c1", "date": "2026-12-10", "attendanceRecords": [{"studentId": "s1", "status": "BOGUS"}]},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 400)

    def test_library_return_blocks_other_student_and_double_return(self):
        with self.assertRaises(HTTPException) as ctx:
            academic.return_book({"checkoutId": "chk1"}, user={"id": "stu-u2", "role": "STUDENT"})
        self.assertEqual(ctx.exception.status_code, 403)

        first = academic.return_book({"checkoutId": "chk1"}, user={"id": "stu-u1", "role": "STUDENT"})
        self.assertTrue(first["success"])

        with self.assertRaises(HTTPException) as ctx:
            academic.return_book({"checkoutId": "chk1"}, user={"id": "stu-u1", "role": "STUDENT"})
        self.assertEqual(ctx.exception.status_code, 400)

    def test_finance_student_invoice_idor_and_negative_tuition(self):
        with self.assertRaises(HTTPException) as ctx:
            finance.get_student_invoices("s1", user={"id": "stu-u2", "role": "STUDENT"})
        self.assertEqual(ctx.exception.status_code, 403)

        with self.assertRaises(HTTPException) as ctx:
            finance.create_fee_invoice({"studentId": "s1", "tuition": -200}, user={"id": "a1", "role": "ADMIN"})
        self.assertEqual(ctx.exception.status_code, 400)

    def test_enterprise_leave_date_order_and_phases_medical_write_guard(self):
        with self.assertRaises(HTTPException) as ctx:
            enterprise.create_leave_request(
                {"startDate": "2026-12-15", "endDate": "2026-12-10", "reason": "Medical"},
                user={"id": "t1", "role": "TEACHER", "name": "Prof"},
            )
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            phases.save_medical_record({"studentId": "s1", "allergies": "None"}, user={"id": "stu-u1", "role": "STUDENT"})
        self.assertEqual(ctx.exception.status_code, 403)

        with self.assertRaises(HTTPException) as ctx:
            phases.update_rbac_policies({"policies": [{"canRead": True}]}, user={"id": "a1", "role": "ADMIN"})
        self.assertEqual(ctx.exception.status_code, 400)

    def test_ecosystem_rejects_unsupported_action(self):
        with self.assertRaises(HTTPException) as ctx:
            ecosystem.execute_module_action(
                {"moduleName": "Gradebook", "actionId": "drop_table"},
                user={"id": "a1", "role": "ADMIN", "email": "admin@school.edu"},
            )
        self.assertEqual(ctx.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
