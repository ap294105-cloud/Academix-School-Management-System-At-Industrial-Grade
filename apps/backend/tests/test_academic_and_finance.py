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

from app import db  # noqa: E402
from app.routers import academic, finance  # noqa: E402


class AcademicAndFinanceTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test_acad_fin.db")
        conn = sqlite3.connect(self.db_path)
        conn.executescript(
            """
            PRAGMA foreign_keys = ON;
            CREATE TABLE "User" ("id" TEXT PRIMARY KEY, "email" TEXT, "passwordHash" TEXT, "name" TEXT, "role" TEXT, "createdAt" INTEGER);
            CREATE TABLE "TeacherProfile" ("id" TEXT PRIMARY KEY, "userId" TEXT, "employeeId" TEXT, "department" TEXT);
            CREATE TABLE "ParentProfile" ("id" TEXT PRIMARY KEY, "userId" TEXT, "phone" TEXT);
            CREATE TABLE "Class" ("id" TEXT PRIMARY KEY, "name" TEXT, "section" TEXT, "teacherId" TEXT);
            CREATE TABLE "StudentProfile" ("id" TEXT PRIMARY KEY, "userId" TEXT, "admissionNo" TEXT, "classId" TEXT, "parentId" TEXT);
            CREATE TABLE "Subject" ("id" TEXT PRIMARY KEY, "name" TEXT, "code" TEXT);
            CREATE TABLE "Attendance" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "classId" TEXT, "date" INTEGER, "status" TEXT, "remarks" TEXT);
            CREATE TABLE "Mark" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "subjectId" TEXT, "examType" TEXT, "score" REAL, "maxScore" REAL, "date" INTEGER);
            CREATE TABLE "Syllabus" ("id" TEXT PRIMARY KEY, "teacherId" TEXT, "title" TEXT, "grade" TEXT, "weeks" INTEGER, "content" TEXT, "createdAt" INTEGER);
            CREATE TABLE "AssignmentSubmission" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "title" TEXT, "filePath" TEXT, "matchRate" REAL, "aiRate" REAL, "report" TEXT, "createdAt" INTEGER);
            CREATE TABLE "Quiz" ("id" TEXT PRIMARY KEY, "teacherId" TEXT, "classId" TEXT, "title" TEXT, "createdAt" INTEGER);
            CREATE TABLE "Question" ("id" TEXT PRIMARY KEY, "quizId" TEXT, "question" TEXT, "options" TEXT, "answer" TEXT);
            CREATE TABLE "Book" ("id" TEXT PRIMARY KEY, "title" TEXT, "author" TEXT, "barcode" TEXT, "quantity" INTEGER, "pdfUrl" TEXT);
            CREATE TABLE "BookCheckout" ("id" TEXT PRIMARY KEY, "bookId" TEXT, "studentId" TEXT, "checkoutDate" INTEGER, "returnDate" INTEGER, "status" TEXT);
            CREATE TABLE "FeeInvoice" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "amount" REAL, "dueDate" INTEGER, "status" TEXT, "description" TEXT, "paidAt" INTEGER, "transactionId" TEXT);
            CREATE TABLE "Asset" ("id" TEXT PRIMARY KEY, "name" TEXT, "barcode" TEXT, "category" TEXT, "purchaseDate" INTEGER, "cost" REAL, "depreciationRate" REAL, "maintenanceSchedule" TEXT);
            CREATE TABLE "ProcurementQuote" ("id" TEXT PRIMARY KEY, "vendorName" TEXT, "particulars" TEXT, "amount" REAL, "status" TEXT, "createdAt" INTEGER);
            CREATE TABLE "Notification" ("id" TEXT PRIMARY KEY, "userId" TEXT, "title" TEXT, "message" TEXT, "isRead" INTEGER, "createdAt" INTEGER);
            CREATE TABLE "AuditLog" ("id" TEXT PRIMARY KEY, "action" TEXT, "performedBy" TEXT, "details" TEXT, "timestamp" INTEGER);

            INSERT INTO "User" VALUES ('u-admin', 'admin@school.edu', 'h', 'Admin', 'ADMIN', 1700000000000);
            INSERT INTO "User" VALUES ('u-teach', 'teach@school.edu', 'h', 'Prof John', 'TEACHER', 1700000000000);
            INSERT INTO "User" VALUES ('u-stu', 'stu@school.edu', 'h', 'Alice', 'STUDENT', 1700000000000);
            INSERT INTO "User" VALUES ('u-par', 'par@school.edu', 'h', 'Parent', 'PARENT', 1700000000000);

            INSERT INTO "TeacherProfile" VALUES ('t1', 'u-teach', 'EMP-1', 'Math');
            INSERT INTO "ParentProfile" VALUES ('p1', 'u-par', '555-0100');
            INSERT INTO "Class" VALUES ('c1', 'Grade 10', 'A', 't1');
            INSERT INTO "StudentProfile" VALUES ('s1', 'u-stu', 'ADM-001', 'c1', 'p1');
            INSERT INTO "Subject" VALUES ('sub1', 'Mathematics', 'MATH-101');
            INSERT INTO "Book" VALUES ('b1', 'Clean Code', 'Martin', 'LIB-1', 2, 'https://sample.pdf');
            INSERT INTO "FeeInvoice" VALUES ('inv1', 's1', 100.1, 1700000000000, 'UNPAID', 'Tuition', NULL, NULL);
            INSERT INTO "FeeInvoice" VALUES ('inv2', 's1', 50.0, 1700000001000, 'UNPAID', 'Lab', NULL, NULL);
            """
        )
        conn.commit()
        conn.close()

        @contextmanager
        def fake_get_db():
            c = sqlite3.connect(self.db_path)
            c.row_factory = sqlite3.Row
            c.execute("PRAGMA foreign_keys = ON")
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
            patch.object(academic, "get_db", side_effect=fake_get_db),
            patch.object(finance, "get_db", side_effect=fake_get_db),
        ]
        for p in self.patchers:
            p.start()

    def tearDown(self):
        for p in self.patchers:
            p.stop()
        self.tmpdir.cleanup()

    def test_mark_attendance_validates_empty_and_missing_foreign_keys(self):
        teacher = {"id": "u-teach", "role": "TEACHER", "email": "teach@school.edu"}
        with self.assertRaises(HTTPException) as ctx:
            academic.mark_attendance({"classId": "c1", "date": "2026-12-10", "attendanceRecords": []}, user=teacher)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            academic.mark_attendance(
                {"classId": "missing-class", "date": "2026-12-10", "attendanceRecords": [{"studentId": "s1", "status": "PRESENT"}]},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 404)

        with self.assertRaises(HTTPException) as ctx:
            academic.mark_attendance(
                {"classId": "c1", "date": "2026-12-10", "attendanceRecords": [{"studentId": "missing-stu", "status": "PRESENT"}]},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 404)

    def test_submit_mark_guards_bool_and_missing_foreign_keys(self):
        teacher = {"id": "u-teach", "role": "TEACHER", "email": "teach@school.edu"}
        with self.assertRaises(HTTPException) as ctx:
            academic.submit_mark(
                {"studentId": "s1", "subjectId": "sub1", "examType": "QUIZ", "score": True, "maxScore": 100},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            academic.submit_mark(
                {"studentId": "missing-stu", "subjectId": "sub1", "examType": "QUIZ", "score": 80, "maxScore": 100},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 404)

        with self.assertRaises(HTTPException) as ctx:
            academic.submit_mark(
                {"studentId": "s1", "subjectId": "missing-sub", "examType": "QUIZ", "score": 80, "maxScore": 100},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 404)

    def test_syllabus_plagiarism_validation_and_learning_path_gpa(self):
        teacher = {"id": "u-teach", "role": "TEACHER", "email": "teach@school.edu"}
        student = {"id": "u-stu", "role": "STUDENT", "email": "stu@school.edu"}

        with self.assertRaises(HTTPException) as ctx:
            academic.create_syllabus({"subject": "   ", "grade": "Grade 10"}, user=teacher)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            academic.scan_plagiarism({"title": "Essay", "text": ["bad"]}, user=student)
        self.assertEqual(ctx.exception.status_code, 400)

        with db.get_db() as conn:
            conn.execute('INSERT INTO "Mark" VALUES (\'m1\', \'s1\', \'sub1\', \'MID\', 60, 100, 1700000000000)')
            conn.execute('INSERT INTO "Mark" VALUES (\'m2\', \'s1\', \'sub1\', \'QUIZ\', 70, 100, 1700000001000)')

        path = academic.get_learning_path(user=student)
        self.assertEqual(path["gpaScore"], 2.6)
        self.assertEqual(len(path["recommendations"]), 1)

    def test_quiz_creation_and_duplicate_library_checkout_guards(self):
        teacher = {"id": "u-teach", "role": "TEACHER", "email": "teach@school.edu"}
        student = {"id": "u-stu", "role": "STUDENT", "email": "stu@school.edu"}

        with self.assertRaises(HTTPException) as ctx:
            academic.create_quiz(
                {"title": "Pop Quiz", "classId": "c1", "questions": [{"question": "2+2?", "options": ["3", "4"], "answer": "5"}]},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            academic.create_quiz(
                {"title": "Pop Quiz", "classId": "missing-c", "questions": [{"question": "2+2?", "options": ["3", "4"], "answer": "4"}]},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 404)

        first = academic.checkout_book({"bookId": "b1"}, user=student)
        self.assertTrue(first["success"])

        with self.assertRaises(HTTPException) as ctx:
            academic.checkout_book({"bookId": "b1"}, user=student)
        self.assertEqual(ctx.exception.status_code, 400)

    def test_finance_invoice_waiver_rounding_and_payment_method_guards(self):
        admin = {"id": "u-admin", "role": "ADMIN", "email": "admin@school.edu"}

        with self.assertRaises(HTTPException) as ctx:
            finance.create_fee_invoice({"studentId": "s1", "tuition": True}, user=admin)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            finance.create_fee_invoice({"studentId": "missing-stu", "tuition": 500}, user=admin)
        self.assertEqual(ctx.exception.status_code, 404)

        with self.assertRaises(HTTPException) as ctx:
            finance.pay_invoice({"invoiceId": "inv1", "paymentMethod": "   "}, user=admin)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            finance.apply_fee_waiver({"studentId": "s1", "amount": 0, "reason": "Grant"}, user=admin)
        self.assertEqual(ctx.exception.status_code, 400)

        res = finance.apply_fee_waiver({"studentId": "s1", "amount": 0.2, "reason": "Scholarship"}, user=admin)
        self.assertTrue(res["success"])
        with db.get_db() as conn:
            inv = db.fetch_one(conn, 'SELECT "amount" FROM "FeeInvoice" WHERE "id" = \'inv1\'')
        self.assertEqual(inv["amount"], 99.9)

    def test_procurement_quote_validates_strings_and_rejects_bool_amount(self):
        for bad in (
            {"vendorName": "   ", "particulars": "Chairs", "amount": 500},
            {"vendorName": "Acme", "particulars": ["Chairs"], "amount": 500},
            {"vendorName": "Acme", "particulars": "Chairs", "amount": True},
        ):
            with self.assertRaises(HTTPException) as ctx:
                finance.submit_procurement_quote(bad)
            self.assertEqual(ctx.exception.status_code, 400)

        created = finance.submit_procurement_quote({"vendorName": " Acme ", "particulars": " Lab Desks ", "amount": 1200})
        self.assertEqual(created["vendorName"], "Acme")
        self.assertEqual(created["particulars"], "Lab Desks")


if __name__ == "__main__":
    unittest.main()
