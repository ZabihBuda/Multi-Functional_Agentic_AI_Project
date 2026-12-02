"""Look and feel: custom CSS, the landing hero, and example prompts.

Kept apart from app.py so the chat logic stays easy to read. Everything here
is presentation only; it never touches keys, quotas or files.
"""

import streamlit as st

SAMPLE_PATH = "samples/coffee_shop_sales.csv"
SAMPLE_NAME = "coffee_shop_sales.csv"

# Credit shown at the top of the page and next to the chat header.
AUTHOR_NAME = "Zabih Buda"
AUTHOR_URL = "https://www.linkedin.com/in/zabih-ai/"  # LinkedIn profile URL; leave empty to show the name without a link

AVATARS = {"user": "🙂", "assistant": "✨"}

# Shown as one-click questions once the sample is loaded.
SAMPLE_PROMPTS = [
    "Which product earned the most, and how much?",
    "Chart monthly revenue from January to June",
    "Do weekends sell more than weekdays?",
    "Did cold brew sales change as summer arrived?",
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
a.fc-pill, a.fc-credit { text-decoration: none; }
a.fc-pill:hover { background: rgba(108,76,241,.16); }
.fc-in {
  display: inline-grid; place-items: center; width: 16px; height: 16px; margin-left: .35rem;
  border-radius: 3px; background: #0A66C2; color: #fff; font-size: .62rem; font-weight: 800;
  vertical-align: -2px;
}
.fc-credit { margin-left: auto; font-size: .85rem; color: var(--fc-muted); }
a.fc-credit:hover { color: var(--fc-accent); }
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

@media (max-width: 640px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; padding-top: 1rem; }
  .fc-arrow { display: none; }
  .fc-grid { grid-template-columns: 1fr; }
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
]


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(free_questions: int):
    badges = ["✓ No sign-up", "✓ Answers cite your files", "✓ Files deleted when you leave"]
    if free_questions > 0:
        badges.insert(0, f"✓ {free_questions} free questions")
    cards = "".join(
        f'<div class="fc-card"><div class="fc-icon">{icon}</div><h3>{title}</h3>'
        f'<p>{body}</p><p class="fc-eg">{eg}</p></div>'
        for icon, title, body, eg in FEATURES)
    st.markdown(f"""
<div class="fc-hero">
  {credit("fc-pill", "👋 Built by ")}
  <h1>Ask your files <span class="fc-grad">anything</span>.</h1>
  <p class="fc-sub">Drop in a spreadsheet, PDF or image and get clear answers, real
  calculations and charts in seconds, with sources you can check.</p>
  <div class="fc-badges">{''.join(f'<span class="fc-badge">{b}</span>' for b in badges)}</div>
</div>
<div class="fc-grid">{cards}</div>
<div class="fc-section">How it works</div>
<div class="fc-steps">
  <div class="fc-step"><span class="fc-num">1</span>Upload files in the sidebar</div>
  <span class="fc-arrow">→</span>
  <div class="fc-step"><span class="fc-num">2</span>Ask a question below</div>
  <span class="fc-arrow">→</span>
  <div class="fc-step"><span class="fc-num">3</span>Get answers, charts and sources</div>
</div>
""", unsafe_allow_html=True)


def credit(css_class: str, prefix: str) -> str:
    """'Built by <name>' as a LinkedIn link, or plain text if no URL is set."""
    text = f"{prefix}<b>{AUTHOR_NAME}</b>"
    if not AUTHOR_URL:
        return f'<span class="{css_class}">{text}</span>'
    return (f'<a class="{css_class}" href="{AUTHOR_URL}" target="_blank" '
            f'rel="noopener">{text}<span class="fc-in">in</span></a>')


def mini_header():
    st.markdown('<div class="fc-mini"><span class="fc-logo">💬</span>'
                '<b>Chat with your files</b>' + credit("fc-credit", "Built by ") + '</div>',
                unsafe_allow_html=True)


def prompt_buttons(prompts, key_prefix: str):
    """Show example questions as buttons; return the one clicked, if any."""
    cols = st.columns(2)
    for i, p in enumerate(prompts):
        if cols[i % 2].button(p, key=f"{key_prefix}_{i}", use_container_width=True):
            return p
    return None
