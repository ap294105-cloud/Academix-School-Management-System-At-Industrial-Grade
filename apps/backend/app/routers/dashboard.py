from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException

from app.auth import get_current_user
from app.db import fetch_all, fetch_one, get_db, get_student_with_user, get_teacher_with_user

router = APIRouter()


@router.get("/api/dashboard/stats")
def get_dashboard_stats(user: Dict[str, Any] = Depends(get_current_user)):
    role = user.get("role")

    with get_db() as conn:
        if role == "ADMIN":
            student_count = conn.execute('SELECT COUNT(*) FROM "StudentProfile"').fetchone()[0]
            teacher_count = conn.execute('SELECT COUNT(*) FROM "TeacherProfile"').fetchone()[0]
            parent_count = conn.execute('SELECT COUNT(*) FROM "ParentProfile"').fetchone()[0]
            class_count = conn.execute('SELECT COUNT(*) FROM "Class"').fetchone()[0]

            paid_fees = conn.execute('SELECT COALESCE(SUM("amount"), 0) FROM "FeeInvoice" WHERE "status" = \'PAID\'').fetchone()[0]
            unpaid_fees = conn.execute(
                'SELECT COALESCE(SUM("amount"), 0) FROM "FeeInvoice" WHERE "status" IN (\'UNPAID\', \'OVERDUE\')'
            ).fetchone()[0]

            recent_logs = fetch_all(conn, 'SELECT * FROM "AuditLog" ORDER BY "timestamp" DESC LIMIT 5')
            recent_payments = fetch_all(
                conn,
                'SELECT * FROM "FeeInvoice" WHERE "status" = \'PAID\' ORDER BY "paidAt" DESC LIMIT 5',
            )
            for p in recent_payments:
                p["student"] = get_student_with_user(conn, p["studentId"])

            return {
                "role": "ADMIN",
                "stats": {
                    "students": student_count,
                    "teachers": teacher_count,
                    "parents": parent_count,
                    "classes": class_count,
                    "feesCollected": paid_fees or 0,
                    "feesOutstanding": unpaid_fees or 0,
                },
                "recentLogs": recent_logs,
                "recentPayments": recent_payments,
            }

        if role == "TEACHER":
            teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
            if not teacher:
                raise HTTPException(status_code=404, detail="Teacher profile not found")

            classes = fetch_all(conn, 'SELECT * FROM "Class" WHERE "teacherId" = ?', (teacher["id"],))
            class_list = []
            student_ids = []
            for c in classes:
                students = fetch_all(conn, 'SELECT "id" FROM "StudentProfile" WHERE "classId" = ?', (c["id"],))
                student_ids.extend([s["id"] for s in students])
                class_list.append(
                    {
                        "id": c["id"],
                        "name": c["name"],
                        "section": c["section"],
                        "studentCount": len(students),
                    }
                )

            recent_marks = []
            if student_ids:
                placeholders = ",".join("?" for _ in student_ids)
                recent_marks = fetch_all(
                    conn,
                    f'SELECT * FROM "Mark" WHERE "studentId" IN ({placeholders}) ORDER BY "date" DESC LIMIT 5',
                    tuple(student_ids),
                )
                for m in recent_marks:
                    m["student"] = get_student_with_user(conn, m["studentId"])
                    m["subject"] = fetch_one(conn, 'SELECT * FROM "Subject" WHERE "id" = ?', (m["subjectId"],))

            return {
                "role": "TEACHER",
                "profile": {
                    "id": teacher["id"],
                    "employeeId": teacher["employeeId"],
                    "department": teacher["department"],
                },
                "classes": class_list,
                "stats": {
                    "totalStudents": len(student_ids),
                    "totalClasses": len(classes),
                },
                "recentMarks": recent_marks,
            }

        if role == "STUDENT":
            student = fetch_one(conn, 'SELECT * FROM "StudentProfile" WHERE "userId" = ?', (user["id"],))
            if not student:
                raise HTTPException(status_code=404, detail="Student profile not found")

            cls = fetch_one(conn, 'SELECT * FROM "Class" WHERE "id" = ?', (student["classId"],)) if student.get("classId") else None
            class_teacher_name = "Unassigned"
            if cls and cls.get("teacherId"):
                t = get_teacher_with_user(conn, cls["teacherId"])
                if t and t.get("user"):
                    class_teacher_name = t["user"]["name"]

            attendance = fetch_all(conn, 'SELECT * FROM "Attendance" WHERE "studentId" = ?', (student["id"],))
            total_att = len(attendance)
            present_count = sum(1 for a in attendance if a.get("status") in ("PRESENT", "LATE"))
            att_rate = round((present_count / total_att) * 100) if total_att > 0 else 100

            marks = fetch_all(conn, 'SELECT * FROM "Mark" WHERE "studentId" = ? ORDER BY "date" DESC', (student["id"],))
            for m in marks:
                m["subject"] = fetch_one(conn, 'SELECT * FROM "Subject" WHERE "id" = ?', (m["subjectId"],))

            fee_invoices = fetch_all(conn, 'SELECT * FROM "FeeInvoice" WHERE "studentId" = ? ORDER BY "dueDate" ASC', (student["id"],))
            outstanding_fees = round(
                sum((i.get("amount") or 0) for i in fee_invoices if i.get("status") != "PAID"),
                2,
            )
            recent_grade = (
                f"{marks[0]['score']}/{marks[0]['maxScore']}"
                if marks and marks[0].get("score") is not None and marks[0].get("maxScore") is not None
                else "N/A"
            )

            return {
                "role": "STUDENT",
                "profile": {
                    "id": student["id"],
                    "admissionNo": student["admissionNo"],
                    "class": f"{cls['name']} - {cls['section']}" if cls else "Unassigned",
                    "classTeacher": class_teacher_name,
                },
                "stats": {
                    "attendanceRate": att_rate,
                    "unpaidInvoicesCount": sum(1 for i in fee_invoices if i.get("status") != "PAID"),
                    "outstandingFees": outstanding_fees,
                    "recentGrade": recent_grade,
                },
                "attendance": attendance,
                "marks": marks,
                "feeInvoices": fee_invoices,
            }

        if role == "PARENT":
            parent = fetch_one(conn, 'SELECT * FROM "ParentProfile" WHERE "userId" = ?', (user["id"],))
            if not parent:
                raise HTTPException(status_code=404, detail="Parent profile not found")

            students = fetch_all(conn, 'SELECT * FROM "StudentProfile" WHERE "parentId" = ?', (parent["id"],))
            children_data = []
            for s in students:
                u = fetch_one(conn, 'SELECT * FROM "User" WHERE "id" = ?', (s["userId"],))
                cls = fetch_one(conn, 'SELECT * FROM "Class" WHERE "id" = ?', (s["classId"],)) if s.get("classId") else None
                att = fetch_all(conn, 'SELECT * FROM "Attendance" WHERE "studentId" = ?', (s["id"],))
                total_att = len(att)
                present_att = sum(1 for a in att if a.get("status") in ("PRESENT", "LATE"))
                att_rate = round((present_att / total_att) * 100) if total_att > 0 else 100

                marks = fetch_all(conn, 'SELECT * FROM "Mark" WHERE "studentId" = ? ORDER BY "date" DESC', (s["id"],))
                marks_out = []
                for m in marks:
                    subj = fetch_one(conn, 'SELECT * FROM "Subject" WHERE "id" = ?', (m["subjectId"],))
                    marks_out.append(
                        {
                            "id": m["id"],
                            "subject": subj["name"] if subj else "Unknown",
                            "examType": m["examType"],
                            "score": m["score"],
                            "maxScore": m["maxScore"],
                            "date": m["date"],
                        }
                    )

                invoices = fetch_all(conn, 'SELECT * FROM "FeeInvoice" WHERE "studentId" = ? ORDER BY "dueDate" ASC', (s["id"],))
                outstanding = round(sum((f.get("amount") or 0) for f in invoices if f.get("status") != "PAID"), 2)

                children_data.append(
                    {
                        "id": s["id"],
                        "name": u["name"] if u else "Unknown",
                        "admissionNo": s["admissionNo"],
                        "class": f"{cls['name']} - {cls['section']}" if cls else "Unassigned",
                        "attendanceRate": att_rate,
                        "outstandingFees": outstanding,
                        "marks": marks_out,
                        "feeInvoices": invoices,
                    }
                )

            return {
                "role": "PARENT",
                "profile": {
                    "id": parent["id"],
                    "phone": parent["phone"],
                },
                "children": children_data,
            }

        raise HTTPException(status_code=400, detail="Invalid user role")
