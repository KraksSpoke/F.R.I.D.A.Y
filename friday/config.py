import os

# "ollama" (local, free, no key) or "claude" (needs ANTHROPIC_API_KEY)
BACKEND = os.environ.get("FRIDAY_BACKEND", "ollama")

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "gemma3:4b")  # small, decent Danish; swap if weak

OLLAMA_KEEP_ALIVE = "30m"  # default 5m unloads the model, costing ~30 s on the next question

# Voice: Fish Audio (online, needs FISH_API_KEY); FRIDAY_TTS=off mutes everything.
TTS_ENABLED = os.environ.get("FRIDAY_TTS", "on") != "off"
FISH_VOICE_ID = os.environ.get("FISH_VOICE_ID", "5bbd039a382c483fa5f6a1fed89d0b2c")
FISH_MODEL = "s1"

CLAUDE_MODEL = "claude-sonnet-5-5"
MAX_TOKENS = 200  # spoken answers are short; also caps slow CPU generation

SYSTEM_PROMPT = (
    "You are F.R.I.D.A.Y, a voice assistant. Answer in the user's language "
    "(Danish or English). Keep replies short and natural to read aloud: "
    "no markdown, no lists, no emoji."
)
