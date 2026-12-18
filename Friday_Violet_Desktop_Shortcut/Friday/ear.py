import collections
import threading
import time

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

import config

SR = 16000
BLOCK = int(SR * 0.03)  # 30 ms


class Ear:
    def __init__(self):
        print("Loading speech model (first run downloads it)...")
        self.model = WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8")
        self.threshold = 0.015
        self.lock = threading.Lock()

    def _stream(self):
        return sd.InputStream(samplerate=SR, channels=1, dtype="float32",
                              blocksize=BLOCK, device=config.MIC_DEVICE)

    def calibrate(self):
        """Measure room noise so we know what counts as speech."""
        print("Measuring background noise, stay quiet for 2 seconds...")
        levels = []
        with self._stream() as s:
            for _ in range(int(2 / 0.03)):
                data, _ = s.read(BLOCK)
                levels.append(float(np.sqrt(np.mean(data[:, 0] ** 2))))
        self.threshold = max(0.012, float(np.mean(levels)) * 3)

    def record(self, wait_seconds=None):
        """Wait for someone to speak and return the audio. None on timeout."""
        pre = collections.deque(maxlen=10)
        frames, started, silent = [], False, 0
        t0, t_start = time.time(), 0.0
        silence_blocks = int(config.SILENCE_SECONDS / 0.03)
        with self._stream() as s:
            while True:
                data, _ = s.read(BLOCK)
                chunk = data[:, 0].copy()
                loud = float(np.sqrt(np.mean(chunk ** 2))) > self.threshold
                if not started:
                    pre.append(chunk)
                    if loud:
                        started, frames, silent, t_start = True, list(pre), 0, time.time()
                    elif wait_seconds and time.time() - t0 > wait_seconds:
                        return None
                else:
                    frames.append(chunk)
                    silent = 0 if loud else silent + 1
                    if silent > silence_blocks or time.time() - t_start > config.MAX_SPEECH_SECONDS:
                        break
        audio = np.concatenate(frames)
        return audio if len(audio) > SR * 0.3 else None

    def transcribe(self, audio) -> str:
        """audio = numpy array from record(), or a file path (Telegram voice notes)."""
        with self.lock:
            segments, _ = self.model.transcribe(audio, language="en", beam_size=1,
                                                condition_on_previous_text=False)
            return " ".join(seg.text for seg in segments).strip()
