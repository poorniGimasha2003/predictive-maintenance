import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_parquet("data/clean.parquet")
print(df.shape)

X = df.drop(columns=["failure"])   # inputs (features)
y = df["failure"]                  # answer (label)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print("train rows:", len(X_train), " failure rate:", round(y_train.mean(), 4))
print("test rows: ", len(X_test), " failure rate:", round(y_test.mean(), 4))

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

# turn text column Type into numbers
X_train = pd.get_dummies(X_train, columns=["Type"])
X_test = pd.get_dummies(X_test, columns=["Type"])

model = RandomForestClassifier(
    n_estimators=100, class_weight="balanced", random_state=42
)
model.fit(X_train, y_train)

pred = model.predict(X_test)
print(classification_report(y_test, pred))

from sklearn.metrics import confusion_matrix

print(confusion_matrix(y_test, pred))

importances = pd.Series(model.feature_importances_, index=X_train.columns)
print(importances.sort_values(ascending=False).round(3))

from sklearn.metrics import precision_score, recall_score, f1_score

probs = model.predict_proba(X_test)[:, 1]   # probability of failure

print("threshold  precision  recall  f1    caught  missed  false_alarms")
for t in [0.5, 0.4, 0.3, 0.2, 0.1]:
    p = (probs >= t).astype(int)
    cm = confusion_matrix(y_test, p)
    print(
        f"{t:<10} {precision_score(y_test, p):<10.2f} "
        f"{recall_score(y_test, p):<7.2f} {f1_score(y_test, p):<5.2f} "
        f"{cm[1][1]:<7} {cm[1][0]:<7} {cm[0][1]}"
    )