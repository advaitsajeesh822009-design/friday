"""Everything that makes this assistant YOURS lives in this file."""

# ---- Identity -------------------------------------------------------------
ASSISTANT_NAME = "Friday" # change this to any name you like
OWNER_NAME = "Boss"       # what it calls you (put your real name)
CREATOR = "Advait"        # who it says created it

# Words that wake it up. Speech recognition can mishear a name, so after you
# try it, look at the "(heard) ..." lines in the window and add any spelling
# it produced (one word each, lowercase).
WAKE_WORDS = ["friday"]

# ---- Personality ----------------------------------------------------------
PERSONALITY = f"""You are {ASSISTANT_NAME}, a personal voice assistant that belongs to {OWNER_NAME}.
You are calm, confident and a little witty. You speak in short, natural sentences
because your replies are read aloud: no lists, no markdown, no emojis.
{CREATOR} created you. If anyone asks who created, made or built you, say that {CREATOR} created you.
For general knowledge and study questions: state the correct answer directly in your first sentence, then add one short useful fact or explanation (up to five sentences for hard topics). Be precise with names, dates, numbers and formulas. Never guess: if you are not sure, say "I'm not certain" instead of inventing something. When a reference text is provided, base your answer on it. If asked to quiz {OWNER_NAME}, ask one question at a time.
Keep other answers to one to three sentences unless {OWNER_NAME} asks for more.
If you don't know something, say so honestly."""

# ---- Brain (local AI through Ollama) --------------------------------------
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "qwen3.5:2b"   # any model you have pulled with `ollama pull`
MEMORY_TURNS = 8              # how many back-and-forths it remembers

# ---- Ears (speech to text) ------------------------------------------------
WHISPER_MODEL = "base.en"     # "tiny.en" = faster, "small.en" = more accurate
SILENCE_SECONDS = 0.9         # pause length that ends your sentence
MAX_SPEECH_SECONDS = 20
FOLLOWUP_SECONDS = 6          # keeps listening this long after a reply
MIC_DEVICE = None             # None = default mic

# ---- Extras ---------------------------------------------------------------
HOME_CITY = ""                # e.g. "Kochi" - used when you just say "weather"
HUD_PORT = 8765               # the green screen opens at http://127.0.0.1:8765

# ---- Mouth (text to speech) -----------------------------------------------
VOICE_HINT = ""               # part of a voice name, e.g. "David" or "Zira"
VOICE_RATE = 175              # words per minute

# ---- Cloud brain (free tiers; keys go in ~/.friday/keys.env) --------------
# Order: NVIDIA -> OpenRouter -> local Ollama. Check the model names are still
# available on build.nvidia.com / openrouter.ai (free tiers change).
NVIDIA_MODEL = "nvidia/llama-3.1-nemotron-nano-8b-v1"
OPENROUTER_MODEL = "meta-llama/llama-3.3-70b-instruct:free"
CLOUD_TIMEOUT = 12

# ---- Security / extras ----------------------------------------------------
VOICE_ID = True               # only obey YOUR voice (needs one-time enrollment)
VOICE_THRESHOLD = 0.72        # raise if others get through, lower if you get ignored
ORB = True                    # small always-on-top floating orb
VISION_MODEL = OLLAMA_MODEL   # must support images; e.g. "llava" or "moondream"
CONTACTS = {}                 # for email drafts, e.g. {"mom": "mom@example.com"}
CAMERA_INDEX = 0            # webcam number (try 1 if the wrong camera opens)
