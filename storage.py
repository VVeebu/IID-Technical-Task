"""CSV persistence for the append-only contact log."""
import csv
from datetime import datetime, timezone

from config import CONTACT_LOG_CSV

LOG_FIELDS = ["timestamp", "signup_id", "category", "source", "status", "detail"]


def already_succeeded(signup_id: str) -> bool:
    if not CONTACT_LOG_CSV.exists():
        return False
    with open(CONTACT_LOG_CSV, newline="", encoding="utf-8") as f:
        return any(r["signup_id"] == signup_id and r["status"] == "SUCCESS"
                   for r in csv.DictReader(f))


def log_contact(signup_id: str, category: str = "-", source: str = "-",
                status: str = "SUCCESS", detail: str = "") -> None:
    new_file = not CONTACT_LOG_CSV.exists()
    with open(CONTACT_LOG_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(LOG_FIELDS)
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    signup_id, category, source, status, detail])
