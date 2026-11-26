# AIESEC Indonesia IID - Sign-up Follow-up Automation (prototype)

Takes new EXPA sign-ups, classifies each person's interest as **Leadership** or **Technical** with a simple AI prompt, drafts a personalised WhatsApp message, logs every contact, skips duplicates, and alerts a human when something fails, without stopping the rest of the batch.

No EXPA token is available yet, so sign-ups come from a 25-row mock CSV.

## Setup

Requires Python 3.11+.

```bash
python -m venv .venv

# activate it
.venv\Scripts\activate          # Windows (cmd / PowerShell)
source .venv/bin/activate       # macOS / Linux / Git Bash: source .venv/Scripts/activate

pip install -r requirements.txt

cp .env.example .env            # Windows PowerShell: copy .env.example .env

# edit .env and set LLM_API_KEY=... (optional, see below)

python main.py                  # add --reset to clear contact_log.csv / alerts.log first
```

**LLM key (optional).** Put any OpenAI-compatible key in `.env` as `LLM_API_KEY`.
For OpenAI nothing else is needed. For a free tier such as Groq also set
`LLM_BASE_URL=https://api.groq.com/openai/v1` and `LLM_MODEL=llama-3.1-8b-instant`.
**With no key the pipeline still runs end-to-end** using a keyword heuristic, and every such row is tagged `source=mock_llm` in the log (never `llm`).

`sample_run_log.txt` is a demo run made without a key (`python main.py --reset`).

## Files

| File | Responsibility |
|---|---|
| `mock_data.py` | Mock sign-up source (stand-in for the EXPA GraphQL query); writes/reads `signups.csv` |
| `classifier.py` | The AI prompt, LLM call, and offline keyword fallback |
| `messages.py` | Pure message drafting per category (no I/O, no sending) |
| `sender.py` | Stubbed WhatsApp send + phone validation |
| `storage.py` | Append-only `contact_log.csv` and duplicate check |
| `alerts.py` | `alert_human()`: console + `alerts.log` |
| `config.py` | Paths and env-var settings (the only place the key is read) |
| `main.py` | Orchestration, per-record error isolation |

## Tools chosen and why

- **Python + plain CSV files**: zero infrastructure, easy for reviewers to open and inspect. A CSV log is enough to prove the pipeline ran; a real deployment would move to a database.
- **`openai` client library**: one client works with OpenAI, Groq and any OpenAI-compatible endpoint, so the provider is a config change (`LLM_BASE_URL`, `LLM_MODEL`), not a code change.
- **`python-dotenv`**: loads `.env` so secrets stay out of the code.
- **Standard library only for everything else** (`csv`, `re`, `json`), so the dependency list stays at two packages.

## The AI prompt

System prompt (exactly as in `classifier.py`), with the sign-up text sent as the user message (`Sign-up text: <interest_text>`), `temperature=0`:

```
You classify the stated interest of a young person who signed up for an AIESEC global exchange.
Read the sign-up text (English or Bahasa Indonesia) and decide which single category fits best:
- "Leadership": wants to lead, manage, organize, inspire, build teamwork, or grow as a leader.
- "Technical": wants to code, build software/apps, work with data, AI, IT, or other technology.
If both appear, choose the one that is the stronger motivation.
Respond with ONLY a JSON object, no markdown, no extra text:
{"category": "Leadership" | "Technical", "confidence": <number 0 to 1>, "reason": "<short phrase>"}
```

The reply is parsed defensively: it must contain a JSON object, `category` must be one of the two allowed values, and `confidence` is clamped to 0-1. Anything else raises, which becomes a logged FAILED record and an alert instead of a silent wrong answer.

**Why a prompt rather than a trained NLP model**

- There is **no labelled dataset** to train on.
- Training on mock data would just **memorise** the mock data.
- A prompt handles English and Bahasa Indonesia out of the box.
- It is **trivially extensible**: adding a category (e.g. "Sustainability") is a one-line prompt edit, not a retraining cycle.
- The brief itself asks for "a simple AI prompt".

## How personal data and the API key are protected

- The key is read only from the `LLM_API_KEY` environment variable (via `python-dotenv` from `.env`). It is never hardcoded, printed or logged.
- `.env` is in `.gitignore`; only `.env.example` (no secrets) is committed. `contact_log.csv` and `alerts.log` are also gitignored.
- `contact_log.csv` stores only the sign-up ID, category, source, status and a short detail, **not** names, emails, phone numbers or message text. Error messages deliberately don't echo the phone number.
- The only PII sent to the LLM is the free-text interest field; names, phone and email never leave the machine. Console output shows first names only.
- All data in this prototype is fictional (`example.com` emails).
- Production additions: secrets in a secret manager, restricted access to the log, a retention policy, and consent/data-processing checks for sending sign-up text to a third-party LLM.

## How errors are caught without crashing

- Each record runs inside its own `try/except` in `main.py`, so one bad record cannot stop the batch.
- On any exception the record is logged as `FAILED` with the error type and message, `alert_human()` prints an alert and appends to `alerts.log`, and the loop moves on.
- Even the logging/alerting step is guarded, so a failure there is printed and the batch still continues.
- The demo shows this: EXPA-10009 and EXPA-10017 have malformed phones, fail with an alert, and every later record is still processed (see `sample_run_log.txt`).
- Duplicates (EXPA-10005, EXPA-10012 appear twice) are detected by checking `contact_log.csv` for an existing `SUCCESS` row and logged as `SKIPPED_DUPLICATE`. Because only `SUCCESS` counts, a previously `FAILED` record is retried on the next run once its data is fixed.
- `alert_human()` is the single place to swap in Slack/email/pager in production.

## Moving to the real EXPA API

Only `mock_data.fetch_new_signups()` changes. It would run an EXPA GraphQL query (authenticated with an access token held in an env var like `EXPA_TOKEN`), filter to sign-ups since the last run, and return the same list of dicts with the fields `signup_id, first_name, last_name, email, phone, home_lc, signup_date, interest_text`. The classifier, message drafting, sender, logging and `main.py` need no changes. Likewise, `sender.send_whatsapp()` is the only file to change when connecting a real WhatsApp Business API provider.
