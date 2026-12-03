"""Chat with your files: a Streamlit UI over Claude.

Run:  streamlit run app.py

Works as a private local tool by default. Set PUBLIC_MODE=1 (see settings.py
and DEPLOY.md) to run it as a public website with usage caps and upload limits.
"""

import datetime
import importlib
import os
import threading
import urllib.parse

import anthropic
import streamlit as st

import settings
import share
import stats
import tables
import ui

# Streamlit re-runs this file on each interaction but keeps imported modules
# cached. After a deploy that changes ui.py, the server could pair new app.py
# with an old ui module (AttributeError: ui.features). Reloading the small,
# side-effect-free modules keeps the two in step without an app reboot.
settings = importlib.reload(settings)
ui = importlib.reload(ui)
share = importlib.reload(share)
stats = importlib.reload(stats)
tables = importlib.reload(tables)
from agent import OVERVIEW_QUESTION, format_answer, run_turn, split_suggestions
from file_handlers import AUDIO_EXTS, SUPPORTED, kind_of, to_blocks

st.set_page_config(page_title="Chat with your files · Ask your files anything",
                   page_icon="💬", layout="wide", initial_sidebar_state="auto")


# ---------------------------------------------------------------- clients

@st.cache_resource
def owner_client():
    """One shared client on the owner's key (None if no key is configured)."""
    return anthropic.Anthropic(api_key=settings.OWNER_KEY) if settings.OWNER_KEY else None


def visitor_client(key: str):
    """A client on the visitor's own key, kept only in their session."""
    ss = st.session_state
    if ss.get("visitor_client_key") != key:
        ss.visitor_client = anthropic.Anthropic(api_key=key)
        ss.visitor_client_key = key
    return ss.visitor_client


# ---------------------------------------------------------------- usage caps

@st.cache_resource
def daily_counter():
    """Questions answered on the owner's key today, shared by all visitors.

    Lives in server memory, so it resets if the app restarts. It is a safety
    net; the real budget guard is the spend limit set in the Claude Console.
    """
    return {"day": None, "count": 0, "lock": threading.Lock()}


def take_daily_slot() -> bool:
    if settings.DAILY_QUESTION_CAP <= 0:
        return True
    c = daily_counter()
    today = datetime.date.today().isoformat()
    with c["lock"]:
        if c["day"] != today:
            c["day"], c["count"] = today, 0
        if c["count"] >= settings.DAILY_QUESTION_CAP:
            return False
        c["count"] += 1
        return True


def give_back_daily_slot():
    if settings.DAILY_QUESTION_CAP <= 0:
        return
    c = daily_counter()
    with c["lock"]:
        c["count"] = max(0, c["count"] - 1)


# ---------------------------------------------------------------- file cleanup

def delete_files(client, file_ids):
    """Best-effort delete of files this session put in the Files API."""
    for fid in file_ids:
        try:
            client.files.delete(fid)
        except anthropic.APIError:
            pass


@st.cache_data(ttl=3600, show_spinner=False)
def sweep_old_files(hours: int) -> int:
    """Delete owner-workspace files older than `hours`. Runs at most hourly.

    Visitors who close the tab never click "Start over", so this catches their
    files. It touches every file in the key's workspace, which is why it's off
    unless FILE_RETENTION_HOURS is set (use a workspace for this app only).
    """
    client = owner_client()
    if client is None or hours <= 0:
        return 0
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)
    deleted = 0
    try:
        for f in client.files.list():
            if f.created_at < cutoff:
                try:
                    client.files.delete(f.id)
                    deleted += 1
                except anthropic.APIError:
                    pass
    except anthropic.APIError:
        pass
    return deleted


def file_ids_in(blocks) -> list[str]:
    ids = []
    for b in blocks:
        if b.get("type") == "container_upload":
            ids.append(b["file_id"])
        elif b.get("source", {}).get("type") == "file":
            ids.append(b["source"]["file_id"])
    return ids


# ---------------------------------------------------------------- state

def init_state():
    ss = st.session_state
    ss.setdefault("messages", [])        # API-format history sent to Claude
    ss.setdefault("chat", [])            # what the UI shows: (role, text, images, sources)
    ss.setdefault("pending", [])         # blocks for files not yet sent
    ss.setdefault("loaded", {})          # file name -> kind
    ss.setdefault("container_id", None)
    ss.setdefault("file_ids", [])        # Files API ids to delete on "Start over"
    ss.setdefault("free_used", 0)        # questions asked on the owner's key
    ss.setdefault("chat_owner", None)    # "owner" or "visitor": whose key the chat is on


def reset_chat(client):
    ss = st.session_state
    if client is not None:
        delete_files(client, ss.file_ids)
    for key in ("messages", "chat", "pending", "loaded", "container_id",
                "file_ids", "chat_owner", "prompt_key"):
        ss.pop(key, None)
    ss.uploader_round = ss.get("uploader_round", 0) + 1  # clears the uploader widget


# ---------------------------------------------------------------- sidebar

def pick_client():
    """Return (client, who) for this visitor, where who is 'visitor' or 'owner'."""
    key = ""
    if settings.ALLOW_VISITOR_KEYS:
        with st.sidebar.expander("Use your own API key",
                                 expanded=not settings.OWNER_KEY):
            key = st.text_input(
                "Anthropic API key", type="password", placeholder="sk-ant-...",
                help="Used only for your session and never stored. Get one at "
                     "platform.claude.com. Usage is billed to your account.",
            ).strip()
    if key:
        return visitor_client(key), "visitor"
    return owner_client(), "owner"


def allowed_types():
    exts = [e for e in SUPPORTED if settings.ALLOW_AUDIO or e not in AUDIO_EXTS]
    return [e.lstrip(".") for e in exts]


def add_file(client, name: str, data: bytes, size: int, sample: bool = False):
    """Check one file against the limits and queue it for the next question."""
    ss = st.session_state
    if name in ss.loaded:
        return
    if len(ss.loaded) >= settings.MAX_FILES:
        st.warning(f"Skipped {name}: the limit is {settings.MAX_FILES} files. "
                           "Click Start over to use different files.")
        ss.loaded[name] = "skipped"
        return
    if size > settings.MAX_FILE_MB * 1024 * 1024:
        st.warning(f"Skipped {name}: larger than {settings.MAX_FILE_MB} MB.")
        ss.loaded[name] = "too large"
        return
    if kind_of(name) == "audio" and not settings.ALLOW_AUDIO:
        ss.loaded[name] = "audio not available here"
        return
    label = f"Preparing {name}…"
    if kind_of(name) == "audio":
        label = f"Transcribing {name}" + (
            f" (first {settings.AUDIO_MAX_SECONDS // 60} min)…" if settings.AUDIO_MAX_SECONDS
            else "…")
    with st.status(label):
        try:
            kind, blocks = to_blocks(client, name, data, settings.AUDIO_MAX_SECONDS,
                                     settings.WHISPER_MODEL)
        except Exception as e:  # show the problem, keep the app running
            st.error(f"{name}: {e}")
            ss.loaded[name] = "error"
            return
    ss.loaded[name] = kind
    ss.pending.extend(blocks)
    ss.file_ids.extend(file_ids_in(blocks))
    if not sample:
        ss.prompt_key = None  # their own file: offer general questions
        ss.want_overview = True
        stats.record("upload")


KIND_ICONS = {"table": "📊", "text": "📝", "pdf": "📄", "image": "🖼️", "audio": "🎧"}


def file_picker(client):
    """The upload box. It sits on the main page, not the sidebar, because
    phones hide the sidebar and visitors there couldn't find it."""
    ss = st.session_state
    limits = f"Up to {settings.MAX_FILES} files, {settings.MAX_FILE_MB} MB each."
    uploads = st.file_uploader(
        "Upload CSV, Excel, text, PDF or images" + (" or audio" if settings.ALLOW_AUDIO else ""),
        type=allowed_types(),
        accept_multiple_files=True,
        help=limits,
        key=f"uploader_{ss.get('uploader_round', 0)}",
    )
    for f in uploads or []:
        add_file(client, f.name, f.getvalue(), f.size)
    if ss.pop("want_overview", False):
        ss.queued_overview = True  # next run asks for an overview of the new file(s)
        st.rerun()


def language_picker():
    # Kept in our own session key (not the widget's), so the choice survives the
    # picker moving between the landing page and the chat view.
    ss = st.session_state
    current = ss.get("lang_choice", ui.LANGUAGES[0])
    ss.lang_choice = st.selectbox("🌐 Answer language", ui.LANGUAGES,
                                  index=ui.LANGUAGES.index(current),
                                  help="Auto answers in the language you ask in.")


def answer_language():
    lang = st.session_state.get("lang_choice") or ui.LANGUAGES[0]
    return None if lang == ui.LANGUAGES[0] else lang


def real_files():
    return [n for n, k in st.session_state.loaded.items()
            if k not in ("skipped", "too large", "error", "audio not available here")]


def table_download(text: str, key: str):
    found = tables.find_tables(text)
    if found:
        st.download_button(
            "📊 Download table as spreadsheet" if len(found) == 1
            else f"📊 Download {len(found)} tables as a spreadsheet",
            tables.to_xlsx(found), file_name="answer-tables.xlsx", key=key,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


def sidebar(client):
    ss = st.session_state
    st.sidebar.markdown("### 📁 Your files")
    if client is None:
        st.sidebar.info("Paste an Anthropic API key above to start.")
        return
    if not ss.loaded:
        st.sidebar.caption("Nothing uploaded yet. Use the upload box on the page.")
    for name, kind in ss.loaded.items():
        icon = KIND_ICONS.get(kind, "⚠️")
        st.sidebar.markdown(f"{icon} **{name}** <span style='color:#8A84A3'>· {kind}</span>",
                            unsafe_allow_html=True)
    if (ss.loaded or ss.chat) and st.sidebar.button("↺ Start over", use_container_width=True):
        reset_chat(client)
        st.rerun()
    if settings.PUBLIC_MODE:
        st.sidebar.caption(
            "Privacy: files are kept only for this browser session and sent to "
            "Anthropic's API to answer your questions. Click Start over to delete "
            "them. Don't upload anything sensitive.")


# ---------------------------------------------------------------- answers

def show_images(client, file_ids):
    images = []
    for fid in file_ids:
        meta = client.files.retrieve_metadata(fid)
        data = client.files.download(fid).read()
        if meta.filename.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
            st.image(data, caption=os.path.basename(meta.filename))
            images.append(data)
        else:
            st.download_button(f"Download {os.path.basename(meta.filename)}", data,
                               file_name=os.path.basename(meta.filename), key=fid)
    return images


def show_sources(sources):
    """List the passages behind the [n] markers in an answer."""
    if not sources:
        return
    ui.sources_strip(sources)
    with st.expander("Show the quoted passages"):
        for s in sources:
            where = f", {s['location']}" if s["location"] else ""
            quote = s["quote"].replace("\n", " ")
            st.markdown(f"**[{s['number']}] {s['title']}{where}**\n\n> {quote}")


def chat_footer():
    """Below the chat: the hire-me card (after a few questions) and share buttons."""
    ss = st.session_state
    if not ss.chat:
        return
    asked = sum(1 for role, *_ in ss.chat if role == "user")
    if settings.HIRE_CARD_AFTER and asked >= settings.HIRE_CARD_AFTER:
        ui.hire_card()
    page = share.chat_html(ss.chat, [n for n, k in ss.loaded.items()
                                     if k not in ("skipped", "too large", "error")],
                           settings.SITE_URL, ui.AUTHOR_NAME, ui.AUTHOR_URL or settings.SITE_URL)
    left, right = st.columns(2)
    left.download_button("⬇️ Download this chat", page, file_name="chat-with-your-files.html",
                         mime="text/html", use_container_width=True,
                         on_click=stats.record, args=("download",),
                         help="A web page with the answers and charts. Open it and use "
                              "Print → Save as PDF for a PDF.")
    right.link_button("🔗 Share this app on LinkedIn",
                      "https://www.linkedin.com/sharing/share-offsite/?url="
                      + urllib.parse.quote(settings.SITE_URL, safe=""),
                      use_container_width=True)


def quota_note(who):
    if who != "owner" or settings.FREE_QUESTIONS_PER_SESSION <= 0:
        return
    left = max(0, settings.FREE_QUESTIONS_PER_SESSION - st.session_state.free_used)
    st.caption(f"{left} free question{'s' if left != 1 else ''} left in this session."
               + (" Add your own API key in the sidebar to keep going."
                  if settings.ALLOW_VISITOR_KEYS else ""))


MAX_FREE_OVERVIEWS = 3  # automatic overviews per session that don't use a free question


def check_quota(who, overview: bool = False) -> str | None:
    """Return a message explaining why this question can't run, or None.

    The automatic overview after an upload doesn't use one of the visitor's free
    questions, but it does count toward the site's daily cap.
    """
    if who != "owner":
        return None
    if overview and st.session_state.get("overviews", 0) >= MAX_FREE_OVERVIEWS:
        return "No more free overviews in this session."
    if (settings.FREE_QUESTIONS_PER_SESSION > 0
            and st.session_state.free_used >= settings.FREE_QUESTIONS_PER_SESSION):
        return ("You've used the free questions for this session."
                + (" Add your own Anthropic API key in the sidebar to keep going."
                   if settings.ALLOW_VISITOR_KEYS else ""))
    if not take_daily_slot():
        return ("The site has reached its free limit for today. Please come back "
                "tomorrow" + (", or add your own API key in the sidebar."
                              if settings.ALLOW_VISITOR_KEYS else "."))
    return None


def main():
    asked_for_stats = st.query_params.get("stats")
    if asked_for_stats:
        key = settings.stats_key()
        if key and asked_for_stats == key:
            stats.render()
            return
        if not key:
            st.info("The stats page is off. Add STATS_KEY to the app's Secrets to turn it on.")
    init_state()
    stats.record_once_per_session("visit")
    if settings.FILE_RETENTION_HOURS > 0:
        sweep_old_files(settings.FILE_RETENTION_HOURS)
    client, who = pick_client()
    ss = st.session_state

    # Files and the sandbox belong to the key that created them, so switching
    # keys mid-chat starts a fresh chat.
    if ss.chat_owner and ss.chat_owner != who and (ss.messages or ss.loaded):
        old = owner_client() if ss.chat_owner == "owner" else None
        reset_chat(old)
        st.toast("Switched API key, so the chat started over.")
    if client is not None and (ss.loaded or ss.messages):
        ss.chat_owner = who

    ui.inject_css()

    # Read the question first (the input box is pinned to the bottom wherever
    # it's called) so the landing page can step aside as soon as one arrives.
    typed = st.chat_input("Ask about your files…", max_chars=settings.MAX_QUESTION_CHARS,
                          disabled=client is None)
    question = typed or ss.pop("queued", None)
    overview = False
    if not question and ss.pop("queued_overview", False) and client is not None:
        question, overview = OVERVIEW_QUESTION, True

    if not ss.chat and not question:
        ui.hero(settings.FREE_QUESTIONS_PER_SESSION if who == "owner" else 0)
        if client is not None:
            _, mid, _ = st.columns([1, 4, 1])
            with mid:
                file_picker(client)
                language_picker()
        if client is not None and not ss.loaded:
            st.markdown('<div class="fc-section">No file handy? Try a sample '
                        '(made-up data):</div>', unsafe_allow_html=True)
            cols = st.columns(len(ui.SAMPLES))
            for col, smp in zip(cols, ui.SAMPLES):
                if col.button(smp["label"], key=f"sample_{smp['key']}", type="primary",
                              use_container_width=True):
                    with open(smp["path"], "rb") as fh:
                        data = fh.read()
                    add_file(client, os.path.basename(smp["path"]), data, len(data),
                             sample=True)
                    ss.prompt_key = smp["key"]
                    stats.record(f"sample:{smp['key']}")
                    st.rerun()
        elif client is not None:
            st.markdown('<div class="fc-section">Try asking</div>', unsafe_allow_html=True)
            chosen = next((x for x in ui.SAMPLES if x["key"] == ss.get("prompt_key")), None)
            if len(real_files()) >= 2:
                prompts = ui.COMPARE_PROMPTS
            else:
                prompts = chosen["prompts"] if chosen else ui.GENERIC_PROMPTS
            clicked = ui.prompt_buttons(prompts, "suggest")
            if clicked:
                ss.queued = clicked
                st.rerun()
        ui.features(settings.ALLOW_AUDIO)
        ui.business(settings.BOOKING_URL or ui.AUTHOR_URL or settings.SITE_URL)
    else:
        ui.mini_header()
        if client is not None:
            with st.expander("📎 Add files  ·  🌐 Language", expanded=False):
                file_picker(client)
                language_picker()
    sidebar(client)  # after the upload box, so its file list is current
    for i, (role, text, images, sources) in enumerate(ss.chat):
        with st.chat_message(role, avatar=ui.AVATARS[role]):
            st.markdown(text)
            for img in images:
                st.image(img)
            show_sources(sources)
            if role == "assistant":
                table_download(text, f"xlsx_{i}")
    if ss.get("suggestions") and not question:
        st.markdown('<div class="fc-section">Try asking</div>', unsafe_allow_html=True)
        clicked = ui.prompt_buttons(ss.suggestions, "overview_q")
        if clicked:
            ss.queued = clicked
            st.rerun()

    if client is None:
        st.info("This site needs an Anthropic API key. Add yours in the sidebar.")
        return
    quota_note(who)

    if not question:
        chat_footer()
        return
    blocked = check_quota(who, overview)
    if blocked:
        if not overview:
            st.warning(blocked)
        chat_footer()
        return
    ss.suggestions = []
    ss.chat_owner = who

    shown = "📋 Give me a quick overview of my file(s)" if overview else question
    with st.chat_message("user", avatar=ui.AVATARS["user"]):
        st.markdown(shown)
    ss.chat.append(("user", shown, [], []))
    # Newly uploaded files ride along with this question, once.
    history_len = len(ss.messages)
    ss.messages.append({"role": "user",
                        "content": ss.pending + [{"type": "text", "text": question}]})
    sent_pending, ss.pending = ss.pending, []

    with st.chat_message("assistant", avatar=ui.AVATARS["assistant"]):
        status = st.empty()
        box = st.empty()
        parts = []

        def on_text(t):
            parts.append(t)
            status.empty()
            box.markdown("".join(parts))

        try:
            ss.container_id, file_ids, stop, blocks = run_turn(
                client, ss.messages, ss.container_id,
                on_text=on_text, on_status=lambda s: status.caption(s),
                language=answer_language())
        except anthropic.AuthenticationError:
            del ss.messages[history_len:]  # drop the failed turn so history stays valid
            ss.chat.pop()
            ss.pending = sent_pending
            if who == "owner":
                give_back_daily_slot()
            st.error("That API key was rejected. Check it and try again."
                     if who == "visitor" else "The site's API key isn't working right now.")
            return
        except anthropic.APIError as e:
            del ss.messages[history_len:]  # drop the failed turn so history stays valid
            ss.chat.pop()
            ss.pending = sent_pending
            if who == "owner":
                give_back_daily_slot()
            st.error("Claude couldn't answer just now. Please try again in a moment."
                     if settings.PUBLIC_MODE else f"Claude API error: {e}")
            return
        if who == "owner" and not overview:
            ss.free_used += 1
        if overview:
            ss.overviews = ss.get("overviews", 0) + 1
        ss.file_ids.extend(file_ids)
        status.empty()
        answer, sources = format_answer(blocks)
        answer = answer or "".join(parts) or "_(no text answer)_"
        if stop == "refusal":
            answer += "\n\n_Claude declined to answer this one._"
        if overview:
            answer, ss.suggestions = split_suggestions(answer)
        box.markdown(answer)
        images = show_images(client, file_ids)
        show_sources(sources)
        table_download(answer, f"xlsx_{len(ss.chat)}")
    ss.chat.append(("assistant", answer, images, sources))
    stats.record("question")
    if overview and ss.suggestions:
        st.rerun()  # redraw so the suggested-question buttons appear under the overview
    chat_footer()


main()
