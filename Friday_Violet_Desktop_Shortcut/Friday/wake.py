import difflib
import re

import config


def find_wake(text: str):
    """Return the words after the wake word, or None if it wasn't said."""
    words = re.sub(r"[^a-z0-9' ]", " ", text.lower()).split()
    for i, word in enumerate(words):
        for wake in config.WAKE_WORDS:
            if word == wake or difflib.SequenceMatcher(None, word, wake).ratio() >= 0.8:
                return " ".join(words[i + 1:])
    return None
