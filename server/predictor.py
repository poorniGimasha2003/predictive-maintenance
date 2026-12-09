"""Failure prediction: the trained model plus the manual's safety rules.

The model gives a probability. The rules (from the maintenance manual) explain
WHY a machine is flagged and what to do about it.
"""
import math

import joblib
import pandas as pd

from . import config

_saved = None

# Overstrain limits from the manual: tool wear x torque, by product type
OVERSTRAIN_LIMIT = {"L": 11000, "M": 12000, "H": 13000}

ACTIONS = {
    "TWF": "Inspect the cutting tool now and replace it within this shift. Log the replacement.",
    "HDF": "Reduce the load, check the cooling system and clean the air vents.",
    "PWF": "Stop the machine, check the motor and power supply, and review the load settings.",
    "OSF": "Reduce the torque setting and replace the worn tool early.",
    "MODEL": "Inspect this machine first and record the sensor readings, the action taken and the result.",
}


def _load():
    global _saved
    if _saved is None:
        _saved = joblib.load(config.MODEL_PATH)
    return _saved


LABELS = {"air_temp": "Air temperature", "process_temp": "Process temperature",
          "rpm": "Rotational speed", "torque": "Torque", "tool_wear": "Tool wear"}


def range_warnings(r):
    """Readings outside what the model was trained on. The prediction is less reliable there."""
    ranges = _load().get("ranges", {})
    out = []
    for key, (low, high) in ranges.items():
        if not low <= r[key] <= high:
            out.append(f"{LABELS[key]} {r[key]:g} is outside the range the model learned from "
                       f"({low:g} to {high:g}), so treat this prediction with care.")
    return out


def _features(r):
    return {
        "air_temp": r["air_temp"],
        "process_temp": r["process_temp"],
        "rpm": r["rpm"],
        "torque": r["torque"],
        "tool_wear": r["tool_wear"],
        "wear_torque": r["tool_wear"] * r["torque"],
        "power": r["torque"] * r["rpm"],
        "Type_H": r["type"] == "H",
        "Type_L": r["type"] == "L",
        "Type_M": r["type"] == "M",
    }


def failure_probabilities(readings):
    """Failure probability for a list of readings, in one model call."""
    saved = _load()
    X = pd.DataFrame([_features(r) for r in readings])[saved["columns"]]
    return [float(p) for p in saved["model"].predict_proba(X)[:, 1]]


def failure_probability(reading):
    return failure_probabilities([reading])[0]


def derived(r):
    """Numbers the manual's rules use."""
    return {
        "temp_gap": round(r["process_temp"] - r["air_temp"], 1),
        "power_w": round(r["torque"] * r["rpm"] * 2 * math.pi / 60),
        "wear_torque": round(r["tool_wear"] * r["torque"]),
        "wear_torque_limit": OVERSTRAIN_LIMIT.get(r["type"], 11000),
    }


def explain(r):
    """Rule-based reasons, each with a severity and a recommended action."""
    d = derived(r)
    reasons = []

    if r["tool_wear"] >= 240:
        reasons.append(("TWF", "critical", "Tool is worn out",
                        f"Tool wear is {r['tool_wear']} min. The manual says replace by 240 min."))
    elif r["tool_wear"] >= 200:
        reasons.append(("TWF", "warning", "Tool needs inspection",
                        f"Tool wear is {r['tool_wear']} min, above the 200 min inspection limit."))

    if d["temp_gap"] < 8.6 and r["rpm"] < 1380:
        reasons.append(("HDF", "critical", "Machine can't shed heat",
                        f"Temperature gap is only {d['temp_gap']} K at {round(r['rpm'])} rpm (needs 8.6 K or more)."))

    if d["power_w"] < 3500 or d["power_w"] > 9000:
        reasons.append(("PWF", "critical", "Power outside safe range",
                        f"Power is {d['power_w']:,} W. Safe range is 3,500 to 9,000 W."))

    limit = d["wear_torque_limit"]
    if d["wear_torque"] > limit:
        reasons.append(("OSF", "critical", "Overstrain",
                        f"Tool wear x torque is {d['wear_torque']:,}, above the {limit:,} limit for type {r['type']}."))
    elif d["wear_torque"] > 0.85 * limit:
        reasons.append(("OSF", "warning", "Close to overstrain",
                        f"Tool wear x torque is {d['wear_torque']:,}, close to the {limit:,} limit for type {r['type']}."))

    return [
        {"code": c, "severity": s, "title": t, "detail": text, "action": ACTIONS[c]}
        for c, s, t, text in reasons
    ]


def assess(r, probability):
    """Combine the model and the rules into one status."""
    reasons = explain(r)
    severities = {x["severity"] for x in reasons}

    if probability >= config.ALERT_THRESHOLD or "critical" in severities:
        status = "critical"
    elif probability >= config.WATCH_THRESHOLD or "warning" in severities:
        status = "watch"
    else:
        status = "healthy"

    if status == "critical" and not reasons:
        reasons.append({
            "code": "MODEL", "severity": "critical",
            "title": "Sensor pattern matches past failures",
            "detail": "No single rule is broken, but the readings look like machines that failed before.",
            "action": ACTIONS["MODEL"],
        })
    return status, reasons
