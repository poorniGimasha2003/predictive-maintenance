import time

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from .. import db
from ..security import create_token, current_user
from ..security_hash import verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

# Very small brute-force guard: 5 wrong passwords per email in 5 minutes
_failures: dict[str, list[float]] = {}
WINDOW, MAX_FAILS = 300, 5


class Login(BaseModel):
    email: str
    password: str


@router.post("/login")
def login(body: Login):
    email = body.email.strip().lower()
    now = time.time()
    recent = [t for t in _failures.get(email, []) if now - t < WINDOW]
    if len(recent) >= MAX_FAILS:
        raise HTTPException(429, "Too many attempts. Try again in a few minutes.")

    user = db.get_user_by_email(email)
    if user is None or not verify_password(body.password, user["password_hash"]):
        _failures[email] = recent + [now]
        raise HTTPException(401, "Wrong email or password.")
    if not user["active"]:
        raise HTTPException(403, "This account is switched off. Ask an admin.")

    _failures.pop(email, None)
    return {"access_token": create_token(user), "user": db.public_user(user)}


@router.get("/me")
def me(user=Depends(current_user)):
    return db.public_user(user)
