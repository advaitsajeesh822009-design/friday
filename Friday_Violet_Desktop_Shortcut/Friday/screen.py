"""Vision: screenshot or webcam frame goes ONLY to your local Ollama vision model."""
import base64
import io

import requests

import config


def _screen_jpeg():
    from PIL import ImageGrab
    img = ImageGrab.grab()
    img.thumbnail((1280, 1280))
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=80)
    return buf.getvalue()


def _camera_jpeg():
    import cv2
    cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW)
    ok, frame = False, None
    for _ in range(6):  # first frames are dark while auto-exposure settles
        ok, frame = cap.read()
    cap.release()
    if not ok:
        raise RuntimeError("no camera")
    scale = 1280 / max(frame.shape[:2])
    if scale < 1:
        frame = cv2.resize(frame, None, fx=scale, fy=scale)
    return cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes()


def ask(source, question):
    """source = "screen" or "camera"."""
    jpeg = _camera_jpeg() if source == "camera" else _screen_jpeg()
    r = requests.post(config.OLLAMA_URL, timeout=180, json={
        "model": config.VISION_MODEL, "stream": False,
        "messages": [{"role": "user", "images": [base64.b64encode(jpeg).decode()],
                      "content": question + " Answer in two or three short spoken sentences."}]})
    r.raise_for_status()
    return r.json()["message"]["content"].strip()
