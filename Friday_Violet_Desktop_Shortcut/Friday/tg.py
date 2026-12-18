"""Telegram bot: text or voice notes in, text replies out, locked to YOUR chat id."""
import tempfile
import time

import requests

import settings


def run(respond, transcribe):
    token, allowed = settings.get("TELEGRAM_BOT_TOKEN"), settings.get("TELEGRAM_CHAT_ID")
    if not token:
        return
    api, offset, history = f"https://api.telegram.org/bot{token}", 0, []
    print("(Telegram bot online)")
    while True:
        try:
            for u in requests.get(api + "/getUpdates", params={"timeout": 25, "offset": offset},
                                  timeout=35).json().get("result", []):
                offset = u["update_id"] + 1
                m = u.get("message") or {}
                chat = str(m.get("chat", {}).get("id", ""))
                if chat != allowed:
                    print(f"(Telegram message from chat {chat} ignored. If that's you, put "
                          f"TELEGRAM_CHAT_ID={chat} in keys.env and restart)")
                    continue
                text = m.get("text")
                if m.get("voice"):
                    path = requests.get(api + "/getFile", params={"file_id": m["voice"]["file_id"]},
                                        timeout=15).json()["result"]["file_path"]
                    data = requests.get(f"https://api.telegram.org/file/bot{token}/{path}", timeout=30).content
                    with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as f:
                        f.write(data)
                    text = transcribe(f.name)
                if text:
                    reply, _ = respond(text, history, remote=True)
                    requests.post(api + "/sendMessage", json={"chat_id": chat, "text": reply}, timeout=15)
        except Exception as e:
            print(f"(Telegram error: {e})")
            time.sleep(5)
