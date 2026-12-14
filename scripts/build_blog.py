import datetime
import glob
import html
import json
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
        <a href="/press/">Embed / Press Kit</a>
      </div>
    </div>
  </footer>
""".strip()

SHARE_SCRIPT_HTML = """
  <script>
  (function(){
    var shareMsg = "Holi 2027: Holika Dahan is on Sunday, March 21, 2027 and Rangwali Holi is on Monday, March 22, 2027. Full guide via HoliKabHai.co.in: " + window.location.href;
    var waHref = "https://wa.me/?text=" + encodeURIComponent(shareMsg);
    document.querySelectorAll('.share-actions').forEach(function(box){
      var wa = document.createElement('a');
      wa.href = waHref;
      wa.target = '_blank';
      wa.rel = 'noopener noreferrer';
      wa.textContent = 'WhatsApp Share';
      wa.style.cssText = 'display:inline-block;background:#128C7E;color:#fff;padding:7px 14px;border-radius:999px;font-size:.85rem;font-weight:600;text-decoration:none';
      box.appendChild(wa);

      if(!navigator.clipboard){ return; }
      var cp = document.createElement('button');
      cp.type = 'button';
      cp.textContent = 'Copy Link';
      cp.style.cssText = 'background:#f4efff;border:1px solid #d8ccf5;color:#5B21B6;padding:7px 14px;border-radius:999px;font-size:.85rem;font-weight:600;cursor:pointer';
      cp.addEventListener('click', function(){
        try{
          navigator.clipboard.writeText(window.location.href).then(function(){
            cp.textContent = 'Copied!';
            setTimeout(function(){ cp.textContent = 'Copy Link'; }, 2000);
          }).catch(function(){ cp.style.display = 'none'; });
        }catch(_e){
          cp.style.display = 'none';
        }
      });
      box.appendChild(cp);
    });
  })();
  </script>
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
  <meta property="og:site_name" content="HoliKabHai">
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
      <div class="share-actions" style="display:flex;flex-wrap:wrap;gap:8px;margin-top:14px"></div>
    </article>

    <section class="card" aria-label="Related posts">
      <h2>Related Posts</h2>
      <div class="related-grid">
        {rel_cards}
      </div>
    </section>
  </main>
{FOOTER_HTML}
{SHARE_SCRIPT_HTML}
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
  <meta property="og:site_name" content="HoliKabHai">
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
      <div class="share-actions" style="display:flex;flex-wrap:wrap;gap:8px;margin-top:14px"></div>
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
{SHARE_SCRIPT_HTML}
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
  <meta property="og:site_name" content="HoliKabHai">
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
      <div class="share-actions" style="display:flex;flex-wrap:wrap;gap:8px;margin-top:14px"></div>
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
{SHARE_SCRIPT_HTML}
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
  <meta property="og:site_name" content="HoliKabHai">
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
{SHARE_SCRIPT_HTML}
</body>
</html>
"""


def get_verified_holi_2027_dataset() -> dict:
    dahan_date = datetime.date(2027, 3, 21)
    holi_date = datetime.date(2027, 3, 22)
    if dahan_date.weekday() != 6 or holi_date.weekday() != 0:
        raise AssertionError("2027 Holi weekday verification failed")
    return {
        "year": 2027,
        "brand": "HoliKabHai",
        "source_audit": "march-22-23-audit.md",
        "holika_dahan": {
            "date": dahan_date.isoformat(),
            "weekday": dahan_date.strftime("%A"),
            "display": f"{dahan_date.strftime('%A, %B')} {dahan_date.day}, {dahan_date.year}",
            "status": "verified",
        },
        "rangwali_holi": {
            "date": holi_date.isoformat(),
            "weekday": holi_date.strftime("%A"),
            "display": f"{holi_date.strftime('%A, %B')} {holi_date.day}, {holi_date.year}",
            "status": "verified",
        },
        "calendar_note": "Drik Panchang and Time and Date confirm Monday, March 22, 2027 for Rangwali Holi and Sunday, March 21, 2027 for Holika Dahan. Some traditional Panchangs and administrative holiday lists show Tuesday, March 23, 2027.",
        "license": "CC BY 4.0 (attribution required)",
        "attribution": "Dates & Muhurat via HoliKabHai.co.in (https://holikabhai.co.in/)",
    }


def render_embed_widget(data: dict) -> str:
    hd = data["holika_dahan"]
    rh = data["rangwali_holi"]
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Holi 2027 Countdown Widget — HoliKabHai</title>
  <style>
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#1C0A3A;color:#fff;padding:16px;text-align:center}}
    .box{{max-width:420px;margin:0 auto;background:rgba(255,255,255,.08);border:1px solid rgba(255,179,0,.4);border-radius:14px;padding:16px}}
    h1{{font-size:1.1rem;color:#FFB300;margin-bottom:8px}}
    .dates{{font-size:.86rem;line-height:1.5;margin-bottom:12px;color:#f3e8ff}}
    .cd{{display:flex;justify-content:center;gap:10px;margin-bottom:12px}}
    .u{{background:rgba(0,0,0,.28);border-radius:10px;padding:8px 10px;min-width:62px}}
    .n{{display:block;font-size:1.35rem;font-weight:800;color:#FFD54F}}
    .l{{font-size:.7rem;text-transform:uppercase;letter-spacing:.05em;color:#e9d5ff}}
    .ft{{font-size:.78rem;color:#e9d5ff}}
    .ft a{{color:#FFB300;text-decoration:underline;font-weight:600}}
  </style>
</head>
<body>
  <div class="box">
    <h1>Holi 2027 Countdown</h1>
    <div class="dates">
      <div><strong>Holika Dahan:</strong> {html.escape(hd['display'])}</div>
      <div><strong>Main Holi:</strong> {html.escape(rh['display'])}</div>
    </div>
    <div class="cd" id="cd">
      <div class="u"><span class="n" id="d">--</span><span class="l">Days</span></div>
      <div class="u"><span class="n" id="h">--</span><span class="l">Hours</span></div>
      <div class="u"><span class="n" id="m">--</span><span class="l">Mins</span></div>
      <div class="u"><span class="n" id="s">--</span><span class="l">Secs</span></div>
    </div>
    <div class="ft"><a href="https://holikabhai.co.in/" target="_blank" rel="noopener">Dates &amp; Muhurat via HoliKabHai.co.in</a></div>
  </div>
  <script>
    (function(){{
      var target = new Date("{rh['date']}T00:00:00+05:30").getTime();
      function tick(){{
        var diff = Math.max(0, target - Date.now());
        var d = Math.floor(diff / 86400000);
        var h = Math.floor((diff % 86400000) / 3600000);
        var m = Math.floor((diff % 3600000) / 60000);
        var s = Math.floor((diff % 60000) / 1000);
        document.getElementById("d").textContent = d;
        document.getElementById("h").textContent = ("0" + h).slice(-2);
        document.getElementById("m").textContent = ("0" + m).slice(-2);
        document.getElementById("s").textContent = ("0" + s).slice(-2);
      }}
      tick();
      setInterval(tick, 1000);
    }})();
  </script>
</body>
</html>
"""


def render_press_page(data: dict) -> str:
    hd = data["holika_dahan"]
    rh = data["rangwali_holi"]
    canonical = f"{BASE_URL}/press/"
    embed_code = (
        '<iframe src="https://holikabhai.co.in/embed/holi-2027-widget.html" '
        'width="100%" height="230" style="border:0;border-radius:14px;max-width:440px" '
        'loading="lazy" title="Holi 2027 Countdown Widget"></iframe>\n'
        '<p><a href="https://holikabhai.co.in/">Dates &amp; Muhurat via HoliKabHai.co.in</a></p>'
    )
    return f"""<!DOCTYPE html>
<html lang="en-IN" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Holi 2027 Press Kit &amp; Embeddable Countdown Widget — HoliKabHai</title>
  <meta name="description" content="Verified Holi 2027 fact sheet, JSON date endpoint, and free embeddable Holi 2027 countdown widget for journalists, schools, and community portals.">
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#1C0A3A">
  <meta property="og:site_name" content="HoliKabHai">
  <style>
{SHARED_CSS}
  pre{{background:#160626;color:#f3e8ff;padding:14px;border-radius:10px;overflow-x:auto;font-size:.84rem;margin:12px 0}}
  </style>
</head>
<body>
{HEADER_HTML}
  <main>
    <div class="card">
      <h1>Holi 2027 Press Kit &amp; Embeddable Widget</h1>
      <p class="meta">For journalists, bloggers, schools, and community portals · Brand: <strong>HoliKabHai</strong></p>

      <h2>Verified 2027 Fact Box</h2>
      <ul>
        <li><strong>Holika Dahan 2027:</strong> {html.escape(hd['display'])} (status: {html.escape(hd['status'])})</li>
        <li><strong>Rangwali Holi 2027:</strong> {html.escape(rh['display'])} (status: {html.escape(rh['status'])})</li>
        <li><strong>Holika Dahan Muhurat Rule:</strong> Performed during Bhadra-free Pradosh Kaal after sunset while Phalguna Purnima Tithi is active.</li>
        <li><strong>March 22 vs. March 23 Note:</strong> {html.escape(data['calendar_note'])} See <a href="/blog/phalguna-month-explained/">Phalguna Month Explained</a> and <a href="/blog/holi-faq/">Holi FAQs</a> for background.</li>
      </ul>

      <h2>JSON Date Endpoint</h2>
      <p>Machine-readable verified 2027 dataset with status, license, and attribution: <a href="/data/holi-2027.json">/data/holi-2027.json</a>.</p>

      <h2>Live Countdown Widget Preview &amp; Embed Code</h2>
      <p>Paste this zero-dependency iframe snippet into any website or school portal:</p>
      <div style="margin:16px 0">
        <iframe src="/embed/holi-2027-widget.html" width="100%" height="230" style="border:0;border-radius:14px;max-width:440px" loading="lazy" title="Holi 2027 Countdown Widget Preview"></iframe>
      </div>
      <pre id="embed-snippet">{html.escape(embed_code)}</pre>
      <button type="button" class="btn-pill" id="copy-embed-btn" onclick="copyEmbedCode()">Copy Embed Code</button>
      <span id="copy-embed-status" style="margin-left:10px;font-size:.88rem;color:var(--purple)"></span>
    </div>
  </main>
{FOOTER_HTML}
  <script>
    function copyEmbedCode(){{
      var code = document.getElementById("embed-snippet").textContent;
      var status = document.getElementById("copy-embed-status");
      if(navigator.clipboard){{
        navigator.clipboard.writeText(code).then(function(){{
          status.textContent = "Copied!";
        }}).catch(function(){{ status.textContent = "Copy manually from above."; }});
      }}else{{
        status.textContent = "Copy manually from above.";
      }}
    }}
  </script>
</body>
</html>
"""


def write_sitemap(posts: list):
    today = datetime.date.today().isoformat()
    urls = [
        (f"{BASE_URL}/", "weekly", "1.0"),
        (f"{BASE_URL}/hi/holi-kab-hai-2027/", "weekly", "0.9"),
        (f"{BASE_URL}/blog/", "weekly", "0.8"),
        (f"{BASE_URL}/press/", "monthly", "0.7"),
        (f"{BASE_URL}/data/holi-2027.json", "monthly", "0.6"),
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

    dataset = get_verified_holi_2027_dataset()
    embed_dir = os.path.join(ROOT, "embed")
    os.makedirs(embed_dir, exist_ok=True)
    with open(os.path.join(embed_dir, "holi-2027-widget.html"), "w", encoding="utf-8") as f:
        f.write(render_embed_widget(dataset))

    data_dir = os.path.join(ROOT, "data")
    os.makedirs(data_dir, exist_ok=True)
    json_str = json.dumps(dataset, indent=2, ensure_ascii=False)
    json.loads(json_str)
    with open(os.path.join(data_dir, "holi-2027.json"), "w", encoding="utf-8") as f:
        f.write(json_str + "\n")

    press_dir = os.path.join(ROOT, "press")
    os.makedirs(press_dir, exist_ok=True)
    with open(os.path.join(press_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_press_page(dataset))

    total_urls = write_sitemap(posts + bengali_posts + hindi_posts)
    print(f"Built {len(posts)} main + {len(bengali_posts)} Bengali + {len(hindi_posts)} Hindi blog posts, embed widget, press hub, holi-2027.json, blog/index.html, and sitemap.xml ({total_urls} URLs).")


if __name__ == "__main__":
    main()
