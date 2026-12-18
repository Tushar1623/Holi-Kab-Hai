"""Unified pure-Python (stdlib only) verification suite for all SEO overhaul phases."""

from __future__ import annotations

import ast
import datetime
import html as html_lib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import astronomy

ROOT = os.path.dirname(SCRIPT_DIR)
BASE_URL = "https://holikabhai.co.in"


def resolve_internal(href: str) -> str:
    clean = href.split("#")[0]
    if not clean:
        return os.path.join(ROOT, "index.html")
    rel = clean.lstrip("/")
    if rel.endswith("/"):
        return os.path.join(ROOT, rel, "index.html")
    return os.path.join(ROOT, rel)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    author = json.load(open(os.path.join(ROOT, "data", "author.json"), "r", encoding="utf-8"))
    nav = json.load(open(os.path.join(ROOT, "data", "nav.json"), "r", encoding="utf-8"))
    holi_dates = json.load(open(os.path.join(ROOT, "data", "holi_dates.json"), "r", encoding="utf-8"))
    states = json.load(open(os.path.join(ROOT, "data", "states_holi_2027.json"), "r", encoding="utf-8"))

    # 1. Check index.html & built HTML for [VERIFY], HinduTone, hindutone.com, [YOUR FULL NAME], empty sameAs
    idx_txt = open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8").read()
    html_files = [
        os.path.join(ROOT, "index.html"),
        os.path.join(ROOT, "404.html"),
        os.path.join(ROOT, "blog", "index.html"),
        os.path.join(ROOT, "hi", "index.html"),
        os.path.join(ROOT, "bn", "index.html"),
        os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html"),
        os.path.join(ROOT, "press", "index.html"),
        os.path.join(ROOT, "about", "index.html"),
        os.path.join(ROOT, "contact", "index.html"),
        os.path.join(ROOT, "privacy-policy", "index.html"),
        os.path.join(ROOT, "terms-of-service", "index.html"),
        os.path.join(ROOT, "disclaimer", "index.html"),
    ]
    for d in sorted(os.listdir(os.path.join(ROOT, "blog"))):
        p = os.path.join(ROOT, "blog", d, "index.html")
        if os.path.isfile(p):
            html_files.append(p)

    forbidden_tokens = [
        "[VERIFY", "[AUTHOR NAME]", "[DATE]", "[ADD:", "[जाँचें]", "[যাচাই করুন]",
        "[Operator", "[Contact Email", "[Postal Address", "[Effective Date", "[Form Handler",
        "YOUR_FORM_ID", "DRAFT:", "HinduTone", "hindutone.com", "[YOUR FULL NAME]", "[FILL IN REAL FULL NAME]",
        "Holi Ka Bhai", "1111111111", "2222222222", "3333333333", "4444444444", "5555555555", "infeed-ad-row",
    ]
    for hf in html_files:
        txt = open(hf, "r", encoding="utf-8", errors="ignore").read()
        for bad in forbidden_tokens + ["og-holi-2026"]:
            if bad.lower() in txt.lower():
                errors.append(f"{os.path.relpath(hf, ROOT)} contains forbidden string {bad!r}")
        if 'class="topic-tag"' in txt:
            errors.append(f"{os.path.relpath(hf, ROOT)} still contains raw .topic-tag keyword dump")
        if '"sameAs": []' in txt or '"sameAs":[]' in txt or '"sameAs": [""]' in txt:
            errors.append(f"{os.path.relpath(hf, ROOT)} contains empty sameAs array")

    # 2. Check 20-year calendar weekdays & 2028/2030 dates
    dates_by_y = {e["year"]: e for e in holi_dates}
    if dates_by_y[2028]["rangwali_holi"] != "2028-03-11" or dates_by_y[2030]["rangwali_holi"] != "2030-03-20":
        errors.append("2028/2030 dates mismatch in data/holi_dates.json")
    if dates_by_y[2032]["rangwali_holi"] != "2032-03-27" or dates_by_y[2038]["rangwali_holi"] != "2038-03-21" or dates_by_y[2043]["rangwali_holi"] != "2043-03-26":
        errors.append("2032/2038/2043 Adhika Maas dates mismatch in data/holi_dates.json")
    for e in holi_dates:
        dh = datetime.date.fromisoformat(e["holika_dahan"])
        dr = datetime.date.fromisoformat(e["rangwali_holi"])
        if dh.strftime("%A") != e["holika_dahan_weekday"] or dr.strftime("%A") != e["rangwali_holi_weekday"]:
            errors.append(f"Weekday mismatch for {e['year']}")

    # 3. Check nav & footer consistency across /, /blog/, and posts
    expected_nav_hrefs = [x["href"] for x in nav["header"]]
    expected_foot_hrefs = [x["href"] for x in nav["footer"]]
    for hf in (
        os.path.join(ROOT, "index.html"),
        os.path.join(ROOT, "blog", "index.html"),
        os.path.join(ROOT, "blog", "holi-faq", "index.html"),
        os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html"),
        os.path.join(ROOT, "blog", "holi-kobe-2027", "index.html"),
    ):
        txt = open(hf, "r", encoding="utf-8").read()
        for h in expected_nav_hrefs + expected_foot_hrefs:
            if f'href="{h}"' not in txt:
                errors.append(f"{os.path.relpath(hf, ROOT)} missing shared nav/footer href {h}")

    # 4. Check EN/HI titles, meta descriptions, #scent-match-bar -> March 23 spoke
    m_t = re.search(r"<title>(.*?)</title>", idx_txt, re.S)
    m_d = re.search(r'<meta\s+name="description"[^>]*content="([^"]*)"', idx_txt, re.I)
    en_title = html_lib.unescape(m_t.group(1)).strip() if m_t else ""
    en_desc = html_lib.unescape(m_d.group(1)).strip() if m_d else ""
    if not (50 <= len(en_title) <= 60):
        errors.append(f"EN title length {len(en_title)} not in 50-60")
    if not (140 <= len(en_desc) <= 155):
        errors.append(f"EN meta description length {len(en_desc)} not in 140-155")
    if "/blog/why-some-calendars-say-holi-23-march-2027/" not in idx_txt:
        errors.append("index.html missing #scent-match-bar link to /blog/why-some-calendars-say-holi-23-march-2027/")

    hi_hub = open(os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html"), "r", encoding="utf-8").read()
    hi_t = html_lib.unescape(re.search(r"<title>(.*?)</title>", hi_hub, re.S).group(1)).strip()
    if not (50 <= len(hi_t) <= 60):
        errors.append(f"HI hub title length {len(hi_t)} not in 50-60: {len(hi_t)}")

    # 5. Check static JSON-LD blocks on index.html & Event gate
    schema_tags = re.findall(r'<script id="(schema-[^"]+)" type="application/ld\+json">(.*?)</script>', idx_txt, re.S)
    if len(schema_tags) == 0:
        errors.append("index.html has 0 static schema-* JSON-LD blocks")
    for sid, body in schema_tags:
        if not body.strip():
            errors.append(f"#{sid} is empty")
            continue
        parsed = json.loads(body)
        if not author.get("march_22_23_audit_verified", False):
            items = parsed if isinstance(parsed, list) else [parsed]
            if any(isinstance(it, dict) and it.get("@type") == "Event" for it in items):
                errors.append(f"#{sid} emitted Event JSON-LD while march_22_23_audit_verified is false")

    # 6. Check astronomy.py stdlib only & 14 cities + Kolkata/Bhubaneswar wording
    tree = ast.parse(open(os.path.join(ROOT, "scripts", "astronomy.py"), "r", encoding="utf-8").read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] not in {"__future__", "datetime", "math"}:
                    errors.append(f"astronomy.py non-stdlib import: {a.name}")
    m_city = re.search(r'<script id="city-timings-data" type="application/json">(.*?)</script>', idx_txt, re.S)
    cities = json.loads(m_city.group(1)) if m_city else []
    if len(cities) != 14:
        errors.append(f"Expected 14 cities in index.html, got {len(cities)}")
    for c in cities:
        if c["city"] == "Kolkata" and "7 Chaitra 1433" not in c["holiday_note"]:
            errors.append("Kolkata missing Dol Purnima 7 Chaitra 1433 wording")
        if c["city"] == "Bhubaneswar" and "udaya tithi" not in c["holiday_note"].lower():
            errors.append("Bhubaneswar missing udaya tithi wording")

    # 7. Check 6 state pages
    for s in states:
        sp = os.path.join(ROOT, "blog", s["slug"], "index.html")
        if not os.path.isfile(sp):
            errors.append(f"Missing state page {sp}")

    # 8. Check reciprocal hreflang on /, /hi/, /bn/ & zero title cannibalization between /hi/ and /hi/holi-kab-hai-2027/
    hi_idx_t = html_lib.unescape(re.search(r"<title>(.*?)</title>", open(os.path.join(ROOT, "hi", "index.html"), "r", encoding="utf-8").read(), re.S).group(1)).strip()
    if hi_idx_t == hi_t:
        errors.append("/hi/index.html and /hi/holi-kab-hai-2027/index.html have identical titles")
    if not os.path.isfile(os.path.join(ROOT, "blog", "2027-mein-holi-kab-hai", "index.html")):
        errors.append("Missing Hinglish guide /blog/2027-mein-holi-kab-hai/index.html")
    for p_rel, req_hrefs in (
        ("index.html", [f"{BASE_URL}/", f"{BASE_URL}/hi/", f"{BASE_URL}/bn/"]),
        (os.path.join("hi", "index.html"), [f"{BASE_URL}/", f"{BASE_URL}/hi/", f"{BASE_URL}/bn/"]),
        (os.path.join("bn", "index.html"), [f"{BASE_URL}/", f"{BASE_URL}/hi/", f"{BASE_URL}/bn/"]),
    ):
        t = open(os.path.join(ROOT, p_rel), "r", encoding="utf-8").read()
        for rh in req_hrefs:
            if f'href="{rh}"' not in t:
                errors.append(f"{p_rel} missing reciprocal hreflang {rh}")

    # 9. Check widget, .htaccess framing, /press/, /data/holi-2027.json, sitemap.xml
    w_path = os.path.join(ROOT, "embed", "holi-2027-widget.html")
    w_txt = open(w_path, "r", encoding="utf-8").read()
    if os.path.getsize(w_path) >= 15360 or "noindex, follow" not in w_txt or "Powered by HoliKabHai.co.in" not in w_txt:
        errors.append("Widget validation failed")
    ht_txt = open(os.path.join(ROOT, ".htaccess"), "r", encoding="utf-8").read()
    if 'm#^/embed/#' not in ht_txt or 'frame-ancestors *' not in ht_txt:
        errors.append(".htaccess framing exemption missing")
    j27 = json.loads(open(os.path.join(ROOT, "data", "holi-2027.json"), "r", encoding="utf-8").read())
    if j27.get("year") != 2027 or "2028" in json.dumps(j27):
        errors.append("data/holi-2027.json must be 2027-only")

    sm = ET.parse(os.path.join(ROOT, "sitemap.xml"))
    locs = [el.text.strip() for el in sm.getroot().findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc") if el.text]
    if any("/embed/" in l or "/data/" in l for l in locs) or f"{BASE_URL}/press/" not in locs:
        errors.append("sitemap.xml /embed/, /data/, or /press/ check failed")
    for l in locs:
        if l.startswith(BASE_URL):
            target = resolve_internal(l[len(BASE_URL):])
            if not os.path.exists(target):
                errors.append(f"sitemap.xml broken URL: {l}")
            elif os.path.isfile(target) and "noindex" in open(target, "r", encoding="utf-8", errors="ignore").read().lower():
                errors.append(f"sitemap.xml includes noindex URL: {l}")

    # 10. Check HOLI_SCHEDULE & tick() preserved + Point 2 factual & snippet regression guards
    if "function tick()" not in idx_txt or "const HOLI_SCHEDULE=" not in idx_txt:
        errors.append("HOLI_SCHEDULE or tick() missing in index.html")

    stale_panchang = [
        "~4:00 PM", "~6:00 PM", "~6:30 PM", "midnight IST",
        "Feb 12", "February 12", "Feb 13", "February 13",
        "Mar 10, Sat", "Thu, March 9", "Friday, March 10, 2028",
    ]
    for check_path in [
        os.path.join(ROOT, "index.html"),
        os.path.join(ROOT, "hi", "index.html"),
        os.path.join(ROOT, "bn", "index.html"),
        os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html"),
        os.path.join(ROOT, "data", "holi_dates.json"),
        os.path.join(ROOT, "data", "holi-2027.json"),
    ]:
        ct = open(check_path, "r", encoding="utf-8", errors="ignore").read()
        for sp in stale_panchang:
            if sp in ct:
                errors.append(f"{os.path.relpath(check_path, ROOT)} contains stale Panchang string {sp!r}")

    for req_str in ("6:21 PM", "4:13 PM", "6:33 PM", "8:55 PM", "2:31 AM", "4:20 AM", "March 16", "March 17", "/blog/lathmar-holi-2027-barsana/", "2026-03-04", "March 4, 2026", "2028-03-11", "March 11, 2028"):
        if req_str not in idx_txt:
            errors.append(f"index.html missing verified Point 2 string {req_str!r}")

    for hf in html_files:
        ht = open(hf, "r", encoding="utf-8", errors="ignore").read()
        if "to the fullest extent permitted by" in ht.lower():
            if not re.search(r'<div[^>]*data-nosnippet[^>]*>.*?to the fullest extent permitted by.*?</div>', ht, re.S | re.I):
                errors.append(f"{os.path.relpath(hf, ROOT)} has liability boilerplate outside data-nosnippet")

    for noindex_legal in ("terms-of-service", "disclaimer", "privacy-policy"):
        lt = open(os.path.join(ROOT, noindex_legal, "index.html"), "r", encoding="utf-8").read()
        if "noindex, follow" not in lt:
            errors.append(f"{noindex_legal}/index.html missing noindex, follow")
    embed_txt = open(os.path.join(ROOT, "embed", "holi-2027-widget.html"), "r", encoding="utf-8").read()
    if "noindex, follow" not in embed_txt:
        errors.append("embed/holi-2027-widget.html missing noindex, follow")

    # 10b. Verify every sitemap URL has exactly one robots meta tag with max-image-preview:large
    for loc in locs:
        fp = resolve_internal(loc[len("https://holikabhai.co.in"):] or "/")
        if not os.path.isfile(fp):
            continue
        ptxt = open(fp, "r", encoding="utf-8", errors="ignore").read()
        rtags = re.findall(r'<meta\s+name=["\']robots["\'][^>]*>', ptxt, re.I)
        if len(rtags) != 1 or "max-image-preview:large" not in rtags[0]:
            errors.append(f"{os.path.relpath(fp, ROOT)} robots meta check failed (found {len(rtags)}: {rtags})")

    # 11. Rich Results required fields on Event (index.html) & Article (blog posts)
    for sid, body in schema_tags:
        parsed = json.loads(body)
        items = parsed if isinstance(parsed, list) else [parsed]
        for it in items:
            if it.get("@type") == "Event":
                for req_k in ("name", "description", "startDate", "endDate", "eventStatus", "eventAttendanceMode", "location", "image", "organizer"):
                    if not it.get(req_k):
                        errors.append(f"index.html #{sid} Event missing {req_k}")
            elif it.get("@type") == "Organization":
                if not it.get("logo") or not it.get("url"):
                    errors.append(f"index.html #{sid} Organization missing logo or url")

    sample_post_txt = open(os.path.join(ROOT, "blog", "holi-faq", "index.html"), "r", encoding="utf-8").read()
    m_art = re.search(r'<script type="application/ld\+json">(.*?)</script>', sample_post_txt, re.S)
    if not m_art:
        errors.append("blog/holi-faq/index.html missing Article JSON-LD")
    else:
        art_obj = json.loads(m_art.group(1))
        for req_k in ("headline", "datePublished", "dateModified", "image", "author", "publisher"):
            if not art_obj.get(req_k):
                errors.append(f"Article JSON-LD missing {req_k}")

    # 12. Check zero stale 2026 hero/countdown/wish strings in T.* JS on index.html
    m_tblock = re.search(r"const T=\{.*?\n\};", idx_txt, re.S)
    if m_tblock:
        tb = m_tblock.group(0)
        for stale_t in ("होली कब है 2026", "হোলি ২০২৬ তারিখ", "होळी कधी आहे 2026", "હોળી ક્યારે છે 2026", "होली 2026 की", "होळी 2026 च्या"):
            if stale_t in tb:
                errors.append(f"index.html T.* JS still contains stale 2026 string: {stale_t}")

    m_og = re.search(r'property="og:image"[^>]*content="([^"]+)"', idx_txt)
    if m_og and not os.path.isfile(resolve_internal(m_og.group(1))):
        warnings.append(f"OG_IMAGE_PATH missing on disk (owner to supply raster): {m_og.group(1)}")
    if author.get("_is_draft") or author.get("name", "").startswith("DRAFT:"):
        warnings.append("AUTHOR_NAME is unfilled (DRAFT mode active; Person schema omitted)")

    # 13. Visible og-holi-2027.jpg <img>, ImageObject schema, and semantic summary <table> checks
    import struct
    og_path = os.path.join(ROOT, "assets", "og-holi-2027.jpg")
    og_bytes = open(og_path, "rb").read()
    og_w = og_h = 0
    idx_b = 2
    while idx_b < len(og_bytes):
        if og_bytes[idx_b] != 0xFF:
            idx_b += 1
            continue
        mk = og_bytes[idx_b + 1]
        if mk in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            og_h, og_w = struct.unpack(">HH", og_bytes[idx_b + 5 : idx_b + 9])
            break
        if mk in (0xD8, 0xD9) or (0xD0 <= mk <= 0xD7):
            idx_b += 2
        else:
            idx_b += 2 + struct.unpack(">H", og_bytes[idx_b + 2 : idx_b + 4])[0]
    if og_w <= 0 or og_h <= 0:
        errors.append("Could not read JPEG dimensions of assets/og-holi-2027.jpg")

    expected_og_url = "https://holikabhai.co.in/assets/og-holi-2027.jpg"
    img_check_files = [
        os.path.join(ROOT, "index.html"),
        os.path.join(ROOT, "hi", "index.html"),
        os.path.join(ROOT, "bn", "index.html"),
        os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html"),
    ] + [os.path.join(ROOT, "blog", s["slug"], "index.html") for s in states]
    for slug in sorted(set(re.findall(r"<loc>https://holikabhai\.co\.in/blog/([^/]+)/</loc>", open(os.path.join(ROOT, "sitemap.xml"), "r", encoding="utf-8").read()))):
        bp = os.path.join(ROOT, "blog", slug, "index.html")
        if os.path.isfile(bp) and bp not in img_check_files:
            img_check_files.append(bp)

    for cf in img_check_files:
        ctxt = open(cf, "r", encoding="utf-8", errors="ignore").read()
        rel_cf = os.path.relpath(cf, ROOT)
        m_img = re.search(r'<img\b[^>]*src=["\']/assets/og-holi-2027\.jpg["\'][^>]*>', ctxt, re.I)
        if not m_img:
            errors.append(f"{rel_cf} missing visible <img src='/assets/og-holi-2027.jpg'>")
        else:
            itag = m_img.group(0)
            if f'width="{og_w}"' not in itag or f'height="{og_h}"' not in itag:
                errors.append(f"{rel_cf} <img> missing exact width='{og_w}' height='{og_h}'")
            if rel_cf.startswith("blog" + os.sep) or rel_cf.startswith("blog/"):
                if 'loading="lazy"' in itag or 'fetchpriority="high"' not in itag or 'loading="eager"' not in itag:
                    errors.append(f"{rel_cf} above-the-fold hero <img> must use loading='eager' fetchpriority='high'")
        fp_count = len(re.findall(r'fetchpriority=["\']high["\']', ctxt, re.I))
        if fp_count > 1:
            errors.append(f"{rel_cf} has {fp_count} fetchpriority='high' attributes (max 1 allowed)")
        # Check ImageObject in WebPage or Article JSON-LD
        ld_ok = False
        seen_ids = set()
        webpage_count = 0
        for blk in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', ctxt, re.S | re.I):
            try:
                obj = json.loads(blk)
            except Exception:
                continue
            for it in (obj if isinstance(obj, list) else [obj]):
                if not isinstance(it, dict):
                    continue
                if it.get("@id"):
                    if it["@id"] in seen_ids:
                        errors.append(f"{rel_cf} duplicate JSON-LD @id: {it['@id']}")
                    seen_ids.add(it["@id"])
                if it.get("@type") == "WebPage":
                    webpage_count += 1
                    pio = it.get("primaryImageOfPage")
                    if isinstance(pio, dict) and pio.get("url") == expected_og_url and pio.get("width") == og_w and pio.get("height") == og_h:
                        ld_ok = True
                elif it.get("@type") in ("Article", "BlogPosting"):
                    im = it.get("image")
                    if isinstance(im, dict) and im.get("url") == expected_og_url and im.get("width") == og_w and im.get("height") == og_h:
                        ld_ok = True
        if webpage_count > 1:
            errors.append(f"{rel_cf} has {webpage_count} WebPage JSON-LD blocks (expected <= 1)")
        if not ld_ok:
            errors.append(f"{rel_cf} missing WebPage.primaryImageOfPage or Article.image ImageObject ({og_w}x{og_h})")

    for tbl_f in [os.path.join(ROOT, "index.html")] + [os.path.join(ROOT, "blog", s["slug"], "index.html") for s in states]:
        ttxt = open(tbl_f, "r", encoding="utf-8", errors="ignore").read()
        rel_tf = os.path.relpath(tbl_f, ROOT)
        if not re.search(r"<table\b[^>]*>.*?<thead>.*?<tbody>.*?</table>", ttxt, re.S | re.I):
            errors.append(f"{rel_tf} missing semantic <table> with <thead> and <tbody>")
        if not re.search(r"(overflow-x\s*:\s*auto|tbl-scroll|twrap|scroll-x)", ttxt, re.I):
            errors.append(f"{rel_tf} missing responsive table overflow wrapper")

    # 14. Homepage word-count guard, FAQ parity, and JS DOM safety
    import subprocess
    res_bloat = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "audit_homepage_bloat.py"), "--guard"],
        capture_output=True, text=True,
    )
    if res_bloat.returncode != 0:
        errors.append(f"Homepage bloat/DOM guard failed:\n{res_bloat.stdout}\n{res_bloat.stderr}")

    # 15. Target blog CTR title-length (<= 60 chars) & placeholder guard
    import html as _html
    ctr_target_slugs = [
        "holika-dahan-2027-muhurat-timings",
        "dol-jatra-2027-west-bengal",
        "holashtak-2027-dates-rules",
        "lathmar-holi-2027-barsana",
        "rang-panchami-2027",
        "mathura-vrindavan-holi-2027",
        "braj-holi-guide",
    ]
    for slug in ctr_target_slugs:
        sp = os.path.join(ROOT, "blog", slug, "index.html")
        if not os.path.exists(sp):
            errors.append(f"Missing target CTR blog page: blog/{slug}/index.html")
            continue
        stxt = open(sp, "r", encoding="utf-8", errors="ignore").read()
        m_t = re.search(r"<title>(.*?)</title>", stxt, re.S)
        if not m_t:
            errors.append(f"blog/{slug}/index.html missing <title>")
        else:
            t_clean = _html.unescape(m_t.group(1)).strip()
            if len(t_clean) > 60:
                errors.append(f"blog/{slug}/index.html <title> exceeds 60 chars ({len(t_clean)}): {t_clean}")
        for ph in ("[VERIFY", "[DATE]", "[AUTHOR NAME]", "[TBD]", "[TODO]"):
            if ph in stxt:
                errors.append(f"blog/{slug}/index.html contains placeholder {ph}")

    # 16. Homepage factual, weekday, freshness & footer data-nosnippet guard
    import datetime as _dt
    idx_txt = open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8").read()
    for bad_pat, bad_lbl in [
        (r"~4:00\s*PM", "~4:00 PM"),
        (r"~6:00\s*PM", "~6:00 PM"),
        (r"~6:30\s*PM", "~6:30 PM"),
        (r"February\s+12[–-]13|Feb\s*12|Feb\s*13", "Feb 12/13"),
        (r"Thu,\s*Mar(?:ch)?\s*9,\s*2028", "Thu, Mar(ch) 9, 2028"),
        (r"Sat,\s*Mar\s*8,\s*202[678]", "Sat, Mar 8 (2026-2028)"),
    ]:
        if re.search(bad_pat, idx_txt, re.I):
            errors.append(f"index.html contains stale/wrong date or timing: {bad_lbl}")
    for req_pat in [
        r"6:21\s*PM", r"4:13\s*PM", r"6:33\s*PM", r"8:55\s*PM",
        r"1:26\s*AM", r"2:31\s*AM", r"4:20\s*AM", r"5:14\s*AM",
        r"Mar(?:ch)?\s*15", r"Mar(?:ch)?\s*16", r"Mar(?:ch)?\s*17",
        r"Mar(?:ch)?\s*4,\s*2026", r"Mar(?:ch)?\s*10,\s*2028", r"Mar(?:ch)?\s*11,\s*2028",
        r"Drik Ganita", r"Dec 18, 2026", r'href="/about/"',
    ]:
        if not re.search(req_pat, idx_txt):
            errors.append(f"index.html missing required verified fact/badge pattern: {req_pat}")

    # Check data-nosnippet on div/span/section (never <footer>) on index.html and sampled blog page
    sample_blog = os.path.join(ROOT, "blog", "braj-holi-guide", "index.html")
    for p_check, lbl_check in [(idx_txt, "index.html"), (open(sample_blog, "r", encoding="utf-8").read(), "blog/braj-holi-guide/index.html")]:
        if not re.search(r"<(?:div|span|section)\b[^>]*\bdata-nosnippet\b", p_check, re.I):
            errors.append(f"{lbl_check} missing data-nosnippet on a div, span, or section")
        if re.search(r"<footer\b[^>]*\bdata-nosnippet\b", p_check, re.I):
            errors.append(f"{lbl_check} puts data-nosnippet directly on <footer> (unsupported by Google)")

    # Validate HOLI_SCHEDULE and HTML table rows against Python datetime weekdays
    sched_rows = re.findall(r"y:(\d{4}),rangwali:'(\d{4}-\d{2}-\d{2})',hd:'([^']+)',hdISO:'(\d{4}-\d{2}-\d{2})',label:'([^']+)'", idx_txt)
    if len(sched_rows) < 21:
        errors.append(f"HOLI_SCHEDULE has only {len(sched_rows)} rows (expected >= 21)")
    for y, r_iso, hd_txt, hd_iso, lbl in sched_rows:
        hd_dt, r_dt = _dt.date.fromisoformat(hd_iso), _dt.date.fromisoformat(r_iso)
        if not hd_txt.startswith(hd_dt.strftime("%a")) or not lbl.endswith(r_dt.strftime("%a")):
            errors.append(f"HOLI_SCHEDULE weekday mismatch {y}: {hd_iso}/{hd_txt} vs {r_iso}/{lbl}")
    tbl_rows = re.findall(r'<tr>\s*<td><span class="ybadge">(\d{4})</span></td>\s*<td class="hdahan"><time datetime="(\d{4}-\d{2}-\d{2})">([^<]+)</time></td>\s*<td class="hrangwali"><time datetime="(\d{4}-\d{2}-\d{2})"><strong>([^<]+)</strong></time></td>\s*<td>([^<]+)</td>', idx_txt)
    for y, d_iso, d_txt, h_iso, h_txt, wd_txt in tbl_rows:
        d_dt, h_dt = _dt.date.fromisoformat(d_iso), _dt.date.fromisoformat(h_iso)
        if not d_txt.startswith(d_dt.strftime("%a")) or not h_txt.startswith(h_dt.strftime("%a")) or wd_txt.strip() != h_dt.strftime("%A"):
            errors.append(f"index.html table weekday mismatch {y}: {d_iso}/{d_txt} vs {h_iso}/{h_txt}/{wd_txt}")

    # Legal noindex + robots.txt check
    rob_txt = open(os.path.join(ROOT, "robots.txt"), "r", encoding="utf-8").read()
    for lp in ("terms-of-service", "privacy-policy", "disclaimer"):
        if re.search(rf"Disallow:\s*/{lp}", rob_txt, re.I):
            errors.append(f"robots.txt must not disallow /{lp}/")
        l_html = open(os.path.join(ROOT, lp, "index.html"), "r", encoding="utf-8").read()
        if not re.search(r'<meta\s+name="robots"\s+content="noindex,\s*follow"', l_html, re.I):
            errors.append(f"/{lp}/index.html missing noindex, follow")

    # 17. Solution 2 title/meta length, DoPT 2027 accuracy, city-count parity & NRI AST guard
    sol2_pages = [
        ("", "index.html"),
        ("holika-dahan-2027-muhurat-timings", "blog/holika-dahan-2027-muhurat-timings/index.html"),
        ("holashtak-2027-dates-rules", "blog/holashtak-2027-dates-rules/index.html"),
        ("dol-jatra-2027-west-bengal", "blog/dol-jatra-2027-west-bengal/index.html"),
        ("holi-2027-holiday-list", "blog/holi-2027-holiday-list/index.html"),
        ("rang-panchami-2027", "blog/rang-panchami-2027/index.html"),
        ("holi-2027-date-usa-uk-canada-australia", "blog/holi-2027-date-usa-uk-canada-australia/index.html"),
    ]
    for slug, relp in sol2_pages:
        p_txt = open(os.path.join(ROOT, relp), "r", encoding="utf-8").read()
        mt = re.search(r"<title>(.*?)</title>", p_txt, re.S)
        md = re.search(r'<meta\b[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\']', p_txt, re.I) or re.search(r'<meta\b[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']description["\']', p_txt, re.I)
        t_val = _html.unescape(mt.group(1)).strip() if mt else ""
        d_val = _html.unescape(md.group(1)).strip() if md else ""
        if not t_val or len(t_val) > 60:
            errors.append(f"{relp} <title> length invalid ({len(t_val)}): {t_val}")
        if not d_val or len(d_val) > 155:
            errors.append(f"{relp} <meta name='description'> length invalid ({len(d_val)}): {d_val}")

    hol_txt = open(os.path.join(ROOT, "blog", "holi-2027-holiday-list", "index.html"), "r", encoding="utf-8").read()
    if "3-day working week" in hol_txt:
        errors.append("blog/holi-2027-holiday-list/index.html still contains '3-day working week'")
    if re.search(r"Central Govt\.?\s+Offices\s*\(India\)</td><td>Monday,\s*March 22", hol_txt, re.I):
        errors.append("blog/holi-2027-holiday-list/index.html still lists Central Govt Holi on Monday, March 22")
    for req_hol in ("F. No. 12/2/2023-JCA", "March 23", "Good Friday", "Tentative"):
        if req_hol not in hol_txt:
            errors.append(f"blog/holi-2027-holiday-list/index.html missing '{req_hol}'")

    muh_txt = open(os.path.join(ROOT, "blog", "holika-dahan-2027-muhurat-timings", "index.html"), "r", encoding="utf-8").read()
    m_tbl1 = re.search(r"<table\b[^>]*>(.*?)</table>", muh_txt, re.S)
    m_tbody1 = re.search(r"<tbody>(.*?)</tbody>", m_tbl1.group(1), re.S) if m_tbl1 else None
    muh_rows = len(re.findall(r"<tr\b", m_tbody1.group(1))) if m_tbody1 else 0
    if "8 cities" in muh_txt and muh_rows != 11:
        errors.append(f"holika-dahan-2027-muhurat-timings meta says 'Delhi, Mumbai, Kolkata & 8 cities' (11) but table has {muh_rows} rows")

    rp_txt = open(os.path.join(ROOT, "blog", "rang-panchami-2027", "index.html"), "r", encoding="utf-8").read()
    rp_mt = re.search(r"<title>(.*?)</title>", rp_txt, re.S)
    rp_md = re.search(r'<meta\b[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\']', rp_txt, re.I)
    rp_meta_str = ((rp_mt.group(1) if rp_mt else "") + " " + (rp_md.group(1) if rp_md else "")).lower()
    if "puja vidhi" in rp_meta_str and not re.search(r"<h[23][^>]*>[^<]*puja vidhi", rp_txt, re.I):
        errors.append("blog/rang-panchami-2027/index.html title/meta promises puja vidhi without heading")
    if "Rangpanchami" not in rp_txt:
        errors.append("blog/rang-panchami-2027/index.html missing 'Rangpanchami' variant")

    nri_txt = open(os.path.join(ROOT, "blog", "holi-2027-date-usa-uk-canada-australia", "index.html"), "r", encoding="utf-8").read()
    if "3:51 PM AST" not in nri_txt:
        errors.append("blog/holi-2027-date-usa-uk-canada-australia/index.html missing Saudi/Kuwait '3:51 PM AST' row")

    for iso_d, exp_wd in [("2027-01-21", "Thursday"), ("2027-03-22", "Monday"), ("2027-03-23", "Tuesday"), ("2027-03-26", "Friday"), ("2027-03-27", "Saturday")]:
        if _dt.date.fromisoformat(iso_d).strftime("%A") != exp_wd:
            errors.append(f"Weekday mismatch for {iso_d}")

    # 18. Solution 5: Puja Vidhi, GCC, 2027 Festival Calendar & State 2027 Notifications
    sol5_pages = [
        "blog/holika-dahan-puja-vidhi/index.html",
        "blog/holi-2027-gcc-uae-saudi-kuwait-qatar-oman/index.html",
        "blog/indian-festivals-calendar-2027-holi-diwali/index.html",
    ] + [f"blog/{s['slug']}/index.html" for s in states]
    for relp in sol5_pages:
        p_txt = open(os.path.join(ROOT, relp), "r", encoding="utf-8").read()
        mt = re.search(r"<title>(.*?)</title>", p_txt, re.S)
        md = re.search(r'<meta\b[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\']', p_txt, re.I) or re.search(r'<meta\b[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']description["\']', p_txt, re.I)
        t_val = _html.unescape(mt.group(1)).strip() if mt else ""
        d_val = _html.unescape(md.group(1)).strip() if md else ""
        if not t_val or len(t_val) > 60:
            errors.append(f"{relp} <title> length invalid ({len(t_val)}): {t_val}")
        if not d_val or len(d_val) > 155:
            errors.append(f"{relp} <meta name='description'> length invalid ({len(d_val)}): {d_val}")

    if os.path.exists(os.path.join(ROOT, "blog", "holi-puja-2027-vidhi-timings")):
        errors.append("Forbidden duplicate /blog/holi-puja-2027-vidhi-timings/ exists")

    gcc_txt = open(os.path.join(ROOT, "blog", "holi-2027-gcc-uae-saudi-kuwait-qatar-oman", "index.html"), "r", encoding="utf-8").read()
    if "4:51 PM GST" not in gcc_txt or "3:51 PM AST" not in gcc_txt or re.search(r"\bKSA\b", gcc_txt):
        errors.append("GCC page missing 4:51 PM GST / 3:51 PM AST or uses KSA label")

    cal_txt = open(os.path.join(ROOT, "blog", "indian-festivals-calendar-2027-holi-diwali", "index.html"), "r", encoding="utf-8").read()
    gap_days = (_dt.date(2027, 10, 29) - _dt.date(2027, 3, 22)).days
    if f"{gap_days} days" not in cal_txt or "March 22, 2027" not in cal_txt or "October 29, 2027" not in cal_txt or "November 13, 2027" not in cal_txt:
        errors.append("Festival calendar missing 221 days or key 2027 dates")

    state_notifs = {
        "dol-jatra-2027-west-bengal": "4418-F(P2)",
        "holi-2027-date-odisha": "44027",
        "holi-2027-date-gujarat": "4611/Protocol",
        "holi-2027-date-bihar": "19063",
        "holi-2027-date-uttar-pradesh": "705/",
        "holi-2027-date-maharashtra": "Pending",
    }
    for st_slug, marker in state_notifs.items():
        st_txt = open(os.path.join(ROOT, "blog", st_slug, "index.html"), "r", encoding="utf-8").read()
        if marker not in st_txt:
            errors.append(f"State page {st_slug} missing notification marker {marker!r}")

    for cal_iso, cal_wd in [
        ("2027-03-06", "Saturday"), ("2027-03-21", "Sunday"), ("2027-03-22", "Monday"),
        ("2027-04-07", "Wednesday"), ("2027-04-15", "Thursday"), ("2027-04-20", "Tuesday"),
        ("2027-05-09", "Sunday"), ("2027-05-20", "Thursday"), ("2027-08-17", "Tuesday"),
        ("2027-08-25", "Wednesday"), ("2027-09-04", "Saturday"), ("2027-09-14", "Tuesday"),
        ("2027-09-30", "Thursday"), ("2027-10-07", "Thursday"), ("2027-10-08", "Friday"),
        ("2027-10-09", "Saturday"), ("2027-10-10", "Sunday"), ("2027-10-27", "Wednesday"),
        ("2027-10-28", "Thursday"), ("2027-10-29", "Friday"), ("2027-10-30", "Saturday"),
        ("2027-10-31", "Sunday"), ("2027-11-04", "Thursday"), ("2027-11-13", "Saturday"),
        ("2027-11-14", "Sunday"),
    ]:
        if _dt.date.fromisoformat(cal_iso).strftime("%A") != cal_wd:
            errors.append(f"Festival calendar weekday mismatch {cal_iso}")

    # 19. Solution 6: data/cities-2027.json (>=30 cities, clamped >=18:21 IST, DST), WhatsApp/print UX, 6-track leave planner, widget link
    c33_path = os.path.join(ROOT, "data", "cities-2027.json")
    if not os.path.isfile(c33_path):
        errors.append("Missing data/cities-2027.json")
    else:
        c33 = json.loads(open(c33_path, "r", encoding="utf-8").read())
        if len(c33) < 30:
            errors.append(f"data/cities-2027.json has only {len(c33)} cities (expected >= 30)")
        for c in c33:
            if c.get("region") == "India":
                m_st = re.match(r"(\d{1,2}:\d{2}\s+[AP]M)\s+IST", c.get("mar21_pradosh", ""))
                if not m_st:
                    errors.append(f"cities-2027.json Indian city {c.get('city')} bad mar21_pradosh")
                else:
                    dt_st = _dt.datetime.strptime(m_st.group(1), "%I:%M %p")
                    if (dt_st.hour, dt_st.minute) < (18, 21):
                        errors.append(f"cities-2027.json {c.get('city')} starts before 18:21 IST")
                    if c.get("city") == "Kolkata" and not c.get("mar21_pradosh", "").startswith("6:21 PM IST"):
                        errors.append("cities-2027.json Kolkata must start at 6:21 PM IST")

    if "wa.me/?text=" not in idx_txt or "@media print" not in idx_txt or 'id="ics-btn"' not in idx_txt:
        errors.append("index.html missing WhatsApp share, @media print, or .ics button")
    for bad_pdf in ("jspdf", "html2pdf", "pdfmake"):
        if bad_pdf in idx_txt.lower():
            errors.append(f"index.html must not load heavy PDF library {bad_pdf}")

    cal20_txt = open(os.path.join(ROOT, "blog", "holi-calendar-2026-2046", "index.html"), "r", encoding="utf-8").read()
    for lp_marker in ("12/2/2023-JCA", "4418-F(P2)", "44027", "4611/Protocol", "19063", "705/", "March 26, 2027"):
        if lp_marker not in cal20_txt:
            errors.append(f"holi-calendar-2026-2046 missing Leave Planner marker {lp_marker!r}")

    emb_txt = open(os.path.join(ROOT, "embed", "holi-2027-widget.html"), "r", encoding="utf-8").read()
    if "best holi" in emb_txt.lower() or "HoliKabHai" not in emb_txt:
        errors.append("embed/holi-2027-widget.html must use plain branded HoliKabHai attribution")

    for w_iso, w_wd in [("2027-03-20", "Saturday"), ("2027-03-28", "Sunday"), ("2027-03-14", "Sunday"), ("2027-04-04", "Sunday")]:
        if _dt.date.fromisoformat(w_iso).strftime("%A") != w_wd:
            errors.append(f"DST/leave weekday mismatch {w_iso}")

    if errors:
        print("SEO VERIFICATION FAILED:")
        for e in errors:
            print("  -", e)
        return 1

    print("OK: ALL SEO OVERHAUL CHECKS PASSED.")
    print(f"  EN <title> ({len(en_title)} chars): {en_title}")
    print(f"  EN meta desc ({len(en_desc)} chars): {en_desc}")
    print(f"  HI <title> ({len(hi_t)} chars): {hi_t}")
    print(f"  Static JSON-LD blocks on index.html: {len(schema_tags)} (Event omitted: {not author.get('march_22_23_audit_verified', False)})")
    print(f"  Precomputed cities: {len(cities)} | State pages: {len(states)} | Sitemap URLs: {len(locs)}")
    for w in warnings:
        print(f"  WARNING: {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
