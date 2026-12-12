import json
import math
from typing import Any, Dict

from fastapi import APIRouter, Body, Depends, HTTPException

from app.auth import get_current_user
from app.db import fetch_all, fetch_one, gen_id, get_db, get_teacher_with_user, log_audit, now_ms, parse_date_to_ms

router = APIRouter()


# --- Medical Records ---
@router.get("/api/medical/{student_id}")
def get_medical_record(student_id: str, user: Dict[str, Any] = Depends(get_current_user)):
    role = user.get("role")
    with get_db() as conn:
        if role == "STUDENT":
            student = fetch_one(conn, 'SELECT "id" FROM "StudentProfile" WHERE "userId" = ?', (user["id"],))
            if not student or student["id"] != student_id:
                raise HTTPException(status_code=403, detail="Forbidden: Cannot access another student's medical record")
        elif role == "PARENT":
            parent = fetch_one(conn, 'SELECT "id" FROM "ParentProfile" WHERE "userId" = ?', (user["id"],))
            student = fetch_one(conn, 'SELECT "parentId" FROM "StudentProfile" WHERE "id" = ?', (student_id,))
            if not parent or not student or student.get("parentId") != parent["id"]:
                raise HTTPException(status_code=403, detail="Forbidden: Cannot access this student's medical record")
        elif role not in ("ADMIN", "TEACHER"):
            raise HTTPException(status_code=403, detail="Forbidden")

        record = fetch_one(conn, 'SELECT * FROM "MedicalRecord" WHERE "studentId" = ?', (student_id,))
        if not record:
            return {
                "studentId": student_id,
                "allergies": "None reported",
                "medicalHistory": "No chronic condition registry",
                "immunizationChecks": json.dumps(
                    {
                        "MMR": "CHECKED",
                        "DTaP": "CHECKED",
                        "Polio": "CHECKED",
                        "HepB": "CHECKED",
                        "Varicella": "PENDING",
                    }
                ),
            }
        return record


@router.post("/api/medical")
def save_medical_record(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") not in ("ADMIN", "TEACHER"):
        raise HTTPException(status_code=403, detail="Only authorized staff can update medical records")

    raw_student_id = body.get("studentId")
    student_id = raw_student_id.strip() if isinstance(raw_student_id, str) else ""
    if not student_id:
        raise HTTPException(status_code=400, detail="studentId is required")

    raw_allergies = body.get("allergies")
    if raw_allergies is not None and not isinstance(raw_allergies, str):
        raise HTTPException(status_code=400, detail="allergies must be a string")
    allergies = raw_allergies.strip() if isinstance(raw_allergies, str) and raw_allergies.strip() else "None reported"

    raw_history = body.get("medicalHistory")
    if raw_history is not None and not isinstance(raw_history, str):
        raise HTTPException(status_code=400, detail="medicalHistory must be a string")
    history = raw_history.strip() if isinstance(raw_history, str) and raw_history.strip() else "No chronic condition registry"

    raw_imm = body.get("immunizationChecks")
    if raw_imm is None:
        imm = "{}"
    elif isinstance(raw_imm, dict):
        imm = json.dumps(raw_imm)
    elif isinstance(raw_imm, str):
        try:
            json.loads(raw_imm)
        except ValueError:
            raise HTTPException(status_code=400, detail="immunizationChecks must be valid JSON")
        imm = raw_imm
    else:
        raise HTTPException(status_code=400, detail="immunizationChecks must be a JSON string or object")

    with get_db() as conn:
        student = fetch_one(conn, 'SELECT "id" FROM "StudentProfile" WHERE "id" = ?', (student_id,))
        if not student:
            raise HTTPException(status_code=404, detail="Student profile not found")

        existing = fetch_one(conn, 'SELECT "id" FROM "MedicalRecord" WHERE "studentId" = ?', (student_id,))
        if existing:
            conn.execute(
                'UPDATE "MedicalRecord" SET "allergies" = ?, "medicalHistory" = ?, "immunizationChecks" = ?, "updatedAt" = ? WHERE "studentId" = ?',
                (allergies, history, imm, now_ms(), student_id),
            )
        else:
            conn.execute(
                'INSERT INTO "MedicalRecord" ("id", "studentId", "allergies", "medicalHistory", "immunizationChecks", "updatedAt") VALUES (?, ?, ?, ?, ?, ?)',
                (gen_id(), student_id, allergies, history, imm, now_ms()),
            )
        record = fetch_one(conn, 'SELECT * FROM "MedicalRecord" WHERE "studentId" = ?', (student_id,))
        return {"success": True, "record": record}


# --- Resource Requisitions ---
@router.get("/api/logistics/requisitions")
def get_requisitions(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        if user["role"] == "ADMIN":
            items = fetch_all(conn, 'SELECT * FROM "ResourceRequisition" ORDER BY "createdAt" DESC')
            for r in items:
                r["teacher"] = get_teacher_with_user(conn, r["teacherId"])
            return items
        if user["role"] == "TEACHER":
            teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
            if not teacher:
                raise HTTPException(status_code=404, detail="Teacher profile not found")
            return fetch_all(
                conn,
                'SELECT * FROM "ResourceRequisition" WHERE "teacherId" = ? ORDER BY "createdAt" DESC',
                (teacher["id"],),
            )
        raise HTTPException(status_code=403, detail="Access denied")


@router.post("/api/logistics/requisitions")
def create_requisition(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "TEACHER":
        raise HTTPException(status_code=403, detail="Only teachers can file requisitions")

    raw_item = body.get("itemName")
    item_name = raw_item.strip() if isinstance(raw_item, str) else ""
    quantity = body.get("quantity")
    est_cost = body.get("estimatedCost")
    if not item_name or quantity is None or est_cost is None:
        raise HTTPException(status_code=400, detail="itemName, quantity and estimatedCost are required")

    if isinstance(quantity, bool) or isinstance(est_cost, bool):
        raise HTTPException(status_code=400, detail="quantity must be an integer and estimatedCost must be numeric")

    try:
        qty_val = int(quantity)
        cost_val = float(est_cost)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="quantity must be an integer and estimatedCost must be numeric")
    if qty_val <= 0 or not math.isfinite(cost_val) or cost_val <= 0:
        raise HTTPException(status_code=400, detail="quantity and estimatedCost must be positive")

    with get_db() as conn:
        teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher profile not found")

        rid = gen_id()
        conn.execute(
            'INSERT INTO "ResourceRequisition" ("id", "teacherId", "itemName", "quantity", "estimatedCost", "status", "createdAt") VALUES (?, ?, ?, ?, ?, ?, ?)',
            (rid, teacher["id"], item_name, qty_val, cost_val, "PENDING", now_ms()),
        )
        req_rec = fetch_one(conn, 'SELECT * FROM "ResourceRequisition" WHERE "id" = ?', (rid,))
        return {"success": True, "requisition": req_rec}


@router.patch("/api/logistics/requisitions/{req_id}")
def update_requisition_status(req_id: str, body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Only administrators can update status")

    status = body.get("status")
    if status not in ("APPROVED", "REJECTED"):
        raise HTTPException(status_code=400, detail="Invalid status parameter")

    with get_db() as conn:
        conn.execute('UPDATE "ResourceRequisition" SET "status" = ? WHERE "id" = ?', (status, req_id))
        rec = fetch_one(conn, 'SELECT * FROM "ResourceRequisition" WHERE "id" = ?', (req_id,))
        if not rec:
            raise HTTPException(status_code=404, detail="Requisition not found")
        return {"success": True, "requisition": rec}


# --- Faculty Development Credits ---
@router.get("/api/faculty/development/{teacher_id}")
def get_development_credits(teacher_id: str, user: Dict[str, Any] = Depends(get_current_user)):
    role = user.get("role")
    if role not in ("ADMIN", "TEACHER"):
        raise HTTPException(status_code=403, detail="Forbidden: Faculty or admin access required")

    with get_db() as conn:
        if role == "TEACHER":
            teacher = fetch_one(conn, 'SELECT "id" FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
            if not teacher or teacher["id"] != teacher_id:
                raise HTTPException(status_code=403, detail="Forbidden: Cannot view another teacher's credits")
        courses = fetch_all(conn, 'SELECT * FROM "ProfessionalDevelopment" WHERE "teacherId" = ?', (teacher_id,))
        total_credits = sum(c["creditsEarned"] for c in courses)
        return {"courses": courses, "totalCredits": total_credits}


@router.post("/api/faculty/development")
def add_development_credit(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "TEACHER":
        raise HTTPException(status_code=403, detail="Only teachers can log credentials")

    raw_title = body.get("courseTitle")
    title = raw_title.strip() if isinstance(raw_title, str) else ""
    credits_earned = body.get("creditsEarned")
    completion_date = body.get("completionDate")
    if not title or credits_earned is None or not completion_date or isinstance(completion_date, bool):
        raise HTTPException(status_code=400, detail="courseTitle, creditsEarned, and completionDate are required")

    if isinstance(credits_earned, bool):
        raise HTTPException(status_code=400, detail="creditsEarned must be an integer")

    try:
        credits_val = int(credits_earned)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="creditsEarned must be an integer")
    if credits_val <= 0:
        raise HTTPException(status_code=400, detail="creditsEarned must be positive")

    with get_db() as conn:
        teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher profile not found")

        cid = gen_id()
        conn.execute(
            'INSERT INTO "ProfessionalDevelopment" ("id", "teacherId", "courseTitle", "creditsEarned", "completionDate", "status") VALUES (?, ?, ?, ?, ?, ?)',
            (cid, teacher["id"], title, credits_val, parse_date_to_ms(completion_date), body.get("status") or "COMPLETED"),
        )
        course = fetch_one(conn, 'SELECT * FROM "ProfessionalDevelopment" WHERE "id" = ?', (cid,))
        return {"success": True, "course": course}


# --- Dynamic RBAC Matrix ---
@router.get("/api/security/rbac")
def get_rbac_policies(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        policies = fetch_all(conn, 'SELECT * FROM "RbacPolicy"')
        if not policies:
            defaults = [
                ("ADMIN", "ACADEMICS", 1, 1),
                ("ADMIN", "FINANCE", 1, 1),
                ("ADMIN", "OPERATIONS", 1, 1),
                ("ADMIN", "HEALTH", 1, 1),
                ("TEACHER", "ACADEMICS", 1, 1),
                ("TEACHER", "FINANCE", 1, 0),
                ("TEACHER", "OPERATIONS", 1, 0),
                ("TEACHER", "HEALTH", 1, 0),
                ("STUDENT", "ACADEMICS", 1, 0),
                ("STUDENT", "FINANCE", 0, 0),
                ("STUDENT", "OPERATIONS", 0, 0),
                ("STUDENT", "HEALTH", 1, 0),
                ("PARENT", "ACADEMICS", 1, 0),
                ("PARENT", "FINANCE", 1, 0),
                ("PARENT", "OPERATIONS", 0, 0),
                ("PARENT", "HEALTH", 1, 0),
            ]
            for role, resource, cr, cw in defaults:
                conn.execute(
                    'INSERT INTO "RbacPolicy" ("id", "role", "resource", "canRead", "canWrite") VALUES (?, ?, ?, ?, ?)',
                    (gen_id(), role, resource, cr, cw),
                )
            policies = fetch_all(conn, 'SELECT * FROM "RbacPolicy"')
        return policies


@router.post("/api/security/rbac")
def update_rbac_policies(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Only administrators can update access control rules")

    policies = body.get("policies")
    if not isinstance(policies, list):
        raise HTTPException(status_code=400, detail="policies array is required")

    for p in policies:
        if not isinstance(p, dict) or not p.get("id"):
            raise HTTPException(status_code=400, detail="Each policy entry must be an object with an id")

    with get_db() as conn:
        for p in policies:
            cur = conn.execute(
                'UPDATE "RbacPolicy" SET "canRead" = ?, "canWrite" = ? WHERE "id" = ?',
                (1 if p.get("canRead") else 0, 1 if p.get("canWrite") else 0, p["id"]),
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail=f"RBAC policy not found: {p['id']}")
        log_audit(conn, "UPDATE_RBAC_POLICY", user.get("email") or "ADMIN", f"Updated {len(policies)} RBAC policy rules")
        updated = fetch_all(conn, 'SELECT * FROM "RbacPolicy"')
        return {"success": True, "policies": updated}
