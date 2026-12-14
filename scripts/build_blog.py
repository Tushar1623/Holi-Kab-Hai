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
NAV_CONFIG_PATH = os.path.join(ROOT, "data", "nav.json")
BASE_URL = "https://holikabhai.co.in"


def load_nav_config() -> dict:
    with open(NAV_CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def render_shared_nav(current_path: str, indent: str = "  ") -> str:
    nav = load_nav_config()
    items = []
    for item in nav["header"]:
        href = item["href"]
        label = html.escape(item["label"])
        active = current_path == href
        cls = ' class="active"' if active else ""
        aria = ' aria-current="page"' if active else ""
        items.append(f'<li><a href="{html.escape(href, quote=True)}"{cls}{aria}>{label}</a></li>')

    langs = nav.get("languages", {}).get(current_path, [])
    lang_html = ""
    if langs:
        links = "".join(
            f'<a class="lang-btn{" active" if l["href"] == current_path else ""}" href="{html.escape(l["href"], quote=True)}" hreflang="{l["lang"]}">{html.escape(l["label"])}</a>'
            for l in langs
        )
        lang_html = f'\n{indent}  <div class="lang-bar" role="group" aria-label="Language selector">{links}</div>'

    return (
        f'<nav aria-label="Main navigation">\n'
        f'{indent}  <a href="/" class="logo"><em>Holi</em> Kab Hai</a>\n'
        f'{indent}  <ul class="nav-links" id="navLinks" role="list">\n'
        + "\n".join(f"{indent}    {li}" for li in items)
        + f"\n{indent}  </ul>"
        + lang_html
        + f'\n{indent}  <button class="menu-toggle" id="menuToggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="navLinks"><span></span><span></span><span></span></button>\n'
        f'{indent}</nav>'
    )


def render_shared_footer_inner(indent: str = "  ") -> str:
    nav = load_nav_config()
    links = "\n".join(
        f'{indent}    <a href="{html.escape(f["href"], quote=True)}">{html.escape(f["label"])}</a>'
        for f in nav["footer"]
    )
    return (
        f'<div class="footer-in">\n'
        f'{indent}  <div class="flogo">🎨 <em>Holi</em> Kab Hai</div>\n'
        f'{indent}  <nav class="flinks" aria-label="Footer site navigation">\n'
        f'{links}\n'
        f'{indent}  </nav>\n'
        f'{indent}  <div style="text-align:right;font-size:.78rem;opacity:.6">© 2026–2027 HoliKabHai.co.in · <time datetime="2027-03-22">Holi: March 22, 2027</time></div>\n'
        f'{indent}</div>'
    )


def sync_index_nav_and_footer() -> None:
    idx_path = os.path.join(ROOT, "index.html")
    with open(idx_path, "r", encoding="utf-8", newline="") as f:
        txt = f.read()
    nl = "\r\n" if "\r\n" in txt else "\n"
    nav_html = render_shared_nav("/", "  ").replace("\n", nl)
    footer_html = render_shared_footer_inner("  ").replace("\n", nl)

    txt, n1 = re.subn(
        r"<!-- BEGIN:nav -->.*?<!-- END:nav -->",
        lambda _: f"<!-- BEGIN:nav -->{nl}  {nav_html}{nl}  <!-- END:nav -->",
        txt, count=1, flags=re.DOTALL,
    )
    txt, n2 = re.subn(
        r"<!-- BEGIN:footer -->.*?<!-- END:footer -->",
        lambda _: f"<!-- BEGIN:footer -->{nl}  {footer_html}{nl}  <!-- END:footer -->",
        txt, count=1, flags=re.DOTALL,
    )
    assert n1 == 1 and n2 == 1, "BEGIN:nav or BEGIN:footer markers missing in index.html"
    with open(idx_path, "w", encoding="utf-8", newline="") as f:
        f.write(txt)
    print("Injected nav and footer into index.html")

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
  header{position:sticky;top:0;z-index:100;background:#1C0A3A;color:#fff;padding:0 24px;border-bottom:1px solid rgba(255,255,255,.08)}
  header nav{max-width:960px;margin:0 auto;height:62px;display:flex;align-items:center;justify-content:space-between;gap:12px}
  .logo{color:#fff;text-decoration:none;font-weight:800;font-size:1.15rem}
  .logo em{color:var(--gold);font-style:normal}
  .nav-links{display:flex;align-items:center;gap:18px;list-style:none}
  .nav-links a{color:rgba(255,255,255,.82);text-decoration:none;font-size:.88rem;font-weight:500}
  .nav-links a:hover,.nav-links a.active{color:var(--gold)}
  .lang-bar{display:flex;align-items:center;gap:4px}
  .lang-btn{color:#fff;text-decoration:none;font-size:.78rem;padding:4px 8px;border-radius:20px;border:1px solid rgba(255,255,255,.2)}
  .lang-btn.active{background:var(--gold);color:var(--dark);border-color:var(--gold);font-weight:700}
  .menu-toggle{display:none;flex-direction:column;gap:5px;background:none;border:0;cursor:pointer;padding:6px}
  .menu-toggle span{display:block;width:22px;height:2px;background:#fff;border-radius:2px}
  @media(max-width:820px){.nav-links{display:none}.nav-links.open{display:flex;flex-direction:column;align-items:stretch;gap:0;position:absolute;top:62px;left:0;right:0;background:var(--dark);padding:12px 24px;border-bottom:1px solid rgba(255,255,255,.12)}.nav-links.open a{display:block;padding:10px 0}.menu-toggle{display:flex}}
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
  .footer-in{max-width:960px;margin:0 auto;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
  .flogo{color:#fff;font-weight:800}
  .flogo em{color:var(--gold);font-style:normal}
  .flinks{display:flex;flex-wrap:wrap;gap:14px}
  .flinks a{color:rgba(255,255,255,.88);text-decoration:none}
  .flinks a:hover{color:var(--gold);text-decoration:underline}
""".strip()

MENU_JS = """<script>(function(){var t=document.getElementById('menuToggle'),l=document.getElementById('navLinks');if(!t||!l)return;function s(o){l.classList.toggle('open',o);t.setAttribute('aria-expanded',String(o));t.setAttribute('aria-label',o?'Close menu':'Open menu');}t.addEventListener('click',function(){s(!l.classList.contains('open'));});l.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){s(false);});});document.addEventListener('keydown',function(e){if(e.key==='Escape')s(false);});})();</script>"""


def render_header(current_path: str) -> str:
    return f"  <header>\n  {render_shared_nav(current_path, '  ')}\n  </header>"


def render_footer() -> str:
    return f"  <footer>\n  {render_shared_footer_inner('  ')}\n  </footer>\n{MENU_JS}"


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
{render_header('/blog/' + post['slug'] + '/')}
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
{render_footer()}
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
{render_header('/blog/' + post['slug'] + '/')}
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
{render_footer()}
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
{render_header('/blog/' + post['slug'] + '/')}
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
{render_footer()}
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
{render_header('/blog/')}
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
{render_footer()}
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

    sync_index_nav_and_footer()
    total_urls = write_sitemap(posts + bengali_posts + hindi_posts)
    print(f"Built {len(posts)} main + {len(bengali_posts)} Bengali + {len(hindi_posts)} Hindi blog posts, blog/index.html, and sitemap.xml ({total_urls} URLs).")


if __name__ == "__main__":
    main()
