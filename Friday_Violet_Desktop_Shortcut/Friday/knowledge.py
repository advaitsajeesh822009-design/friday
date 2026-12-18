"""Accuracy tools for GK/study questions: exact maths, unit conversion, dictionary, Wikipedia."""
import ast
import math
import operator as op
import re
import urllib.parse

import requests

UA = {"User-Agent": "FridayAssistant/1.0 (personal project)"}
_OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv,
        ast.Mod: op.mod, ast.FloorDiv: op.floordiv, ast.Pow: op.pow}
_CUE = re.compile(r"^(what is|what's|whats|calculate|compute|solve|find|how much is)\s+")
_WORDS = [(r"\bplus\b", "+"), (r"\bminus\b", "-"), (r"\b(times|multiplied by|into)\b", "*"),
          (r"\b(divided by|over)\b", "/"), (r"\bto the power (of )?", "**"), (r"\bsquared\b", "**2"),
          (r"\bcubed\b", "**3"), (r"(?<=\d)\s*x\s*(?=\d)", "*"), (r"\^", "**"), (r"\bmod(ulo)?\b", "%")]


def _eval(n):
    if isinstance(n, ast.Expression):
        return _eval(n.body)
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
        return n.value
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
        v = _eval(n.operand)
        return -v if isinstance(n.op, ast.USub) else v
    if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
        a, b = _eval(n.left), _eval(n.right)
        if isinstance(n.op, ast.Pow) and (abs(b) > 100 or abs(a) > 1e6):
            raise ValueError
        return _OPS[type(n.op)](a, b)
    raise ValueError


def _fmt(v):
    if isinstance(v, float) and v == int(v) and abs(v) < 1e15:
        v = int(v)
    return f"{v:,}" if isinstance(v, int) else str(round(v, 6))


def calc(text):
    """Exact arithmetic, never guessed by the AI."""
    s = text.lower().replace(",", "").strip()
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:percent|%) of (\d+(?:\.\d+)?)", s)
    if m:
        return f"The answer is {_fmt(float(m[1]) * float(m[2]) / 100)}."
    m = re.search(r"(square|cube) root of (\d+(?:\.\d+)?)", s)
    if m:
        v = float(m[2])
        return f"The answer is {_fmt(math.sqrt(v) if m[1] == 'square' else round(v ** (1 / 3), 10))}."
    cue = bool(_CUE.match(s))
    s = _CUE.sub("", s).rstrip("?.! ")
    changed = False
    for pat, rep in _WORDS:
        s2 = re.sub(pat, rep, s)
        changed, s = changed or s2 != s, s2
    if not (cue or changed) or not re.fullmatch(r"[\d\s.+\-*/()%]+", s) \
            or not re.search(r"\d\s*(\*\*|[+\-*/%])\s*\(?\d", s):
        return None
    try:
        return f"The answer is {_fmt(_eval(ast.parse(s.strip(), mode='eval')))}."
    except Exception:
        return None


_LEN = {"m": 1, "meter": 1, "metre": 1, "km": 1000, "kilometer": 1000, "kilometre": 1000, "cm": .01,
        "centimeter": .01, "centimetre": .01, "mm": .001, "mile": 1609.344, "foot": .3048, "feet": .3048,
        "ft": .3048, "inch": .0254, "inche": .0254, "yard": .9144}
_MASS = {"kg": 1, "kilogram": 1, "g": .001, "gram": .001, "lb": .45359237, "pound": .45359237,
         "ounce": .028349523, "oz": .028349523, "tonne": 1000}
_TEMP = {"c": "c", "celsius": "c", "centigrade": "c", "f": "f", "fahrenheit": "f", "k": "k", "kelvin": "k"}


def _unit(u):
    u = u.strip().lower().rstrip(".")
    return u[:-1] if u.endswith("s") and len(u) > 2 and u not in _TEMP else u


def convert(text):
    m = re.search(r"convert (-?\d+(?:\.\d+)?)\s*(?:degrees? )?([a-z ]+?) (?:to|into|in) (?:degrees? )?([a-z ]+)$",
                  text.lower().replace(",", "").rstrip("?.! "))
    if not m:
        return None
    v, a, b = float(m[1]), _unit(m[2]), _unit(m[3])
    if a in _TEMP and b in _TEMP:
        c = {"c": v, "f": (v - 32) * 5 / 9, "k": v - 273.15}[_TEMP[a]]
        r = {"c": c, "f": c * 9 / 5 + 32, "k": c + 273.15}[_TEMP[b]]
    else:
        table = next((t for t in (_LEN, _MASS) if a in t and b in t), None)
        if not table:
            return None
        r = v * table[a] / table[b]
    return f"{_fmt(v)} {m[2].strip()} is {_fmt(r)} {m[3].strip()}."


def define(text):
    m = re.match(r"(?:define|meaning of|what is the meaning of|what does) ([a-z\-]+?)(?: mean)?$",
                 text.lower().rstrip("?.! "))
    if not m:
        return None
    try:
        r = requests.get("https://api.dictionaryapi.dev/api/v2/entries/en/" + m[1], timeout=6)
        if r.status_code != 200:
            return None
        meaning = r.json()[0]["meanings"][0]
        return f"{m[1].capitalize()}, {meaning['partOfSpeech']}: {meaning['definitions'][0]['definition'].rstrip('.')}."
    except Exception:
        return None


_Q = re.compile(r"^(who|whom|whose|what|when|where|which|why|how (many|much|far|tall|long|old|big|high|deep|fast)|"
                r"explain|describe|tell me about|name|full form of|capital of|give me)\b")


def wiki(query, n=2):
    r = requests.get("https://en.wikipedia.org/w/api.php", headers=UA, timeout=8, params={
        "action": "query", "list": "search", "srsearch": query, "format": "json", "srlimit": n}).json()
    out = []
    for hit in r["query"]["search"]:
        s = requests.get("https://en.wikipedia.org/api/rest_v1/page/summary/"
                         + urllib.parse.quote(hit["title"].replace(" ", "_")), headers=UA, timeout=8)
        snippet = re.sub(r"<[^>]+>", "", hit.get("snippet", ""))
        extract = s.json().get("extract", "")[:1200] if s.ok else ""
        out.append(f"{hit['title']}: {extract} (search excerpt: {snippet})")
    return "\n\n".join(out) or None


def lookup(text):
    """Reference text from Wikipedia for knowledge questions, or None."""
    t = text.lower().strip()
    if not (_Q.match(t) or t.endswith("?")) or re.search(r"\b(you|your|yourself|me|my|mine|i|we|our)\b", t):
        return None
    query = re.sub(r"^(who|whom|whose|what|when|where|which|why|how|explain|describe|tell me about|name)\b\s*"
                   r"(is|are|was|were|did|does|do|many|much)?\s*(the|a|an)?\s*", "", t).rstrip("?.! ") or t
    try:
        ctx = wiki(query)
        if ctx:
            print("(checked Wikipedia)")
        return ctx
    except Exception:
        return None
