"""This is for classifying the interest text of a sign-up into one of two categories: Leadership or Technical.
The classification is done by calling an API keyed LLM (OpenAI as default)
"""
import json
import re

from config import LLM_BASE_URL, LLM_MODEL, get_api_key

CATEGORIES = ("Leadership", "Technical")

SYSTEM_PROMPT = """You classify the stated interest of a young person who signed up for an AIESEC global exchange.
Read the sign-up text (English or Bahasa Indonesia) and decide which single category fits best:
- "Leadership": wants to lead, manage, organize, inspire, build teamwork, or grow as a leader.
- "Technical": wants to code, build software/apps, work with data, AI, IT, or other technology.
If both appear, choose the one that is the stronger motivation.
Respond with ONLY a JSON object, no markdown, no extra text:
{"category": "Leadership" | "Technical", "confidence": <number 0 to 1>, "reason": "<short phrase>"}"""

# offline heuristic (mock_llm), tanpa API key, for testing the pipeline end-to-end without a real LLM call. Mainly using regex
_TECH = (r"cod(e|ing)|program\w*|pemrograman|software|developer|development|web|apps?|aplikasi|data|ai|"
         r"machine learning|cyber\w*|it|tech\w*|teknologi|komputer|computer|cloud|devops|robotics|"
         r"python|ui/?ux|engineer\w*|jaringan")
_LEAD = (r"lead\w*|leader\w*|manage\w*|manajemen|mengelola|pemimpin|memimpin|kepemimpinan|"
         r"organi[sz]\w*|organisasi|team\w*|tim|inspire|community|komunitas|volunteers?")
_TECH_RE = re.compile(rf"\b({_TECH})\b", re.I)
_LEAD_RE = re.compile(rf"\b({_LEAD})\b", re.I)


def _heuristic(text: str) -> dict:
    tech, lead = len(_TECH_RE.findall(text)), len(_LEAD_RE.findall(text))
    if tech == lead:
        return {"category": "Leadership", "confidence": 0.5, "reason": "no clear keywords, default"}
    hi, lo = max(tech, lead), min(tech, lead)
    return {"category": "Technical" if tech > lead else "Leadership",
            "confidence": round(hi / (hi + lo + 1), 2),
            "reason": f"{hi} keyword hit(s)"}


def _parse_json(raw: str) -> dict:
    m = re.search(r"\{.*\}", raw, re.S)  # tolerate stray text / code fences
    if not m:
        raise ValueError("LLM reply contained no JSON object")
    data = json.loads(m.group(0))
    if data.get("category") not in CATEGORIES:
        raise ValueError("LLM returned an invalid category")
    data["confidence"] = max(0.0, min(1.0, float(data.get("confidence", 0))))
    data["reason"] = str(data.get("reason", ""))[:80]
    return data


def _call_llm(text: str, api_key: str) -> dict:
    from openai import OpenAI  # lazy: offline mode needs neither key nor network
    client = OpenAI(api_key=api_key, base_url=LLM_BASE_URL, timeout=20)
    resp = client.chat.completions.create(
        model=LLM_MODEL, temperature=0,
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": f"Sign-up text: {text}"}],
    )
    return _parse_json(resp.choices[0].message.content or "")


def classify_interest(interest_text: str) -> tuple[dict, str]:
    """Return (result dict, source) where source is "llm" or "mock_llm"."""
    key = get_api_key()
    if not key:
        return _heuristic(interest_text), "mock_llm"
    return _call_llm(interest_text, key), "llm"
