import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier

df = pd.read_parquet("data/clean.parquet")
X = pd.get_dummies(df.drop(columns=["failure"]), columns=["Type"])
y = df["failure"]

model = RandomForestClassifier(
    n_estimators=100, class_weight="balanced", random_state=42
)
model.fit(X, y)

joblib.dump({"model": model, "columns": list(X.columns)}, "model.joblib")
print("saved", list(X.columns))