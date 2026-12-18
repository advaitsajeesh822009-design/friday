"""Private keys + notes live in your home folder (~/.friday), never in this project."""
import os
from pathlib import Path

DATA_DIR = Path.home() / ".friday"
KEYS_FILE = DATA_DIR / "keys.env"
NOTES = DATA_DIR / "notes.txt"
LOG = DATA_DIR / "actions.log"
_TEMPLATE = """# Friday's private keys. Never share this file. Leave blank what you don't use.
NVIDIA_API_KEY=
OPENROUTER_API_KEY=
# Gmail: use a Google "App password", NOT your real password
GMAIL_ADDRESS=
GMAIL_APP_PASSWORD=
# Google Calendar: Settings -> your calendar -> "Secret address in iCal format"
GOOGLE_CALENDAR_ICS=
# Telegram: token from @BotFather. Chat id: message your bot once, Friday prints it.
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
"""
_vals = {}


def load():
    DATA_DIR.mkdir(exist_ok=True)
    if not KEYS_FILE.exists():
        KEYS_FILE.write_text(_TEMPLATE, encoding="utf-8")
        print(f"(Created {KEYS_FILE} - fill it in to unlock cloud models, email, calendar, Telegram)")
    for line in KEYS_FILE.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            _vals[k.strip()] = v.strip()


def get(name):
    return _vals.get(name) or os.environ.get(name, "")


def read_notes():
    return NOTES.read_text(encoding="utf-8").strip() if NOTES.exists() else ""


def log(msg):
    import datetime
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}\n")


load()
