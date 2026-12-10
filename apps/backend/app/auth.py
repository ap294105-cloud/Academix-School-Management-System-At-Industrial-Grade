import os
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List

import bcrypt
import jwt
from fastapi import Depends, HTTPException, Request

JWT_SECRET = os.environ.get("JWT_SECRET", "super-secret-key-industrial-grade-sms-12345")
JWT_ALGORITHM = "HS256"


def verify_password(plain_password: str, password_hash: str) -> bool:
    if not isinstance(plain_password, str) or not isinstance(password_hash, str) or not plain_password or not password_hash:
        return False
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def create_access_token(payload: Dict[str, Any], expires_days: int = 1) -> str:
    if expires_days <= 0:
        raise ValueError("expires_days must be positive")
    to_encode = payload.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=expires_days)
    to_encode["exp"] = expire
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(request: Request) -> Dict[str, Any]:
    auth_header = request.headers.get("authorization") or request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=401, detail="Unauthorized: No token provided")

    parts = auth_header.strip().split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid authorization header")

    token = parts[1].strip()
    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if not isinstance(decoded, dict) or not decoded.get("id"):
            raise HTTPException(status_code=403, detail="Forbidden: Invalid token payload")
        return decoded
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid or expired token")


def require_roles(roles: List[str]) -> Callable:
    def dependency(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        if user.get("role") not in roles:
            raise HTTPException(status_code=403, detail="Forbidden: Insufficient privileges")
        return user

    return dependency
