"""Turn a chat into a standalone HTML page visitors can download and share.

The page carries the questions, answers, charts (embedded as images) and
sources, plus a link back to the site, so every shared copy points new people
to it. It prints cleanly to PDF from any browser.
"""

import base64
import datetime
import html

import markdown


def _md(text: str) -> str:
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])


def _img_tag(data: bytes) -> str:
    kind = "jpeg" if data[:3] == b"\xff\xd8\xff" else "png"
    return f'<img src="data:image/{kind};base64,{base64.b64encode(data).decode()}" alt="chart">'


def chat_html(chat, files, site_url: str, author: str, author_url: str) -> str:
    """chat: list of (role, text, images, sources) as kept in session state."""
    parts = []
    for role, text, images, sources in chat:
        who = "You" if role == "user" else "Answer"
        body = _md(text) + "".join(_img_tag(i) for i in images)
        if sources:
            items = "".join(
                f"<li><b>[{s['number']}] {html.escape(s['title'])}"
                f"{', ' + html.escape(s['location']) if s['location'] else ''}</b>"
                f"<blockquote>{html.escape(s['quote'])}</blockquote></li>" for s in sources)
            body += f'<div class="src"><div class="lbl">Sources</div><ol>{items}</ol></div>'
        parts.append(f'<section class="{role}"><div class="who">{who}</div>{body}</section>')
    file_list = ", ".join(html.escape(f) for f in files) or "none"
    when = datetime.date.today().strftime("%B %d, %Y")
    site = html.escape(site_url)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chat with your files: conversation</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
         color: #1E1B2E; background: #FCFBFF; margin: 0; padding: 24px 16px; line-height: 1.55; }}
  main {{ max-width: 760px; margin: 0 auto; }}
  header {{ border-bottom: 1px solid #E7E3F5; padding-bottom: 14px; margin-bottom: 20px; }}
  header h1 {{ margin: 0; font-size: 1.6rem; letter-spacing: -.02em; }}
  .grad {{ background: linear-gradient(90deg,#6C4CF1,#E0479E); -webkit-background-clip: text;
           background-clip: text; color: transparent; }}
  .meta {{ color: #5F5A73; font-size: .9rem; }}
  section {{ background: #fff; border: 1px solid #E7E3F5; border-radius: 14px;
             padding: 12px 16px; margin: 12px 0; }}
  section.user {{ background: #F3F0FF; }}
  .who {{ font-size: .75rem; font-weight: 700; text-transform: uppercase; letter-spacing: .06em;
          color: #6C4CF1; margin-bottom: 4px; }}
  img {{ max-width: 100%; border-radius: 10px; margin: 8px 0; }}
  table {{ border-collapse: collapse; }} td, th {{ border: 1px solid #E7E3F5; padding: 4px 8px; }}
  .src {{ font-size: .88rem; color: #5F5A73; border-top: 1px dashed #E7E3F5; margin-top: 8px; padding-top: 6px; }}
  .lbl {{ font-weight: 700; }}
  blockquote {{ margin: 4px 0 8px; padding-left: 10px; border-left: 3px solid #CBBFF7; }}
  footer {{ text-align: center; color: #5F5A73; font-size: .9rem; margin-top: 28px; }}
  a {{ color: #6C4CF1; }}
  @media print {{ body {{ background: #fff; }} section {{ break-inside: avoid; }} }}
</style></head>
<body><main>
<header>
  <h1>Chat with your files: <span class="grad">conversation</span></h1>
  <div class="meta">{when} · Files: {file_list}</div>
</header>
{''.join(parts)}
<footer>
  Made with <a href="{site}">Chat with your files</a>, built by
  <a href="{html.escape(author_url)}">{html.escape(author)}</a>.<br>
  Try it on your own spreadsheets, PDFs and images: <a href="{site}">{site}</a>
</footer>
</main></body></html>"""
