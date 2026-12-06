"""Look and feel: custom CSS, the landing hero, and example prompts.

Kept apart from app.py so the chat logic stays easy to read. Everything here
is presentation only; it never touches keys, quotas or files.
"""

import html

import streamlit as st

# One-click demo files (all made-up data) and the questions offered for each.
SAMPLES = [
    {"key": "sales", "label": "☕ Sales spreadsheet", "path": "samples/coffee_shop_sales.csv",
     "prompts": ["Which product earned the most, and how much?",
                 "Chart monthly revenue from January to June",
                 "Do weekends sell more than weekdays?",
                 "Did cold brew sales change as summer arrived?"]},
    {"key": "invoice", "label": "🧾 Invoice PDF", "path": "samples/invoice_northwind_design.pdf",
     "prompts": ["What's the total due, and when is it due?",
                 "List every line item with its amount",
                 "What happens if I pay late?",
                 "Do the line items add up to the total?"]},
    {"key": "resume", "label": "📄 Résumé", "path": "samples/resume_alex_rivera.pdf",
     "prompts": ["Summarize this candidate in 3 bullet points",
                 "How many years of experience, and where?",
                 "Is this person a fit for a Power BI analyst role?",
                 "Write 5 interview questions for this candidate"]},
    {"key": "receipt", "label": "📸 Receipt photo", "path": "samples/receipt_photo.jpg",
     "prompts": ["Turn this receipt into a table",
                 "What was the most expensive item?",
                 "How much tax was paid, and at what rate?",
                 "Chart my spending by item"]},
]

# Credit shown at the top of the page and next to the chat header.
AUTHOR_NAME = "Zabih Buda"
AUTHOR_URL = "https://www.linkedin.com/in/zabih-ai/"  # LinkedIn; leave empty for no link
GITHUB_URL = "https://github.com/ZabihBuda"  # leave empty to hide the GitHub link
BIO_URL = "https://zabihbuda.github.io/"  # personal site; leave empty to hide "About me"

AVATARS = {"user": "🙂", "assistant": "✨"}

# Shown when two or more files are loaded.
COMPARE_PROMPTS = [
    "What are the key differences between these files?",
    "Compare these files side by side in a table",
    "Which file shows better results, and why?",
    "What appears in one file but not the other?",
]

# Answer languages offered in the picker. "Auto" answers in the question's language.
LANGUAGES = ["Auto (same as my question)", "English", "Français", "Español", "Deutsch",
             "Português", "Italiano", "فارسی (Persian)", "دری (Dari)", "پښتو (Pashto)",
             "العربية (Arabic)", "اردو (Urdu)", "हिन्दी (Hindi)", "Türkçe", "Русский",
             "Українська", "中文", "日本語", "한국어"]

# "Built for business" use cases on the landing page.
USE_CASES = [
    ("💼", "Finance reports", "Ask about budgets, invoices and P&L sheets in plain "
     "English. Get totals, variances and charts that are calculated, not guessed."),
    ("🧑‍💼", "HR policies", "Give your team instant, cited answers from handbooks, "
     "contracts and policy PDFs, so HR stops answering the same questions."),
    ("📈", "Sales data", "Find top customers, slow months and trends in your CRM "
     "exports, then share a chart with the team in one click."),
]

# Shown once the visitor has loaded files of their own.
GENERIC_PROMPTS = [
    "Summarize these files in 5 bullet points",
    "What are the most important numbers here?",
    "Make a chart of the clearest trend",
    "What questions should I be asking about this?",
]

CSS = """
<style>
:root {
  --fc-accent: #6C4CF1;
  --fc-accent-2: #E0479E;
  --fc-ink: #1E1B2E;
  --fc-muted: #5F5A73;
  --fc-card: #FFFFFF;
  --fc-line: #E7E3F5;
}

/* Hide Streamlit chrome visitors don't need. */
#MainMenu, footer, [data-testid="stDecoration"] { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }

/* Soft gradient wash behind the page. */
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(1100px 420px at 85% -10%, rgba(108,76,241,.13), transparent 60%),
    radial-gradient(900px 380px at -5% 5%, rgba(224,71,158,.09), transparent 60%),
    #FCFBFF;
}
.block-container { padding-top: 2.2rem; max-width: 1080px; }

/* ---------- hero ---------- */
.fc-hero { text-align: center; padding: 1.2rem 0 .6rem; }
.fc-pill {
  display: inline-block; padding: .3rem .85rem; border-radius: 999px;
  background: rgba(108,76,241,.10); color: var(--fc-accent);
  font-size: .82rem; font-weight: 600; letter-spacing: .02em;
  border: 1px solid rgba(108,76,241,.20);
}
.fc-pill a, .fc-credit a { text-decoration: none; color: inherit; }
.fc-pill a:hover, .fc-credit a:hover { color: var(--fc-accent-2); }
.fc-credit b { font-size: inherit !important; }
.fc-pill, .fc-credit { display: inline-flex; align-items: center; }
.fc-pill a, .fc-credit a { display: inline-flex; align-items: center; }
.fc-pill, .fc-credit { flex-wrap: wrap; row-gap: .15rem; }
.fc-pill { justify-content: center; }
.fc-pill a, .fc-credit a, .fc-pill b { white-space: nowrap; }
.fc-in { vertical-align: middle !important; }
.fc-sep { opacity: .45; margin: 0 .45rem; }
.fc-gh { display: inline-flex; align-items: center; gap: .3rem; }
.fc-gh svg { width: 15px; height: 15px; fill: currentColor; vertical-align: -2px; }
.fc-in {
  display: inline-grid; place-items: center; width: 16px; height: 16px; margin-left: .35rem;
  border-radius: 3px; background: #0A66C2; color: #fff; font-size: .62rem; font-weight: 800;
  vertical-align: -2px;
}
.fc-credit { margin-left: auto; font-size: .85rem; color: var(--fc-muted); }
.fc-hero h1 {
  font-size: clamp(2.2rem, 5.5vw, 3.6rem); line-height: 1.08;
  font-weight: 800; letter-spacing: -.03em; color: var(--fc-ink);
  margin: .9rem 0 .7rem; padding: 0;
}
.fc-grad {
  background: linear-gradient(90deg, var(--fc-accent), var(--fc-accent-2));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.fc-sub {
  font-size: clamp(1rem, 2.2vw, 1.2rem); color: var(--fc-muted);
  max-width: 640px; margin: 0 auto 1.1rem; line-height: 1.55;
}
.fc-badges { display: flex; gap: .5rem; justify-content: center; flex-wrap: wrap; margin-bottom: .4rem; }
.fc-badge {
  font-size: .8rem; color: var(--fc-muted); background: var(--fc-card);
  border: 1px solid var(--fc-line); border-radius: 999px; padding: .25rem .7rem;
}

/* ---------- feature cards ---------- */
.fc-grid {
  display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem; margin: 1.6rem 0 1.2rem;
}
.fc-card {
  background: var(--fc-card); border: 1px solid var(--fc-line);
  border-radius: 18px; padding: 1.15rem 1.2rem 1.05rem;
  box-shadow: 0 1px 2px rgba(30,27,46,.04), 0 8px 24px -12px rgba(108,76,241,.18);
  transition: transform .15s ease, box-shadow .15s ease;
}
.fc-card:hover { transform: translateY(-3px);
  box-shadow: 0 2px 4px rgba(30,27,46,.05), 0 16px 32px -14px rgba(108,76,241,.30); }
.fc-icon {
  width: 42px; height: 42px; border-radius: 12px; display: grid; place-items: center;
  font-size: 1.35rem; margin-bottom: .65rem;
  background: linear-gradient(135deg, rgba(108,76,241,.14), rgba(224,71,158,.14));
}
.fc-card h3 { font-size: 1.02rem; font-weight: 700; color: var(--fc-ink); margin: 0 0 .3rem; padding: 0; }
.fc-card p { font-size: .9rem; color: var(--fc-muted); margin: 0 0 .55rem; line-height: 1.45; }
.fc-card .fc-eg { font-size: .82rem; color: var(--fc-accent); font-style: italic; margin: 0; }

/* ---------- steps ---------- */
.fc-steps { display: flex; gap: .8rem; flex-wrap: wrap; justify-content: center; margin: .4rem 0 1.4rem; }
.fc-step { display: flex; align-items: center; gap: .55rem; color: var(--fc-muted); font-size: .92rem; }
.fc-num {
  width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center;
  font-size: .8rem; font-weight: 700; color: #fff;
  background: linear-gradient(135deg, var(--fc-accent), var(--fc-accent-2));
}
.fc-arrow { color: #C9C2E6; }

.fc-section { text-align: center; font-weight: 700; color: var(--fc-ink); margin: .6rem 0 .5rem; font-size: 1.05rem; }
.fc-small { text-align: center; color: var(--fc-muted); font-size: .85rem; margin-top: .3rem; }

/* Compact header once a chat is going. */
.fc-mini { display: flex; align-items: center; gap: .6rem; margin-bottom: .6rem; }
.fc-mini .fc-logo {
  width: 36px; height: 36px; border-radius: 10px; display: grid; place-items: center;
  background: linear-gradient(135deg, var(--fc-accent), var(--fc-accent-2)); color: #fff; font-size: 1.1rem;
}
.fc-mini b { font-size: 1.25rem; color: var(--fc-ink); letter-spacing: -.01em; }

/* ---------- Streamlit widgets ---------- */
.stButton > button {
  border-radius: 999px; border: 1px solid var(--fc-line); background: var(--fc-card);
  color: var(--fc-ink); font-weight: 500; transition: all .15s ease;
}
.stButton > button:hover { border-color: var(--fc-accent); color: var(--fc-accent); background: rgba(108,76,241,.05); }
.stButton > button[kind="primary"] {
  background: linear-gradient(90deg, var(--fc-accent), var(--fc-accent-2));
  border: none; color: #fff; font-weight: 600; padding: .55rem 1.4rem;
  box-shadow: 0 8px 20px -8px rgba(108,76,241,.55);
}
.stButton > button[kind="primary"]:hover { filter: brightness(1.06); color: #fff; }

[data-testid="stChatInput"] textarea { font-size: 1rem; }
[data-testid="stChatInput"] > div {
  border-radius: 16px; border: 1px solid var(--fc-line);
  box-shadow: 0 6px 24px -12px rgba(108,76,241,.35);
}
[data-testid="stChatMessage"] {
  background: var(--fc-card); border: 1px solid var(--fc-line);
  border-radius: 16px; padding: .9rem 1rem;
}

/* Sidebar */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #F6F3FF 0%, #FBF7FD 100%); border-right: 1px solid var(--fc-line); }
[data-testid="stFileUploaderDropzone"] { border-radius: 14px; border: 1.5px dashed #CBBFF7; background: #fff; }
[data-testid="stFileUploader"] label p { font-weight: 600; color: var(--fc-ink); }

/* ---------- sources ---------- */
.fc-src { display: flex; flex-wrap: wrap; gap: .4rem; align-items: center; margin: .5rem 0 .2rem; }
.fc-src-lbl { font-size: .8rem; font-weight: 700; color: var(--fc-muted); margin-right: .1rem; }
.fc-chip {
  font-size: .8rem; color: var(--fc-accent); background: rgba(108,76,241,.08);
  border: 1px solid rgba(108,76,241,.18); border-radius: 999px; padding: .15rem .6rem;
}

/* ---------- hire-me card ---------- */
.fc-hire {
  margin: 1rem 0; padding: 1.2rem 1.3rem; border-radius: 18px; color: #fff;
  background: linear-gradient(120deg, #5B3FE0, #B83FC4 60%, #E0479E);
  box-shadow: 0 14px 30px -16px rgba(108,76,241,.7);
}
.fc-hire h3 { color: #fff; margin: 0 0 .35rem; padding: 0; font-size: 1.2rem; }
.fc-hire p { margin: 0 0 .9rem; opacity: .95; line-height: 1.5; }
.fc-hire a {
  display: inline-block; margin: 0 .5rem .4rem 0; padding: .5rem 1rem; border-radius: 999px;
  background: #fff; color: #5B3FE0 !important; font-weight: 700; text-decoration: none; font-size: .92rem;
}
.fc-hire a.fc-ghost { background: rgba(255,255,255,.14); color: #fff !important; border: 1px solid rgba(255,255,255,.5); }

/* Share row link buttons match the theme. */
.stLinkButton a, .stDownloadButton button { border-radius: 999px !important; }

/* ---------- built for business ---------- */
.fc-biz-head { text-align: center; margin: 2.2rem 0 .3rem; }
.fc-biz-head h2 { font-size: 1.6rem; font-weight: 800; letter-spacing: -.02em; color: var(--fc-ink); margin: 0; padding: 0; }
.fc-biz-head p { color: var(--fc-muted); margin: .3rem 0 0; }
.fc-biz {
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; margin: 1rem 0 .4rem;
}
.fc-biz .fc-card { display: flex; flex-direction: column; }
.fc-biz .fc-card p { flex: 1; }
.fc-book {
  display: inline-block; align-self: flex-start; margin-top: .4rem; padding: .45rem 1rem;
  border-radius: 999px; font-weight: 700; font-size: .88rem; text-decoration: none !important;
  color: #fff !important; background: linear-gradient(90deg, var(--fc-accent), var(--fc-accent-2));
}

/* Right-to-left scripts (Persian, Arabic, Urdu, Pashto) lay out correctly. */
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li { unicode-bidi: plaintext; text-align: start; }

@media (max-width: 640px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; padding-top: 1rem; }
  .fc-arrow { display: none; }
  .fc-grid, .fc-biz { grid-template-columns: 1fr; }
  .fc-mini { flex-wrap: wrap; }
  .fc-mini b { font-size: 1.1rem; }
  .fc-credit { margin-left: 0; width: 100%; font-size: .8rem; }
  .fc-steps { flex-direction: column; align-items: flex-start; padding-left: .5rem; }
}
</style>
"""

FEATURES = [
    ("📊", "Spreadsheets", "Upload a CSV or Excel file and ask in plain English. "
     "Claude runs real Python on it, so the numbers are calculated, not guessed.",
     "“What were our top 3 months?”"),
    ("📄", "PDFs & documents", "Contracts, reports, papers, notes. Get summaries and "
     "answers with citations that point to the exact passage.",
     "“What does section 4 say about refunds?”"),
    ("🖼️", "Images & screenshots", "Charts, receipts, whiteboards, scanned pages. "
     "Claude reads them and explains what's there.",
     "“Turn this receipt into a table”"),
    ("📈", "Charts on demand", "Ask for a chart and get one back, built from your "
     "own data and ready to download.",
     "“Plot sales by region as a bar chart”"),
    ("⚖️", "Compare files", "Upload two versions of a contract, report or price list "
     "and see what changed, side by side.",
     "“What changed between these two contracts?”"),
    ("🎙️", "Meeting recordings", "Upload a short recording and get a summary, decisions "
     "and action items, in any language.",
     "“List the action items and who owns them”"),
]


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(free_questions: int):
    badges = ["✓ No sign-up", "✓ Answers cite your files", "✓ Files deleted when you leave"]
    if free_questions > 0:
        badges.insert(0, f"✓ {free_questions} free questions")
    st.markdown(f"""
<div class="fc-hero">
  {credit("fc-pill", "👋 Built by ")}
  <h1>Ask your files <span class="fc-grad">anything</span>.</h1>
  <p class="fc-sub">Drop in a spreadsheet, PDF or image and get clear answers, real
  calculations and charts in seconds, with sources you can check.</p>
  <div class="fc-badges">{''.join(f'<span class="fc-badge">{b}</span>' for b in badges)}</div>
</div>
""", unsafe_allow_html=True)


def features(allow_audio: bool = True):
    """Feature cards and the how-it-works strip, shown below the upload box."""
    cards = "".join(
        f'<div class="fc-card"><div class="fc-icon">{icon}</div><h3>{title}</h3>'
        f'<p>{body}</p><p class="fc-eg">{eg}</p></div>'
        for icon, title, body, eg in FEATURES if allow_audio or title != "Meeting recordings")
    st.markdown(f"""
<div class="fc-grid">{cards}</div>
<div class="fc-section">How it works</div>
<div class="fc-steps">
  <div class="fc-step"><span class="fc-num">1</span>Upload your files</div>
  <span class="fc-arrow">→</span>
  <div class="fc-step"><span class="fc-num">2</span>Ask a question below</div>
  <span class="fc-arrow">→</span>
  <div class="fc-step"><span class="fc-num">3</span>Get answers, charts and sources</div>
</div>
""", unsafe_allow_html=True)


GITHUB_ICON = ('<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 '
               '8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37'
               '-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08'
               '.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64'
               '-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 '
               '1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 '
               '2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 '
               '1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/>'
               '</svg>')



# In-app browsers (LinkedIn, Facebook, Instagram...) ignore links that open a new
# tab, so there links open in the same tab instead.
IN_APP_MARKERS = ("LinkedInApp", "FBAN", "FBAV", "FB_IAB", "Instagram", "Twitter", "Line/", "MicroMessenger")


def link_target() -> str:
    try:
        ua = st.context.headers.get("User-Agent", "") or ""
    except Exception:
        ua = ""
    return "_top" if any(m in ua for m in IN_APP_MARKERS) else "_blank"

def credit(css_class: str, prefix: str) -> str:
    """'Built by <name>' linking to LinkedIn, plus GitHub and "About me" links when set."""
    name = f"<b>{AUTHOR_NAME}</b>"
    if AUTHOR_URL:
        name = (f'<a href="{AUTHOR_URL}" target="{link_target()}" rel="noopener" title="LinkedIn">'
                f'{name}<span class="fc-in">in</span></a>')
    gh = ""
    if GITHUB_URL:
        gh = (f'<span class="fc-sep">·</span><a class="fc-gh" href="{GITHUB_URL}" '
              f'target="{link_target()}" rel="noopener" title="GitHub">{GITHUB_ICON}GitHub</a>')
    if BIO_URL:
        gh += (f'<span class="fc-sep">·</span><a class="fc-gh" href="{BIO_URL}" '
               f'target="{link_target()}" rel="noopener" title="About {AUTHOR_NAME}">👤 About me</a>')
    # &nbsp; keeps the space before the name inside the flex layout.
    return f'<span class="{css_class}">{prefix.rstrip()}&nbsp;{name}{gh}</span>'


def mini_header():
    st.markdown('<div class="fc-mini"><span class="fc-logo">💬</span>'
                '<b>Chat with your files</b>' + credit("fc-credit", "Built by ") + '</div>',
                unsafe_allow_html=True)


def sources_strip(sources):
    """Compact chips naming where an answer came from, above the quote details."""
    if not sources:
        return
    chips = "".join(
        f'<span class="fc-chip">[{s["number"]}] {html.escape(s["title"])}'
        f'{" · " + html.escape(s["location"]) if s["location"] else ""}</span>'
        for s in sources)
    st.markdown(f'<div class="fc-src"><span class="fc-src-lbl">📎 Sources</span>{chips}</div>',
                unsafe_allow_html=True)


def business(book_url: str):
    cards = "".join(
        f'<div class="fc-card"><div class="fc-icon">{icon}</div><h3>{title}</h3>'
        f'<p>{body}</p><a class="fc-book" href="{html.escape(book_url)}" target="{link_target()}" '
        f'rel="noopener">📅 Book a call</a></div>'
        for icon, title, body in USE_CASES)
    st.markdown(f"""
<div class="fc-biz-head"><h2>Built for business</h2>
<p>I set up private versions of this for teams, on their own documents and data.</p></div>
<div class="fc-biz">{cards}</div>""", unsafe_allow_html=True)


def hire_card():
    links = ""
    if AUTHOR_URL:
        links += f'<a href="{AUTHOR_URL}" target="{link_target()}" rel="noopener">💬 Message me on LinkedIn</a>'
    if GITHUB_URL:
        links += (f'<a class="fc-ghost" href="{GITHUB_URL}" target="{link_target()}" rel="noopener">'
                  'See my work on GitHub</a>')
    if BIO_URL:
        links += (f'<a class="fc-ghost" href="{BIO_URL}" target="{link_target()}" rel="noopener">'
                  'About me</a>')
    st.markdown(f"""
<div class="fc-hire">
  <h3>Need this for your business?</h3>
  <p>I'm {AUTHOR_NAME}. I build custom AI assistants like this one that work on your own
  documents and data: invoices, reports, contracts, spreadsheets. Tell me what you need.</p>
  {links}
</div>""", unsafe_allow_html=True)


def prompt_buttons(prompts, key_prefix: str):
    """Show example questions as buttons; return the one clicked, if any."""
    cols = st.columns(2)
    for i, p in enumerate(prompts):
        if cols[i % 2].button(p, key=f"{key_prefix}_{i}", use_container_width=True):
            return p
    return None
