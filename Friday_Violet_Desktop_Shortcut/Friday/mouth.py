import re

import pyttsx3

import config
import hud


def list_voices():
    for v in pyttsx3.init().getProperty("voices"):
        print("-", v.name)


def speak(text: str):
    print(f"{config.ASSISTANT_NAME}: {text}")
    hud.push(state="speaking", reply=text)
    engine = pyttsx3.init()  # fresh engine each time avoids a known hang
    engine.setProperty("rate", config.VOICE_RATE)
    if config.VOICE_HINT:
        for v in engine.getProperty("voices"):
            if config.VOICE_HINT.lower() in v.name.lower():
                engine.setProperty("voice", v.id)
                break
    engine.say(re.sub(r"[*_`#]", "", text))
    engine.runAndWait()
    engine.stop()
    hud.push(state="idle")
