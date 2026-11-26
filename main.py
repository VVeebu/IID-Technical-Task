import sys

from alerts import alert_human
from classifier import classify_interest
from config import ALERTS_LOG, CONTACT_LOG_CSV
from messages import draft_message
from mock_data import fetch_new_signups
from sender import send_whatsapp
from storage import already_succeeded, log_contact


def process(signup: dict) -> str:
    sid = signup["signup_id"]
    if already_succeeded(sid):
        log_contact(sid, status="SKIPPED_DUPLICATE", detail="already contacted successfully")
        print(f"[SKIP] {sid} ({signup['first_name']}) -> duplicate, already contacted")
        return "SKIPPED_DUPLICATE"

    result, source = classify_interest(signup["interest_text"])
    category = result["category"]
    message = draft_message(signup["first_name"], signup["home_lc"], category)
    send_whatsapp(signup["phone"], message)  # raises on malformed phone
    log_contact(sid, category, source, "SUCCESS",
                f"conf={result['confidence']} reason={result['reason']}")
    print(f"[OK]   {sid} ({signup['first_name']}) -> {category} "
          f"(conf={result['confidence']}, source={source}) | drafted {len(message)} chars")
    return "SUCCESS"


def main() -> None:
    if "--reset" in sys.argv:
        for p in (CONTACT_LOG_CSV, ALERTS_LOG):
            p.unlink(missing_ok=True)

    signups = fetch_new_signups()
    print(f"Fetched {len(signups)} sign-up rows\n")
    counts = {"SUCCESS": 0, "SKIPPED_DUPLICATE": 0, "FAILED": 0}

    for signup in signups:
        sid = signup.get("signup_id", "?")
        try:
            counts[process(signup)] += 1
        except Exception as exc:  # isolate each record; the batch keeps going
            counts["FAILED"] += 1
            detail = f"{type(exc).__name__}: {exc}"[:200]
            print(f"[FAIL] {sid} ({signup.get('first_name', '?')}) -> {detail}")
            try:
                log_contact(sid, status="FAILED", detail=detail)
                alert_human(sid, f"processing failed: {detail}")
            except Exception as log_exc:  # even logging/alerting must not kill the batch
                print(f"[ERROR] could not log/alert for {sid}: {log_exc}")

    print(f"\nDone. success={counts['SUCCESS']} skipped_duplicate={counts['SKIPPED_DUPLICATE']} "
          f"failed={counts['FAILED']}")


if __name__ == "__main__":
    main()
