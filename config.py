"""Central paths and settings. Secrets come only from environment variables."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SIGNUPS_CSV = BASE_DIR / "signups.csv"
CONTACT_LOG_CSV = BASE_DIR / "contact_log.csv"
ALERTS_LOG = BASE_DIR / "alerts.log"

# The one secret. Read on demand, never printed or logged.
def get_api_key() -> str:
    return os.getenv("LLM_API_KEY", "").strip()

LLM_BASE_URL = os.getenv("LLM_BASE_URL", "").strip() or None  # None -> OpenAI default
LLM_MODEL = os.getenv("LLM_MODEL", "").strip() or "gpt-4o-mini"
