"""Login tokens (JWT) and role checks."""
import time

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import config, db

bearer = HTTPBearer(auto_error=False)


def create_token(user) -> str:
    payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "exp": int(time.time()) + config.TOKEN_HOURS * 3600,
    }
    return jwt.encode(payload, config.jwt_secret(), algorithm="HS256")


def current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    if creds is None:
        raise HTTPException(401, "Please sign in.")
    try:
        data = jwt.decode(creds.credentials, config.jwt_secret(), algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Your session expired. Please sign in again.")
    user = db.get_user(int(data["sub"]))
    if user is None or not user["active"]:
        raise HTTPException(401, "This account is not active.")
    return user


def require_roles(*roles):
    """Dependency that only lets the listed roles through."""

    def checker(user=Depends(current_user)):
        if user["role"] not in roles:
            raise HTTPException(403, "You don't have access to this.")
        return user

    return checker
