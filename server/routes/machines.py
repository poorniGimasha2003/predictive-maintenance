import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from .. import machines
from ..security import current_user, require_roles

router = APIRouter(prefix="/machines", tags=["machines"])

# Only supervisors log in, and they can add and change machines.
EDITORS = ("supervisor",)


class ReadingIn(BaseModel):
    type: str = Field(pattern="^[LMH]$")
    air_temp: float = Field(ge=250, le=350)         # kelvin
    process_temp: float = Field(ge=250, le=380)     # kelvin
    rpm: float = Field(ge=0, le=10000)
    torque: float = Field(ge=0, le=300)             # newton metres
    tool_wear: float = Field(ge=0, le=1000)         # minutes


class MachineIn(ReadingIn):
    name: str = Field(min_length=1, max_length=40)


def _guard(call, *args):
    try:
        return call(*args)
    except FileNotFoundError:
        raise HTTPException(503, "The model file is missing. Run: python save_model.py")


@router.get("")
def list_all(
    status: str | None = Query(None, pattern="^(critical|watch|healthy)$"),
    q: str = Query("", max_length=40),
    user=Depends(current_user),
):
    return _guard(machines.list_machines, status, q)


@router.post("", status_code=201)
def add(body: MachineIn, user=Depends(require_roles(*EDITORS))):
    reading = body.model_dump(exclude={"name"})
    try:
        new_id = _guard(machines.create, body.name, reading, user["name"])
    except sqlite3.IntegrityError:
        raise HTTPException(409, "A machine with that name already exists.")
    return machines.get(new_id)


@router.get("/{machine_id}")
def detail(machine_id: int, user=Depends(current_user)):
    found = _guard(machines.get, machine_id)
    if found is None:
        raise HTTPException(404, "Machine not found.")
    return found


@router.put("/{machine_id}")
def change_readings(machine_id: int, body: ReadingIn, user=Depends(require_roles(*EDITORS))):
    if not _guard(machines.update, machine_id, body.model_dump(), user["name"]):
        raise HTTPException(404, "Machine not found.")
    return machines.get(machine_id)


@router.delete("/{machine_id}")
def remove(machine_id: int, user=Depends(require_roles(*EDITORS))):
    if not machines.delete(machine_id):
        raise HTTPException(404, "Machine not found.")
    return {"deleted": machine_id}
