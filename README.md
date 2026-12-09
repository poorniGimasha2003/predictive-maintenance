# Predictive Maintenance with PySpark

A learning project that explores machine sensor data with **Apache Spark (PySpark)** to understand what happens before a machine fails. The goal is to predict failures early so repairs can be scheduled before a breakdown.

## Dataset
[AI4I 2020 Predictive Maintenance Dataset](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset) (UCI): 10,000 machine readings with air/process temperature, rotational speed, torque, tool wear and a failure label.

- Only about 3.4% of rows are failures (339 of 10,000), so the data is **imbalanced**.
- The columns `TWF, HDF, PWF, OSF, RNF` describe the *cause* of a failure, so they must be excluded when training a model (**data leakage**).

## Pipeline
```
CSV data -> Spark (load, explore) -> Feature engineering -> Model -> API -> Dashboard
```

## What is done
- [x] Loaded and explored the data with PySpark (`explore.py`)
- [x] Compared failed vs normal machines with `groupBy` and `agg`
- [x] Engineered a `wear_torque` feature (tool wear x torque) (`features.py`)
- [x] Cleaned data (renamed columns, removed ID and leakage columns) and saved as Parquet (`features.py`)
- [x] Trained a Random Forest failure classifier with class weights (`model.py`): failure-class recall 0.72, precision 0.79, F1 0.75
- [x] Tuned the decision threshold using error costs: lowering it from 0.5 to 0.3 raised failure recall from 68% to 82%, with more false alarms (`model.py`)
- [x] RAG assistant (`ask.py`): manual sections embedded in Chroma, top matches retrieved, local Llama 3.2 (Ollama) answers only from them, and says "I don't know" otherwise. The manual is a small synthetic demo document.
- [x] FastAPI service (`api.py`): `/health` and `/predict` (failure probability + alert at 0.3 threshold)
- [x] `/ask` endpoint (`assistant.py`): the RAG assistant is served through the API

## Key findings
| | Failed | Normal |
|---|---|---|
| Avg torque (Nm) | 50.2 | 39.6 |
| Avg tool wear (min) | 143.8 | 106.7 |
| Avg wear x torque | 7187.9 | 4213.8 |

Failed machines have higher torque and more tool wear. The combined `wear_torque` feature separates the two groups more strongly (about 70% higher for failures) than either column alone.

## Planned
- [ ] Streamlit dashboard
- [ ] Docker packaging

## How to run
```bash
python3 -m venv venv && source venv/bin/activate
pip install pyspark pandas scikit-learn pyarrow chromadb ollama fastapi uvicorn joblib

export JAVA_HOME=$(/usr/libexec/java_home -v 17)   # Java 17 required
# download the dataset from the link above and save it as data/ai4i.csv
python explore.py
python features.py
python model.py
python save_model.py

# RAG assistant: install Ollama (https://ollama.com), then run:
#   ollama pull llama3.2:3b
python ask.py

# API (then open http://127.0.0.1:8000/docs)
uvicorn api:app --reload
```

## Tech
Python, PySpark, scikit-learn, Chroma, Ollama (Llama 3.2), FastAPI, Java 17