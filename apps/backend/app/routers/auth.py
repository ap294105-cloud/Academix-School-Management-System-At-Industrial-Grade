from typing import Any, Dict, Optional

from fastapi import APIRouter, Body, Depends, HTTPException

from app.auth import create_access_token, get_current_user, verify_password
from app.db import fetch_all, fetch_one, get_db, log_audit

router = APIRouter()


def _get_profile_id(conn, user_id: str, role: str) -> Optional[str]:
    if role == "TEACHER":
        row = fetch_one(conn, 'SELECT "id" FROM "TeacherProfile" WHERE "userId" = ?', (user_id,))
        return row["id"] if row else None
    if role == "STUDENT":
        row = fetch_one(conn, 'SELECT "id" FROM "StudentProfile" WHERE "userId" = ?', (user_id,))
        return row["id"] if row else None
    if role == "PARENT":
        row = fetch_one(conn, 'SELECT "id" FROM "ParentProfile" WHERE "userId" = ?', (user_id,))
        return row["id"] if row else None
    return None


@router.post("/api/auth/login")
def login(body: Dict[str, Any] = Body(...)):
    raw_email = body.get("email")
    password = body.get("password")

    if not isinstance(raw_email, str) or not isinstance(password, str):
        raise HTTPException(status_code=400, detail="Email and password are required")

    email = raw_email.strip()
    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password are required")

    with get_db() as conn:
        user = fetch_one(conn, 'SELECT * FROM "User" WHERE LOWER("email") = LOWER(?)', (email,))
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        if not verify_password(password, user["passwordHash"]):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        payload = {
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"],
        }
        token = create_access_token(payload)
        profile_id = _get_profile_id(conn, user["id"], user["role"])

        log_audit(conn, "USER_LOGIN", user["email"], f"Successful login for role {user['role']}")

        return {
            "token": token,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "role": user["role"],
                "profileId": profile_id,
            },
        }


@router.get("/api/auth/me")
def get_me(current_user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        user = fetch_one(conn, 'SELECT * FROM "User" WHERE "id" = ?', (current_user["id"],))
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        profile_id = _get_profile_id(conn, user["id"], user["role"])
        return {
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "role": user["role"],
                "profileId": profile_id,
            }
        }


@router.get("/api/notifications")
def get_notifications(current_user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        return fetch_all(
            conn,
            'SELECT * FROM "Notification" WHERE "userId" = ? ORDER BY "createdAt" DESC LIMIT 10',
            (current_user["id"],),
        )


@router.post("/api/notifications/{notif_id}/read")
def mark_notification_read(notif_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        notif = fetch_one(
            conn,
            'SELECT * FROM "Notification" WHERE "id" = ? AND "userId" = ?',
            (notif_id, current_user["id"]),
        )
        if not notif:
            raise HTTPException(status_code=404, detail="Notification not found")
        conn.execute(
            'UPDATE "Notification" SET "isRead" = 1 WHERE "id" = ? AND "userId" = ?',
            (notif_id, current_user["id"]),
        )
        notif["isRead"] = True
        return notif
