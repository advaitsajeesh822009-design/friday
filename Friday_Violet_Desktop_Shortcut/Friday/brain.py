import re

import requests

import config
import settings

PROVIDERS = [("NVIDIA_API_KEY", "https://integrate.api.nvidia.com/v1/chat/completions", "NVIDIA_MODEL"),
             ("OPENROUTER_API_KEY", "https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_MODEL")]
_SECRETS = [(r"\b(?:nvapi|sk-or|sk)-[A-Za-z0-9_\-]{10,}", "[key]"),
            (r"\b\d(?:[ -]?\d){12,18}\b", "[card]"),
            (r"(?i)\b(otp|code|pin|password)\b([^0-9a-z]{0,6})([0-9]{4,8})\b", r"\1\2[hidden]")]


def redact(text):
    """Strip keys, card numbers and codes before anything goes to a cloud model."""
    for pat, rep in _SECRETS:
        text = re.sub(pat, rep, text)
    return text


def _cloud(messages):
    for key_name, url, model_attr in PROVIDERS:
        key = settings.get(key_name)
        if not key:
            continue
        try:
            r = requests.post(url, headers={"Authorization": f"Bearer {key}"}, timeout=config.CLOUD_TIMEOUT,
                              json={"model": getattr(config, model_attr), "messages": messages, "max_tokens": 400, "temperature": 0.3})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"({key_name.split('_')[0]} failed: {e}; trying next)")
    return None


def _local(messages):
    body = {"model": config.OLLAMA_MODEL, "messages": messages, "stream": False, "options": {"temperature": 0.3}}
    try:
        r = requests.post(config.OLLAMA_URL, json={**body, "think": False}, timeout=180)
        if r.status_code == 400:  # model doesn't support the "think" flag
            r = requests.post(config.OLLAMA_URL, json=body, timeout=180)
        r.raise_for_status()
        return r.json()["message"]["content"], True
    except requests.ConnectionError:
        return "I can't reach my brain. Please start Ollama.", False
    except Exception as e:
        return f"Something went wrong with my brain: {e}", False


def _with_context(msgs, context, question):
    if not context:
        return msgs
    msgs = list(msgs)
    msgs[-1] = {**msgs[-1], "content": f"Reference text (Wikipedia):\n{context}\n\nUsing the reference, answer this question "
                "accurately and directly. If the reference does not contain the answer, say so briefly and only add what "
                f"you are certain of.\nQuestion: {question}"}
    return msgs


def ask(history, user_text, context=None):
    history.append({"role": "user", "content": user_text})
    del history[:-config.MEMORY_TURNS * 2]
    notes = settings.read_notes()
    system = config.PERSONALITY + (f"\nThings {config.OWNER_NAME} asked you to remember:\n{notes}" if notes else "")
    reply = None
    if settings.get("NVIDIA_API_KEY") or settings.get("OPENROUTER_API_KEY"):
        safe = [{"role": "system", "content": redact(system).replace(config.OWNER_NAME, "<owner>")}]
        safe += [{"role": m["role"], "content": redact(m["content"])} for m in history]
        reply = _cloud(_with_context(safe, redact(context) if context else None, user_text))
        if reply:
            reply = reply.replace("<owner>", config.OWNER_NAME)
    if reply is None:
        reply, ok = _local(_with_context([{"role": "system", "content": system}] + history, context, user_text))
        if not ok:
            history.pop()
            return reply
    reply = re.sub(r"<think>.*?</think>", "", reply, flags=re.S).strip()
    history.append({"role": "assistant", "content": reply})
    return reply or "I have nothing to say to that."
