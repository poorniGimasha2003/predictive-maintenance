"""Machines that people add in the app. Readings are stored; the risk is worked out by the model
every time a machine is shown, so it always matches the current model."""
from . import db, predictor

LABELS = {"critical": "High risk", "watch": "Medium risk", "healthy": "Low risk"}
ORDER = {"critical": 0, "watch": 1, "healthy": 2}
FIELDS = ("air_temp", "process_temp", "rpm", "torque", "tool_wear")


def _reading(row):
    return {"type": row["type"], **{f: row[f] for f in FIELDS}}


def _view(row, probability):
    r = _reading(row)
    status, reasons = predictor.assess(r, probability)
    return {
        "id": row["id"], "name": row["name"], "type": row["type"], "readings": r,
        "probability": round(probability, 3), "status": status, "status_label": LABELS[status],
        "reasons": reasons, "main_issue": reasons[0]["title"] if reasons else None,
        "updated_at": row["updated_at"], "updated_by": row["updated_by"],
    }


def list_machines(status=None, q=""):
    with db.connect() as c:
        rows = c.execute("SELECT * FROM machines ORDER BY name COLLATE NOCASE").fetchall()
    probabilities = predictor.failure_probabilities([_reading(r) for r in rows]) if rows else []
    items = [_view(r, p) for r, p in zip(rows, probabilities)]
    counts = {s: sum(1 for m in items if m["status"] == s) for s in ORDER}
    counts["all"] = len(items)
    q = q.strip().lower()
    items = [m for m in items if (not status or m["status"] == status) and (not q or q in m["name"].lower())]
    items.sort(key=lambda m: (ORDER[m["status"]], -m["probability"], m["name"].lower()))
    return {"items": items, "counts": counts}


def get(machine_id):
    with db.connect() as c:
        row = c.execute("SELECT * FROM machines WHERE id = ?", (machine_id,)).fetchone()
        if row is None:
            return None
        history = c.execute(
            "SELECT * FROM readings WHERE machine_id = ? ORDER BY id DESC LIMIT 20", (machine_id,)
        ).fetchall()
    r = _reading(row)
    view = _view(row, predictor.failure_probability(r))
    view["derived"] = predictor.derived(r)
    view["warnings"] = predictor.range_warnings(r)
    view["history"] = [
        {"changed_at": h["changed_at"], "changed_by": h["changed_by"],
         "readings": {f: h[f] for f in FIELDS}, "type": h["type"],
         "probability": round(h["probability"], 3), "status_label": LABELS[h["status"]],
         "status": h["status"]}
        for h in history
    ]
    return view


def _log(c, machine_id, r, probability, status, who):
    c.execute(
        "INSERT INTO readings (machine_id, type, air_temp, process_temp, rpm, torque, tool_wear,"
        " probability, status, changed_by, changed_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (machine_id, r["type"], *[r[f] for f in FIELDS], probability, status, who, db.now()),
    )


def create(name, r, who):
    probability = predictor.failure_probability(r)   # fails early if the model is missing
    status, _ = predictor.assess(r, probability)
    with db.connect() as c:
        cur = c.execute(
            "INSERT INTO machines (name, type, air_temp, process_temp, rpm, torque, tool_wear,"
            " created_by, created_at, updated_by, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (name.strip(), r["type"], *[r[f] for f in FIELDS], who, db.now(), who, db.now()),
        )
        _log(c, cur.lastrowid, r, probability, status, who)
        return cur.lastrowid


def update(machine_id, r, who):
    probability = predictor.failure_probability(r)
    status, _ = predictor.assess(r, probability)
    with db.connect() as c:
        cur = c.execute(
            "UPDATE machines SET type=?, air_temp=?, process_temp=?, rpm=?, torque=?, tool_wear=?,"
            " updated_by=?, updated_at=? WHERE id=?",
            (r["type"], *[r[f] for f in FIELDS], who, db.now(), machine_id),
        )
        if cur.rowcount == 0:
            return False
        _log(c, machine_id, r, probability, status, who)
        return True


def delete(machine_id):
    with db.connect() as c:
        return c.execute("DELETE FROM machines WHERE id = ?", (machine_id,)).rowcount > 0
