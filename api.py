import joblib
import pandas as pd
from assistant import answer
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Predictive Maintenance API")

saved = joblib.load("model.joblib")
model = saved["model"]
columns = saved["columns"]


class Reading(BaseModel):
    type: str          # "L", "M" or "H"
    air_temp: float
    process_temp: float
    rpm: float
    torque: float
    tool_wear: float

class Question(BaseModel):
    question: str

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(r: Reading):
    row = {
        "air_temp": r.air_temp,
        "process_temp": r.process_temp,
        "rpm": r.rpm,
        "torque": r.torque,
        "tool_wear": r.tool_wear,
        "wear_torque": r.tool_wear * r.torque,
        "power": r.torque * r.rpm,
        "Type_H": r.type == "H",
        "Type_L": r.type == "L",
        "Type_M": r.type == "M",
    }
    X = pd.DataFrame([row])[columns]
    prob = float(model.predict_proba(X)[0][1])
    return {"failure_probability": round(prob, 3), "alert": prob >= 0.3}

@app.post("/ask")
def ask(q: Question):
    return {"question": q.question, "answer": answer(q.question)}