import os

# "ollama" (local, free, no key) or "claude" (needs ANTHROPIC_API_KEY)
BACKEND = os.environ.get("FRIDAY_BACKEND", "ollama")

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "gemma3:4b")  # small, decent Danish; swap if weak

CLAUDE_MODEL = "claude-sonnet-5-5"
MAX_TOKENS = 512

SYSTEM_PROMPT = (
    "You are F.R.I.D.A.Y, a voice assistant. Answer in the user's language "
    "(Danish or English). Keep replies short and natural to read aloud: "
    "no markdown, no lists, no emoji."
)
