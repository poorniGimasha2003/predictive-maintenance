"""Settings in one place. Everything can be overridden with environment variables."""
import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("PM_DATA_DIR", ROOT / "data"))
MODEL_PATH = Path(os.environ.get("PM_MODEL_PATH", ROOT / "model.joblib"))
DATASET_PATH = Path(os.environ.get("PM_DATASET", ROOT / "data" / "ai4i.csv"))

DB_PATH = DATA_DIR / "app.db"
MANUALS_DIR = DATA_DIR / "manuals"
CHROMA_DIR = DATA_DIR / "chroma"

LLM_MODEL = os.environ.get("PM_LLM_MODEL", "llama3.2:3b")
TOKEN_HOURS = 12
MAX_UPLOAD_MB = 25

# Risk thresholds used for the machine status
ALERT_THRESHOLD = 0.3   # same threshold we tuned in model.py
WATCH_THRESHOLD = 0.1

DATA_DIR.mkdir(parents=True, exist_ok=True)
MANUALS_DIR.mkdir(parents=True, exist_ok=True)


def jwt_secret() -> str:
    """Secret used to sign login tokens. Created once and kept out of git."""
    env = os.environ.get("PM_SECRET")
    if env:
        return env
    path = DATA_DIR / ".jwt_secret"
    if not path.exists():
        path.write_text(secrets.token_hex(32))
    return path.read_text().strip()
