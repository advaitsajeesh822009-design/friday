FRIDAY - MY OWN VOICE AI (Windows)

ONE-TIME SETUP (PowerShell):
  winget install astral-sh.uv
  winget install Ollama.Ollama
  (close and reopen PowerShell)
  ollama pull qwen3.5:2b

RUN: double-click run.bat. First run downloads a lot (~1-2 GB incl. voice ID),
  so be patient. A green full-screen HUD and a floating orb appear.
  First start: Friday asks you to read 3 sentences to learn your voice.
  Then say "Friday", plus your request. Ctrl+C or "goodbye" to stop.

YOUR PRIVATE KEYS: first run creates C:\Users\<you>\.friday\keys.env - open it in
  Notepad and fill in what you want:
  - NVIDIA_API_KEY (build.nvidia.com) / OPENROUTER_API_KEY (openrouter.ai): free fast
    cloud brain. Falls back to local Ollama when offline or rate-limited.
  - GMAIL_ADDRESS + GMAIL_APP_PASSWORD (Google "App password"): read unread, make drafts.
    Needs 2-step verification on and IMAP enabled in Gmail. It never sends mail.
  - GOOGLE_CALENDAR_ICS: calendar settings -> "Secret address in iCal format".
  - TELEGRAM_BOT_TOKEN (@BotFather). Message your bot once; Friday prints your chat id;
    put it in TELEGRAM_CHAT_ID and restart. Text or voice notes in, text replies out.

CAMERA: allow it in Windows Settings > Privacy & security > Camera (desktop apps too).
  Vision needs a model that understands images: ollama pull llava (or moondream),
  then set VISION_MODEL in config.py.

SCREEN DETAILS: full date with day/week number, live CPU/memory/battery, weather
  (set HOME_CITY in config.py), today's calendar, and a status list (brain, voice ID,
  Telegram, email, calendar, reminders, notes).

MAKE IT YOURS: config.py (name, wake word, personality, HOME_CITY, contacts, models).
  Orb: click = open HUD, right-click = hide.

VOICE COMMANDS: time, date, weather (in <city>), remind me in 10 minutes to <task>,
  remember that <note>, what do you remember, open youtube / notepad / github.com,
  play <song> on youtube, search for <text>, summarize <site.com>, volume up/down, mute,
  pause/play, next song, lock the computer, shut down the computer (asks yes),
  check my email, draft an email to <contact> saying <text>, what's on my calendar
  (today / tomorrow), what's on my screen, learn my voice, forget my voice,
  open <any app on your PC> (e.g. open spotify, open word), close <app> (asks yes),
  show desktop, switch window, take a screenshot,
  what do you see / look at me (webcam), what's on my screen,
  vision mode on (every question is answered by looking through the camera),
  screen mode on, vision mode off,
  study: "what is 15 percent of 240", "12 times 7 plus 3", "square root of 144",
  "convert 5 km to miles", "define photosynthesis", any GK question ("who wrote ...",
  "capital of ...", "explain ..."), "quiz me on <topic>". Maths/units/definitions are
  exact; GK questions are checked against Wikipedia first (needs internet).
  forget everything, goodbye. Anything else goes to the AI.
  Actions that change things are written to C:\Users\<you>\.friday\actions.log.
  Telegram can't run computer-control commands (lock, shutdown, open, screen).


DOCUMENT Q&A (VIOLET HUD):
  Use the DOCUMENT INTELLIGENCE panel at the lower-right of the HUD. Choose a file,
  click LOAD FILE, type a question, then click ASK FRIDAY. Supported formats: TXT,
  Markdown, CSV, JSON, PDF, DOCX, XLSX and PPTX. Files are processed locally by Friday,
  held in memory only while Friday is running, and cleared when you click CLEAR or
  close Friday. Maximum upload size is 15 MB; extracted text is capped at 60,000 chars.
  Scanned/image-only PDFs are not OCR'd. Do not upload confidential files unless you
  understand that questions may be sent to your configured cloud AI provider; use the
  local Ollama brain if you want document questions to stay on your computer.


DESKTOP SHORTCUT:
  The first time you run run.bat, Friday attempts to create a Windows desktop
  shortcut named "Friday" automatically. If Windows blocks that, double-click
  "Create Desktop Shortcut.bat" once. After that, launch Friday anytime from
  the desktop shortcut. Keep the project folder in the same location so the
  shortcut continues to work.
