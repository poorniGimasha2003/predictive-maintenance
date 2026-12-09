"""Train the failure model and save it for the API.

Step 1: train on 80% and test on the other 20%, to see how well it really does.
Step 2: train the final model on ALL the records (more data, better model) and save it.
The machines in the web app are entered by people, so nothing here is listed in the app.
"""
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from server import config

raw = pd.read_csv(config.DATASET_PATH, encoding="utf-8-sig")

df = pd.DataFrame({
    "air_temp": raw["Air temperature [K]"],
    "process_temp": raw["Process temperature [K]"],
    "rpm": raw["Rotational speed [rpm]"],
    "torque": raw["Torque [Nm]"],
    "tool_wear": raw["Tool wear [min]"],
    "Type": raw["Type"],
})
df["wear_torque"] = df["tool_wear"] * df["torque"]   # same features as features.py
df["power"] = df["torque"] * df["rpm"]

X = pd.get_dummies(df, columns=["Type"])
y = raw["Machine failure"]


def new_model():
    return RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42)


# Step 1: honest test on machines the model has not seen
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
alert = new_model().fit(X_train, y_train).predict_proba(X_test)[:, 1] >= config.ALERT_THRESHOLD
caught = int((alert & (y_test == 1)).sum())
missed = int((~alert & (y_test == 1)).sum())
false_alarms = int((alert & (y_test == 0)).sum())
print(f"Test on {len(y_test)} unseen records ({int(y_test.sum())} real failures)")
print(f"Caught {caught}, missed {missed}, false alarms {false_alarms}")
print(f"Recall {caught / (caught + missed):.0%}, precision {caught / (caught + false_alarms):.0%}")

# Step 2: final model on everything. Also remember the sensor ranges it has seen.
model = new_model().fit(X, y)
ranges = {c: [float(df[c].min()), float(df[c].max())] for c in ("air_temp", "process_temp", "rpm", "torque", "tool_wear")}
joblib.dump({"model": model, "columns": list(X.columns), "ranges": ranges}, config.MODEL_PATH)
print("Saved", config.MODEL_PATH.name)
