"""Learns your voice once, then ignores everyone else (TV, guests, its own speaker)."""
import numpy as np

import config
import settings

FILE = settings.DATA_DIR / "voiceprint.npy"


class VoiceID:
    def __init__(self):
        self.available, self.samples, self.vec = False, [], None
        if not config.VOICE_ID:
            return
        try:
            from resemblyzer import VoiceEncoder
            self.enc = VoiceEncoder("cpu", verbose=False)
            self.available = True
            self.vec = np.load(FILE) if FILE.exists() else None
        except Exception as e:
            print(f"(Voice ID unavailable: {e})")

    @property
    def enrolled(self):
        return self.vec is not None

    def _embed(self, audio):
        from resemblyzer import preprocess_wav
        return self.enc.embed_utterance(preprocess_wav(audio.astype(np.float32), source_sr=16000))

    def add(self, audio):
        try:
            self.samples.append(self._embed(audio))
        except Exception:
            pass

    def save(self):
        if len(self.samples) < 2:
            self.samples = []
            return False
        v = np.mean(self.samples, axis=0)
        self.vec = v / np.linalg.norm(v)
        np.save(FILE, self.vec)
        self.samples = []
        return True

    def forget(self):
        FILE.unlink(missing_ok=True)
        self.vec = None

    def is_owner(self, audio):
        if not (self.available and self.vec is not None):
            return True
        try:
            sim = float(np.dot(self._embed(audio), self.vec))
        except Exception:
            return False  # too short/unclear: fail closed
        print(f"(voice match {sim:.2f}, need {config.VOICE_THRESHOLD})")
        return sim >= config.VOICE_THRESHOLD
