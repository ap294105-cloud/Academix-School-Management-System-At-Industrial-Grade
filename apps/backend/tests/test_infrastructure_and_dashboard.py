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
from app.routers import dashboard, infrastructure  # noqa: E402


class InfrastructureAndDashboardTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test_infra.db")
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
            CREATE TABLE "Mark" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "subjectId" TEXT, "examType" TEXT, "score" REAL, "maxScore" REAL, "date" INTEGER);
            CREATE TABLE "Attendance" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "classId" TEXT, "date" INTEGER, "status" TEXT, "remarks" TEXT);
            CREATE TABLE "FeeInvoice" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "amount" REAL, "dueDate" INTEGER, "status" TEXT, "description" TEXT, "paidAt" INTEGER, "transactionId" TEXT);
            CREATE TABLE "Notification" ("id" TEXT PRIMARY KEY, "userId" TEXT, "title" TEXT, "message" TEXT, "isRead" INTEGER, "createdAt" INTEGER);
            CREATE TABLE "AuditLog" ("id" TEXT PRIMARY KEY, "action" TEXT, "performedBy" TEXT, "details" TEXT, "timestamp" INTEGER);
            CREATE TABLE "BiometricLog" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "timestamp" INTEGER, "gate" TEXT);
            CREATE TABLE "DisciplinaryIncident" ("id" TEXT PRIMARY KEY, "studentId" TEXT, "teacherId" TEXT, "severity" TEXT, "description" TEXT, "actionTaken" TEXT, "status" TEXT, "createdAt" INTEGER);
            CREATE TABLE "ParentTeacherMeeting" ("id" TEXT PRIMARY KEY, "parentId" TEXT, "teacherId" TEXT, "studentId" TEXT, "date" INTEGER, "timeSlot" TEXT, "status" TEXT);
            CREATE TABLE "Announcement" ("id" TEXT PRIMARY KEY, "title" TEXT, "content" TEXT, "authorRole" TEXT, "category" TEXT, "createdAt" INTEGER);

            INSERT INTO "User" VALUES ('u-admin', 'admin@school.edu', 'h', 'Admin', 'ADMIN', 1700000000000);
            INSERT INTO "User" VALUES ('u-teach', 'teach@school.edu', 'h', 'Prof John', 'TEACHER', 1700000000000);
            INSERT INTO "User" VALUES ('u-stu', 'stu@school.edu', 'h', 'Alice', 'STUDENT', 1700000000000);
            INSERT INTO "User" VALUES ('u-par', 'par@school.edu', 'h', 'Bob Parent', 'PARENT', 1700000000000);

            INSERT INTO "TeacherProfile" VALUES ('t1', 'u-teach', 'EMP-1', 'Math');
            INSERT INTO "ParentProfile" VALUES ('p1', 'u-par', '555-0100');
            INSERT INTO "Class" VALUES ('c1', 'Grade 10', 'A', 't1');
            INSERT INTO "StudentProfile" VALUES ('s1', 'u-stu', 'ADM-001', 'c1', 'p1');
            INSERT INTO "Subject" VALUES ('sub1', 'Mathematics', 'MATH-101');

            INSERT INTO "ParentTeacherMeeting" VALUES ('m1', 'p1', 't1', 's1', 1700000000000, '14:30', 'BOOKED');
            INSERT INTO "DisciplinaryIncident" VALUES ('inc1', 's1', 't1', 'MEDIUM', 'Late arrival', 'Counselor review scheduled', 'PENDING', 1700000000000);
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
            patch.object(infrastructure, "get_db", side_effect=fake_get_db),
            patch.object(dashboard, "get_db", side_effect=fake_get_db),
        ]
        for p in self.patchers:
            p.start()

    def tearDown(self):
        for p in self.patchers:
            p.stop()
        self.tmpdir.cleanup()

    def test_get_meetings_blocks_student_idor_and_allows_admin(self):
        with self.assertRaises(HTTPException) as ctx:
            infrastructure.get_meetings(user={"id": "u-stu", "role": "STUDENT"})
        self.assertEqual(ctx.exception.status_code, 403)

        meetings = infrastructure.get_meetings(user={"id": "u-admin", "role": "ADMIN"})
        self.assertEqual(len(meetings), 1)
        self.assertEqual(meetings[0]["id"], "m1")

    def test_update_incident_status_preserves_existing_action_taken(self):
        admin = {"id": "u-admin", "role": "ADMIN", "email": "admin@school.edu"}
        updated = infrastructure.update_incident_status("inc1", {"status": "RESOLVED"}, user=admin)
        self.assertEqual(updated["status"], "RESOLVED")
        self.assertEqual(updated["actionTaken"], "Counselor review scheduled")

        with self.assertRaises(HTTPException) as ctx:
            infrastructure.update_incident_status("inc1", {"status": "RESOLVED", "actionTaken": "   "}, user=admin)
        self.assertEqual(ctx.exception.status_code, 400)

    def test_create_incident_validates_severity_and_student_existence(self):
        teacher = {"id": "u-teach", "role": "TEACHER", "email": "teach@school.edu"}
        with self.assertRaises(HTTPException) as ctx:
            infrastructure.create_disciplinary_incident(
                {"studentId": "s1", "severity": "EXTREME", "description": "Disruption"},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            infrastructure.create_disciplinary_incident(
                {"studentId": "missing-stu", "severity": "HIGH", "description": "Disruption"},
                user=teacher,
            )
        self.assertEqual(ctx.exception.status_code, 404)

        created = infrastructure.create_disciplinary_incident(
            {"studentId": "s1", "severity": "high", "description": " Lab safety issue "},
            user=teacher,
        )
        self.assertEqual(created["severity"], "HIGH")
        self.assertEqual(created["description"], "Lab safety issue")

    def test_upload_biometric_csv_guards_type_and_blank_fields(self):
        admin = {"id": "u-admin", "role": "ADMIN", "email": "admin@school.edu"}
        for bad_payload in ({"csvText": ["bad"]}, {"csvText": "   "}):
            with self.assertRaises(HTTPException) as ctx:
                infrastructure.upload_biometric_csv(bad_payload, user=admin)
            self.assertEqual(ctx.exception.status_code, 400)

        res = infrastructure.upload_biometric_csv(
            {"csvText": "admissionNo,timestamp,gate\nADM-001,2026-06-30T08:15:00Z, \nADM-001,2026-06-30T08:15:00Z,North Gate"},
            user=admin,
        )
        self.assertTrue(res["success"])
        self.assertIn("1 student biometric records", res["message"])

    def test_book_meeting_validates_teacher_existence_and_lists_teachers(self):
        parent = {"id": "u-par", "role": "PARENT", "email": "par@school.edu"}
        with self.assertRaises(HTTPException) as ctx:
            infrastructure.book_meeting(
                {"studentId": "s1", "teacherId": "missing-t", "date": "2026-12-20", "timeSlot": "09:00"},
                user=parent,
            )
        self.assertEqual(ctx.exception.status_code, 404)

        teachers = infrastructure.list_consultation_teachers(user=parent)
        self.assertEqual(len(teachers), 1)
        self.assertEqual(teachers[0]["id"], "t1")
        self.assertEqual(teachers[0]["name"], "Prof John")

    def test_broadcast_and_announcement_payload_validation(self):
        admin = {"id": "u-admin", "role": "ADMIN", "email": "admin@school.edu"}
        for bad in ({"message": "   "}, {"message": ["bad"]}):
            with self.assertRaises(HTTPException) as ctx:
                infrastructure.broadcast_emergency(bad, user=admin)
            self.assertEqual(ctx.exception.status_code, 400)

        with self.assertRaises(HTTPException) as ctx:
            infrastructure.create_announcement(
                {"title": "Notice", "content": "Details", "category": "INVALID"},
                user=admin,
            )
        self.assertEqual(ctx.exception.status_code, 400)

        created = infrastructure.create_announcement(
            {"title": " PTA Meet ", "content": " Friday 4PM ", "category": "pta"},
            user=admin,
        )
        self.assertEqual(created["announcement"]["title"], "PTA Meet")
        self.assertEqual(created["announcement"]["category"], "PTA")

    def test_dashboard_stats_student_and_parent_null_safety_and_ordering(self):
        with db.get_db() as conn:
            conn.execute('INSERT INTO "Mark" VALUES (\'mk1\', \'s1\', \'sub1\', \'QUIZ\', 85, NULL, 1700000001000)')
            conn.execute('INSERT INTO "Mark" VALUES (\'mk2\', \'s1\', \'sub1\', \'MID\', 90, 100, 1700000000000)')
            conn.execute('INSERT INTO "FeeInvoice" VALUES (\'f1\', \'s1\', NULL, 1700000002000, \'UNPAID\', \'Misc\', NULL, NULL)')
            conn.execute('INSERT INTO "FeeInvoice" VALUES (\'f2\', \'s1\', 250.5, 1700000001000, \'UNPAID\', \'Tuition\', NULL, NULL)')

        stu_stats = dashboard.get_dashboard_stats(user={"id": "u-stu", "role": "STUDENT"})
        self.assertEqual(stu_stats["stats"]["recentGrade"], "N/A")
        self.assertEqual(stu_stats["stats"]["outstandingFees"], 250.5)

        par_stats = dashboard.get_dashboard_stats(user={"id": "u-par", "role": "PARENT"})
        child = par_stats["children"][0]
        self.assertEqual(child["outstandingFees"], 250.5)
        self.assertEqual(child["marks"][0]["id"], "mk1")
        self.assertEqual(child["feeInvoices"][0]["id"], "f2")


if __name__ == "__main__":
    unittest.main()
