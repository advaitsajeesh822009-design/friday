"""Instant commands that don't need the AI model. Add your own here."""
import datetime
import re
import subprocess
import threading
import urllib.parse
import webbrowser

import config
import settings

notify = None   # main.py sets this to the speak function (used by reminders)
_pending = None  # an action waiting for the user to say "yes"
vision_mode = None  # None, "camera" or "screen"
LOCAL = "That only works by voice at the computer."

APPS = {"notepad": ["notepad"], "calculator": ["calc"], "paint": ["mspaint"],
        "file explorer": ["explorer"], "explorer": ["explorer"]}
SITES = {"youtube": "https://www.youtube.com", "google": "https://www.google.com",
         "browser": "https://www.google.com", "gmail": "https://mail.google.com",
         "whatsapp": "https://web.whatsapp.com"}
# Windows media keys: phrase -> (virtual key, repeats)
KEYS = {"volume up": (0xAF, 5), "louder": (0xAF, 5), "volume down": (0xAE, 5),
        "quieter": (0xAE, 5), "mute": (0xAD, 1), "unmute": (0xAD, 1),
        "pause": (0xB3, 1), "play": (0xB3, 1), "next song": (0xB0, 1),
        "next track": (0xB0, 1), "previous song": (0xB1, 1)}
WORD_NUM = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
            "ten": 10, "fifteen": 15, "twenty": 20, "thirty": 30}


def _clean(text):
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).strip()


def _key(vk, n):
    import ctypes
    u = ctypes.windll.user32
    for _ in range(n):
        u.keybd_event(vk, 0, 0, 0)
        u.keybd_event(vk, 0, 2, 0)


def _combo(*vks):
    import ctypes
    u = ctypes.windll.user32
    for v in vks:
        u.keybd_event(v, 0, 0, 0)
    for v in reversed(vks):
        u.keybd_event(v, 0, 2, 0)


def _weather_text(code):
    for hi, label in [(0, "clear sky"), (2, "partly cloudy skies"), (3, "overcast skies"),
                      (48, "fog"), (57, "drizzle"), (67, "rain"), (77, "snow"),
                      (82, "rain showers"), (99, "thunderstorms")]:
        if code <= hi:
            return label
    return "mixed conditions"


def weather_data(city):
    import requests
    g = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                     params={"name": city, "count": 1}, timeout=10).json()
    if not g.get("results"):
        return None
    p = g["results"][0]
    w = requests.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": p["latitude"], "longitude": p["longitude"],
        "current": "temperature_2m,weather_code,wind_speed_10m"}, timeout=10).json()["current"]
    return {"city": p["name"], "temp": round(w["temperature_2m"]),
            "desc": _weather_text(w["weather_code"]), "wind": round(w["wind_speed_10m"])}


def weather(city):
    d = weather_data(city)
    if not d:
        return f"I couldn't find a place called {city}."
    return (f"In {d['city']} it's {d['temp']} degrees Celsius with {d['desc']}, "
            f"wind {d['wind']} kilometres per hour.")


reminders = 0  # pending reminder count (shown on the HUD)


def _remind(secs, task):
    global reminders
    reminders += 1

    def fire():
        global reminders
        reminders -= 1
        if notify:
            notify(f"Reminder: {task}")
    threading.Timer(secs, fire).start()


def _addr(who):
    who = who.strip()
    if who in config.CONTACTS:
        return config.CONTACTS[who]
    a = who.replace(" at ", "@").replace(" dot ", ".").replace(" ", "")
    return a if re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", a) else None


def try_skill(text, remote=False):
    """Return (reply, action) if a skill handled it, else None.
    action is "exit" to quit, "forget" to clear memory, or None."""
    global _pending
    t = _clean(text)
    raw = text.lower().strip().rstrip(".!?")

    if _pending and not remote:  # approval gate for risky actions
        action, _pending = _pending, None
        if t in ("yes", "yes please", "confirm", "do it", "go ahead"):
            action()
            return "Done.", None
        return "Cancelled.", None

    if re.search(r"who (created|made|built|designed|developed|programmed|invented) (you|u)|who is your (creator|maker|developer)|who s your (creator|maker|developer)", t):
        return f"{config.CREATOR} created me.", None
    if t in ("goodbye", "exit", "quit", "go to sleep", "bye"):
        return "Goodbye.", "exit"
    if t in ("forget everything", "forget this", "clear memory", "start over"):
        return "Done. Memory cleared.", "forget"
    if (re.search(r"what time|the time|current time", t) and len(t.split()) < 7) or t == "time":
        return "It's " + datetime.datetime.now().strftime("%I:%M %p").lstrip("0") + ".", None
    if "date" in t.split() or "what day" in t:
        return "Today is " + datetime.datetime.now().strftime("%A, %B %d.").replace(" 0", " "), None

    import knowledge
    for fn in (knowledge.calc, knowledge.convert, knowledge.define):
        answer = fn(raw)
        if answer:
            return answer, None

    if "weather" in t:
        m = re.search(r"weather (?:in|at|for) (.+)", t)
        city = m.group(1) if m else config.HOME_CITY
        if not city:
            return "Which city? Or set HOME_CITY in my config file.", None
        try:
            return weather(city), None
        except Exception:
            return "I couldn't reach the weather service.", None

    m = re.match(r"remind me in (\w+) (second|minute|hour)s? (?:to |that )?(.+)", t)
    if m:
        n = int(m.group(1)) if m.group(1).isdigit() else WORD_NUM.get(m.group(1))
        if n:
            secs = n * {"second": 1, "minute": 60, "hour": 3600}[m.group(2)]
            _remind(secs, m.group(3))
            return f"Okay, I'll remind you in {n} {m.group(2)}{'s' if n > 1 else ''}.", None

    if t.startswith("remember "):
        note = re.sub(r"^remember (that )?", "", t)
        with open(settings.NOTES, "a", encoding="utf-8") as f:
            f.write(note + "\n")
        return "Noted. I'll remember that.", None
    if t in ("what do you remember", "what did i tell you", "read my notes"):
        return (settings.read_notes().replace("\n", ". ") or "I have no notes yet."), None
    if t == "clear my notes":
        settings.NOTES.unlink(missing_ok=True)
        return "Notes cleared.", None

    # ---- Desktop control + vision ----
    if remote and (t.startswith(("close ", "take a screenshot", "show desktop", "switch window", "vision mode", "camera mode", "screen mode"))
                   or re.search(r"what do you see|look at me|what am i holding|look at this|use (the|your) camera|can you see me", t)):
        return LOCAL, None
    if re.fullmatch(r"(turn on |enable )?(vision|camera) mode( on)?|(camera|vision) mode on", t):
        globals()["vision_mode"] = "camera"
        import hud
        hud.push(vision="camera")
        return "Vision mode on. I'll look through the camera for every question.", None
    if re.fullmatch(r"(turn on |enable )?screen (vision )?mode( on)?", t):
        globals()["vision_mode"] = "screen"
        import hud
        hud.push(vision="screen")
        return "Screen vision mode on. I'll look at your screen for every question.", None
    if re.fullmatch(r"(turn off |disable )?(vision|camera|screen)( vision)? mode( off)?|(vision|camera|screen) mode off", t) and "on" not in t.split():
        globals()["vision_mode"] = None
        import hud
        hud.push(vision="")
        return "Vision mode off.", None
    if re.search(r"what do you see|look at me|what am i holding|look at this|use (the|your) camera|can you see me", t):
        try:
            import screen
            return screen.ask("camera", "Describe what you see in this camera image."), None
        except Exception:
            return "I couldn't use the camera. Check camera permission and the vision model.", None
    if t == "take a screenshot":
        try:
            from PIL import ImageGrab
            from pathlib import Path
            import datetime
            p = Path.home() / "Pictures" / f"friday_{datetime.datetime.now():%Y%m%d_%H%M%S}.png"
            p.parent.mkdir(exist_ok=True)
            ImageGrab.grab().save(p)
            settings.log(f"screenshot {p}")
            return "Screenshot saved in your Pictures folder.", None
        except Exception:
            return "I couldn't take a screenshot.", None
    if t in ("show desktop", "switch window"):
        try:
            _combo(*((0x5B, 0x44) if t == "show desktop" else (0x12, 0x09)))
            return "Okay.", None
        except Exception:
            return "That only works on Windows.", None
    m = re.match(r"close (.+)", t)
    if m and m.group(1) not in ("window", "this"):
        import apps
        exe = apps.exe_for(m.group(1))
        settings.log(f"close requested: {exe}")
        _pending = lambda: subprocess.Popen(["taskkill", "/IM", exe], creationflags=0x08000000)
        return f"Close {m.group(1)}? Unsaved work may be lost. Say yes to confirm.", None

    if t in KEYS:
        if remote:
            return LOCAL, None
        settings.log(f"media key: {t}")
        try:
            _key(*KEYS[t])
            return "Okay.", None
        except Exception:
            return "I can only control media keys on Windows.", None
    if t in ("lock the computer", "lock my pc", "lock screen"):
        if remote:
            return LOCAL, None
        settings.log("lock screen")
        try:
            import ctypes
            ctypes.windll.user32.LockWorkStation()
            return "Locking.", None
        except Exception:
            return "I can only lock the screen on Windows.", None
    if t in ("shut down the computer", "shutdown the computer", "shut down my pc"):
        if remote:
            return LOCAL, None
        settings.log("shutdown requested")
        _pending = lambda: subprocess.Popen("shutdown /s /t 15", shell=True)
        return "Shut down the computer? Say yes to confirm.", None

    if t.startswith(("search for ", "google ", "open ", "play ")) and remote:
        return LOCAL, None
    if t.startswith("search for ") or t.startswith("google "):
        query = t[11:] if t.startswith("search for ") else t[7:]
        webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(query))
        return f"Searching for {query}.", None
    m = re.match(r"open ([a-z0-9-]+(?:\.[a-z0-9-]+)+)$", raw)
    if m:
        webbrowser.open("https://" + m.group(1))
        return f"Opening {m.group(1)}.", None
    m = re.match(r"play (.+) on youtube$", raw)
    if m:
        webbrowser.open("https://www.youtube.com/results?search_query=" + urllib.parse.quote(m.group(1)))
        return f"Searching YouTube for {m.group(1)}.", None
    if t.startswith("open "):
        name = t[5:].strip()
        if name in SITES:
            webbrowser.open(SITES[name])
            return f"Opening {name}.", None
        if name in APPS:
            try:
                subprocess.Popen(APPS[name])
                return f"Opening {name}.", None
            except Exception:
                return f"I couldn't open {name} on this computer.", None
        import apps
        found = apps.launch(name)
        settings.log(f"open app: {name} -> {found}")
        return (f"Opening {found}.", None) if found else (f"I couldn't find an app called {name}.", None)
    # ---- Gmail / Calendar / Screen / Web ----
    if t in ("check my email", "check my emails", "read my emails", "read my email", "any new emails"):
        try:
            import mail
            return mail.unread(), None
        except RuntimeError:
            return "Add your Gmail address and app password to keys.env first.", None
        except Exception:
            return "I couldn't reach Gmail.", None
    m = re.match(r"draft (?:an? )?e-?mail to (.+?) (?:saying|that says|about|telling (?:him|her|them)) (.+)", raw)
    if m:
        to = _addr(m.group(1))
        if not to:
            return "I don't know that contact. Add them to CONTACTS in my config file.", None
        try:
            import mail
            mail.draft(to, m.group(2))
            settings.log(f"email draft to {to}")
            return f"Draft saved for {to}. I never send emails, check it in Gmail.", None
        except RuntimeError:
            return "Add your Gmail address and app password to keys.env first.", None
        except Exception:
            return "I couldn't save that draft.", None
    if re.search(r"calendar|agenda|schedule", t) and not t.startswith("schedule a"):
        try:
            import gcal
            return gcal.agenda(1 if "tomorrow" in t else 0), None
        except RuntimeError:
            return "Add your calendar link to keys.env first.", None
        except Exception:
            return "I couldn't read your calendar.", None
    if re.search(r"on my screen|look at my screen|what am i looking at|read my screen", t):
        if remote:
            return LOCAL, None
        try:
            import screen
            return screen.ask("screen", "Describe what is on this screen."), None
        except Exception:
            return "I couldn't read the screen. Is your vision model pulled in Ollama?", None
    m = re.match(r"summari[sz]e (?:the )?(?:page |site |website )?([a-z0-9-]+(?:\.[a-z0-9-]+)+)$", raw)
    if m:
        try:
            import brain
            import requests
            html = requests.get("https://" + m.group(1), timeout=15, headers={"User-Agent": "Mozilla/5.0"}).text
            page = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", html)))[:3500]
            return brain.ask([], f"Summarize this web page in two or three short sentences: {page}"), None
        except Exception:
            return "I couldn't read that page.", None
    return None
