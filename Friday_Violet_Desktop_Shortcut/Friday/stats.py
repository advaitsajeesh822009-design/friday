"""Feeds live details (system, weather, calendar, status) to the HUD."""
import threading
import time

import psutil

import config
import hud
import settings
import skills

START = time.time()
_static = {}


def set_info(vid):
    _static.update(
        brain="CLOUD + LOCAL" if (settings.get("NVIDIA_API_KEY") or settings.get("OPENROUTER_API_KEY")) else "LOCAL",
        voice=("ON" if vid.enrolled else "NOT LEARNED") if vid.available else "OFF",
        tg="ON" if settings.get("TELEGRAM_BOT_TOKEN") and settings.get("TELEGRAM_CHAT_ID") else "OFF",
        mail="LINKED" if settings.get("GMAIL_ADDRESS") and settings.get("GMAIL_APP_PASSWORD") else "OFF",
        cal="LINKED" if settings.get("GOOGLE_CALENDAR_ICS") else "OFF")
    _push_info()


def _push_info():
    hud.push(info={**_static, "rem": str(skills.reminders),
                   "notes": str(len(settings.read_notes().splitlines()))})


def _fast():
    while True:
        try:
            b = psutil.sensors_battery()
            hud.push(sys={"cpu": psutil.cpu_percent(), "ram": psutil.virtual_memory().percent,
                          "bat": round(b.percent) if b else None, "up": int(time.time() - START)})
            _push_info()
        except Exception:
            pass
        time.sleep(3)


def _slow():
    while True:
        if config.HOME_CITY:
            try:
                d = skills.weather_data(config.HOME_CITY)
                if d:
                    hud.push(wx=d)
            except Exception:
                pass
        if settings.get("GOOGLE_CALENDAR_ICS"):
            try:
                import gcal
                hud.push(cal=gcal.items(0) or ["Nothing scheduled"])
            except Exception:
                pass
        time.sleep(600)


def start():
    threading.Thread(target=_fast, daemon=True).start()
    threading.Thread(target=_slow, daemon=True).start()
