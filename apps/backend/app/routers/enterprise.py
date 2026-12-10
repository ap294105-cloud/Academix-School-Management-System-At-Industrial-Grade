import math
from datetime import datetime, timezone
from typing import Any, Dict

from fastapi import APIRouter, Body, Depends, HTTPException

from app.auth import get_current_user
from app.db import (
    create_notification,
    fetch_all,
    fetch_one,
    gen_id,
    get_db,
    get_student_with_user,
    get_teacher_with_user,
    log_audit,
    now_ms,
    parse_date_to_ms,
)

router = APIRouter()


# --- Faculty HR / Leaves ---
@router.get("/api/enterprise/leaves")
def get_leave_requests(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        if user["role"] == "ADMIN":
            leaves = fetch_all(conn, 'SELECT * FROM "LeaveRequest" ORDER BY "createdAt" DESC')
            for lv in leaves:
                lv["teacher"] = get_teacher_with_user(conn, lv["teacherId"])
            return leaves
        if user["role"] == "TEACHER":
            teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
            if not teacher:
                raise HTTPException(status_code=404, detail="Teacher profile not found")
            return fetch_all(
                conn,
                'SELECT * FROM "LeaveRequest" WHERE "teacherId" = ? ORDER BY "createdAt" DESC',
                (teacher["id"],),
            )
        raise HTTPException(status_code=403, detail="Forbidden")


@router.post("/api/enterprise/leaves")
def create_leave_request(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "TEACHER":
        raise HTTPException(status_code=403, detail="Only teachers can request leaves")

    start_date = body.get("startDate")
    end_date = body.get("endDate")
    reason = body.get("reason")
    if not start_date or not end_date or not reason:
        raise HTTPException(status_code=400, detail="Missing parameters")

    start_ms = parse_date_to_ms(start_date)
    end_ms = parse_date_to_ms(end_date)
    if end_ms < start_ms:
        raise HTTPException(status_code=400, detail="endDate cannot be earlier than startDate")

    with get_db() as conn:
        teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher profile not found")

        lid = gen_id()
        conn.execute(
            'INSERT INTO "LeaveRequest" ("id", "teacherId", "startDate", "endDate", "reason", "status", "createdAt") VALUES (?, ?, ?, ?, ?, ?, ?)',
            (lid, teacher["id"], start_ms, end_ms, reason, "PENDING", now_ms()),
        )

        admins = fetch_all(conn, 'SELECT "id" FROM "User" WHERE "role" = \'ADMIN\'')
        for admin in admins:
            create_notification(
                conn,
                admin["id"],
                "New Leave Application",
                f'{user["name"]} submitted a leave request: "{reason}"',
            )
        return fetch_one(conn, 'SELECT * FROM "LeaveRequest" WHERE "id" = ?', (lid,))


@router.patch("/api/enterprise/leaves/{leave_id}")
def update_leave_status(leave_id: str, body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Only admins can review leaves")

    status = body.get("status")
    if status not in ("APPROVED", "REJECTED"):
        raise HTTPException(status_code=400, detail="Invalid status")

    with get_db() as conn:
        conn.execute('UPDATE "LeaveRequest" SET "status" = ? WHERE "id" = ?', (status, leave_id))
        leave = fetch_one(conn, 'SELECT * FROM "LeaveRequest" WHERE "id" = ?', (leave_id,))
        if not leave:
            raise HTTPException(status_code=404, detail="Leave request not found")

        teacher = get_teacher_with_user(conn, leave["teacherId"])
        leave["teacher"] = teacher
        if teacher:
            create_notification(
                conn,
                teacher["userId"],
                f"Leave Request: {status}",
                f"Your leave request from {str(leave['startDate'])[:10]} to {str(leave['endDate'])[:10]} has been {status.lower()}.",
            )
            teacher_name = (teacher.get("user") or {}).get("name") or "Teacher"
            log_audit(
                conn,
                "REVIEW_LEAVE",
                user["email"],
                f"Leave request for {teacher_name} was {status.lower()}",
            )
        return leave


# --- Academics / Lesson Planning ---
@router.get("/api/enterprise/lessons")
def get_lesson_plans(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        if user["role"] == "ADMIN":
            plans = fetch_all(conn, 'SELECT * FROM "LessonPlan" ORDER BY "createdAt" DESC')
            for p in plans:
                p["teacher"] = get_teacher_with_user(conn, p["teacherId"])
            return plans
        if user["role"] == "TEACHER":
            teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
            if not teacher:
                raise HTTPException(status_code=404, detail="Teacher profile not found")
            return fetch_all(
                conn,
                'SELECT * FROM "LessonPlan" WHERE "teacherId" = ? ORDER BY "createdAt" DESC',
                (teacher["id"],),
            )
        raise HTTPException(status_code=403, detail="Forbidden")


@router.post("/api/enterprise/lessons")
def create_lesson_plan(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "TEACHER":
        raise HTTPException(status_code=403, detail="Only teachers can write plans")

    title = body.get("title")
    content = body.get("content")
    class_name = body.get("className")
    subject_name = body.get("subjectName")
    if not title or not content or not class_name or not subject_name:
        raise HTTPException(status_code=400, detail="Missing parameters")

    with get_db() as conn:
        teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher profile not found")

        pid = gen_id()
        conn.execute(
            'INSERT INTO "LessonPlan" ("id", "teacherId", "title", "content", "className", "subjectName", "createdAt") VALUES (?, ?, ?, ?, ?, ?, ?)',
            (pid, teacher["id"], title, content, class_name, subject_name, now_ms()),
        )
        return fetch_one(conn, 'SELECT * FROM "LessonPlan" WHERE "id" = ?', (pid,))


# --- Operations / Maintenance ---
@router.get("/api/enterprise/maintenance")
def get_maintenance_tickets(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        return fetch_all(conn, 'SELECT * FROM "MaintenanceTicket" ORDER BY "createdAt" DESC')


@router.post("/api/enterprise/maintenance")
def create_maintenance_ticket(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    title = body.get("title")
    description = body.get("description")
    location = body.get("location")
    if not title or not description or not location:
        raise HTTPException(status_code=400, detail="Missing parameters")

    tid = gen_id()
    with get_db() as conn:
        conn.execute(
            'INSERT INTO "MaintenanceTicket" ("id", "title", "description", "status", "location", "createdAt") VALUES (?, ?, ?, ?, ?, ?)',
            (tid, title, description, "PENDING", location, now_ms()),
        )
        log_audit(conn, "CREATE_MAINTENANCE", user["email"], f'Created maintenance ticket: "{title}" at {location}')
        return fetch_one(conn, 'SELECT * FROM "MaintenanceTicket" WHERE "id" = ?', (tid,))


@router.patch("/api/enterprise/maintenance/{ticket_id}")
def update_maintenance_status(ticket_id: str, body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Only admins can review facility tickets")

    status = body.get("status")
    if status not in ("PENDING", "IN_PROGRESS", "RESOLVED"):
        raise HTTPException(status_code=400, detail="Invalid status")

    with get_db() as conn:
        conn.execute('UPDATE "MaintenanceTicket" SET "status" = ? WHERE "id" = ?', (status, ticket_id))
        ticket = fetch_one(conn, 'SELECT * FROM "MaintenanceTicket" WHERE "id" = ?', (ticket_id,))
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        log_audit(
            conn,
            "UPDATE_MAINTENANCE",
            user["email"],
            f'Updated maintenance ticket status to {status.lower()} for "{ticket["title"]}"',
        )
        return ticket


# --- Logistics / Cafeteria ---
@router.get("/api/enterprise/cafeteria")
def get_cafeteria_orders(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        if user["role"] == "ADMIN":
            orders = fetch_all(conn, 'SELECT * FROM "CafeteriaOrder" ORDER BY "orderDate" DESC')
            for o in orders:
                o["student"] = get_student_with_user(conn, o["studentId"])
            return orders
        if user["role"] == "STUDENT":
            student = fetch_one(conn, 'SELECT * FROM "StudentProfile" WHERE "userId" = ?', (user["id"],))
            if not student:
                raise HTTPException(status_code=404, detail="Student profile not found")
            return fetch_all(
                conn,
                'SELECT * FROM "CafeteriaOrder" WHERE "studentId" = ? ORDER BY "orderDate" DESC',
                (student["id"],),
            )
        raise HTTPException(status_code=403, detail="Forbidden")


@router.post("/api/enterprise/cafeteria")
def create_cafeteria_order(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "STUDENT":
        raise HTTPException(status_code=403, detail="Only students can pre-order lunch")

    item_names = body.get("itemNames")
    total_price = body.get("totalPrice")
    if not item_names or total_price is None:
        raise HTTPException(status_code=400, detail="Missing parameters")

    try:
        price_val = float(total_price)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="totalPrice must be numeric")
    if not math.isfinite(price_val) or price_val <= 0:
        raise HTTPException(status_code=400, detail="totalPrice must be positive")

    with get_db() as conn:
        student = fetch_one(conn, 'SELECT * FROM "StudentProfile" WHERE "userId" = ?', (user["id"],))
        if not student:
            raise HTTPException(status_code=404, detail="Student profile not found")

        oid = gen_id()
        conn.execute(
            'INSERT INTO "CafeteriaOrder" ("id", "studentId", "itemNames", "totalPrice", "orderDate", "status") VALUES (?, ?, ?, ?, ?, ?)',
            (oid, student["id"], item_names, price_val, now_ms(), "ORDERED"),
        )
        return fetch_one(conn, 'SELECT * FROM "CafeteriaOrder" WHERE "id" = ?', (oid,))


# --- Community / Events ---
@router.get("/api/enterprise/events")
def get_events(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        return fetch_all(conn, 'SELECT * FROM "Event" ORDER BY "startDate" ASC')


# --- Finance / Expenses ---
@router.get("/api/enterprise/expenses")
def get_expenses(user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Only admins can review ledger expenses")
    with get_db() as conn:
        return fetch_all(conn, 'SELECT * FROM "Expense" ORDER BY "date" DESC')


@router.post("/api/enterprise/expenses")
def create_expense(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Only admins can record expenses")

    amount = body.get("amount")
    category = body.get("category")
    description = body.get("description")
    if amount is None or not category or not description:
        raise HTTPException(status_code=400, detail="Missing parameters")

    try:
        amount_val = float(amount)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Expense amount must be numeric")
    if not math.isfinite(amount_val) or amount_val <= 0:
        raise HTTPException(status_code=400, detail="Expense amount must be positive")

    eid = gen_id()
    with get_db() as conn:
        conn.execute(
            'INSERT INTO "Expense" ("id", "amount", "category", "description", "date") VALUES (?, ?, ?, ?, ?)',
            (eid, amount_val, category, description, now_ms()),
        )
        log_audit(conn, "CREATE_EXPENSE", user["email"], f'Recorded expense of ${amount_val} for {category}: "{description}"')
        return fetch_one(conn, 'SELECT * FROM "Expense" WHERE "id" = ?', (eid,))
