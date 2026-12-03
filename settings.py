"""Settings for running the app locally or as a public website.

Every setting is read from an environment variable, or, if that's unset, from
Streamlit's secrets (the Secrets box on Streamlit Community Cloud, or a local
.streamlit/secrets.toml). Locally they can also go in `.env`.

With PUBLIC_MODE off (the default), the app behaves like a private local tool:
no question caps, audio allowed. Turn PUBLIC_MODE on for a public deployment.
"""

import os

from dotenv import load_dotenv

load_dotenv()  # local .env, if present; hosted platforms set real env vars


def _get(name: str, default: str = "") -> str:
    """An env var, else a top-level Streamlit secret, else the default."""
    value = os.environ.get(name)
    if value is not None and value.strip() != "":
        return value
    try:
        import streamlit as st

        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:  # no secrets file, or not running under Streamlit
        pass
    return default


def _flag(name: str, default: bool) -> bool:
    value = _get(name)
    if value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    try:
        return int(_get(name, str(default)))
    except ValueError:
        return default


PUBLIC_MODE = _flag("PUBLIC_MODE", False)

# Your own key. Leave it unset to require every visitor to bring their own.
OWNER_KEY = _get("ANTHROPIC_API_KEY").strip()

# Let visitors paste their own Anthropic API key (used only for their session,
# never stored). Their questions don't count against the caps below.
ALLOW_VISITOR_KEYS = _flag("ALLOW_VISITOR_KEYS", True)

# Caps that protect the owner's key in public mode.
FREE_QUESTIONS_PER_SESSION = _int("FREE_QUESTIONS_PER_SESSION", 10 if PUBLIC_MODE else 0)
DAILY_QUESTION_CAP = _int("DAILY_QUESTION_CAP", 300 if PUBLIC_MODE else 0)  # 0 = no cap

# Upload limits. The hard per-file size limit is server.maxUploadSize in
# .streamlit/config.toml (10 MB); raise both to allow bigger files locally.
MAX_FILE_MB = _int("MAX_FILE_MB", 10)
MAX_FILES = _int("MAX_FILES", 5 if PUBLIC_MODE else 50)
MAX_QUESTION_CHARS = _int("MAX_QUESTION_CHARS", 2000 if PUBLIC_MODE else 100_000)

# Audio is transcribed on the web server's CPU, which is slow and memory-hungry
# on free hosting. Off by default in public mode.
ALLOW_AUDIO = _flag("ALLOW_AUDIO", not PUBLIC_MODE)
# Keep public transcription small: only the first N seconds of each recording
# (0 = no limit), with a small speech model.
AUDIO_MAX_SECONDS = _int("AUDIO_MAX_SECONDS", 180 if PUBLIC_MODE else 0)
WHISPER_MODEL = _get("WHISPER_MODEL", "base")

# Delete files the app uploaded to Anthropic's Files API once they're older
# than this many hours, sweeping the owner key's whole workspace. Only turn
# this on when the key belongs to a workspace used by this app alone.
FILE_RETENTION_HOURS = _int("FILE_RETENTION_HOURS", 0)  # 0 = sweep off

# Model and effort, overridable without code changes.
MODEL = _get("CLAUDE_MODEL", "claude-opus-5-5")
EFFORT = _get("CLAUDE_EFFORT", "high")

# The public address, used in share links and downloaded chats.
SITE_URL = _get("SITE_URL",
                "https://multi-functionalagenticaiproject-m38ddregsfkwmyym3c3hmx.streamlit.app/")

# Private usage stats page at <site>/?stats=<STATS_KEY>. Empty = page off.
# Read on each request (not once at import) so a key added in the Secrets box
# works without rebooting the app.
def stats_key() -> str:
    return _get("STATS_KEY").strip()

# Show the "Need this for your business?" card after this many questions (0 = never).
HIRE_CARD_AFTER = _int("HIRE_CARD_AFTER", 3)

# Where "Book a call" buttons go. Defaults to the LinkedIn profile in ui.py.
BOOKING_URL = _get("BOOKING_URL").strip()
