import sys
import threading

import assistant
import config
import hud
import skills
from wake import find_wake

SENTENCES = ["The quick brown fox jumps over the lazy dog.",
             "My voice is my password, so please verify me.",
             "Today is a great day to build something new."]


def enroll(ear, vid, speak):
    speak("Let's learn your voice. I'll give you three sentences. Read each one after I say it.")
    for s in SENTENCES:
        speak(f"Please say: {s}")
        audio = ear.record(wait_seconds=15)
        if audio is not None:
            vid.add(audio)
    speak("Voice saved. I will only obey you now." if vid.save() else "That didn't work. Say, learn my voice, to try again.")


def main():
    if "--voices" in sys.argv:
        from mouth import list_voices
        list_voices()
        return

    from ear import Ear
    from mouth import speak
    import orb
    import tg
    import voiceid

    hud.start()
    import apps
    apps.load()
    if config.ORB:
        orb.start()
    skills.notify = speak
    ear = Ear()
    ear.calibrate()
    vid = voiceid.VoiceID()
    import stats
    stats.start()
    stats.set_info(vid)
    threading.Thread(target=tg.run, args=(assistant.respond, ear.transcribe), daemon=True).start()
    history = []
    speak(f"{config.ASSISTANT_NAME} online. Say my name when you need me.")
    if vid.available and not vid.enrolled:
        enroll(ear, vid, speak)

    try:
        while True:
            audio = ear.record()
            if audio is None:
                continue
            text = ear.transcribe(audio)
            if not text:
                continue
            print(f"(heard) {text}")
            rest = find_wake(text)
            if rest is None:
                continue
            if not vid.is_owner(audio):
                print("(ignored: not your voice)")
                continue
            hud.push(state="listening", you="", reply="")
            if not rest:
                speak("Yes?")
                hud.push(state="listening")
                audio = ear.record(wait_seconds=6)
                rest = ear.transcribe(audio) if audio is not None and vid.is_owner(audio) else ""

            while rest:  # conversation mode: no wake word needed for follow-ups
                print(f"You: {rest}")
                hud.push(state="thinking", you=rest, reply="")
                t = skills._clean(rest)
                if t == "learn my voice" and vid.available:
                    enroll(ear, vid, speak)
                    stats.set_info(vid)
                    break
                if t == "forget my voice":
                    vid.forget()
                    stats.set_info(vid)
                    speak("Voice ID turned off. Say, learn my voice, to turn it back on.")
                    break
                reply, action = assistant.respond(rest, history)
                if action == "forget":
                    history.clear()
                speak(reply)
                if action == "exit":
                    return
                hud.push(state="listening")
                audio = ear.record(wait_seconds=config.FOLLOWUP_SECONDS)
                rest = ear.transcribe(audio) if audio is not None and vid.is_owner(audio) else ""
            hud.push(state="idle", you="", reply="")
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
