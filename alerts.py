"""Human alerting. Stand-in for a Slack/email/pager integration in production."""
from datetime import datetime, timezone

from config import ALERTS_LOG


def alert_human(signup_id: str, message: str) -> None:
    """Print to console and append to alerts.log. Contains no PII or secrets."""
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    print(f"[ALERT] signup={signup_id} :: {message}")
    with open(ALERTS_LOG, "a", encoding="utf-8") as f:
        f.write(f"{ts} signup={signup_id} :: {message}\n")
