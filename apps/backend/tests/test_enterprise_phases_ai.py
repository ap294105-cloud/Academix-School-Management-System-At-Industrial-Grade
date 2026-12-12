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
from app.routers import ai_appstore, ecosystem, enterprise, phases  # noqa: E402


class EnterprisePhasesAndAiTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test_epa.db")
        conn = sqlite3.connect(self.db_path)
        conn.executescript(
            """
            PRAGMA foreign_keys = ON;
            CREATE TABLE "User" ("id" TEXT PRIMARY KEY, "email" TEXT, "passwordHash" TEXT, "name" TEXT, "role" TEXT, "createdAt" INTEGER);
            CREATE TABLE "TeacherProfile" ("id" TEXT PRIMARY KEY, "userId" TEXT, "employeeId" TEXT, "department" TEXT);
            CREATE TABLE "ParentProfile" ("id" TEXT PRIMARY KEY, "userId" TEXT, "phone" TEXT);
            CREATE TABLE "Class" ("id" TEXT PRIMARY KEY, "name" TEXT, "section" TEXT, "teacherId" TEXT);
            CREATE TABLE "StudentProfile" ("id" TEXT PRIMARY KEY, "userId" TEXT, "admissionNo" TEXT, "classId" TEXT, "parentId" TEXT);
            CREATE TABLE "LeaveRequest" ("id" TEXT PRIMARY KEY, "teacherId" TEXT, "startDate" INTEGER, "endDate" INTEGER, "reason" TEXT, "status" TEXT, "createdAt" INTEGER);
            CREATE TABLE "LessonPlan" ("id" TEXT PRIMARY KEY, "teacherId" TEXT, "title" TEXT, "content" TEXT, "className" TEXT, "subjectName" TEXT, "createdAt" INTEGER);
            CREATE TABLE "MaintenanceTicket" ("id" TEXT PRIMARY KEY, "title" TEXT, "description" TEXT, "status" TEXT, "location" TEXT, "createdAt" INTEGER);
            CREATE TABLE "CafeteriaOrder" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "itemNames" TEXT, "totalPrice" REAL, "orderDate" INTEGER, "status" TEXT);
            CREATE TABLE "Expense" ("id" TEXT PRIMARY KEY, "amount" REAL, "category" TEXT, "description" TEXT, "date" INTEGER);
            CREATE TABLE "MedicalRecord" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "allergies" TEXT, "medicalHistory" TEXT, "immunizationChecks" TEXT, "updatedAt" INTEGER);
            CREATE TABLE "ResourceRequisition" ("id" TEXT PRIMARY KEY, "teacherId" TEXT, "itemName" TEXT, "quantity" INTEGER, "estimatedCost" REAL, "status" TEXT, "createdAt" INTEGER);
            CREATE TABLE "ProfessionalDevelopment" ("id" TEXT PRIMARY KEY, "teacherId" TEXT, "courseTitle" TEXT, "creditsEarned" INTEGER, "completionDate" INTEGER, "status" TEXT);
            CREATE TABLE "RbacPolicy" ("id" TEXT PRIMARY KEY, "role" TEXT, "resource" TEXT, "canRead" INTEGER, "canWrite" INTEGER);
            CREATE TABLE "ProcurementQuote" ("id" TEXT PRIMARY KEY, "vendorName" TEXT, "particulars" TEXT, "amount" REAL, "status" TEXT, "createdAt" INTEGER);
            CREATE TABLE "AppPackage" ("id" TEXT PRIMARY KEY, "name" TEXT, "category" TEXT, "description" TEXT, "icon" TEXT, "isInstalled" INTEGER, "configSchema" TEXT, "createdAt" INTEGER);
            CREATE TABLE "AppInstance" ("id" TEXT PRIMARY KEY, "packageId" TEXT, "configData" TEXT, "createdAt" INTEGER);
            CREATE TABLE "Notification" ("id" TEXT PRIMARY KEY, "userId" TEXT, "title" TEXT, "message" TEXT, "isRead" INTEGER, "createdAt" INTEGER);
            CREATE TABLE "AuditLog" ("id" TEXT PRIMARY KEY, "action" TEXT, "performedBy" TEXT, "details" TEXT, "timestamp" INTEGER);

            INSERT INTO "User" VALUES ('u-admin', 'admin@school.edu', 'h', 'Admin', 'ADMIN', 1700000000000);
            INSERT INTO "User" VALUES ('u-teach', 'teach@school.edu', 'h', 'Prof John', 'TEACHER', 1700000000000);
            INSERT INTO "User" VALUES ('u-stu', 'stu@school.edu', 'h', 'Alice', 'STUDENT', 1700000000000);

            INSERT INTO "TeacherProfile" VALUES ('t1', 'u-teach', 'EMP-1', 'Math');
            INSERT INTO "Class" VALUES ('c1', 'Grade 10', 'A', 't1');
            INSERT INTO "StudentProfile" VALUES ('s1', 'u-stu', 'ADM-001', 'c1', NULL);
            INSERT INTO "RbacPolicy" VALUES ('pol1', 'TEACHER', 'FINANCE', 1, 0);
            INSERT INTO "ProcurementQuote" VALUES ('q1', 'Vendor A', 'Laptops', 1000.0, 'PENDING', 1700000000000);
            INSERT INTO "ProcurementQuote" VALUES ('q2', 'Vendor B', 'Laptops', 1500.0, 'PENDING', 1700000000000);
            INSERT INTO "AppPackage" VALUES ('pkg1', 'Tracker', 'ERP', 'Desc', '📦', 1, '[]', 1700000000000);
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
            patch.object(enterprise, "get_db", side_effect=fake_get_db),
            patch.object(phases, "get_db", side_effect=fake_get_db),
            patch.object(ai_appstore, "get_db", side_effect=fake_get_db),
            patch.object(ecosystem, "get_db", side_effect=fake_get_db),
        ]
        for p in self.patchers:
            p.start()

    def tearDown(self):
        for p in self.patchers:
            p.stop()
        self.tmpdir.cleanup()

    def test_enterprise_text_and_bool_guards(self):
        teacher = {"id": "u-teach", "role": "TEACHER", "name": "Prof", "email": "teach@school.edu"}
        student = {"id": "u-stu", "role": "STUDENT", "name": "Alice", "email": "stu@school.edu"}
        admin = {"id": "u-admin", "role": "ADMIN", "name": "Admin", "email": "admin@school.edu"}

        with self.assertRaises(HTTPException) as ctx:
            enterprise.create_leave_request({"startDate": "2026-12-10", "endDate": "2026-12-11", "reason": "   "}, user=teacher)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            enterprise.create_cafeteria_order({"itemNames": ["Burger"], "totalPrice": 8.5}, user=student)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            enterprise.create_cafeteria_order({"itemNames": "Burger", "totalPrice": True}, user=student)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            enterprise.create_expense({"amount": True, "category": "OPS", "description": "Paper"}, user=admin)
        self.assertEqual(ctx.exception.status_code, 400)

    def test_phases_medical_credits_and_rbac_guards(self):
        teacher = {"id": "u-teach", "role": "TEACHER", "name": "Prof", "email": "teach@school.edu"}
        admin = {"id": "u-admin", "role": "ADMIN", "name": "Admin", "email": "admin@school.edu"}

        with self.assertRaises(HTTPException) as ctx:
            phases.save_medical_record({"studentId": "missing-stu"}, user=teacher)
        self.assertEqual(ctx.exception.status_code, 404)

        saved = phases.save_medical_record(
            {"studentId": "s1", "allergies": "Peanuts", "immunizationChecks": {"MMR": "CHECKED"}},
            user=teacher,
        )
        self.assertTrue(saved["success"])
        self.assertEqual(saved["record"]["allergies"], "Peanuts")

        with self.assertRaises(HTTPException) as ctx:
            phases.add_development_credit(
                {"courseTitle": "AI Pedagogy", "creditsEarned": True, "completionDate": "2026-12-01"},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            phases.update_rbac_policies({"policies": [{"id": "missing-pol", "canRead": True, "canWrite": False}]}, user=admin)
        self.assertEqual(ctx.exception.status_code, 404)

        ok = phases.update_rbac_policies({"policies": [{"id": "pol1", "canRead": True, "canWrite": True}]}, user=admin)
        self.assertTrue(ok["success"])

    def test_ai_procurement_rejects_losing_bids_and_ecosystem_category_normalization(self):
        admin = {"id": "u-admin", "role": "ADMIN", "name": "Admin", "email": "admin@school.edu"}

        with self.assertRaises(HTTPException) as ctx:
            ai_appstore.execute_ai_command({"command": ["bad"]}, user=admin)
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            ai_appstore.save_instance_config({"packageId": "pkg1", "configData": ["bad"]}, user=admin)
        self.assertEqual(ctx.exception.status_code, 400)

        res = ai_appstore.execute_ai_command({"command": "approve lowest procurement bids"}, user=admin)
        self.assertTrue(res["success"])
        with db.get_db() as conn:
            q1 = db.fetch_one(conn, 'SELECT "status" FROM "ProcurementQuote" WHERE "id" = \'q1\'')
            q2 = db.fetch_one(conn, 'SELECT "status" FROM "ProcurementQuote" WHERE "id" = \'q2\'')
        self.assertEqual(q1["status"], "APPROVED")
        self.assertEqual(q2["status"], "REJECTED")

        eco = ecosystem.get_module_data(name="Test Module", category="UNKNOWN", user=admin)
        self.assertEqual(eco["category"], "ACADEMIC")

        with self.assertRaises(HTTPException) as ctx:
            ecosystem.create_module_record({"target": ["bad"]}, user=admin)
        self.assertEqual(ctx.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
