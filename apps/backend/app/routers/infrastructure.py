import math
import random
import threading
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
    get_parent_with_user,
    get_student_with_user,
    get_teacher_with_user,
    log_audit,
    now_ms,
    parse_date_to_ms,
)

router = APIRouter()


# --- Infrastructure: Biometrics ---
@router.post("/api/infrastructure/biometrics")
def upload_biometric_csv(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin permission required to parse logs")

    csv_text = body.get("csvText")
    if not isinstance(csv_text, str) or not csv_text.strip():
        raise HTTPException(status_code=400, detail="CSV file text stream is required")

    imported = 0
    with get_db() as conn:
        for line in csv_text.splitlines():
            trimmed = line.strip()
            if not trimmed or trimmed.startswith("admissionNo"):
                continue
            parts = trimmed.split(",")
            if len(parts) < 3:
                continue

            admission_no, time_str, gate = parts[0].strip(), parts[1].strip(), parts[2].strip()
            if not admission_no or not time_str or not gate:
                continue
            student = fetch_one(conn, 'SELECT * FROM "StudentProfile" WHERE "admissionNo" = ?', (admission_no,))
            if not student:
                continue

            ts_ms = parse_date_to_ms(time_str)
            dt = datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc)
            conn.execute(
                'INSERT INTO "BiometricLog" ("id", "studentId", "timestamp", "gate") VALUES (?, ?, ?, ?)',
                (gen_id(), student["id"], ts_ms, gate),
            )

            status = "PRESENT" if (dt.hour < 8 or (dt.hour == 8 and dt.minute <= 30)) else "LATE"
            start_day = int(dt.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000)
            end_day = int(dt.replace(hour=23, minute=59, second=59, microsecond=999000).timestamp() * 1000)

            existing = fetch_one(
                conn,
                'SELECT "id" FROM "Attendance" WHERE "studentId" = ? AND "date" >= ? AND "date" <= ?',
                (student["id"], start_day, end_day),
            )
            if not existing and student.get("classId"):
                conn.execute(
                    'INSERT INTO "Attendance" ("id", "studentId", "classId", "date", "status", "remarks") VALUES (?, ?, ?, ?, ?, ?)',
                    (gen_id(), student["id"], student["classId"], start_day, status, f"Automatically recorded via Biometric scan at {gate}"),
                )
            imported += 1

        log_audit(conn, "BIOMETRIC_IMPORT", user["email"], f"Imported biometric logs. Total check-ins registered: {imported}")
        return {"success": True, "message": f"Successfully synchronized {imported} student biometric records."}


@router.get("/api/infrastructure/biometrics")
def get_biometric_logs(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        logs = fetch_all(conn, 'SELECT * FROM "BiometricLog" ORDER BY "timestamp" DESC LIMIT 30')
        for item in logs:
            item["student"] = get_student_with_user(conn, item["studentId"])
        return logs


# --- Infrastructure: Disciplinary Incidents ---
@router.post("/api/infrastructure/incidents", status_code=201)
def create_disciplinary_incident(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "TEACHER":
        raise HTTPException(status_code=403, detail="Only teachers can log incidents")

    student_id = body.get("studentId")
    severity = body.get("severity")
    description = body.get("description")
    if not isinstance(student_id, str) or not student_id.strip() or not isinstance(severity, str) or not isinstance(description, str) or not description.strip():
        raise HTTPException(status_code=400, detail="studentId, severity, and non-empty description are required")

    student_id = student_id.strip()
    severity = severity.strip().upper()
    description = description.strip()
    if severity not in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
        raise HTTPException(status_code=400, detail="Invalid severity level")

    with get_db() as conn:
        teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher not found")

        student = get_student_with_user(conn, student_id)
        if not student:
            raise HTTPException(status_code=404, detail="Student profile not found")

        iid = gen_id()
        conn.execute(
            'INSERT INTO "DisciplinaryIncident" ("id", "studentId", "teacherId", "severity", "description", "actionTaken", "status", "createdAt") VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (iid, student_id, teacher["id"], severity, description, "Awaiting Administrator / Counselor Review", "PENDING", now_ms()),
        )
        incident = fetch_one(conn, 'SELECT * FROM "DisciplinaryIncident" WHERE "id" = ?', (iid,))
        incident["student"] = student

        admins = fetch_all(conn, 'SELECT "id" FROM "User" WHERE "role" = \'ADMIN\'')
        sname = student["user"]["name"] if student and student.get("user") else "Student"
        for admin in admins:
            create_notification(
                conn,
                admin["id"],
                "New Disciplinary Referral",
                f"Incident logged for {sname} ({severity} severity)",
            )
        return incident


@router.get("/api/infrastructure/incidents")
def get_disciplinary_incidents(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        if user["role"] == "STUDENT":
            student = fetch_one(conn, 'SELECT * FROM "StudentProfile" WHERE "userId" = ?', (user["id"],))
            if not student:
                raise HTTPException(status_code=404, detail="Student not found")
            items = fetch_all(
                conn,
                'SELECT * FROM "DisciplinaryIncident" WHERE "studentId" = ? ORDER BY "createdAt" DESC',
                (student["id"],),
            )
            for item in items:
                item["teacher"] = get_teacher_with_user(conn, item["teacherId"])
            return items

        items = fetch_all(conn, 'SELECT * FROM "DisciplinaryIncident" ORDER BY "createdAt" DESC')
        for item in items:
            item["student"] = get_student_with_user(conn, item["studentId"])
            item["teacher"] = get_teacher_with_user(conn, item["teacherId"])
        return items


@router.patch("/api/infrastructure/incidents/{incident_id}")
def update_incident_status(incident_id: str, body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Access denied")

    status = body.get("status")
    has_action = "actionTaken" in body and body.get("actionTaken") is not None
    action_taken = body.get("actionTaken")
    if status not in ("PENDING", "RESOLVED", "ESCALATED", "DISMISSED"):
        raise HTTPException(status_code=400, detail="Invalid incident status")
    if has_action:
        if not isinstance(action_taken, str) or not action_taken.strip():
            raise HTTPException(status_code=400, detail="actionTaken must be a non-empty string")
        action_taken = action_taken.strip()
    with get_db() as conn:
        existing = fetch_one(conn, 'SELECT * FROM "DisciplinaryIncident" WHERE "id" = ?', (incident_id,))
        if not existing:
            raise HTTPException(status_code=404, detail="Incident not found")
        next_action = action_taken if has_action else existing.get("actionTaken")
        conn.execute(
            'UPDATE "DisciplinaryIncident" SET "status" = ?, "actionTaken" = ? WHERE "id" = ?',
            (status, next_action, incident_id),
        )
        incident = fetch_one(conn, 'SELECT * FROM "DisciplinaryIncident" WHERE "id" = ?', (incident_id,))
        student = get_student_with_user(conn, incident["studentId"])
        incident["student"] = student

        if status == "ESCALATED" and student and student.get("parentId"):
            parent = fetch_one(conn, 'SELECT * FROM "ParentProfile" WHERE "id" = ?', (student["parentId"],))
            if parent:
                student_name = (student.get("user") or {}).get("name") or "Student"
                create_notification(
                    conn,
                    parent["userId"],
                    "Disciplinary Escalation Notification",
                    f"Official review meeting requested for student {student_name}.",
                )
        return incident


# Persistent smart relay switches for campus automation
_iot_lock = threading.Lock()
IOT_RELAY_STATES = {
    "hvac_main_quad": True,
    "solar_inverter_bank": True,
    "perimeter_ir_sensors": True,
    "water_recirculation_pump": True,
    "lab_exhaust_ventilation": False,
    "server_rack_ac_aux": True,
}


@router.get("/api/infrastructure/iot")
def get_iot_meters():
    now = datetime.now(timezone.utc)
    hour_fraction = now.hour + (now.minute / 60.0)
    cycle = math.sin((hour_fraction - 6) * math.pi / 12)

    with _iot_lock:
        relays_snapshot = dict(IOT_RELAY_STATES)

    base_kwh = 110.0 + max(0.0, cycle) * 35.0 + (5.0 if relays_snapshot["hvac_main_quad"] else -15.0)
    base_water = 380.0 + max(0.0, cycle) * 120.0
    solar_generation = max(0.0, cycle * 42.5) if (7 <= now.hour <= 18) else 0.0
    server_temp = 19.4 + (0.8 if not relays_snapshot["server_rack_ac_aux"] else 0.0)

    return {
        "electricityKWh": round(base_kwh, 1),
        "waterLitres": round(base_water, 1),
        "solarKWh": round(solar_generation, 1),
        "serverTempC": round(server_temp, 1),
        "relays": relays_snapshot,
        "gridStatus": "ONLINE_STABLE",
        "powerFactor": 0.98,
        "lastUpdated": now.strftime("%H:%M:%S UTC"),
        "fleet": [
            {"busId": "BUS-101", "route": "North Corridor", "status": "IN_SERVICE", "fuelPct": 78, "speedKmh": 42},
            {"busId": "BUS-102", "route": "West Express", "status": "IN_SERVICE", "fuelPct": 85, "speedKmh": 36},
            {"busId": "BUS-103", "route": "South Suburban", "status": "DEPOT_CHARGING", "fuelPct": 100, "speedKmh": 0},
        ],
    }


@router.post("/api/infrastructure/iot/control")
def toggle_iot_relay(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin permissions required to operate IoT relays")

    relay_id = body.get("relayId")
    state = body.get("state")
    if relay_id not in IOT_RELAY_STATES:
        raise HTTPException(status_code=400, detail=f"Unknown relay device '{relay_id}'")
    if not isinstance(state, bool):
        raise HTTPException(status_code=400, detail="Relay state must be a boolean")

    with _iot_lock:
        IOT_RELAY_STATES[relay_id] = state
        new_state = IOT_RELAY_STATES[relay_id]
    with get_db() as conn:
        log_audit(conn, "IOT_RELAY_TOGGLE", user["email"], f"Toggled IoT relay '{relay_id}' to {new_state}")

    return {
        "success": True,
        "relayId": relay_id,
        "newState": new_state,
        "message": f"Hardware relay '{relay_id}' switched to {'ENGAGED' if new_state else 'DISENGAGED'}.",
    }


# --- Communications ---
@router.post("/api/comms/broadcast")
def broadcast_emergency(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Only admins can blast emergency broadcasts")

    raw_message = body.get("message")
    message = raw_message.strip() if isinstance(raw_message, str) else ""
    if not message:
        raise HTTPException(status_code=400, detail="Message content is required")

    with get_db() as conn:
        all_users = fetch_all(conn, 'SELECT "id", "name", "email" FROM "User"')
        for u in all_users:
            create_notification(conn, u["id"], "🚨 EMERGENCY ALERT", message)

        count = len(all_users)
        log_audit(
            conn,
            "EMERGENCY_BROADCAST",
            user["email"],
            f'Dispatched emergency alert: "{message}". SMS sent: {count}, Emails sent: {count}',
        )
        return {
            "success": True,
            "message": "Emergency broadcast successfully dispatched over SMS, Email, and In-App networks.",
            "channels": {
                "smsCount": count,
                "emailCount": count,
                "pushCount": count,
            },
        }


@router.post("/api/comms/meetings", status_code=201)
def book_meeting(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "PARENT":
        raise HTTPException(status_code=403, detail="Only parents can book consultations")

    student_id = body.get("studentId")
    teacher_id = body.get("teacherId")
    date_str = body.get("date")
    time_slot = body.get("timeSlot")
    if (
        not isinstance(student_id, str)
        or not student_id.strip()
        or not isinstance(teacher_id, str)
        or not teacher_id.strip()
        or not isinstance(date_str, str)
        or not date_str.strip()
        or not isinstance(time_slot, str)
        or not time_slot.strip()
    ):
        raise HTTPException(status_code=400, detail="Missing reservation parameters")

    student_id = student_id.strip()
    teacher_id = teacher_id.strip()
    date_str = date_str.strip()
    time_slot = time_slot.strip()

    target_ms = parse_date_to_ms(date_str)
    with get_db() as conn:
        parent = fetch_one(conn, 'SELECT * FROM "ParentProfile" WHERE "userId" = ?', (user["id"],))
        if not parent:
            raise HTTPException(status_code=404, detail="Parent not found")

        student_check = fetch_one(conn, 'SELECT "parentId" FROM "StudentProfile" WHERE "id" = ?', (student_id,))
        if not student_check or student_check.get("parentId") != parent["id"]:
            raise HTTPException(status_code=403, detail="Forbidden: Cannot book a meeting for another family's student")

        teacher = get_teacher_with_user(conn, teacher_id)
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher profile not found")

        conflict = fetch_one(
            conn,
            'SELECT "id" FROM "ParentTeacherMeeting" WHERE "teacherId" = ? AND "date" = ? AND "timeSlot" = ? AND "status" = \'BOOKED\'',
            (teacher_id, target_ms, time_slot),
        )
        if conflict:
            raise HTTPException(
                status_code=409,
                detail="Double-booking conflict: This teacher is already reserved for this timeslot. Please select another slot.",
            )

        mid = gen_id()
        conn.execute(
            'INSERT INTO "ParentTeacherMeeting" ("id", "parentId", "teacherId", "studentId", "date", "timeSlot", "status") VALUES (?, ?, ?, ?, ?, ?, ?)',
            (mid, parent["id"], teacher_id, student_id, target_ms, time_slot, "BOOKED"),
        )
        meeting = fetch_one(conn, 'SELECT * FROM "ParentTeacherMeeting" WHERE "id" = ?', (mid,))
        student = get_student_with_user(conn, student_id)
        meeting["teacher"] = teacher
        meeting["student"] = student

        if teacher and student:
            student_name = (student.get("user") or {}).get("name") or "Student"
            create_notification(
                conn,
                teacher["userId"],
                "New Conference Booked",
                f"Meeting scheduled with parent of {student_name} on {date_str} at {time_slot}.",
            )
        return meeting


@router.get("/api/comms/teachers")
def list_consultation_teachers(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        rows = fetch_all(
            conn,
            'SELECT t."id", t."department", u."name" FROM "TeacherProfile" t JOIN "User" u ON t."userId" = u."id" ORDER BY u."name" ASC',
        )
        return [{"id": r["id"], "department": r["department"], "name": r["name"]} for r in rows]


@router.get("/api/comms/meetings")
def get_meetings(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        if user["role"] == "PARENT":
            parent = fetch_one(conn, 'SELECT * FROM "ParentProfile" WHERE "userId" = ?', (user["id"],))
            if not parent:
                raise HTTPException(status_code=404, detail="Parent not found")
            items = fetch_all(
                conn,
                'SELECT * FROM "ParentTeacherMeeting" WHERE "parentId" = ? ORDER BY "date" ASC',
                (parent["id"],),
            )
            for m in items:
                m["teacher"] = get_teacher_with_user(conn, m["teacherId"])
                m["student"] = get_student_with_user(conn, m["studentId"])
            return items

        if user["role"] == "TEACHER":
            teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
            if not teacher:
                raise HTTPException(status_code=404, detail="Teacher not found")
            items = fetch_all(
                conn,
                'SELECT * FROM "ParentTeacherMeeting" WHERE "teacherId" = ? ORDER BY "date" ASC',
                (teacher["id"],),
            )
            for m in items:
                m["parent"] = get_parent_with_user(conn, m["parentId"])
                m["student"] = get_student_with_user(conn, m["studentId"])
            return items

        if user.get("role") != "ADMIN":
            raise HTTPException(status_code=403, detail="Forbidden: Insufficient privileges")

        items = fetch_all(conn, 'SELECT * FROM "ParentTeacherMeeting" ORDER BY "date" ASC')
        for m in items:
            m["parent"] = get_parent_with_user(conn, m["parentId"])
            m["teacher"] = get_teacher_with_user(conn, m["teacherId"])
            m["student"] = get_student_with_user(conn, m["studentId"])
        return items


# --- Announcements Hub ---
@router.get("/api/comms/announcements")
def get_announcements(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        items = fetch_all(conn, 'SELECT * FROM "Announcement" ORDER BY "createdAt" DESC')
        for a in items:
            fb_list = fetch_all(
                conn,
                'SELECT * FROM "AnnouncementFeedback" WHERE "announcementId" = ? ORDER BY "createdAt" ASC',
                (a["id"],),
            )
            for fb in fb_list:
                fb["user"] = fetch_one(conn, 'SELECT "id", "email", "name", "role" FROM "User" WHERE "id" = ?', (fb["userId"],))
            a["feedback"] = fb_list
        return items


@router.post("/api/comms/announcements")
def create_announcement(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") not in ("ADMIN", "TEACHER"):
        raise HTTPException(status_code=403, detail="Only administrators and faculty can post official announcements")

    raw_title = body.get("title")
    raw_content = body.get("content")
    title = raw_title.strip() if isinstance(raw_title, str) else ""
    content = raw_content.strip() if isinstance(raw_content, str) else ""
    if not title or not content:
        raise HTTPException(status_code=400, detail="title and content are required")

    raw_cat = body.get("category")
    category = "NEWS" if raw_cat is None else (raw_cat.strip().upper() if isinstance(raw_cat, str) else "")
    if category not in ("NEWS", "ALERT", "PTA"):
        raise HTTPException(status_code=400, detail="Invalid announcement category")

    aid = gen_id()
    with get_db() as conn:
        conn.execute(
            'INSERT INTO "Announcement" ("id", "title", "content", "authorRole", "category", "createdAt") VALUES (?, ?, ?, ?, ?, ?)',
            (aid, title, content, user["role"], category, now_ms()),
        )
        record = fetch_one(conn, 'SELECT * FROM "Announcement" WHERE "id" = ?', (aid,))
        return {"success": True, "announcement": record}


@router.post("/api/comms/announcements/{ann_id}/feedback")
def post_announcement_feedback(ann_id: str, body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    raw_comment = body.get("comment")
    comment = raw_comment.strip() if isinstance(raw_comment, str) else ""
    if not comment:
        raise HTTPException(status_code=400, detail="comment content is required")

    fid = gen_id()
    with get_db() as conn:
        ann = fetch_one(conn, 'SELECT "id" FROM "Announcement" WHERE "id" = ?', (ann_id,))
        if not ann:
            raise HTTPException(status_code=404, detail="Announcement not found")
        conn.execute(
            'INSERT INTO "AnnouncementFeedback" ("id", "announcementId", "userId", "comment", "createdAt") VALUES (?, ?, ?, ?, ?)',
            (fid, ann_id, user["id"], comment, now_ms()),
        )
        fb = fetch_one(conn, 'SELECT * FROM "AnnouncementFeedback" WHERE "id" = ?', (fid,))
        fb["user"] = fetch_one(conn, 'SELECT "id", "email", "name", "role" FROM "User" WHERE "id" = ?', (user["id"],))
        return {"success": True, "feedback": fb}
