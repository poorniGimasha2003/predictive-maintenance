"""Predictive Maintenance API. Run with:  uvicorn api:app --reload"""
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from server import db, predictor
from server.routes import auth, chat, machines, manuals, users
from server.security import current_user


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    if db.user_count() == 0:
        print("No users yet. Create the first account with:  python create_user.py")
    yield


app = FastAPI(title="Predictive Maintenance API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(machines.router)
app.include_router(chat.router)
app.include_router(manuals.router)
app.include_router(users.router)


class Reading(BaseModel):
    type: str          # "L", "M" or "H"
    air_temp: float
    process_temp: float
    rpm: float
    torque: float
    tool_wear: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(r: Reading, user=Depends(current_user)):
    reading = r.model_dump()
    prob = predictor.failure_probability(reading)
    status, reasons = predictor.assess(reading, prob)
    return {"failure_probability": round(prob, 3), "alert": status == "critical",
            "status": status, "reasons": reasons}
