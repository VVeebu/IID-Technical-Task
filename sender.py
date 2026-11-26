import re

_PHONE_RE = re.compile(r"^(\+62|62|0)8\d{8,11}$")


def validate_phone(phone: str) -> None:
    if not _PHONE_RE.match((phone or "").strip()):
        raise ValueError("malformed phone number (expected Indonesian mobile format)")


def send_whatsapp(phone: str, message: str) -> None:
    validate_phone(phone)
    #if we were to go for a real WA API, it would be here
