import re
import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .. import db
from ..security import require_roles

router = APIRouter(prefix="/users", tags=["users"])
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class NewUser(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str
    password: str = Field(min_length=8, max_length=72)


class UserChange(BaseModel):
    active: bool | None = None
    password: str | None = Field(default=None, min_length=8, max_length=72)


@router.get("")
def list_users(user=Depends(require_roles("supervisor"))):
    return [db.public_user(u) for u in db.list_users()]


@router.post("", status_code=201)
def create_user(body: NewUser, user=Depends(require_roles("supervisor"))):
    if not EMAIL.match(body.email.strip()):
        raise HTTPException(400, "Enter a valid email address.")
    try:
        new_id = db.create_user(body.name, body.email, body.password, "supervisor")
    except sqlite3.IntegrityError:
        raise HTTPException(409, "That email already has an account.")
    return db.public_user(db.get_user(new_id))


@router.patch("/{user_id}")
def change_user(user_id: int, body: UserChange, me=Depends(require_roles("supervisor"))):
    target = db.get_user(user_id)
    if target is None:
        raise HTTPException(404, "User not found.")
    if user_id == me["id"] and body.active is False:
        raise HTTPException(400, "You can't switch off your own account.")
    db.update_user(user_id, active=body.active, password=body.password)
    return db.public_user(db.get_user(user_id))
