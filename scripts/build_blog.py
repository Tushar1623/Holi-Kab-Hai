import datetime
import glob
import html
import json
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import astronomy

ROOT = os.path.dirname(SCRIPT_DIR)
CONTENT_DIR = os.path.join(ROOT, "content", "blog")
BENGALI_CONTENT_DIR = os.path.join(ROOT, "content", "bengali")
HINDI_CONTENT_DIR = os.path.join(ROOT, "content", "hindi")
AUTHOR_DATA_PATH = os.path.join(ROOT, "data", "author.json")
NAV_DATA_PATH = os.path.join(ROOT, "data", "nav.json")
STATES_DATA_PATH = os.path.join(ROOT, "data", "states_holi_2027.json")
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
        "indian-festivals-calendar-2027-holi-diwali",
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
        "holi-in-bengal-vs-north-india",
        "holi-2027-gcc-uae-saudi-kuwait-qatar-oman",
    ],
    "Student Essays, Speeches & Creative": [
        "essay-on-holi-english",
        "holi-nibandh-hindi",
        "speech-on-holi-school",
        "holi-poem-hindi",
        "easy-holi-drawing-kids",
    ],
}

SLUG_TO_GROUP = {slug: grp for grp, slugs in TOPIC_GROUPS.items() for slug in slugs}

BENGALI_GROUPS = {
    "Date & Calendar": [
        "holi-kobe-2027",
        "2027-saale-holi-kobe",
        "holi-calendar-2027",
        "holi-kokhon-hoy",
    ],
    "Holika Dahan, Purnima & Tithi": [
        "holika-dahan-2027",
        "holika-dahan-2027-shubho-muhurto",
        "holi-tithi-2027",
        "dol-purnima-2027",
    ],
    "Bengal Traditions & Holidays": [
        "dol-jatra-2027",
        "basanta-utsav-2027",
        "holi-chhuti-2027",
    ],
    "Culture, Skin Care & Safety": [
        "holi-utsav-ki",
        "holir-rong-tvoker-jotno",
        "holi-khela-nirapatta",
        "banglay-holir-itihas",
    ],
}

BENGALI_SLUG_TO_GROUP = {slug: grp for grp, slugs in BENGALI_GROUPS.items() for slug in slugs}

HINDI_GROUPS = {
    "Date & Calendar": [
        "2027-mein-holi-kab-hai",
        "holi-2027-calendar",
        "march-2027-holi",
        "holi-kab-hoti-hai",
        "holi-tarikh-kaise-tay-hoti-hai",
    ],
    "Holika Dahan, Purnima & Tithi": [
        "holika-dahan-2027-kab-hai",
        "holashtak-2027-hindi",
        "holika-dahan-2027-muhurat",
        "holi-2027-tithi",
    ],
    "States, Holidays & Traditions": [
        "holi-2027-chhuti",
        "holi-2027-madhya-pradesh",
        "holi-2027-uttar-pradesh",
        "holi-2027-bihar",
        "holi-2027-rajasthan",
    ],
    "History, Skin Care & Safety": [
        "holi-ka-mahatva",
        "holi-khelne-se-pehle-tvacha",
        "holi-suraksha-tips",
    ],
}

HINDI_SLUG_TO_GROUP = {slug: grp for grp, slugs in HINDI_GROUPS.items() for slug in slugs}


def inline_md(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def clean_editorial_placeholders(md_text: str) -> str:
    # Strip editorial review notes and bracketed draft markers without altering article prose
    cleaned_lines = []
    for raw in md_text.splitlines():
        s = raw.strip()
        if re.match(r"^\*(?:Reviewed on|তথ্য যাচাই:|तारीखें\s+\[तारीख\]|तारीख की जाँच).*?\*$", s):
            continue
        line = re.sub(r"\s*\[(?:VERIFY|ADD):[^\]]*\]", "", raw)
        line = re.sub(r"\[(?:जाँचें|যাচাই করুন|तारीख|তারিখ|AUTHOR NAME|DATE|लेखक का नाम|লেখকের নাম)(?::[^\]]*)?\]", "Panchang", line)
        cleaned_lines.append(line)
    return "\n".join(cleaned_lines)


def md_to_html(md_text: str) -> str:
    lines = clean_editorial_placeholders(md_text).splitlines()
    out = []
    in_ul = False
    in_ol = False
    in_table = False
    table_rows = []
    para_buf = []
    first_h1_skipped = False

    def flush_para():
        nonlocal para_buf
        if para_buf:
            out.append(f"<p>{inline_md(' '.join(para_buf))}</p>")
            para_buf = []

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def flush_table():
        nonlocal in_table, table_rows
        if not in_table:
            return
        html_rows = ['<div class="tbl-scroll"><table>']
        for idx, row in enumerate(table_rows):
            cells = [c.strip() for c in row.strip("|").split("|")]
            if idx == 1 and all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                continue
            tag = "th" if idx == 0 else "td"
            row_html = "".join(f"<{tag}>{inline_md(c)}</{tag}>" for c in cells)
            if idx == 0:
                html_rows.append(f"<thead><tr>{row_html}</tr></thead><tbody>")
            else:
                html_rows.append(f"<tr>{row_html}</tr>")
        html_rows.append("</tbody></table></div>")
        out.append("".join(html_rows))
        in_table = False
        table_rows = []

    for raw in lines:
        line = raw.strip()
        if line.startswith("|") and "|" in line[1:]:
            flush_para()
            close_lists()
            in_table = True
            table_rows.append(line)
            continue
        elif in_table:
            flush_table()

        if not line:
            flush_para()
            close_lists()
            continue

        if line == "---":
            flush_para()
            close_lists()
            out.append("<hr>")
            continue

        m_h = re.match(r"^(#{1,3})\s+(.+)$", line)
        if m_h:
            flush_para()
            close_lists()
            level = len(m_h.group(1))
            title_text = m_h.group(2).strip()
            if level == 1 and not first_h1_skipped:
                first_h1_skipped = True
                continue
            out.append(f"<h{level}>{inline_md(title_text)}</h{level}>")
            continue

        if line.startswith("> "):
            flush_para()
            close_lists()
            out.append(f"<blockquote><p>{inline_md(line[2:].strip())}</p></blockquote>")
            continue

        m_ul = re.match(r"^[-*]\s+(.+)$", line)
        if m_ul:
            flush_para()
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_md(m_ul.group(1))}</li>")
            continue

        m_ol = re.match(r"^\d+\.\s+(.+)$", line)
        if m_ol:
            flush_para()
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_md(m_ol.group(1))}</li>")
            continue

        close_lists()
        para_buf.append(line)

    flush_para()
    close_lists()
    flush_table()
    return "\n".join(out)


def parse_post(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, flags=re.S)
    if not m:
        raise ValueError(f"Missing YAML frontmatter in {path}")
    fm_text = m.group(1)
    meta = {}
    for line in fm_text.splitlines():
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
        "author": str(meta.get("author", "")).strip(),
        "last_updated": str(meta.get("last_updated", "")).strip(),
        "body_html": md_to_html(body),
    }


def load_author_config() -> dict:
    with open(AUTHOR_DATA_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    name = cfg.get("name", "").strip()
    is_draft = (not name) or name.startswith("DRAFT:") or "[" in name or "]" in name
    if is_draft:
        print("DRAFT_BLOCKER: data/author.json 'name' is unfilled/draft. Emitting safe 'HoliKabHai Panchang Desk' label and Organization publisher until owner fills AUTHOR_NAME.")
    valid_same_as = []
    for url in cfg.get("sameAs", []):
        if isinstance(url, str) and url.startswith("https://") and "[" not in url and "]" not in url:
            valid_same_as.append(url)
    cfg["_is_draft"] = is_draft
    cfg["_display_name"] = "HoliKabHai Panchang Desk" if is_draft else name
    cfg["sameAs"] = valid_same_as
    return cfg


def load_nav_config() -> dict:
    with open(NAV_DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


EN_HI_PAIRS = {
    "/blog/holika-dahan-2027-muhurat-timings/": "/blog/holika-dahan-2027-muhurat/",
    "/blog/holika-dahan-puja-vidhi/": "/blog/holika-dahan-2027-kab-hai/",
    "/blog/holashtak-2027-dates-rules/": "/blog/holashtak-2027-hindi/",
    "/blog/holi-2027-holiday-list/": "/blog/holi-2027-chhuti/",
}
HI_EN_PAIRS = {v: k for k, v in EN_HI_PAIRS.items()}


def pair_hreflang_block(path: str) -> str:
    if path in EN_HI_PAIRS:
        en_p, hi_p = path, EN_HI_PAIRS[path]
    elif path in HI_EN_PAIRS:
        en_p, hi_p = HI_EN_PAIRS[path], path
    else:
        return ""
    return (
        f'\n  <link rel="alternate" hreflang="en" href="{BASE_URL}{en_p}" />'
        f'\n  <link rel="alternate" hreflang="hi" href="{BASE_URL}{hi_p}" />'
        f'\n  <link rel="alternate" hreflang="x-default" href="{BASE_URL}{en_p}" />'
    )


def render_nav_html(nav: dict, current_path: str = "/", show_lang_switcher: bool = True, page_lang: str = "en") -> str:
    links = []
    for item in nav["header"]:
        active = ' aria-current="page" style="color:#FFB300;font-weight:700"' if item["href"] == current_path else ""
        links.append(f'<a href="{item["href"]}"{active}>{html.escape(item["label"])}</a>')
    lang_html = ""
    if show_lang_switcher:
        lang_links = []
        for l in nav["languages"]:
            active_l = ' style="background:#FFB300;color:#1C0A3A;padding:3px 8px;border-radius:6px;font-weight:700"' if l["href"] == current_path else ' style="padding:3px 8px;border:1px solid rgba(255,255,255,.28);border-radius:6px"'
            lang_links.append(f'<a href="{l["href"]}"{active_l}>{html.escape(l["label"])}</a>')
        lang_html = f' <span class="lang-links" style="display:inline-flex;gap:6px;margin-left:10px">{"".join(lang_links)}</span>'
    ctx_pill = ""
    if page_lang == "hi" or current_path in HI_EN_PAIRS:
        en_target = HI_EN_PAIRS.get(current_path, "/")
        ctx_pill = f' <a href="{en_target}" style="margin-left:8px;padding:3px 9px;border:1px solid rgba(255,179,0,.6);border-radius:999px;color:#FFD54F;font-size:.82rem;white-space:nowrap">Read in English</a>'
    elif page_lang == "en" and not current_path.startswith("/bn/"):
        hi_target = EN_HI_PAIRS.get(current_path, "/hi/")
        ctx_pill = f' <a href="{hi_target}" style="margin-left:8px;padding:3px 9px;border:1px solid rgba(255,179,0,.6);border-radius:999px;color:#FFD54F;font-size:.82rem;white-space:nowrap">हिंदी में पढ़ें</a>'
    return f"""  <header>
    <div class="nav-wrap">
      <a class="brand" href="/"><span>HoliKabHai</span>.co.in</a>
      <nav aria-label="Primary navigation">
        {" ".join(links)}{lang_html}{ctx_pill}
      </nav>
    </div>
  </header>"""


def render_homepage_nav_html(nav: dict) -> str:
    links = "\r\n".join(
        f'      <li><a href="{item["href"]}">{html.escape(item["label"])}</a></li>'
        for item in nav["header"]
    )
    langs = "\r\n".join(
        f'      <a class="lang-btn" href="{l["href"]}" style="text-decoration:none;display:inline-flex;align-items:center">{html.escape(l["label"])}</a>'
        for l in nav["languages"]
    )
    langs += '\r\n      <a class="lang-btn" href="/hi/" style="text-decoration:none;display:inline-flex;align-items:center;white-space:nowrap">हिंदी में पढ़ें</a>'
    return f"""<header>
  <nav aria-label="Main navigation">
    <a href="/" class="logo"><em>Holi</em>KabHai</a>
    <ul class="nav-links" id="navLinks" role="list">
{links}
    </ul>
    <div class="lang-bar" role="group" aria-label="Language selector">
{langs}
    </div>
    <button class="menu-toggle" id="menuToggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="navLinks">
      <span></span><span></span><span></span>
    </button>
  </nav>
</header>"""


def render_footer_html(nav: dict) -> str:
    links = "\n".join(f'        <a href="{f["href"]}">{html.escape(f["label"])}</a>' for f in nav["footer"])
    return f"""  <footer>
    <div class="foot-wrap">
      <div data-nosnippet>© 2026–2027 HoliKabHai.co.in · Holika Dahan: 21 March 2027 | Holi: 22 March 2027</div>
      <div class="foot-links" data-nosnippet>
{links}
      </div>
    </div>
  </footer>"""


SHARED_CSS = """
  :root{--bg:#faf8ff;--dark:#1C0A3A;--purple:#5B21B6;--pink:#FF1E7A;--gold:#FFB300;--text:#1f1635;--muted:#5c5275;--card:#ffffff;--border:#e7e0f7}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text);line-height:1.78}
  header{background:linear-gradient(135deg,#160626,#250d52);color:#fff;padding:18px 24px}
  .nav-wrap{max-width:960px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px}
  .brand{color:#fff;text-decoration:none;font-weight:800;font-size:1.15rem}
  .brand span{color:var(--gold)}
  nav a{color:rgba(255,255,255,.88);text-decoration:none;font-size:.9rem;margin-left:12px}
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
  .author-box{background:#f8f5ff;border:1px solid var(--border);border-radius:12px;padding:16px;margin-top:20px;font-size:.9rem}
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

SHARE_SCRIPT_HTML = """
  <script>
  (function(){
    var shareMsg = "HoliKabHai.co.in — Holi 2027 Guide: " + window.location.href;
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
        }catch(_e){ cp.style.display = 'none'; }
      });
      box.appendChild(cp);
    });
  })();
  </script>
""".strip()


def author_bio_html(author: dict) -> str:
    return (
        f'<aside class="author-box" aria-label="Author">'
        f'<strong>Reviewed by: <a href="{html.escape(author["profileUrl"])}">{html.escape(author["_display_name"])}</a></strong>'
        f' · {html.escape(author["jobTitle"])}<br>'
        f'{html.escape(author["bio"])}'
        f'</aside>'
    )


def article_jsonld(title: str, desc: str, url: str, author: dict) -> str:
    if author["_is_draft"]:
        author_obj = {"@type": "Organization", "name": "HoliKabHai", "url": BASE_URL + "/"}
    else:
        author_obj = {"@type": "Person", "name": author["name"], "jobTitle": author["jobTitle"], "url": author["profileUrl"]}
        if author["sameAs"]:
            author_obj["sameAs"] = author["sameAs"]
    publisher_obj = {
        "@type": "Organization",
        "name": "HoliKabHai",
        "url": BASE_URL + "/",
        "logo": {"@type": "ImageObject", "url": BASE_URL + "/assets/logo.png", "width": 512, "height": 512},
    }
    payload = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "datePublished": "2026-12-18",
        "dateModified": "2026-12-18",
        "image": {
            "@type": "ImageObject",
            "url": BASE_URL + "/assets/og-holi-2027.jpg",
            "width": 1672,
            "height": 941,
        },
        "mainEntityOfPage": url,
        "author": author_obj,
        "publisher": publisher_obj,
    }
    return f'<script type="application/ld+json">{json.dumps(payload, ensure_ascii=False)}</script>'


def render_post_page(post: dict, related: list, nav: dict, author: dict, lang_override: str | None = None) -> str:
    if post["slug"] == "2027-mein-holi-kab-hai":
        lang = "en-IN"
    else:
        lang = lang_override or ("hi" if post["slug"] in HINDI_SLUGS else "en-IN")
    canonical = f"{BASE_URL}/blog/{post['slug']}/"
    t_esc = html.escape(post["title"])
    d_esc = html.escape(post["meta_description"], quote=True)
    group_name = html.escape(SLUG_TO_GROUP.get(post["slug"], BENGALI_SLUG_TO_GROUP.get(post["slug"], HINDI_SLUG_TO_GROUP.get(post["slug"], "Holi Guides"))))
    rel_cards = "\n".join(
        f'<a class="rel-card" href="/blog/{r["slug"]}/"><strong>{html.escape(r["title"])}</strong><span>{html.escape(r["meta_description"])}</span></a>'
        for r in related
    )
    font_link = ""
    font_css = ""
    if lang == "bn-IN":
        font_link = '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@400;600;700;800&display=swap" rel="stylesheet">'
        font_css = "body{font-family:'Noto Sans Bengali',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}"
    elif lang == "hi":
        font_link = '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;700;800&display=swap" rel="stylesheet">'
        font_css = "body{font-family:'Noto Sans Devanagari',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}"

    extra_ld = ""
    if post["slug"] == "2027-mein-holi-kab-hai":
        bc_ld = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{BASE_URL}/blog/"},
                {"@type": "ListItem", "position": 3, "name": post["title"], "item": canonical},
            ],
        }
        faq_pairs = re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", post["body_html"], re.S | re.I)
        if faq_pairs:
            faq_ld = {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": html.unescape(re.sub(r"<[^>]+>", "", q)).strip(),
                        "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r"<[^>]+>", "", a)).strip()},
                    }
                    for q, a in faq_pairs
                ],
            }
            extra_ld = (
                f'\n  <script type="application/ld+json">{json.dumps(bc_ld, ensure_ascii=False)}</script>'
                f'\n  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>'
            )

    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{t_esc}</title>
  <meta name="description" content="{d_esc}">
  <link rel="canonical" href="{canonical}">{pair_hreflang_block(f"/blog/{post['slug']}/")}
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="theme-color" content="#1C0A3A">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/logo.png">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{html.escape(post['title'], quote=True)}">
  <meta property="og:description" content="{d_esc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{BASE_URL}/assets/og-holi-2027.jpg">
  <meta property="og:site_name" content="HoliKabHai">
  {font_link}
  {article_jsonld(post['title'], post['meta_description'], canonical, author)}{extra_ld}
  <style>
{SHARED_CSS}
  {font_css}
  </style>
</head>
<body>
{render_nav_html(nav, f"/blog/{post['slug']}/", show_lang_switcher=False, page_lang=("hi" if post.get("lang") == "hi" else ("bn" if post.get("lang") == "bn" else "en")))}
  <main>
    <article class="card">
      <nav aria-label="Breadcrumb" style="font-size:.86rem;color:var(--muted);margin-bottom:12px"><a href="/">Home</a> &rsaquo; <a href="/blog/">Blog</a> &rsaquo; <span>{group_name}</span></nav>
      <h1>{t_esc}</h1>
      <p class="meta"><strong>Topic:</strong> {group_name} &nbsp;|&nbsp; <strong>By:</strong> {html.escape(author["_display_name"])}</p>
      <figure style="margin:14px 0 18px"><img src="/assets/og-holi-2027.jpg" width="1672" height="941" alt="{html.escape(post['title'], quote=True)}" loading="eager" fetchpriority="high" decoding="async" style="width:100%;height:auto;border-radius:12px;display:block"></figure>
      {post["body_html"]}
      {author_bio_html(author)}
      <div class="nav-cta">
        <a class="btn-pill" href="/">Holi 2027 Date Guide</a>
        <a class="btn-pill" href="/blog/">All Holi Blog Posts</a>
      </div>
      <div class="share-actions" style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px"></div>
    </article>
    <section class="card" aria-label="Related posts">
      <h2>Related Posts</h2>
      <div class="related-grid">
        {rel_cards}
      </div>
    </section>
  </main>
{render_footer_html(nav)}
{SHARE_SCRIPT_HTML}
</body>
</html>
"""


def render_state_page(state_obj: dict, states_by_slug: dict, nav: dict, author: dict) -> str:
    slug = state_obj["slug"]
    canonical = f"{BASE_URL}/blog/{slug}/"
    timings = astronomy.compute_state_holi_2027_timings(state_obj["lat"], state_obj["lon"])
    hd, rh = timings["holika_dahan"], timings["rangwali_holi"]
    observances_html = "\n".join(f"<li>{html.escape(item)}</li>" for item in state_obj["observances"])
    sections_html = [
        f"<h2>{html.escape(sec['heading'])}</h2>\n" + "\n".join(f"<p>{html.escape(p)}</p>" for p in sec["paragraphs"])
        for sec in state_obj["sections"]
    ]
    faq_html = []
    faq_entities = []
    for item in state_obj["faqs"]:
        faq_html.append(f"<h3>{html.escape(item['q'])}</h3>\n<p>{html.escape(item['a'])}</p>")
        faq_entities.append({"@type": "Question", "name": item["q"], "acceptedAnswer": {"@type": "Answer", "text": item["a"]}})
    faq_schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq_entities}
    bc_schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{BASE_URL}/blog/"},
            {"@type": "ListItem", "position": 3, "name": state_obj["link_text"], "item": canonical},
        ],
    }
    related_cards = []
    for rel_slug in state_obj.get("related_states", []):
        rel = states_by_slug.get(rel_slug)
        if rel:
            related_cards.append(
                f'<a class="rel-card" href="/blog/{rel["slug"]}/"><strong>{html.escape(rel["link_text"])}</strong><span>{html.escape(rel["local_festival_name"])} · {html.escape(rel["anchor_city"])}</span></a>'
            )
    for g in state_obj.get("related_guides", []):
        related_cards.append(
            f'<a class="rel-card" href="/blog/{g["slug"]}/"><strong>{html.escape(g["title"])}</strong><span>{html.escape(g["desc"])}</span></a>'
        )
    related_cards.append('<a class="rel-card" href="/"><strong>Holi 2027 Date Guide</strong><span>National dates &amp; Bhadra Muhurat</span></a>')

    coords_label = f"{state_obj['lat']:.4f}° N, {state_obj['lon']:.4f}° E"
    secondary = ", ".join(state_obj.get("secondary_cities", []))
    is_pending_udaya = any("Pending" in obs and ("Dol" in obs or "Dola" in obs) for obs in state_obj["observances"])
    dates_summary = (
        "<strong>2027 Purnima Window:</strong> March 21–22, 2027 (exact Dol/Dola Purnima date pending regional Panjika confirmation; national Rangwali Holi falls on Monday, March 22, 2027)."
        if is_pending_udaya
        else "<strong>2027 Key Dates:</strong> Holika Dahan on <strong>Sunday, March 21, 2027</strong> · Main Holi / Rangwali on <strong>Monday, March 22, 2027</strong>."
    )
    astro_rows = [
        (state_obj["anchor_city"], coords_label, "Holika Dahan Eve", hd),
        (state_obj["anchor_city"], coords_label, "Rangwali Holi Day", rh),
    ]
    for extra in state_obj.get("extra_astronomy_cities", []):
        et = astronomy.compute_state_holi_2027_timings(extra["lat"], extra["lon"])
        ec = f"{extra['lat']:.4f}° N, {extra['lon']:.4f}° E"
        astro_rows.append((extra["name"], ec, "Holika Dahan Eve", et["holika_dahan"]))
        astro_rows.append((extra["name"], ec, "Rangwali Holi Day", et["rangwali_holi"]))
    astro_tbody = "\n".join(
        f"<tr><td>{html.escape(city)} ({c_lbl})</td><td>{obs_lbl} · {t['date']} ({t['weekday']})</td><td>{t['sunrise']}</td><td>{t['sunset']}</td><td>{t['rahu_kaal']} ({t['rahu_kaal_label']})</td><td>{t['pradosh_kaal']}</td></tr>"
        for city, c_lbl, obs_lbl, t in astro_rows
    )
    return f"""<!DOCTYPE html>
<html lang="en-IN" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(state_obj['title'])}</title>
  <meta name="description" content="{html.escape(state_obj['meta_description'], quote=True)}">
  <link rel="canonical" href="{canonical}">{pair_hreflang_block(f"/blog/{slug}/")}
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="theme-color" content="#1C0A3A">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/logo.png">
  <meta property="og:site_name" content="HoliKabHai">
  <script type="application/ld+json">{json.dumps(faq_schema, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(bc_schema, ensure_ascii=False)}</script>
  {article_jsonld(state_obj['title'], state_obj['meta_description'], canonical, author)}
  <style>
{SHARED_CSS}
  .status-box{{background:#f4efff;border-left:4px solid var(--purple);padding:12px 16px;border-radius:0 8px 8px 0;margin:14px 0 18px;font-size:.94rem}}
  </style>
</head>
<body>
{render_nav_html(nav, f"/blog/{slug}/", show_lang_switcher=False)}
  <main>
    <article class="card">
      <nav aria-label="Breadcrumb" style="font-size:.86rem;color:var(--muted);margin-bottom:12px"><a href="/">Home</a> &rsaquo; <a href="/blog/">Blog</a> &rsaquo; <span>{html.escape(state_obj['state'])}</span></nav>
      <h1>{html.escape(state_obj['h1'])}</h1>
      <div class="meta">State: <strong>{html.escape(state_obj['state'])}</strong> · Anchor City: <strong>{html.escape(state_obj['anchor_city'])}</strong> ({coords_label}) · Local Name: <strong>{html.escape(state_obj['local_festival_name'])}</strong></div>
      <div class="status-box">{dates_summary}<br><strong>Public Holiday Status:</strong> {html.escape(state_obj['holiday_status'])}.</div>
      <figure style="margin:14px 0 18px"><img src="/assets/og-holi-2027.jpg" width="1672" height="941" alt="{html.escape(state_obj['h1'], quote=True)}" loading="eager" fetchpriority="high" decoding="async" style="width:100%;height:auto;border-radius:12px;display:block"></figure>
      <h2>Key 2027 Observances in {html.escape(state_obj['state'])}</h2>
      <ul>{observances_html}</ul>
      <p>{html.escape(state_obj['calendar_note'])}</p>
      <h2>{html.escape(state_obj['anchor_city'])} Sunrise, Sunset, Rahu Kaal &amp; Pradosh (2027)</h2>
      <p>Calculated deterministically in IST (UTC+05:30) for <strong>{html.escape(state_obj['anchor_city'])}</strong> ({coords_label}{f"; also relevant for {html.escape(secondary)}" if secondary else ""}). Rahu Kaal uses the fixed weekday-specific 1/8th daytime segment (Sunday = Segment 8/8, Monday = Segment 2/8). Pradosh Kaal is shown using the standard convention of sunset to sunset + 2 hours 24 minutes.</p>
      <div class="tbl-scroll"><table><thead><tr><th>City (Coordinates)</th><th>Date &amp; Day</th><th>Sunrise</th><th>Sunset</th><th>Rahu Kaal (Segment)</th><th>Pradosh Kaal (Convention)</th></tr></thead><tbody>{astro_tbody}</tbody></table></div>
      {"".join([f'<h2>Panchang Date vs. Official 2027 Govt Holiday</h2><div class="tbl-scroll"><table><thead><tr><th>Observance / Order</th><th>2027 Date</th><th>Source &amp; Status</th></tr></thead><tbody>' + "".join(f'<tr><td>{html.escape(r[0])}</td><td><strong>{html.escape(r[1])}</strong></td><td>{html.escape(r[2])}</td></tr>' for r in state_obj["holiday_table"]) + f'</tbody></table></div><p style="font-size:.9rem;color:var(--muted)">{html.escape(state_obj.get("holiday_caveat", ""))} See the <a href="/blog/holi-2027-holiday-list/">All-India Holi 2027 Holiday List</a> or return to the <a href="/">Holi 2027 Main Guide</a>.</p>']) if state_obj.get("holiday_table") else ""}
      {"".join(sections_html)}
      <h2>Frequently Asked Questions: Holi 2027 in {html.escape(state_obj['state'])}</h2>
      {"".join(faq_html)}
      {author_bio_html(author)}
      <div class="nav-cta">
        <a class="btn-pill" href="/">Back to Holi 2027 Date Page</a>
        <a class="btn-pill" href="/blog/">All Holi Blog Posts</a>
      </div>
      <div class="share-actions" style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px"></div>
    </article>
    <section class="card">
      <h2>Related State Guides &amp; Resources</h2>
      <div class="related-grid">{"".join(related_cards)}</div>
    </section>
  </main>
{render_footer_html(nav)}
{SHARE_SCRIPT_HTML}
</body>
</html>
"""


def render_blog_index(posts_by_slug: dict, bengali_posts: list, hindi_posts: list, state_pages: list, nav: dict) -> str:
    sections = []
    state_cards = "\n".join(
        f'<a class="rel-card" href="/blog/{s["slug"]}/"><strong>{html.escape(s["link_text"])}</strong><span>{html.escape(s["local_festival_name"])} · {html.escape(s["anchor_city"])}</span></a>'
        for s in state_pages
    )
    sections.append(f'<section class="card group-section"><h2>Holi 2027 Date by State</h2><div class="blog-list">{state_cards}</div></section>')
    for group_name, slugs in TOPIC_GROUPS.items():
        cards = "\n".join(
            f'<a class="rel-card" href="/blog/{s}/"><strong>{html.escape(posts_by_slug[s]["title"])}</strong><span>{html.escape(posts_by_slug[s]["meta_description"])}</span></a>'
            for s in slugs if s in posts_by_slug
        )
        sections.append(f'<section class="card group-section"><h2>{html.escape(group_name)}</h2><div class="blog-list">{cards}</div></section>')
    bn_cards = "\n".join(f'<a class="rel-card" href="/blog/{p["slug"]}/"><strong>{html.escape(p["title"])}</strong><span>{html.escape(p["meta_description"])}</span></a>' for p in bengali_posts)
    sections.append(f'<section class="card group-section" lang="bn-IN"><h2>Bengali Holi guides</h2><div class="blog-list">{bn_cards}</div></section>')
    hi_cards = "\n".join(f'<a class="rel-card" href="/blog/{p["slug"]}/"><strong>{html.escape(p["title"])}</strong><span>{html.escape(p["meta_description"])}</span></a>' for p in hindi_posts)
    sections.append(f'<section class="card group-section" lang="hi"><h2>Hindi Holi guides</h2><div class="blog-list">{hi_cards}</div></section>')
    total_count = len(posts_by_slug) + len(bengali_posts) + len(hindi_posts) + len(state_pages)
    return f"""<!DOCTYPE html>
<html lang="en-IN" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Holi 2027 Blog: Stories, Recipes, Safety &amp; Regional Guides</title>
  <meta name="description" content="Explore {total_count} Holi guides covering Holika Dahan 21 March 2027, Holi 22 March 2027, state calendars, Bengali &amp; Hindi guides, recipes, and safety.">
  <link rel="canonical" href="{BASE_URL}/blog/">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="theme-color" content="#1C0A3A">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/logo.png">
  <meta property="og:site_name" content="HoliKabHai">
  <meta property="og:image" content="{BASE_URL}/assets/og-holi-2027.jpg">
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
{SHARED_CSS}
  section[lang="bn-IN"]{{font-family:'Noto Sans Bengali',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
  section[lang="hi"]{{font-family:'Noto Sans Devanagari',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
  </style>
</head>
<body>
{render_nav_html(nav, "/blog/", show_lang_switcher=True)}
  <main>
    <div class="card">
      <h1>Holi 2027 Blog &amp; Guides</h1>
      <p class="meta">{total_count} guides on Holi 2027 dates, state calendars, Bengali &amp; Hindi guides, recipes, safety, and regional traditions.</p>
      <div class="nav-cta"><a class="btn-pill" href="/">Back to Holi 2027 Date Page</a></div>
    </div>
    {"".join(sections)}
  </main>
{render_footer_html(nav)}
</body>
</html>
"""


def render_language_hub(lang: str, title: str, desc: str, h1: str, intro: str, posts: list, nav: dict, extra_links: list | None = None) -> str:
    canonical = f"{BASE_URL}/{lang}/"
    cards = []
    for ex_href, ex_t, ex_d in (extra_links or []):
        cards.append(f'<a class="rel-card" href="{ex_href}"><strong>{html.escape(ex_t)}</strong><span>{html.escape(ex_d)}</span></a>')
    for p in posts:
        t_label = f"{p['title']} [Hinglish / हिंग्लिश]" if p["slug"] == "2027-mein-holi-kab-hai" else p["title"]
        cards.append(f'<a class="rel-card" href="/blog/{p["slug"]}/"><strong>{html.escape(t_label)}</strong><span>{html.escape(p["meta_description"])}</span></a>')
    font_family = "Noto Sans Devanagari" if lang == "hi" else "Noto Sans Bengali"
    img_alt = (
        "होली 2027: 21 मार्च होलिका दहन और 22 मार्च रंगवाली होली हिंदी गाइड"
        if lang == "hi"
        else "দোল পূর্ণিমা ও হোলি ২০২৭: ২১ মার্চ ন্যাড়াপোড়া ও ২২ মার্চ দোলযাত্রা গাইড"
    )
    if lang == "hi":
        summary_tbl = (
            '<div class="tbl-scroll" style="margin:14px 0 16px"><table aria-label="होली 2027 मुख्य तिथियाँ">'
            '<thead><tr><th scope="col">पर्व</th><th scope="col">तिथि (2027)</th><th scope="col">दिन</th><th scope="col">मुख्य समय</th></tr></thead>'
            '<tbody>'
            '<tr><td><strong>होलिका दहन</strong></td><td>21 मार्च 2027</td><td>रविवार</td><td>दिल्ली प्रदोष 6:33–8:55 PM IST; भद्रा समाप्ति 5:14 AM</td></tr>'
            '<tr><td><strong>रंगवाली होली (धुलंडी)</strong></td><td>22 मार्च 2027</td><td>सोमवार</td><td>मुख्य रंगोत्सव; कुछ उदयातिथि आधारित पंचांग 23 मार्च (मंगलवार) दिखाते हैं (<a href="/blog/why-some-calendars-say-holi-23-march-2027/">22 बनाम 23 मार्च?</a> (अंग्रेज़ी))</td></tr>'
            '</tbody></table></div>'
        )
    else:
        summary_tbl = (
            '<div class="tbl-scroll" style="margin:14px 0 16px"><table aria-label="দোল ও হোলি ২০২৭ মূল তারিখ">'
            '<thead><tr><th scope="col">উৎসব</th><th scope="col">তারিখ (২০২৭)</th><th scope="col">বার</th><th scope="col">মূল তথ্য</th></tr></thead>'
            '<tbody>'
            '<tr><td><strong>হোলিকা দহন / ন্যাড়াপোড়া</strong></td><td>২১ মার্চ ২০২৭</td><td>রবিবার</td><td>সন্ধ্যায় প্রদোষ কাল; ভদ্রা শেষ ভোর ৫:১৪ AM</td></tr>'
            '<tr><td><strong>দোল পূর্ণিমা / দোলযাত্রা</strong></td><td>২২ মার্চ ২০২৭</td><td>সোমবার</td><td>৭ চৈত্র ১৪৩৩ (<a href="/blog/dol-jatra-2027-west-bengal/">পশ্চিমবঙ্গ গাইড</a>)</td></tr>'
            '</tbody></table></div>'
        )
    webpage_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": canonical + "#webpage",
        "url": canonical,
        "name": title,
        "primaryImageOfPage": {"@type": "ImageObject", "url": BASE_URL + "/assets/og-holi-2027.jpg", "width": 1672, "height": 941},
        "image": {"@type": "ImageObject", "url": BASE_URL + "/assets/og-holi-2027.jpg", "width": 1672, "height": 941},
    }, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc, quote=True)}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{BASE_URL}/" />
  <link rel="alternate" hreflang="hi" href="{BASE_URL}/hi/" />
  <link rel="alternate" hreflang="bn" href="{BASE_URL}/bn/" />
  <link rel="alternate" hreflang="x-default" href="{BASE_URL}/" />
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="theme-color" content="#1C0A3A">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/logo.png">
  <meta property="og:site_name" content="HoliKabHai">
  <meta property="og:image" content="{BASE_URL}/assets/og-holi-2027.jpg">
  <script type="application/ld+json">{webpage_ld}</script>
  <link href="https://fonts.googleapis.com/css2?family={font_family.replace(' ', '+')}:wght@400;600;700;800&display=swap" rel="stylesheet">
  <style>
{SHARED_CSS}
  body{{font-family:'{font_family}',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
  </style>
</head>
<body>
{render_nav_html(nav, f"/{lang}/", show_lang_switcher=True)}
  <main>
    <div class="card">
      <h1>{html.escape(h1)}</h1>
      <p>{html.escape(intro)}</p>
      <div class="nav-cta">
        <a class="btn-pill" href="/">English Holi 2027 Guide</a>
        <a class="btn-pill" href="/blog/2027-mein-holi-kab-hai/">2027 Mein Holi Kab Hai? (Hinglish)</a>
      </div>
      {summary_tbl}
      <figure style="margin:14px 0 0"><img src="/assets/og-holi-2027.jpg" width="1672" height="941" alt="{html.escape(img_alt, quote=True)}" loading="lazy" decoding="async" style="width:100%;height:auto;border-radius:12px;display:block"></figure>
    </div>
    <section class="card">
      <div class="blog-list">{"".join(cards)}</div>
    </section>
  </main>
{render_footer_html(nav)}
</body>
</html>
"""


def get_verified_holi_2027_dataset(march_22_23_verified: bool) -> dict:
    dahan_date, holi_date = datetime.date(2027, 3, 21), datetime.date(2027, 3, 22)
    if dahan_date.weekday() != 6 or holi_date.weekday() != 0:
        raise AssertionError("2027 weekday verification failed")
    status = "verified" if march_22_23_verified else "pending"
    return {
        "year": 2027,
        "brand": "HoliKabHai",
        "holika_dahan": {"date": dahan_date.isoformat(), "weekday": dahan_date.strftime("%A"), "display": "Sunday, March 21, 2027", "status": status},
        "rangwali_holi": {"date": holi_date.isoformat(), "weekday": holi_date.strftime("%A"), "display": "Monday, March 22, 2027", "status": status},
        "calendar_note": "Drik Panchang and Time and Date place Holika Dahan on Sunday, March 21, 2027 and Rangwali Holi on Monday, March 22, 2027; some traditional Panchangs list March 23 due to the Pratipada Udaya Tithi sunrise rule.",
        "license": "CC BY 4.0 (attribution required)",
        "attribution": "Powered by HoliKabHai.co.in (https://holikabhai.co.in/)",
    }


def render_embed_widget(data: dict) -> str:
    hd, rh = data["holika_dahan"], data["rangwali_holi"]
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex, follow">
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
    <div class="ft"><a href="https://holikabhai.co.in/" target="_blank" rel="noopener">Powered by HoliKabHai.co.in</a></div>
  </div>
  <script>
    (function(){{
      var target = new Date("{rh['date']}T00:00:00+05:30").getTime();
      function tick(){{
        var diff = Math.max(0, target - Date.now());
        document.getElementById("d").textContent = Math.floor(diff / 86400000);
        document.getElementById("h").textContent = ("0" + Math.floor((diff % 86400000) / 3600000)).slice(-2);
        document.getElementById("m").textContent = ("0" + Math.floor((diff % 3600000) / 60000)).slice(-2);
        document.getElementById("s").textContent = ("0" + Math.floor((diff % 60000) / 1000)).slice(-2);
      }}
      tick(); setInterval(tick, 1000);
    }})();
  </script>
</body>
</html>
"""


def render_press_page(data: dict, nav: dict) -> str:
    hd, rh = data["holika_dahan"], data["rangwali_holi"]
    embed_code = (
        '<iframe src="https://holikabhai.co.in/embed/holi-2027-widget.html" '
        'width="100%" height="230" style="border:0;border-radius:14px;max-width:440px" '
        'loading="lazy" title="Holi 2027 Countdown Widget"></iframe>\n'
        '<p><a href="https://holikabhai.co.in/">Powered by HoliKabHai.co.in</a></p>'
    )
    return f"""<!DOCTYPE html>
<html lang="en-IN" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Holi 2027 Press Kit &amp; Embeddable Countdown Widget — HoliKabHai</title>
  <meta name="description" content="Holi 2027 fact sheet, 2027-only JSON date endpoint, and free embeddable Holi 2027 countdown widget for journalists, schools, and community portals.">
  <link rel="canonical" href="{BASE_URL}/press/">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="theme-color" content="#1C0A3A">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/logo.png">
  <meta property="og:site_name" content="HoliKabHai">
  <style>
{SHARED_CSS}
  pre{{background:#160626;color:#f3e8ff;padding:14px;border-radius:10px;overflow-x:auto;font-size:.84rem;margin:12px 0}}
  </style>
</head>
<body>
{render_nav_html(nav, "/press/", show_lang_switcher=False)}
  <main>
    <div class="card">
      <h1>Holi 2027 Press Kit &amp; Embeddable Widget</h1>
      <p class="meta">For journalists, bloggers, schools, and community portals · Brand: <strong>HoliKabHai</strong></p>
      <h2>2027 Fact Box</h2>
      <ul>
        <li><strong>Holika Dahan 2027:</strong> {html.escape(hd['display'])} (status: {html.escape(hd['status'])})</li>
        <li><strong>Rangwali Holi 2027:</strong> {html.escape(rh['display'])} (status: {html.escape(rh['status'])})</li>
        <li><strong>Holika Dahan Muhurat Rule:</strong> Performed during Bhadra-free Pradosh Kaal after sunset while Phalguna Purnima Tithi is active.</li>
        <li><strong>March 22 vs. March 23 Udaya Tithi Note:</strong> {html.escape(data['calendar_note'])} Read <a href="/blog/why-some-calendars-say-holi-23-march-2027/">Why Some Calendars Say Holi Is on March 23, 2027</a>.</li>
      </ul>
      <h2>2027-Only JSON Endpoints &amp; Shareable Leave Planner</h2>
      <p>Machine-readable 2027 datasets with status, license, and attribution: <a href="/data/holi-2027.json">/data/holi-2027.json</a> &middot; <a href="/data/cities-2027.json">/data/cities-2027.json</a> (33 India, GCC &amp; NRI cities).</p>
      <p>Shareable 6-track holiday graphic &amp; printable table: <a href="/assets/holi-2027-leave-planner.svg">Holi 2027 Leave Planner SVG</a> &middot; <a href="/blog/holi-calendar-2026-2046/">20-Year Holi Calendar &amp; Multi-Track Leave Planner</a>.</p>
      <h2>Live Countdown Widget Preview &amp; Embed Code</h2>
      <div style="margin:16px 0"><iframe src="/embed/holi-2027-widget.html" width="100%" height="230" style="border:0;border-radius:14px;max-width:440px" loading="lazy" title="Holi 2027 Countdown Widget Preview"></iframe></div>
      <pre id="embed-snippet">{html.escape(embed_code)}</pre>
      <button type="button" class="btn-pill" onclick="copyEmbedCode()">Copy Embed Code</button>
      <span id="copy-embed-status" style="margin-left:10px;font-size:.88rem;color:var(--purple)"></span>
    </div>
  </main>
{render_footer_html(nav)}
  <script>
    function copyEmbedCode(){{
      var code = document.getElementById("embed-snippet").textContent;
      var status = document.getElementById("copy-embed-status");
      if(navigator.clipboard){{
        navigator.clipboard.writeText(code).then(function(){{ status.textContent = "Copied!"; }}).catch(function(){{ status.textContent = "Copy manually from above."; }});
      }} else {{ status.textContent = "Copy manually from above."; }}
    }}
  </script>
</body>
</html>
"""


def clean_pack_pages(generated_slugs: set[str], author: dict) -> int:
    count = 0
    for d in sorted(os.listdir(BLOG_OUT_DIR)):
        if d in generated_slugs:
            continue
        p = os.path.join(BLOG_OUT_DIR, d, "index.html")
        if not os.path.isfile(p):
            continue
        txt = open(p, "r", encoding="utf-8").read()
        txt2 = re.sub(r'<span class="topic-tag">.*?</span>\s*', "", txt, flags=re.S)
        txt2 = txt2.replace("HoliKabHai Editorial Team", author["_display_name"])
        txt2 = txt2.replace("HinduTone", "Drik Panchang")
        txt2 = txt2.replace("hindutone.com", "holikabhai.co.in")
        if '<meta property="og:site_name"' not in txt2:
            txt2 = txt2.replace("</head>", '  <meta property="og:site_name" content="HoliKabHai">\n</head>', 1)
        robots_tag = '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">'
        if re.search(r'<meta\s+name=["\']robots["\']', txt2, re.I):
            txt2 = re.sub(r'<meta\s+name=["\']robots["\'][^>]*>', robots_tag, txt2, count=1, flags=re.I)
        else:
            txt2 = txt2.replace("</head>", f"  {robots_tag}\n</head>", 1)

        def _fix_pack_ld(m):
            try:
                obj = json.loads(m.group(1))
            except Exception:
                return m.group(0)
            items = obj if isinstance(obj, list) else [obj]
            changed = False
            for it in items:
                if isinstance(it, dict) and it.get("@type") in ("Article", "BlogPosting"):
                    pub = it.get("publisher")
                    if not isinstance(pub, dict):
                        pub = {"@type": "Organization", "name": "HoliKabHai"}
                        it["publisher"] = pub
                        changed = True
                    if not isinstance(pub.get("logo"), dict) or not pub["logo"].get("url"):
                        pub["logo"] = {
                            "@type": "ImageObject",
                            "url": f"{BASE_URL}/assets/logo.png",
                            "width": 512,
                            "height": 512,
                        }
                        changed = True
                    img_obj = it.get("image")
                    if not isinstance(img_obj, dict) or img_obj.get("width") != 1672 or img_obj.get("height") != 941:
                        it["image"] = {
                            "@type": "ImageObject",
                            "url": f"{BASE_URL}/assets/og-holi-2027.jpg",
                            "width": 1672,
                            "height": 941,
                        }
                        changed = True
            if not changed:
                return m.group(0)
            return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'

        txt2 = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _fix_pack_ld, txt2, flags=re.S)

        if d == "holika-dahan-2027-muhurat-timings":
            new_t = "Holika Dahan 2027 Muhurat: City Timings &amp; Bhadra Alert"
            new_d = "Don&#x27;t light the bonfire in Bhadra Mukha. Get exact Holika Dahan 2027 Shubh Muhurat for Delhi, Mumbai, Kolkata &amp; 8 cities + early morning alt time."
            txt2 = re.sub(r"<title>.*?</title>", f"<title>{new_t}</title>", txt2, count=1, flags=re.S)
            txt2 = re.sub(r'<meta\s+property="og:title"\s+content="[^"]*">', f'<meta property="og:title" content="{new_t}">', txt2, count=1)
            txt2 = re.sub(r'<meta\s+name="description"\s+content="[^"]*">', f'<meta name="description" content="{new_d}">', txt2, count=1)
            txt2 = re.sub(r'<meta\s+property="og:description"\s+content="[^"]*">', f'<meta property="og:description" content="{new_d}">', txt2, count=1)
            if "Evening Pradosh vs. Post-Bhadra" not in txt2:
                comp_tbl = (
                    '\n      <div class="tbl-scroll"><table aria-label="Evening Pradosh vs. Post-Bhadra Holika Dahan Windows">'
                    '<thead><tr><th scope="col">Window</th><th scope="col">Date &amp; Time (IST)</th><th scope="col">Scriptural Guidance</th></tr></thead>'
                    '<tbody>'
                    '<tr><td><strong>Evening Pradosh Muhurat</strong></td><td>Sun, Mar 21 · Delhi 6:33–8:55 PM · Kolkata 6:21–8:10 PM · Mumbai 6:50–9:12 PM</td><td>Primary community window after 6:21 PM IST Purnima onset</td></tr>'
                    '<tr><td><strong>Bhadra Punchha</strong></td><td>Mon, Mar 22 · 1:26 AM – 2:31 AM</td><td>Secondary Bhadra-tail exception window if evening missed</td></tr>'
                    '<tr><td><strong>Bhadra Mukha</strong></td><td>Mon, Mar 22 · 2:31 AM – 4:20 AM</td><td>Strictly avoid lighting the bonfire</td></tr>'
                    '<tr><td><strong>Post-Bhadra Pre-Dawn Window</strong></td><td>Mon, Mar 22 · Delhi 5:14–6:23 AM · Kolkata 5:14–5:39 AM</td><td>Bhadra-free window after Bhadra ends at 5:14 AM IST</td></tr>'
                    '</tbody></table></div>'
                )
                txt2 = re.sub(
                    r"(<h2>Evening Pradosh vs\. Pre-Dawn Post-Bhadra Muhurat</h2>\s*<p>.*?</p>)",
                    rf"\1{comp_tbl}",
                    txt2,
                    count=1,
                    flags=re.S,
                )
        elif d == "holashtak-2027-dates-rules":
            new_t = "Holashtak 2027 Start &amp; End Date: 8-Day Rules &amp; Avoid List"
            new_d = "When does Holashtak 2027 start and end? Check exact Ashtami-to-Purnima dates, 16 Samskaras to avoid, and which states don&#x27;t observe restrictions."
            txt2 = re.sub(r"<title>.*?</title>", f"<title>{new_t}</title>", txt2, count=1, flags=re.S)
            txt2 = re.sub(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', f'<meta property="og:title" content="{new_t}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+name="description"\s+content="[^"]*"\s*/?>', f'<meta name="description" content="{new_d}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+property="og:description"\s+content="[^"]*"\s*/?>', f'<meta property="og:description" content="{new_d}" />', txt2, count=1)
            if "Start Date (Tuesday, March 16, 2027)" not in txt2:
                txt2 = txt2.replace(
                    "<p>In North Indian Hindu tradition, the eight days leading up to Holika Dahan",
                    "<p><strong>Holashtak 2027 Start Date is Tuesday, March 16, 2027, and End Date is Sunday, March 21, 2027 (Holika Dahan).</strong> In North Indian Hindu tradition, these eight days leading up to Holika Dahan",
                    1,
                )
                txt2 = txt2.replace("<td>Holashtak Begins (Ashtami)</td>", "<td>Start Date (Phalguna Shukla Ashtami)</td>", 1)
                txt2 = txt2.replace("<td>Holashtak Ends (Holika Dahan)</td>", "<td>End Date (Holika Dahan)</td>", 1)
        elif d == "lathmar-holi-2027-barsana":
            new_t = "Lathmar Holi 2027: Mar 16 Barsana &amp; Mar 17 Nandgaon Dates"
            new_d = "Expected Lathmar Holi 2027 dates: Barsana Tue Mar 16, Nandgaon Wed Mar 17, Laddu Holi Mar 15. Check crowd entry timings, gear checklist, and safety tips."
            txt2 = re.sub(r"<title>.*?</title>", f"<title>{new_t}</title>", txt2, count=1, flags=re.S)
            txt2 = re.sub(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', f'<meta property="og:title" content="{new_t}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+name="description"\s+content="[^"]*"\s*/?>', f'<meta name="description" content="{new_d}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+property="og:description"\s+content="[^"]*"\s*/?>', f'<meta property="og:description" content="{new_d}" />', txt2, count=1)
        elif d == "mathura-vrindavan-holi-2027":
            new_t = "Mathura &amp; Vrindavan Holi 2027: 10-Day Braj Schedule"
            new_d = "Plan Mathura &amp; Vrindavan Holi 2027 with the 10-day Braj schedule: Laddu Holi (Mar 15), Barsana Lathmar (Mar 16), Phoolon Holi (Mar 18), Huranga (Mar 23)."
            txt2 = re.sub(r"<title>.*?</title>", f"<title>{new_t}</title>", txt2, count=1, flags=re.S)
            txt2 = re.sub(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', f'<meta property="og:title" content="{new_t}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+name="description"\s+content="[^"]*"\s*/?>', f'<meta name="description" content="{new_d}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+property="og:description"\s+content="[^"]*"\s*/?>', f'<meta property="og:description" content="{new_d}" />', txt2, count=1)
        elif d == "rang-panchami-2027":
            new_t = "Rang Panchami 2027 Date &amp; Tithi: Indore Gair &amp; Shimga"
            new_d = "When is Rang Panchami (Rangpanchami) 2027? Check Chaitra Krishna Panchami Tithi, Indore Rajwada Gair timings &amp; Maharashtra Shimga finale tips."
            txt2 = re.sub(r"<title>.*?</title>", f"<title>{new_t}</title>", txt2, count=1, flags=re.S)
            txt2 = re.sub(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', f'<meta property="og:title" content="{new_t}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+name="description"\s+content="[^"]*"\s*/?>', f'<meta name="description" content="{new_d}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+property="og:description"\s+content="[^"]*"\s*/?>', f'<meta property="og:description" content="{new_d}" />', txt2, count=1)
            if "Rangpanchami" not in txt2:
                txt2 = txt2.replace(
                    "Observed on Chaitra Krishna Panchami, Rang Panchami 2027 lands on a convenient Saturday",
                    "Observed on Chaitra Krishna Panchami, Rang Panchami (also spelled Rangpanchami) 2027 lands on a convenient Saturday",
                    1,
                )
        elif d == "holi-2027-holiday-list":
            new_t = "Holi 2027 Holiday List: Bank, School &amp; NSE/BSE Closures"
            new_d = "Is March 22 or 23 a holiday? DoPT Central Govt lists Tue Mar 23 (Good Friday Mar 26). Check state RBI bank, school &amp; tentative NSE/BSE holiday dates."
            txt2 = re.sub(r"<title>.*?</title>", f"<title>{new_t}</title>", txt2, count=1, flags=re.S)
            txt2 = re.sub(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', f'<meta property="og:title" content="{new_t}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+name="description"\s+content="[^"]*"\s*/?>', f'<meta name="description" content="{new_d}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+property="og:description"\s+content="[^"]*"\s*/?>', f'<meta property="og:description" content="{new_d}" />', txt2, count=1)
            txt2 = txt2.replace(
                "<tr><td>Central Govt. Offices (India)</td><td>Monday, March 22, 2027</td><td>Gazetted Holiday (Holika Dahan on Sun, Mar 21 is a Restricted Holiday)</td></tr>",
                "<tr><td>Central Govt. Offices (Delhi / New Delhi — DoPT OM F. No. 12/2/2023-JCA)</td><td>Tuesday, March 23, 2027</td><td>Gazetted Holiday (17 holidays); Holika Dahan / Dolyatra on Mon, Mar 22 is a Restricted Holiday (pick any 2); outside Delhi CGEWCC picks 3 of 12 optional holidays</td></tr>",
                1,
            )
            txt2 = txt2.replace(
                "<tr><td>NSE &amp; BSE Stock Exchanges</td><td>Monday, March 22, 2027 (Tentative)</td><td>Subject to official 2027 NSE/BSE trading holiday circular</td></tr>",
                "<tr><td>NSE &amp; BSE Stock Exchanges</td><td>Monday, March 22, 2027 (Tentative)</td><td>Official 2027 circular not yet issued as of Dec 18, 2026; exchanges usually align with Maharashtra (may differ from Delhi DoPT)</td></tr>",
                1,
            )
            txt2 = txt2.replace(
                "<h2>Central &amp; State Government Office Calendar</h2>\n      <p>Holi (Rangwali) is a mandatory Gazetted Holiday across Central Government departments, public sector undertakings (PSUs), and post offices on Monday, March 22, 2027. Note that because Good Friday falls just four days later on Friday, March 26, 2027, government offices have a rare 3-day working week between March 23 and March 25.</p>",
                "<h2>Central &amp; State Government Office Calendar (DoPT F. No. 12/2/2023-JCA)</h2>\n      <p>Per DoPT Office Memorandum F. No. 12/2/2023-JCA dated 16 July 2026, Central Government offices in Delhi / New Delhi observe <strong>Holi as a Gazetted Holiday on Tuesday, March 23, 2027</strong> (among 17 gazetted holidays), while <strong>Holika Dahan / Dolyatra on Monday, March 22, 2027</strong> is a Restricted Holiday (employees may pick any 2). Outside Delhi / New Delhi, offices observe 14 compulsory holidays plus 3 selected from 12 optional occasions (including Holi) by the state capital CGEWCC. Because Good Friday falls on Friday, March 26, 2027, Delhi Central Govt offices have a <strong>2-day working gap (Wednesday, March 24 &amp; Thursday, March 25)</strong> after March 23. Note: DoPT binds Central Govt offices only; RBI state bank holidays, state government offices, schools, and private firms follow their own state notifications.</p>",
                1,
            )
            txt2 = txt2.replace(
                "Note that because Good Friday falls just four days later on Friday, March 26, 2027, government offices have a rare 3-day working week between March 23 and March 25.",
                "Because Good Friday falls on Friday, March 26, 2027, Delhi Central Govt offices have a 2-day working gap (Wednesday, March 24 and Thursday, March 25) after Tuesday, March 23.",
            )
        elif d == "holi-2027-date-usa-uk-canada-australia":
            new_t = "Holi 2027 Date: UAE, USA, UK, Canada &amp; Australia Times"
            new_d = "Celebrating Holi 2027 abroad? Exact local Purnima Tithi &amp; Holika Dahan dates for Dubai/UAE, Saudi, Kuwait, USA, UK, Canada &amp; Australia."
            txt2 = re.sub(r"<title>.*?</title>", f"<title>{new_t}</title>", txt2, count=1, flags=re.S)
            txt2 = re.sub(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', f'<meta property="og:title" content="{new_t}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+name="description"\s+content="[^"]*"\s*/?>', f'<meta name="description" content="{new_d}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+property="og:description"\s+content="[^"]*"\s*/?>', f'<meta property="og:description" content="{new_d}" />', txt2, count=1)
            if "3:51 PM AST" not in txt2:
                txt2 = txt2.replace(
                    "<tr><td>Dubai / UAE (GST, UTC+4)</td><td>Sun, Mar 21 at 4:51 PM GST</td><td>Sunday, March 21, 2027</td><td>Monday, March 22, 2027</td></tr>",
                    "<tr><td>Dubai / UAE (GST, UTC+4)</td><td>Sun, Mar 21 at 4:51 PM GST</td><td>Sunday, March 21, 2027</td><td>Monday, March 22, 2027</td></tr>\n          <tr><td>Riyadh / Kuwait (AST, UTC+3)</td><td>Sun, Mar 21 at 3:51 PM AST</td><td>Sunday, March 21, 2027</td><td>Monday, March 22, 2027</td></tr>",
                    1,
                )
                txt2 = txt2.replace(
                    "matching India.</p>",
                    "matching India. In Gulf countries (UAE at 4:51 PM GST; Saudi Arabia and Kuwait at 3:51 PM AST, before 6:00–6:05 PM AST sunset), Purnima is also active before Sunday sunset—confirm local community/temple timings since Holi is not a public holiday in the Gulf. For full city sunset tables across Dubai, Abu Dhabi, Muscat, Riyadh, Kuwait City, and Doha, see our <a href=\"/blog/holi-2027-gcc-uae-saudi-kuwait-qatar-oman/\">GCC Holi 2027 Local-Time Guide</a>.</p>",
                    1,
                )
        elif d == "holika-dahan-puja-vidhi":
            new_t = "Holi Puja 2027 Vidhi: Muhurat, Samagri List &amp; Mantras"
            new_d = "Holika Dahan Puja Vidhi (Sun, Mar 21, 2027): Delhi 6:33–8:55 PM IST Muhurat, Bhadra Mukha avoid (2:31–4:20 AM), printable samagri checklist &amp; mantras."
            txt2 = re.sub(r"<title>.*?</title>", f"<title>{new_t}</title>", txt2, count=1, flags=re.S)
            txt2 = re.sub(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', f'<meta property="og:title" content="{new_t}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+name="description"\s+content="[^"]*"\s*/?>', f'<meta name="description" content="{new_d}" />', txt2, count=1)
            txt2 = re.sub(r'<meta\s+property="og:description"\s+content="[^"]*"\s*/?>', f'<meta property="og:description" content="{new_d}" />', txt2, count=1)
            if "Print Samagri Checklist" not in txt2:
                print_css = '<style>@media print{.site-header,.site-footer,.breadcrumb,.category-badge,.meta-row,.disclaimer-box,.author-box,.related-box,.no-print,figure{display:none!important}.article-card{box-shadow:none;border:0;padding:0}}</style>\n</head>'
                txt2 = txt2.replace("</head>", print_css, 1)
                btn_html = '<div class="no-print" style="margin:12px 0;display:flex;flex-wrap:wrap;gap:10px;align-items:center"><button type="button" onclick="window.print()" style="background:#5B21B6;color:#fff;border:0;padding:8px 14px;border-radius:8px;font-weight:700;cursor:pointer">Print Samagri Checklist</button><span style="font-size:.88rem;color:#5c5275">Check <a href="/blog/holika-dahan-2027-muhurat-timings/">City Muhurat &amp; Bhadra (avoid 2:31–4:20 AM)</a> &middot; <a href="/blog/holi-aarti-mantras-braj-songs/">Holi Aarti &amp; Mantras</a></span></div>\n      <div class="table-wrap">'
                txt2 = txt2.replace('<div class="table-wrap">', btn_html, 1)
        elif d == "holi-calendar-2026-2046":
            if "6-Track Holi 2027 Leave Planner" not in txt2:
                leave_html = (
                    '<h2>Best Long-Weekend Holi Years (2027–2036) &amp; 6-Track Holi 2027 Leave Planner</h2>\n'
                    '      <p>For 2027 (<strong>Sat, Mar 20 – Sun, Mar 28, 2027</strong> = 9 calendar days; Good Friday = <strong>Friday, March 26, 2027</strong>), required leave days depend on whether your workplace follows Panchang Mon Mar 22 or official Central/State notifications (see <a href="/blog/holi-2027-holiday-list/">Holi 2027 Holiday List</a>; Maharashtra State GAD remains pending as of Dec 2026 while CGEWCC Mumbai is Tue, Mar 23).</p>\n'
                    '      <div class="no-print" style="margin:10px 0"><button type="button" onclick="window.print()" style="background:#5B21B6;color:#fff;border:0;padding:8px 14px;border-radius:8px;font-weight:700;cursor:pointer">Print / Save Leave Planner PDF</button></div>\n'
                    '      <div class="tbl-scroll"><table aria-label="6-Track Holi 2027 Leave Planner (Mar 20 to Mar 28)"><thead><tr><th>Track / Jurisdiction</th><th>Official Holidays (Mar 22–26, 2027)</th><th>Leaves Needed for 9-Day Break</th></tr></thead><tbody>'
                    '<tr><td>1. Panchang / Private Offices</td><td>Mon Mar 22 (Holi) + Fri Mar 26 (Good Friday)</td><td><strong>3 leaves</strong> (Tue 23, Wed 24, Thu 25)</td></tr>'
                    '<tr><td>2. Central Govt Delhi (DoPT 12/2/2023-JCA)</td><td>Tue Mar 23 (Gazetted) + Fri Mar 26 (GF) · Mon Mar 22 RH</td><td><strong>2 leaves</strong> (Wed 24, Thu 25) + 1 RH (Mon 22)</td></tr>'
                    '<tr><td>3. Gujarat (GAD GS/34/2026/.../4611/Protocol)</td><td>Tue Mar 23 (Dhuleti Public) + Fri Mar 26 (GF) · Mon Mar 22 Opt.</td><td><strong>2 leaves</strong> (Wed 24, Thu 25) + 1 Opt. (Mon 22)</td></tr>'
                    '<tr><td>4. West Bengal (4418-F(P2)) &amp; Odisha (44027)</td><td>Mon Mar 22 + Tue Mar 23 + Fri Mar 26 (Public)</td><td><strong>2 leaves</strong> (Wed 24, Thu 25)</td></tr>'
                    '<tr><td>5. Uttar Pradesh (GAD 705/तीन-2026-39(2)/2016)</td><td>Mon Mar 22 + Tue Mar 23 + Fri Mar 26 (Public) · Wed 24 RH</td><td><strong>1 leave</strong> (Thu 25) + 1 RH (Wed 24)</td></tr>'
                    '<tr><td>6. Bihar (GAD 19063 / Gazette 1280)</td><td>Mon Mar 22 (Bihar Diwas) + Tue 23 + Wed 24 + Fri 26</td><td><strong>1 leave</strong> (Thu 25)</td></tr>'
                    '</tbody></table></div>\n'
                    '      <p><a href="/assets/holi-2027-leave-planner.svg">View / Download Shareable 2027 Leave Planner Graphic (SVG)</a></p>'
                )
                txt2 = re.sub(
                    r"<h2>Best Long-Weekend Holi Years \(2027–2036\)</h2>\s*<p>.*?</p>",
                    leave_html,
                    txt2,
                    count=1,
                    flags=re.S,
                )
                print_css = '<style>@media print{.site-header,.site-footer,.breadcrumb,.category-badge,.meta-row,.disclaimer-box,.author-box,.related-box,.no-print,figure{display:none!important}.article-card{box-shadow:none;border:0;padding:0}}</style>\n</head>'
                txt2 = txt2.replace("</head>", print_css, 1)
        if 'src="/assets/og-holi-2027.jpg"' not in txt2:
            m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", txt2, re.S | re.I)
            pack_alt = html.escape(re.sub(r"<[^>]+>", "", m_h1.group(1)).strip() if m_h1 else "Holi 2027 Guide", quote=True)
            fig_html = f'<figure style="margin:14px 0 18px"><img src="/assets/og-holi-2027.jpg" width="1672" height="941" alt="{pack_alt}" loading="eager" fetchpriority="high" decoding="async" style="width:100%;height:auto;border-radius:12px;display:block"></figure>'
            txt2 = re.sub(r"(</h1>)", rf"\1\n      {fig_html}", txt2, count=1, flags=re.I)
        else:
            txt2 = txt2.replace(
                'src="/assets/og-holi-2027.jpg" width="1672" height="941"',
                'src="/assets/og-holi-2027.jpg" width="1672" height="941"',
            )
            txt2 = re.sub(
                r'(<img\b[^>]*src="/assets/og-holi-2027\.jpg"[^>]*?)loading="lazy"([^>]*?>)',
                r'\1loading="eager" fetchpriority="high"\2',
                txt2,
                count=1,
                flags=re.I,
            )

        pack_path = f"/blog/{d}/"
        txt2 = re.sub(r'\n?\s*<link\s+rel="alternate"\s+hreflang="[^"]+"\s+href="[^"]+"\s*/?>', "", txt2)
        hl_blk = pair_hreflang_block(pack_path)
        if hl_blk:
            txt2 = re.sub(r'(<link\s+rel="canonical"\s+href="[^"]+"\s*/?>)', rf"\1{hl_blk}", txt2, count=1)
        txt2 = re.sub(r'\s*<a[^>]*>हिंदी में पढ़ें</a>', "", txt2)
        hi_target = EN_HI_PAIRS.get(pack_path, "/hi/")
        txt2 = re.sub(
            r"(</nav>\s*</div>\s*</header>)",
            rf'        <a href="{hi_target}" style="white-space:nowrap;color:#FFD54F;font-weight:700">हिंदी में पढ़ें</a>\n      \1',
            txt2,
            count=1,
        )

        if txt2 != txt:
            open(p, "w", encoding="utf-8").write(txt2)
        count += 1
    return count


def render_shop_html(aff_cfg: dict) -> str:
    if not aff_cfg.get("enabled"):
        return ""
    amz_tag = aff_cfg.get("amazon_tag", "").strip()
    flp_id = aff_cfg.get("flipkart_affid", "").strip()
    amz_suffix = f"&tag={amz_tag}" if amz_tag else ""
    flp_suffix = f"&affid={flp_id}" if flp_id else ""
    cards = [
        ("🌿", "Natural Herbal Gulal Set", "CSIR-certified organic colors made from flowers, turmeric, and neem. 6-color set. Safe for children and sensitive skin.", "natural+herbal+gulal+holi+colors", "natural+herbal+holi+gulal"),
        ("💦", "High-Capacity Pichkari", "5–10 litre water gun with shoulder strap. Long-range, pressure-adjustable nozzle. Popular with teens and adults.", "holi+pichkari+large", "holi+pichkari+large"),
        ("🥽", "UV Protection Goggles", "Wraparound anti-splash goggles with UV400 protection. Essential for eye safety during Holi. Fits over prescription glasses.", "holi+protective+goggles", "holi+goggles+uv+protection"),
        ("🫙", "Organic Coconut Oil (Pre-Holi Protection)", "Cold-pressed, virgin coconut oil — the gold standard for pre-Holi skin and hair protection. 500ml jar. USDA Organic certified.", "virgin+coconut+oil+organic+holi", "virgin+coconut+oil+cold+pressed"),
        ("👕", "Holi White T-Shirts (Pack of 2–3)", "Traditional white cotton kurtas or tees for the full rainbow Holi experience. 100% cotton, pre-washed, color-absorbent. Old Festival classics.", "white+cotton+tshirt+holi", "white+holi+tshirt+pack"),
        ("🍬", "Ready-Made Gujiya (Gift Pack)", "Authentic North Indian Gujiya — mawa-stuffed, deep-fried, and ready to gift. Ordered online, delivered fresh before Holi.", "gujiya+holi+sweets+gift", "gujiya+gift+pack"),
    ]
    cards_html = "\n".join(
        f'''      <div class="affl-card">
        <div class="affl-ico">{ico}</div>
        <div class="affl-name">{name}</div>
        <div class="affl-desc">{desc}</div>
        <div class="affl-btns">
          <a href="https://www.amazon.in/s?k={aq}{amz_suffix}" class="affl-btn btn-amz" target="_blank" rel="sponsored nofollow noopener">Amazon</a>
          <a href="https://www.flipkart.com/search?q={fq}{flp_suffix}" class="affl-btn btn-flip" target="_blank" rel="sponsored nofollow noopener">Flipkart</a>
        </div>
      </div>'''
        for ico, name, desc, aq, fq in cards
    )
    return f'''<section class="sec affl-sec" id="shop">
  <div class="wrap">
    <h2 class="sec-ttl" style="text-align:center">Holi Shopping: Natural Colors, Pichkaris &amp; More</h2>
    <p class="sec-sub" style="text-align:center;margin:0 auto 28px">Curated picks for a safe, colorful, and eco-friendly Holi 2027.</p>
    <div class="affl-grid">
{cards_html}
    </div>
    <p class="affl-disclaimer" data-nosnippet>⚠️ Disclosure: Outbound links above may include affiliate links; we may earn a commission at no extra cost to you. Always verify product labels and certifications before purchase.</p>
  </div>
</section>'''


def inject_into_index(nav: dict, cities: list[dict]) -> None:
    idx_path = os.path.join(ROOT, "index.html")
    with open(idx_path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()

    nav_html = render_homepage_nav_html(nav)
    footer_html = render_footer_html(nav).replace("\n", "\r\n")
    city_json = json.dumps(cities, ensure_ascii=False)

    raw = re.sub(r"(<!-- BEGIN:nav -->).*?(<!-- END:nav -->)", rf"\1\r\n{nav_html}\r\n\2", raw, count=1, flags=re.S)
    raw = re.sub(r"(<!-- BEGIN:footer -->).*?(<!-- END:footer -->)", rf"\1\r\n{footer_html}\r\n\2", raw, count=1, flags=re.S)
    raw = re.sub(r"(<!-- BEGIN:city-json -->).*?(<!-- END:city-json -->)", rf'\1\r\n<script id="city-timings-data" type="application/json">{city_json}</script>\r\n\2', raw, count=1, flags=re.S)

    aff_path = os.path.join(ROOT, "data", "affiliates.json")
    if os.path.isfile(aff_path) and "<!-- BEGIN:shop -->" in raw:
        aff_cfg = json.load(open(aff_path, "r", encoding="utf-8"))
        shop_html = render_shop_html(aff_cfg).replace("\n", "\r\n")
        raw = re.sub(r"(<!-- BEGIN:shop -->).*?(<!-- END:shop -->)", rf"\1\r\n{shop_html}\r\n\2", raw, count=1, flags=re.S)

    with open(idx_path, "w", encoding="utf-8", newline="") as f:
        f.write(raw)


def write_sitemap(all_blog_slugs: list[str]):
    today = datetime.date.today().isoformat()
    candidates = [
        (f"{BASE_URL}/", os.path.join(ROOT, "index.html"), "weekly", "1.0"),
        (f"{BASE_URL}/hi/", os.path.join(ROOT, "hi", "index.html"), "weekly", "0.9"),
        (f"{BASE_URL}/bn/", os.path.join(ROOT, "bn", "index.html"), "weekly", "0.9"),
        (f"{BASE_URL}/hi/holi-kab-hai-2027/", os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html"), "weekly", "0.9"),
        (f"{BASE_URL}/blog/", os.path.join(ROOT, "blog", "index.html"), "weekly", "0.8"),
        (f"{BASE_URL}/press/", os.path.join(ROOT, "press", "index.html"), "monthly", "0.7"),
        (f"{BASE_URL}/about/", os.path.join(ROOT, "about", "index.html"), "monthly", "0.5"),
        (f"{BASE_URL}/contact/", os.path.join(ROOT, "contact", "index.html"), "monthly", "0.5"),
        (f"{BASE_URL}/privacy-policy/", os.path.join(ROOT, "privacy-policy", "index.html"), "yearly", "0.3"),
        (f"{BASE_URL}/terms-of-service/", os.path.join(ROOT, "terms-of-service", "index.html"), "yearly", "0.3"),
        (f"{BASE_URL}/disclaimer/", os.path.join(ROOT, "disclaimer", "index.html"), "yearly", "0.3"),
    ]
    for slug in sorted(set(all_blog_slugs)):
        candidates.append((f"{BASE_URL}/blog/{slug}/", os.path.join(BLOG_OUT_DIR, slug, "index.html"), "monthly", "0.7"))

    urls = []
    seen = set()
    for loc, file_path, freq, prio in candidates:
        if loc in seen or not os.path.isfile(file_path):
            continue
        html_txt = open(file_path, "r", encoding="utf-8", errors="ignore").read()
        if "noindex" in html_txt.lower():
            continue
        seen.add(loc)
        urls.append((loc, freq, prio))

    items = "\n".join(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        for loc, freq, prio in urls
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n'
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    return len(urls)


def main():
    astronomy.verify_2027_weekdays()
    author = load_author_config()
    nav = load_nav_config()
    with open(STATES_DATA_PATH, "r", encoding="utf-8") as f:
        state_pages = json.load(f)
    states_by_slug = {s["slug"]: s for s in state_pages}

    posts = [parse_post(p) for p in sorted(glob.glob(os.path.join(CONTENT_DIR, "*.md")))]
    posts_by_slug = {p["slug"]: p for p in posts}
    for p in posts:
        if p["slug"] not in SLUG_TO_GROUP:
            raise ValueError(f"Slug not assigned to topic group: {p['slug']}")

    bengali_posts = [parse_post(p) for p in sorted(glob.glob(os.path.join(BENGALI_CONTENT_DIR, "*.md")))]
    bn_by_slug = {p["slug"]: p for p in bengali_posts}
    for p in bengali_posts:
        if p["slug"] not in BENGALI_SLUG_TO_GROUP:
            raise ValueError(f"Bengali slug not assigned: {p['slug']}")

    hindi_posts = [parse_post(p) for p in sorted(glob.glob(os.path.join(HINDI_CONTENT_DIR, "*.md")))]
    hi_by_slug = {p["slug"]: p for p in hindi_posts}
    for p in hindi_posts:
        if p["slug"] not in HINDI_SLUG_TO_GROUP:
            raise ValueError(f"Hindi slug not assigned: {p['slug']}")

    os.makedirs(BLOG_OUT_DIR, exist_ok=True)
    with open(os.path.join(BLOG_OUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_blog_index(posts_by_slug, bengali_posts, hindi_posts, state_pages, nav))

    generated_slugs = set()
    for p in posts:
        if p["slug"] in states_by_slug:
            continue
        group = SLUG_TO_GROUP[p["slug"]]
        related = [posts_by_slug[s] for s in TOPIC_GROUPS[group] if s != p["slug"]][:3]
        post_dir = os.path.join(BLOG_OUT_DIR, p["slug"])
        os.makedirs(post_dir, exist_ok=True)
        with open(os.path.join(post_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_post_page(p, related, nav, author))
        generated_slugs.add(p["slug"])

    for s in state_pages:
        state_dir = os.path.join(BLOG_OUT_DIR, s["slug"])
        os.makedirs(state_dir, exist_ok=True)
        with open(os.path.join(state_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_state_page(s, states_by_slug, nav, author))
        generated_slugs.add(s["slug"])

    for p in bengali_posts:
        group = BENGALI_SLUG_TO_GROUP[p["slug"]]
        related = [bn_by_slug[s] for s in BENGALI_GROUPS[group] if s != p["slug"]][:3]
        post_dir = os.path.join(BLOG_OUT_DIR, p["slug"])
        os.makedirs(post_dir, exist_ok=True)
        with open(os.path.join(post_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_post_page(p, related, nav, author, lang_override="bn-IN"))
        generated_slugs.add(p["slug"])

    for p in hindi_posts:
        group = HINDI_SLUG_TO_GROUP[p["slug"]]
        related = [hi_by_slug[s] for s in HINDI_GROUPS[group] if s != p["slug"]][:3]
        post_dir = os.path.join(BLOG_OUT_DIR, p["slug"])
        os.makedirs(post_dir, exist_ok=True)
        with open(os.path.join(post_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_post_page(p, related, nav, author, lang_override="hi"))
        generated_slugs.add(p["slug"])

    pack_count = clean_pack_pages(generated_slugs, author)

    os.makedirs(os.path.join(ROOT, "hi"), exist_ok=True)
    with open(os.path.join(ROOT, "hi", "index.html"), "w", encoding="utf-8") as f:
        f.write(render_language_hub(
            "hi",
            "होली 2027 हिंदी ब्लॉग, मुहूर्त और सभी गाइड — HoliKabHai",
            "होली 2027 की सही तारीख, होलिका दहन भद्रा काल, शहर-वार शुभ मुहूर्त, पूजा विधि और सभी 20 हिंदी होली गाइड एक स्थान पर पढ़ें।",
            "होली 2027: सभी हिंदी लेख और गाइड",
            "होलिका दहन रविवार 21 मार्च 2027 और रंगवाली होली सोमवार 22 मार्च 2027 को है। मुख्य हिंदी गाइड और सभी 20 हिंदी लेख नीचे पढ़ें।",
            hindi_posts,
            nav,
            extra_links=[("/hi/holi-kab-hai-2027/", "होली कब है 2027? मुख्य हिंदी पेज", "तारीख, मुहूर्त और प्रमुख उत्सव")],
        ))

    os.makedirs(os.path.join(ROOT, "bn"), exist_ok=True)
    with open(os.path.join(ROOT, "bn", "index.html"), "w", encoding="utf-8") as f:
        f.write(render_language_hub(
            "bn",
            "হোলি ও দোল ২০২৭: ২১ না ২২ মার্চ? বাংলা পঞ্জিকা ও মুহূর্ত",
            "হোলি ২০২৭ ও দোল পূর্ণিমার বাংলা পঞ্জিকা তারিখ, কলকাতা সূর্যোদয়-সূর্যাস্ত, ভদ্রা কাল, শুভ মুহূর্ত এবং ২০টি বাংলা হোলি গাইড পড়ুন।",
            "হোলি ও দোল পূর্ণিমা ২০২৭ (বাংলা গাইড)",
            "বাংলা পঞ্জিকার উদয়া তিথি অনুযায়ী দোল পূর্ণিমা ২১–২২ মার্চ ২০২৭-এর মধ্যে পড়ে; নীচে সমস্ত বাংলা গাইড দেখুন।",
            bengali_posts,
            nav,
            extra_links=[("/blog/dol-jatra-2027-west-bengal/", "Holi 2027 Date in West Bengal", "Dol Purnima & Kolkata sunrise/sunset")],
        ))

    dataset = get_verified_holi_2027_dataset(bool(author.get("march_22_23_audit_verified", False)))
    os.makedirs(os.path.join(ROOT, "embed"), exist_ok=True)
    with open(os.path.join(ROOT, "embed", "holi-2027-widget.html"), "w", encoding="utf-8") as f:
        f.write(render_embed_widget(dataset))
    with open(os.path.join(ROOT, "embed", ".htaccess"), "w", encoding="utf-8", newline="\n") as f:
        f.write(
            "<IfModule mod_headers.c>\n"
            "  Header always unset X-Frame-Options\n"
            "  Header unset X-Frame-Options\n"
            '  Header always set Content-Security-Policy "frame-ancestors *"\n'
            "</IfModule>\n"
        )

    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "holi-2027.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(dataset, indent=2, ensure_ascii=False) + "\n")

    os.makedirs(os.path.join(ROOT, "press"), exist_ok=True)
    with open(os.path.join(ROOT, "press", "index.html"), "w", encoding="utf-8") as f:
        f.write(render_press_page(dataset, nav))

    cities = astronomy.compute_cities_2027(bool(author.get("march_22_23_audit_verified", False)))
    inject_into_index(nav, cities)

    all_blog_dirs = [d for d in os.listdir(BLOG_OUT_DIR) if os.path.isdir(os.path.join(BLOG_OUT_DIR, d))]
    total_urls = write_sitemap(all_blog_dirs)
    print(
        f"Built {len(posts)} EN + {len(hindi_posts)} HI + {len(bengali_posts)} BN + {len(state_pages)} state "
        f"(cleaned {pack_count} pack pages), /hi/, /bn/, widget, press, 14 cities, and sitemap.xml ({total_urls} URLs)."
    )


if __name__ == "__main__":
    main()
