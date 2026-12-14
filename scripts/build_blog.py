import datetime
import glob
import html
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT_DIR = os.path.join(ROOT, "content", "blog")
BENGALI_CONTENT_DIR = os.path.join(ROOT, "content", "bengali")
HINDI_CONTENT_DIR = os.path.join(ROOT, "content", "hindi")
BLOG_OUT_DIR = os.path.join(ROOT, "blog")
BASE_URL = "https://holikabhai.co.in"

HINDI_SLUGS = {
    "happy-holi-wishes-hindi",
    "holi-nibandh-hindi",
    "holi-poem-hindi",
    "holi-shayari-hindi",
}

TOPIC_GROUPS = {
    "History, Legends & Calendar": [
        "holika-dahan-story-prahlad",
        "meaning-of-holi",
        "rangwali-holi-vs-dhulandi",
        "history-of-holi-colours",
        "holi-faq",
        "holi-vs-diwali",
        "basant-panchami-and-holi",
        "phalguna-month-explained",
        "origin-of-holi-legends",
    ],
    "Wishes, Quotes, Shayari & Music": [
        "holi-songs-and-music",
        "happy-holi-wishes-hindi",
        "holi-captions-instagram",
        "holi-rangoli-designs",
        "holi-quotes",
        "holi-shayari-hindi",
    ],
    "Recipes, Parties & Celebration Guides": [
        "gujiya-recipe",
        "thandai-recipe",
        "holi-travel-tips",
        "holi-party-ideas",
        "holi-photography-tips",
        "holi-celebration-in-school",
        "holi-office-celebration",
        "what-to-carry-on-holi",
        "holi-day-checklist",
    ],
    "Safety, Skin, Hair & Eco Care": [
        "safe-holi-colours-checklist",
        "skin-care-before-holi",
        "hair-care-after-holi",
        "holi-eye-safety",
        "holi-safety-for-kids",
        "protect-pets-during-holi",
        "protect-car-bike-holi-colours",
        "dry-holi-eco-friendly",
        "remove-holi-colour-from-skin",
        "holi-first-aid-basics",
    ],
    "Regional Holi Across India": [
        "lathmar-holi-barsana",
        "braj-holi-guide",
        "phoolon-wali-holi",
        "basanta-utsav-shantiniketan",
        "shigmo-goa",
        "hola-mohalla-anandpur-sahib",
        "yaoshang-manipur",
        "holi-in-punjab",
        "holi-in-rajasthan",
        "holi-in-kolkata",
        "holi-in-bengal-vs-north-india",
    ],
    "Student Essays, Speeches & Creative": [
        "essay-on-holi-english",
        "holi-nibandh-hindi",
        "speech-on-holi-school",
        "holi-poem-hindi",
        "easy-holi-drawing-kids",
    ],
}

SLUG_TO_GROUP = {
    slug: group for group, slugs in TOPIC_GROUPS.items() for slug in slugs
}

BENGALI_GROUPS = {
    "Date & Calendar": [
        "holi-kobe-2027",
        "2027-saale-holi-kobe",
        "holi-calendar-2027",
        "holi-2027-din-tarikh",
        "holi-kobe-hobe-2027",
        "holi-kokhon-hoy",
    ],
    "Holika Dahan, Purnima & Tithi": [
        "holika-dahan-2027",
        "holika-dahan-2027-shubho-muhurto",
        "holi-tithi-2027",
        "purnima-tithi-2027",
        "dol-purnima-2027",
    ],
    "Bengal Traditions & Holidays": [
        "dol-jatra-2027",
        "basanta-utsav-2027",
        "holi-2027-paschimbanga",
        "kolkata-holi-2027",
        "holi-chhuti-2027",
    ],
    "Culture, Skin Care & Safety": [
        "holi-utsav-ki",
        "holir-rong-tvoker-jotno",
        "holi-khela-nirapatta",
        "banglay-holir-itihas",
    ],
}

BENGALI_SLUG_TO_GROUP = {
    slug: grp for grp, slugs in BENGALI_GROUPS.items() for slug in slugs
}

HINDI_GROUPS = {
    "Date & Calendar": [
        "holi-2027-kab-hai",
        "2027-mein-holi-kab-hai",
        "holi-2027-calendar",
        "march-2027-holi",
        "holi-2027-din-aur-tarikh",
        "holi-tarikh-kaise-tay-hoti-hai",
    ],
    "Holika Dahan, Muhurat & Tithi": [
        "holika-dahan-2027-kab-hai",
        "holika-dahan-2027-muhurat",
        "holika-dahan-2027-samay",
        "holi-2027-tithi",
        "holi-purnima-2027",
    ],
    "State Guides & Holidays": [
        "holi-2027-chhuti",
        "holi-2027-madhya-pradesh",
        "holi-2027-uttar-pradesh",
        "holi-2027-bihar",
        "holi-2027-rajasthan",
    ],
    "Significance, Skin Care & Safety": [
        "holi-kab-hoti-hai",
        "holi-ka-mahatva",
        "holi-khelne-se-pehle-tvacha",
        "holi-suraksha-tips",
    ],
}

HINDI_SLUG_TO_GROUP = {
    slug: grp for grp, slugs in HINDI_GROUPS.items() for slug in slugs
}


def inline_md(text: str) -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        escaped,
    )
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    return escaped


def md_to_html(body: str) -> str:
    lines = body.splitlines()
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx < len(lines) and lines[idx].startswith("# "):
        idx += 1
    lines = lines[idx:]

    out = []
    in_ul = False
    in_ol = False
    in_bq = False
    table_rows = []
    para_buf = []

    def flush_para():
        nonlocal para_buf
        if para_buf:
            out.append(f"<p>{inline_md(' '.join(para_buf))}</p>")
            para_buf = []

    def flush_table():
        nonlocal table_rows
        if not table_rows:
            return
        parsed = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table_rows]
        if len(parsed) >= 2 and all(re.fullmatch(r":?-{3,}:?", c) for c in parsed[1]):
            headers = parsed[0]
            body_rows = parsed[2:]
            ths = "".join(f"<th>{inline_md(h)}</th>" for h in headers)
            trs = "\n".join(
                "<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in row) + "</tr>"
                for row in body_rows
            )
            out.append(f'<div class="tbl-scroll"><table><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>')
        else:
            for row in parsed:
                out.append(f"<p>{inline_md(' | '.join(row))}</p>")
        table_rows = []

    def close_lists():
        nonlocal in_ul, in_ol, in_bq
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False
        if in_bq:
            out.append("</blockquote>")
            in_bq = False

    for raw in lines:
        s = raw.strip()
        if not s:
            flush_para()
            flush_table()
            close_lists()
            continue

        if s.startswith("|") and s.endswith("|"):
            flush_para()
            close_lists()
            table_rows.append(s)
            continue

        flush_table()

        if s in ("---", "***"):
            flush_para()
            close_lists()
            out.append("<hr>")
            continue

        m_head = re.match(r"^(#{2,4})\s+(.+)$", s)
        if m_head:
            flush_para()
            close_lists()
            lvl = len(m_head.group(1))
            out.append(f"<h{lvl}>{inline_md(m_head.group(2))}</h{lvl}>")
            continue

        if s.startswith("> "):
            flush_para()
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_bq:
                out.append("<blockquote>")
                in_bq = True
            out.append(f"<p>{inline_md(s[2:])}</p>")
            continue

        m_ul = re.match(r"^[-*]\s+(.+)$", s)
        if m_ul:
            flush_para()
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if in_bq:
                out.append("</blockquote>")
                in_bq = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_md(m_ul.group(1))}</li>")
            continue

        m_ol = re.match(r"^\d+\.\s+(.+)$", s)
        if m_ol:
            flush_para()
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if in_bq:
                out.append("</blockquote>")
                in_bq = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_md(m_ol.group(1))}</li>")
            continue

        close_lists()
        para_buf.append(s)

    flush_para()
    flush_table()
    close_lists()
    return "\n".join(out)


def parse_post(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        raise ValueError(f"Missing YAML frontmatter in {path}")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    body = m.group(2)
    return {
        "filename": os.path.basename(path),
        "title": str(meta["title"]).strip(),
        "slug": str(meta["slug"]).strip(),
        "target_keyword": str(meta.get("target_keyword", "")).strip(),
        "meta_description": str(meta["meta_description"]).strip(),
        "author": str(meta.get("author", "[AUTHOR NAME]")).strip(),
        "last_updated": str(meta.get("last_updated", "[DATE]")).strip(),
        "body_html": md_to_html(body),
    }


SHARED_CSS = """
  :root{--bg:#faf8ff;--dark:#1C0A3A;--purple:#5B21B6;--pink:#FF1E7A;--gold:#FFB300;--text:#1f1635;--muted:#5c5275;--card:#ffffff;--border:#e7e0f7}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text);line-height:1.78}
  header{background:linear-gradient(135deg,#160626,#250d52);color:#fff;padding:18px 24px}
  .nav-wrap{max-width:960px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px}
  .brand{color:#fff;text-decoration:none;font-weight:800;font-size:1.15rem}
  .brand span{color:var(--gold)}
  nav a{color:rgba(255,255,255,.88);text-decoration:none;font-size:.92rem;margin-left:16px}
  nav a:hover{color:#fff;text-decoration:underline}
  main{max-width:960px;margin:36px auto;padding:0 20px}
  .card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:32px;box-shadow:0 8px 24px rgba(28,10,58,.05);margin-bottom:24px}
  h1{font-size:clamp(1.65rem,3.6vw,2.2rem);color:var(--dark);line-height:1.25;margin-bottom:10px}
  .meta{font-size:.88rem;color:var(--muted);margin-bottom:22px;padding-bottom:14px;border-bottom:1px solid var(--border)}
  h2{font-size:1.3rem;color:var(--purple);margin:24px 0 10px}
  h3{font-size:1.1rem;color:var(--dark);margin:18px 0 8px}
  p,li{margin-bottom:12px}
  ul,ol{padding-left:22px;margin-bottom:14px}
  blockquote{border-left:4px solid var(--purple);padding:10px 16px;background:#f4efff;border-radius:0 8px 8px 0;margin:16px 0}
  .tbl-scroll{overflow-x:auto;margin:16px 0}
  table{width:100%;border-collapse:collapse;font-size:.94rem}
  th,td{border:1px solid var(--border);padding:10px 12px;text-align:left}
  th{background:#f4efff;color:var(--dark);font-weight:700}
  hr{border:0;border-top:1px solid var(--border);margin:24px 0}
  a{color:var(--purple)}
  .nav-cta{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0 8px}
  .btn-pill{display:inline-block;background:#f4efff;border:1px solid var(--border);color:var(--purple);padding:8px 14px;border-radius:999px;text-decoration:none;font-weight:600;font-size:.9rem}
  .btn-pill:hover{background:var(--purple);color:#fff}
  .related-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-top:14px}
  .rel-card{display:block;padding:16px;border:1px solid var(--border);border-radius:12px;text-decoration:none;background:#fcfbff}
  .rel-card:hover{border-color:var(--purple)}
  .rel-card strong{display:block;color:var(--dark);margin-bottom:6px;font-size:.98rem}
  .rel-card span{color:var(--muted);font-size:.85rem}
  .group-section{margin-bottom:32px}
  .blog-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin-top:12px}
  footer{background:#160626;color:rgba(255,255,255,.78);padding:24px;margin-top:48px;font-size:.88rem}
  .foot-wrap{max-width:960px;margin:0 auto;display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px}
  .foot-links a{color:rgba(255,255,255,.88);text-decoration:none;margin-right:14px}
  .foot-links a:hover{text-decoration:underline}
""".strip()

HEADER_HTML = """
  <header>
    <div class="nav-wrap">
      <a class="brand" href="/">Holi<span>KabHai</span>.co.in</a>
      <nav aria-label="Primary navigation">
        <a href="/">Holi 2027 Date</a>
        <a href="/blog/">Blog</a>
        <a href="/hi/holi-kab-hai-2027/">हिंदी</a>
        <a href="/about/">About</a>
        <a href="/contact/">Contact</a>
      </nav>
    </div>
  </header>
""".strip()

FOOTER_HTML = """
  <footer>
    <div class="foot-wrap">
      <div>© 2026–2027 HoliKabHai.co.in · Holika Dahan: 21 March 2027 | Holi: 22 March 2027</div>
      <div class="foot-links">
        <a href="/about/">About</a>
        <a href="/contact/">Contact</a>
        <a href="/privacy-policy/">Privacy Policy</a>
        <a href="/terms-of-service/">Terms of Service</a>
        <a href="/disclaimer/">Disclaimer</a>
      </div>
    </div>
  </footer>
""".strip()


def render_post_page(post: dict, related: list) -> str:
    lang = "hi" if post["slug"] in HINDI_SLUGS else "en-IN"
    canonical = f"{BASE_URL}/blog/{post['slug']}/"
    t_esc = html.escape(post["title"])
    d_esc = html.escape(post["meta_description"], quote=True)
    a_esc = html.escape(post["author"])
    u_esc = html.escape(post["last_updated"])
    group_name = html.escape(SLUG_TO_GROUP.get(post["slug"], "Holi Guides"))

    rel_cards = "\n".join(
        f'<a class="rel-card" href="/blog/{r["slug"]}/"><strong>{html.escape(r["title"])}</strong><span>{html.escape(r["meta_description"])}</span></a>'
        for r in related
    )

    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{t_esc}</title>
  <meta name="description" content="{d_esc}">
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#1C0A3A">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{html.escape(post['title'], quote=True)}">
  <meta property="og:description" content="{d_esc}">
  <meta property="og:url" content="{canonical}">
  <style>
{SHARED_CSS}
  </style>
</head>
<body>
{HEADER_HTML}
  <main>
    <article class="card">
      <h1>{t_esc}</h1>
      <p class="meta"><strong>Topic:</strong> {group_name} &nbsp;|&nbsp; <strong>Author:</strong> {a_esc} &nbsp;|&nbsp; <strong>Last Updated:</strong> {u_esc}</p>
      {post["body_html"]}
      <div class="nav-cta">
        <a class="btn-pill" href="/">Holi 2027 Date Guide (21–22 March 2027)</a>
        <a class="btn-pill" href="/blog/">All Holi Blog Posts</a>
      </div>
    </article>

    <section class="card" aria-label="Related posts">
      <h2>Related Posts</h2>
      <div class="related-grid">
        {rel_cards}
      </div>
    </section>
  </main>
{FOOTER_HTML}
</body>
</html>
"""


def render_bengali_post_page(post: dict, related: list) -> str:
    canonical = f"{BASE_URL}/blog/{post['slug']}/"
    t_esc = html.escape(post["title"])
    d_esc = html.escape(post["meta_description"], quote=True)
    a_esc = html.escape(post["author"])
    u_esc = html.escape(post["last_updated"])
    group_name = html.escape(BENGALI_SLUG_TO_GROUP.get(post["slug"], "Bengali Holi Guides"))

    rel_cards = "\n".join(
        f'<a class="rel-card" href="/blog/{r["slug"]}/"><strong>{html.escape(r["title"])}</strong><span>{html.escape(r["meta_description"])}</span></a>'
        for r in related
    )

    return f"""<!DOCTYPE html>
<html lang="bn-IN" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{t_esc}</title>
  <meta name="description" content="{d_esc}">
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#1C0A3A">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{html.escape(post['title'], quote=True)}">
  <meta property="og:description" content="{d_esc}">
  <meta property="og:url" content="{canonical}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@400;600;700;800&display=swap" rel="stylesheet">
  <style>
{SHARED_CSS}
  body{{font-family:'Noto Sans Bengali',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
  </style>
</head>
<body>
{HEADER_HTML}
  <main>
    <article class="card">
      <h1>{t_esc}</h1>
      <p class="meta"><strong>বিষয়:</strong> {group_name} &nbsp;|&nbsp; <strong>লেখক:</strong> {a_esc} &nbsp;|&nbsp; <strong>আপডেট:</strong> {u_esc}</p>
      {post["body_html"]}
      <div class="nav-cta">
        <a class="btn-pill" href="/#dates">Holi 2027 Date Guide (21–22 March 2027)</a>
        <a class="btn-pill" href="/hi/holi-kab-hai-2027/">होली 2027 (हिंदी)</a>
        <a class="btn-pill" href="/blog/">All Holi Blog Posts</a>
      </div>
    </article>

    <section class="card" aria-label="Related posts">
      <h2>Related posts</h2>
      <div class="related-grid">
        <a class="rel-card" href="/#dates"><strong>Holi 2027 Date &amp; 20-Year Calendar</strong><span>Holika Dahan: Sunday, 21 March 2027 · Rangwali Holi: Monday, 22 March 2027.</span></a>
        <a class="rel-card" href="/hi/holi-kab-hai-2027/"><strong>होली कब है 2027? (हिंदी गाइड)</strong><span>21 मार्च होलिका दहन और 22 मार्च रंगवाली होली की पूरी जानकारी।</span></a>
        {rel_cards}
      </div>
    </section>
  </main>
{FOOTER_HTML}
</body>
</html>
"""


def render_hindi_post_page(post: dict, related: list) -> str:
    canonical = f"{BASE_URL}/blog/{post['slug']}/"
    t_esc = html.escape(post["title"])
    d_esc = html.escape(post["meta_description"], quote=True)
    a_esc = html.escape(post["author"])
    u_esc = html.escape(post["last_updated"])
    group_name = html.escape(HINDI_SLUG_TO_GROUP.get(post["slug"], "Hindi Holi Guides"))

    rel_cards = "\n".join(
        f'<a class="rel-card" href="/blog/{r["slug"]}/"><strong>{html.escape(r["title"])}</strong><span>{html.escape(r["meta_description"])}</span></a>'
        for r in related
    )

    return f"""<!DOCTYPE html>
<html lang="hi" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{t_esc}</title>
  <meta name="description" content="{d_esc}">
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#1C0A3A">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{html.escape(post['title'], quote=True)}">
  <meta property="og:description" content="{d_esc}">
  <meta property="og:url" content="{canonical}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;700;800&display=swap" rel="stylesheet">
  <style>
{SHARED_CSS}
  body{{font-family:'Noto Sans Devanagari',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
  </style>
</head>
<body>
{HEADER_HTML}
  <main>
    <article class="card">
      <h1>{t_esc}</h1>
      <p class="meta"><strong>विषय:</strong> {group_name} &nbsp;|&nbsp; <strong>लेखक:</strong> {a_esc} &nbsp;|&nbsp; <strong>अपडेट:</strong> {u_esc}</p>
      {post["body_html"]}
      <div class="nav-cta">
        <a class="btn-pill" href="/#dates">Holi 2027 Date Guide (21–22 March 2027)</a>
        <a class="btn-pill" href="/hi/holi-kab-hai-2027/">होली 2027 (हिंदी)</a>
        <a class="btn-pill" href="/blog/">All Holi Blog Posts</a>
      </div>
    </article>

    <section class="card" aria-label="Related posts">
      <h2>Related posts</h2>
      <div class="related-grid">
        <a class="rel-card" href="/#dates"><strong>Holi 2027 Date &amp; 20-Year Calendar</strong><span>Holika Dahan: Sunday, 21 March 2027 · Rangwali Holi: Monday, 22 March 2027.</span></a>
        <a class="rel-card" href="/hi/holi-kab-hai-2027/"><strong>होली कब है 2027? (मुख्य हिंदी गाइड)</strong><span>21 मार्च होलिका दहन और 22 मार्च रंगवाली होली की पूरी जानकारी।</span></a>
        {rel_cards}
      </div>
    </section>
  </main>
{FOOTER_HTML}
</body>
</html>
"""


def render_blog_index(posts_by_slug: dict, bengali_posts: list, hindi_posts: list) -> str:
    sections = []
    for group_name, slugs in TOPIC_GROUPS.items():
        cards = "\n".join(
            f'<a class="rel-card" href="/blog/{s}/"><strong>{html.escape(posts_by_slug[s]["title"])}</strong><span>{html.escape(posts_by_slug[s]["meta_description"])}</span></a>'
            for s in slugs
            if s in posts_by_slug
        )
        sections.append(
            f'<section class="card group-section"><h2>{html.escape(group_name)}</h2><div class="blog-list">{cards}</div></section>'
        )

    bn_cards = "\n".join(
        f'<a class="rel-card" href="/blog/{p["slug"]}/"><strong>{html.escape(p["title"])}</strong><span>{html.escape(p["meta_description"])}</span></a>'
        for p in bengali_posts
    )
    sections.append(
        f'<section class="card group-section" lang="bn-IN"><h2>Bengali Holi guides</h2><div class="blog-list">{bn_cards}</div></section>'
    )

    hi_cards = "\n".join(
        f'<a class="rel-card" href="/blog/{p["slug"]}/"><strong>{html.escape(p["title"])}</strong><span>{html.escape(p["meta_description"])}</span></a>'
        for p in hindi_posts
    )
    sections.append(
        f'<section class="card group-section" lang="hi"><h2>Hindi Holi guides</h2><div class="blog-list">{hi_cards}</div></section>'
    )

    canonical = f"{BASE_URL}/blog/"
    return f"""<!DOCTYPE html>
<html lang="en-IN" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Holi 2027 Blog: Stories, Recipes, Safety &amp; Regional Guides</title>
  <meta name="description" content="Explore 70 Holi guides covering Holika Dahan 21 March 2027, Holi 22 March 2027, Bengali Dol Jatra guides, recipes, skin safety, and regional festivals.">
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#1C0A3A">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
{SHARED_CSS}
  section[lang="bn-IN"]{{font-family:'Noto Sans Bengali',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
  section[lang="hi"]{{font-family:'Noto Sans Devanagari',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
  </style>
</head>
<body>
{HEADER_HTML}
  <main>
    <div class="card">
      <h1>Holi 2027 Blog &amp; Guides</h1>
      <p class="meta">70 guides on Holi traditions, Bengali Dol Jatra guides, recipes, safety, regional celebrations, wishes, and essays.</p>
      <p>Looking for the main 2027 festival dates? Holika Dahan 2027 is on <strong>Sunday, 21 March 2027</strong> and Rangwali Holi 2027 is on <strong>Monday, 22 March 2027</strong>.</p>
      <div class="nav-cta">
        <a class="btn-pill" href="/">Back to Holi 2027 Date Page</a>
      </div>
    </div>
    {"".join(sections)}
  </main>
{FOOTER_HTML}
</body>
</html>
"""


def write_sitemap(posts: list):
    today = datetime.date.today().isoformat()
    urls = [
        (f"{BASE_URL}/", "weekly", "1.0"),
        (f"{BASE_URL}/hi/holi-kab-hai-2027/", "weekly", "0.9"),
        (f"{BASE_URL}/blog/", "weekly", "0.8"),
        (f"{BASE_URL}/about/", "monthly", "0.5"),
        (f"{BASE_URL}/contact/", "monthly", "0.5"),
        (f"{BASE_URL}/privacy-policy/", "yearly", "0.3"),
        (f"{BASE_URL}/terms-of-service/", "yearly", "0.3"),
        (f"{BASE_URL}/disclaimer/", "yearly", "0.3"),
    ]
    for p in posts:
        urls.append((f"{BASE_URL}/blog/{p['slug']}/", "monthly", "0.7"))

    items = "\n".join(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        for loc, freq, prio in urls
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n'
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    return len(urls)


IST_OFFSET_HOURS = 5.5
IST_TZ = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

CITIES_2027 = [
    {"city": "Delhi", "lat": 28.6139, "lon": 77.2090, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Mumbai", "lat": 19.0760, "lon": 72.8777, "festival": "Rangwali Holi (Dhulivandan)", "guide": "/blog/holi-faq/"},
    {"city": "Kolkata", "lat": 22.5726, "lon": 88.3639, "festival": "Dol Purnima / Dol Jatra", "guide": "/blog/holi-in-kolkata/"},
    {"city": "Bengaluru", "lat": 12.9716, "lon": 77.5946, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Chennai", "lat": 13.0827, "lon": 80.2707, "festival": "Rangwali Holi / Kaman Pandigai", "guide": "/blog/holi-faq/"},
    {"city": "Hyderabad", "lat": 17.3850, "lon": 78.4867, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Jaipur", "lat": 26.9124, "lon": 75.7873, "festival": "Rangwali Holi", "guide": "/blog/holi-in-rajasthan/"},
    {"city": "Lucknow", "lat": 26.8467, "lon": 80.9462, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Patna", "lat": 25.5941, "lon": 85.1376, "festival": "Phaguwa", "guide": "/blog/holi-faq/"},
    {"city": "Ahmedabad", "lat": 23.0225, "lon": 72.5714, "festival": "Dhuleti", "guide": "/blog/holi-faq/"},
    {"city": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245, "festival": "Dola Purnima", "guide": "/blog/holi-faq/"},
    {"city": "Pune", "lat": 18.5204, "lon": 73.8567, "festival": "Rangwali Holi (Dhulivandan)", "guide": "/blog/holi-faq/"},
    {"city": "Varanasi", "lat": 25.3176, "lon": 82.9739, "festival": "Rangwali Holi", "guide": "/blog/braj-holi-guide/"},
    {"city": "Mathura", "lat": 27.4924, "lon": 77.6737, "festival": "Rangwali Holi / Braj Holi", "guide": "/blog/braj-holi-guide/"},
]


def _solar_event_minutes_ist(target_date: datetime.date, lat: float, lon: float, is_sunrise: bool) -> float:
    day_of_year = target_date.timetuple().tm_yday
    lng_hour = lon / 15.0
    approx_t = day_of_year + ((6.0 - lng_hour) / 24.0 if is_sunrise else (18.0 - lng_hour) / 24.0)
    mean_anomaly = (0.9856 * approx_t) - 3.289
    true_lon = (
        mean_anomaly
        + 1.916 * math.sin(math.radians(mean_anomaly))
        + 0.020 * math.sin(math.radians(2.0 * mean_anomaly))
        + 282.634
    ) % 360.0
    ra_deg = math.degrees(math.atan(0.91764 * math.tan(math.radians(true_lon)))) % 360.0
    l_quad = math.floor(true_lon / 90.0) * 90.0
    ra_quad = math.floor(ra_deg / 90.0) * 90.0
    ra_hours = (ra_deg + (l_quad - ra_quad)) / 15.0
    sin_dec = 0.39782 * math.sin(math.radians(true_lon))
    cos_dec = math.cos(math.asin(sin_dec))
    cos_h = (math.cos(math.radians(90.8333)) - (sin_dec * math.sin(math.radians(lat)))) / (
        cos_dec * math.cos(math.radians(lat))
    )
    h_deg = (360.0 - math.degrees(math.acos(cos_h))) if is_sunrise else math.degrees(math.acos(cos_h))
    local_mean_t = (h_deg / 15.0) + ra_hours - (0.06571 * approx_t) - 6.622
    ist_hours = (((local_mean_t - lng_hour) % 24.0) + IST_OFFSET_HOURS) % 24.0
    return ist_hours * 60.0


def _fmt_ist(target_date: datetime.date, minutes_from_midnight: float) -> str:
    base = datetime.datetime(target_date.year, target_date.month, target_date.day, tzinfo=IST_TZ)
    dt = base + datetime.timedelta(seconds=round(minutes_from_midnight * 60.0))
    return dt.strftime("%I:%M %p IST").lstrip("0")


def compute_cities_2027() -> list[dict]:
    d_dahan = datetime.date(2027, 3, 21)
    d_holi = datetime.date(2027, 3, 22)
    if d_dahan.weekday() != 6 or d_holi.weekday() != 0:
        raise AssertionError("2027 weekday verification failed")
    out = []
    for c in CITIES_2027:
        sr21 = _solar_event_minutes_ist(d_dahan, c["lat"], c["lon"], True)
        ss21 = _solar_event_minutes_ist(d_dahan, c["lat"], c["lon"], False)
        sr22 = _solar_event_minutes_ist(d_holi, c["lat"], c["lon"], True)
        ss22 = _solar_event_minutes_ist(d_holi, c["lat"], c["lon"], False)
        out.append({
            "city": c["city"],
            "lat": c["lat"],
            "lon": c["lon"],
            "festival": c["festival"],
            "guide": c["guide"],
            "mar21_sunrise": _fmt_ist(d_dahan, sr21),
            "mar21_sunset": _fmt_ist(d_dahan, ss21),
            "mar21_pradosh": f"{_fmt_ist(d_dahan, ss21)} – {_fmt_ist(d_dahan, ss21 + 144.0)}",
            "mar22_sunrise": _fmt_ist(d_holi, sr22),
            "mar22_sunset": _fmt_ist(d_holi, ss22),
            "mar22_pradosh": f"{_fmt_ist(d_holi, ss22)} – {_fmt_ist(d_holi, ss22 + 144.0)}",
            "holiday_note": "Standard Holi holiday: Monday, March 22, 2027. State bank and school holidays are subject to official state notification.",
        })
    return out


def inject_cities_into_index(cities: list[dict]) -> None:
    idx_path = os.path.join(ROOT, "index.html")
    with open(idx_path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    payload = json.dumps(cities, ensure_ascii=False)
    pattern = r'(<!-- BEGIN:city-json -->)(.*?)(<!-- END:city-json -->)'
    if not re.search(pattern, raw, flags=re.S):
        raise ValueError("Missing <!-- BEGIN:city-json --> markers in index.html")
    updated = re.sub(
        pattern,
        rf'\1\n<script id="city-timings-data" type="application/json">{payload}</script>\n\3',
        raw,
        flags=re.S,
    )
    with open(idx_path, "w", encoding="utf-8", newline="") as f:
        f.write(updated)


def main():
    md_paths = sorted(glob.glob(os.path.join(CONTENT_DIR, "*.md")))
    posts = [parse_post(p) for p in md_paths]
    posts_by_slug = {p["slug"]: p for p in posts}

    for p in posts:
        if p["slug"] not in SLUG_TO_GROUP:
            raise ValueError(f"Slug not assigned to topic group: {p['slug']}")

    bn_paths = sorted(glob.glob(os.path.join(BENGALI_CONTENT_DIR, "*.md")))
    bengali_posts = [parse_post(p) for p in bn_paths]
    bn_by_slug = {p["slug"]: p for p in bengali_posts}

    for p in bengali_posts:
        if p["slug"] not in BENGALI_SLUG_TO_GROUP:
            raise ValueError(f"Bengali slug not assigned to topic group: {p['slug']}")

    hi_paths = sorted(glob.glob(os.path.join(HINDI_CONTENT_DIR, "*.md")))
    hindi_posts = [parse_post(p) for p in hi_paths]
    hi_by_slug = {p["slug"]: p for p in hindi_posts}

    for p in hindi_posts:
        if p["slug"] not in HINDI_SLUG_TO_GROUP:
            raise ValueError(f"Hindi slug not assigned to topic group: {p['slug']}")

    os.makedirs(BLOG_OUT_DIR, exist_ok=True)
    with open(os.path.join(BLOG_OUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_blog_index(posts_by_slug, bengali_posts, hindi_posts))

    for p in posts:
        group = SLUG_TO_GROUP[p["slug"]]
        siblings = [s for s in TOPIC_GROUPS[group] if s != p["slug"]]
        related = [posts_by_slug[s] for s in siblings[:3]]
        post_dir = os.path.join(BLOG_OUT_DIR, p["slug"])
        os.makedirs(post_dir, exist_ok=True)
        with open(os.path.join(post_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_post_page(p, related))

    for p in bengali_posts:
        group = BENGALI_SLUG_TO_GROUP[p["slug"]]
        siblings = [s for s in BENGALI_GROUPS[group] if s != p["slug"]]
        related = [bn_by_slug[s] for s in siblings[:3]]
        post_dir = os.path.join(BLOG_OUT_DIR, p["slug"])
        os.makedirs(post_dir, exist_ok=True)
        with open(os.path.join(post_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_bengali_post_page(p, related))

    for p in hindi_posts:
        group = HINDI_SLUG_TO_GROUP[p["slug"]]
        siblings = [s for s in HINDI_GROUPS[group] if s != p["slug"]]
        related = [hi_by_slug[s] for s in siblings[:3]]
        post_dir = os.path.join(BLOG_OUT_DIR, p["slug"])
        os.makedirs(post_dir, exist_ok=True)
        with open(os.path.join(post_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_hindi_post_page(p, related))

    cities = compute_cities_2027()
    inject_cities_into_index(cities)
    total_urls = write_sitemap(posts + bengali_posts + hindi_posts)
    print(f"Built {len(posts)} main + {len(bengali_posts)} Bengali + {len(hindi_posts)} Hindi blog posts, {len(cities)} city timings, blog/index.html, and sitemap.xml ({total_urls} URLs).")


if __name__ == "__main__":
    main()
