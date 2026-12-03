"""Simple, private usage stats: visits, questions, samples tried, uploads.

Counts are kept in server memory and copied to a small JSON file in the
server's temp folder, so they survive page reloads and app idling. They reset
when the server itself is replaced (a reboot, or Streamlit Cloud moving the
app), so treat them as "since the last restart". No personal data is stored:
only counts per event and per day.

The owner views them at <site>/?stats=<STATS_KEY>, where STATS_KEY is a secret
set in the app's settings. With no STATS_KEY set, the page is off.
"""

import datetime
import json
import os
import tempfile
import threading

import streamlit as st

_PATH = os.path.join(tempfile.gettempdir(), "chat_with_files_stats.json")

LABELS = {
    "visit": "Visits (new browser sessions)",
    "question": "Questions answered",
    "upload": "Files uploaded by visitors",
    "download": "Chats downloaded",
}


@st.cache_resource
def _store():
    data = {"since": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes"),
            "totals": {}, "days": {}}
    try:
        with open(_PATH) as fh:
            saved = json.load(fh)
        if isinstance(saved, dict) and "totals" in saved and "days" in saved:
            data = saved
    except (OSError, ValueError):
        pass
    return {"data": data, "lock": threading.Lock()}


def record(event: str, n: int = 1):
    """Count one event. Never raises: stats must not break the app."""
    try:
        s = _store()
        today = datetime.date.today().isoformat()
        with s["lock"]:
            d = s["data"]
            d["totals"][event] = d["totals"].get(event, 0) + n
            day = d["days"].setdefault(today, {})
            day[event] = day.get(event, 0) + n
            for old in sorted(d["days"])[:-60]:  # keep 60 days
                del d["days"][old]
            tmp = _PATH + ".tmp"
            with open(tmp, "w") as fh:
                json.dump(d, fh)
            os.replace(tmp, _PATH)
    except Exception:
        pass


def record_once_per_session(event: str):
    flag = f"_stats_{event}_counted"
    if not st.session_state.get(flag):
        st.session_state[flag] = True
        record(event)


def render():
    """The private stats page."""
    d = _store()["data"]
    t = d["totals"]
    st.title("📊 Usage stats")
    st.caption(f"Counting since {d['since'].replace('T', ' ')} UTC (the last server restart). "
               "Streamlit Cloud's own Analytics (Manage app → Analytics) also shows viewers.")
    cols = st.columns(4)
    for col, key in zip(cols, ["visit", "question", "upload", "download"]):
        col.metric(LABELS[key], t.get(key, 0))
    samples = {k.split(":", 1)[1]: v for k, v in t.items() if k.startswith("sample:")}
    if samples:
        st.subheader("Samples tried")
        st.bar_chart(samples, color="#6C4CF1")
    if d["days"]:
        st.subheader("By day")
        rows = []
        for day in sorted(d["days"], reverse=True):
            v = d["days"][day]
            rows.append({"day": day, **{LABELS[k]: v.get(k, 0) for k in LABELS},
                         "Samples tried": sum(n for k, n in v.items() if k.startswith("sample:"))})
        st.dataframe(rows, hide_index=True, use_container_width=True)
