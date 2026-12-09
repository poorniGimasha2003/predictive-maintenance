from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .. import machines, rag
from ..security import current_user

router = APIRouter(tags=["assistant"])


class Question(BaseModel):
    question: str = Field(min_length=2, max_length=500)
    machine_id: int | None = None


def _machine_context(machine_id):
    """Text describing the machine for the assistant, and the flagged issues to search the manuals for."""
    found = machines.get(machine_id)
    if found is None:
        return "", ""
    r, d = found["readings"], found["derived"]
    issues = "\n".join(
        f"- {x['title']}: {x['detail']} Recommended action: {x['action']}" for x in found["reasons"]
    ) or "- none"
    context = (
        f"Machine {found['name']} (product type {found['type']}). Risk: {found['status_label']}. "
        f"Torque {r['torque']} Nm, speed {r['rpm']:g} rpm, tool wear {r['tool_wear']:g} min, "
        f"temperature gap {d['temp_gap']} K, power {d['power_w']} W.\nFlagged problems:\n{issues}"
    )
    return context, " ".join(x["title"] for x in found["reasons"])


@router.post("/chat")
def chat(body: Question, user=Depends(current_user)):
    try:
        context, hint = _machine_context(body.machine_id) if body.machine_id is not None else ("", "")
    except FileNotFoundError:
        context, hint = "", ""  # the model isn't ready: still answer from the manuals
    try:
        return rag.answer(body.question.strip(), context, hint)
    except rag.LLMUnavailable as e:
        raise HTTPException(503, str(e))
