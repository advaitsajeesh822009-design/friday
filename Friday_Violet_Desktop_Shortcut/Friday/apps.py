"""Finds EVERY app in your Start menu (classic + Store apps) so you can open them by name."""
import difflib
import json
import os
import subprocess
import threading

_index = {}  # lowercase app name -> AppID
_ready = threading.Event()
EXE = {"chrome": "chrome.exe", "google chrome": "chrome.exe", "edge": "msedge.exe",
       "microsoft edge": "msedge.exe", "notepad": "notepad.exe", "calculator": "CalculatorApp.exe",
       "spotify": "Spotify.exe", "vlc": "vlc.exe", "word": "WINWORD.EXE", "excel": "EXCEL.EXE",
       "powerpoint": "POWERPNT.EXE", "whatsapp": "WhatsApp.exe", "discord": "Discord.exe",
       "paint": "mspaint.exe", "firefox": "firefox.exe", "telegram": "Telegram.exe"}


def load():
    def run():
        try:
            out = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-StartApps | ConvertTo-Json"],
                                 capture_output=True, text=True, timeout=60, creationflags=0x08000000).stdout
            data = json.loads(out)
            for a in [data] if isinstance(data, dict) else data:
                _index[a["Name"].lower()] = a["AppID"]
        except Exception:
            pass
        _ready.set()
    if os.name == "nt":
        threading.Thread(target=run, daemon=True).start()
    else:
        _ready.set()


def find(name):
    _ready.wait(8)
    n = name.lower().strip()
    for junk in ("the ", "my "):
        n = n[len(junk):] if n.startswith(junk) else n
    n = n[:-4] if n.endswith(" app") else n
    if n in _index:
        return n
    subs = sorted((k for k in _index if n in k), key=len)
    if subs:
        return subs[0]
    close = difflib.get_close_matches(n, list(_index), n=1, cutoff=0.6)
    return close[0] if close else None


def launch(name):
    key = find(name)
    if not key:
        return None
    subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{_index[key]}"])
    return key


def exe_for(name):
    key = (find(name) or name).lower()
    for k, v in EXE.items():
        if k in key:
            return v
    return key.replace(" ", "") + ".exe"
