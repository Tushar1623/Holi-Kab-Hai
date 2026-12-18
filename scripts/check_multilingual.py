#!/usr/bin/env python3
"""
Verify multilingual hubs, language switchers, reciprocal hreflang clusters,
Hinglish guide isolation (lang="en-IN", outside hreflang), and 2027 weekdays.
Pure Python stdlib only.
"""
import datetime
import html as html_lib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://holikabhai.co.in"


def url_to_file(url_path: str) -> Path:
    rel = url_path.replace(BASE_URL, "").lstrip("/")
    if not rel:
        return ROOT / "index.html"
    p = ROOT / rel
    return p if p.is_file() else p / "index.html"


def parse_meta(path: Path) -> dict:
    txt = path.read_text(encoding="utf-8", errors="ignore")
    ml = re.search(r'<html[^>]*lang="([^"]+)"', txt, re.I)
    mt = re.search(r"<title>(.*?)</title>", txt, re.S | re.I)
    mh = re.search(r"<h1[^>]*>(.*?)</h1>", txt, re.S | re.I)
    mc = re.search(r'<link[^>]*rel="canonical"[^>]*href="([^"]*)"', txt, re.I)
    hls = dict(re.findall(r'<link[^>]*rel="alternate"[^>]*hreflang="([^"]+)"[^>]*href="([^"]+)"', txt, re.I))
    return {
        "txt": txt,
        "lang": ml.group(1) if ml else "",
        "title": html_lib.unescape(mt.group(1)).strip() if mt else "",
        "h1": html_lib.unescape(re.sub(r"<[^>]+>", "", mh.group(1))).strip() if mh else "",
        "canonical": mc.group(1) if mc else "",
        "hreflangs": hls,
    }


def main() -> int:
    errors = []

    # 1. Datetime weekday assertions
    assert datetime.date(2027, 3, 21).strftime("%A") == "Sunday"
    assert datetime.date(2027, 3, 22).strftime("%A") == "Monday"
    assert datetime.date(2027, 3, 23).strftime("%A") == "Tuesday"

    # 2. Expected <html lang>
    expected_langs = {
        "index.html": "en-IN",
        "hi/index.html": "hi",
        "bn/index.html": "bn",
        "hi/holi-kab-hai-2027/index.html": "hi",
        "blog/2027-mein-holi-kab-hai/index.html": "en-IN",
    }
    pages = {}
    for rel, exp_lang in expected_langs.items():
        p = ROOT / rel
        if not p.is_file():
            errors.append(f"Missing required page: {rel}")
            continue
        info = parse_meta(p)
        pages[rel] = info
        if info["lang"] != exp_lang:
            errors.append(f"{rel}: expected lang={exp_lang!r}, got {info['lang']!r}")

    # 3. Language switcher links on /, /hi/, /bn/, /hi/holi-kab-hai-2027/
    for rel in ("index.html", "hi/index.html", "bn/index.html", "hi/holi-kab-hai-2027/index.html"):
        info = pages.get(rel)
        if not info:
            continue
        txt = info["txt"]
        if "/mr/" in txt or "/gu/" in txt or "hi-Latn" in txt:
            errors.append(f"{rel}: contains forbidden /mr/, /gu/, or hi-Latn reference")
        m_nav = re.search(r"<nav\b[^>]*>(.*?)</nav>", txt, re.S | re.I)
        if m_nav:
            for href in re.findall(r'<a[^>]*href="([^"]+)"', m_nav.group(1), re.I):
                if href.startswith("#") or href.startswith("javascript:"):
                    errors.append(f"{rel}: nav uses non-page href {href!r}")
                elif href.startswith("/"):
                    target = url_to_file(href.split("#")[0])
                    if not target.is_file():
                        errors.append(f"{rel}: nav link {href!r} missing built file {target}")

    # 4. Homepage hreflang cluster (/, /hi/, /bn/) reciprocal + x-default
    expected_cluster = {
        "en": f"{BASE_URL}/",
        "hi": f"{BASE_URL}/hi/",
        "bn": f"{BASE_URL}/bn/",
        "x-default": f"{BASE_URL}/",
    }
    for rel in ("index.html", "hi/index.html", "bn/index.html"):
        hls = pages[rel]["hreflangs"]
        if hls != expected_cluster:
            errors.append(f"{rel}: hreflang cluster mismatch: {hls} != {expected_cluster}")

    # 5. Hinglish guide excluded from all hreflang clusters
    hinglish_info = pages.get("blog/2027-mein-holi-kab-hai/index.html")
    if hinglish_info:
        if hinglish_info["hreflangs"]:
            errors.append(f"Hinglish guide must have no hreflang tags, got {hinglish_info['hreflangs']}")
        if "hi-Latn" in hinglish_info["txt"]:
            errors.append("Hinglish guide must never use hi-Latn")

    # 6. /hi/index.html vs /hi/holi-kab-hai-2027/index.html distinctness & links
    hi_hub = pages.get("hi/index.html")
    hi_spoke = pages.get("hi/holi-kab-hai-2027/index.html")
    if hi_hub and hi_spoke:
        if "/hi/holi-kab-hai-2027/" not in hi_hub["txt"]:
            errors.append("/hi/index.html missing link to /hi/holi-kab-hai-2027/")
        if "/blog/2027-mein-holi-kab-hai/" not in hi_hub["txt"]:
            errors.append("/hi/index.html missing link to /blog/2027-mein-holi-kab-hai/")
        if hi_hub["title"] == hi_spoke["title"]:
            errors.append("/hi/index.html and /hi/holi-kab-hai-2027/ share identical <title>")
        if hi_hub["h1"] == hi_spoke["h1"]:
            errors.append("/hi/index.html and /hi/holi-kab-hai-2027/ share identical <h1>")

    # 7. Muhurat regression guard: all 14 cities >= 18:21 IST on 2027-03-21 (Kolkata starts 6:21 PM IST)
    idx_txt = pages["index.html"]["txt"]
    m_cd = re.search(r'<script[^>]*id="city-timings-data"[^>]*>(.*?)</script>', idx_txt, re.S | re.I)
    if not m_cd:
        errors.append("index.html missing #city-timings-data JSON")
    else:
        cities = json.loads(m_cd.group(1))
        if len(cities) != 14:
            errors.append(f"Expected 14 cities in #city-timings-data, got {len(cities)}")
        for c in cities:
            pr = c.get("mar21_pradosh", "")
            m_st = re.match(r"(\d{1,2}:\d{2}\s+[AP]M)\s+IST", pr)
            if not m_st:
                errors.append(f"City {c.get('city')} unparseable mar21_pradosh: {pr!r}")
                continue
            dt_st = datetime.datetime.strptime(m_st.group(1), "%I:%M %p")
            if (dt_st.hour, dt_st.minute) < (18, 21):
                errors.append(f"City {c.get('city')} mar21_pradosh starts before 6:21 PM IST: {pr}")
            if c.get("city") == "Kolkata" and not pr.startswith("6:21 PM IST"):
                errors.append(f"Kolkata mar21_pradosh must start at 6:21 PM IST, got {pr!r}")

    # 7b. Verify data/holi-2027.json has no stale 5:47 PM or pre-18:21 city start
    h27_path = ROOT / "data" / "holi-2027.json"
    if not h27_path.is_file():
        errors.append("Missing data/holi-2027.json")
    else:
        h27_txt = h27_path.read_text(encoding="utf-8")
        h27 = json.loads(h27_txt)
        if "5:47 PM" in h27_txt:
            errors.append("data/holi-2027.json contains stale 5:47 PM time")
        for c in h27.get("cities", []):
            pr = c.get("mar21_pradosh", "")
            m_st = re.match(r"(\d{1,2}:\d{2}\s+[AP]M)\s+IST", pr)
            if m_st:
                dt_st = datetime.datetime.strptime(m_st.group(1), "%I:%M %p")
                if (dt_st.hour, dt_st.minute) < (18, 21):
                    errors.append(f"data/holi-2027.json {c.get('city')} starts before 18:21 IST: {pr}")

    # 8. Sitemap URLs exist on disk & include Hinglish guide
    sm = ET.parse(ROOT / "sitemap.xml")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text.strip() for el in sm.findall(".//sm:loc", ns) if el.text]
    if f"{BASE_URL}/blog/2027-mein-holi-kab-hai/" not in locs:
        errors.append("Hinglish guide /blog/2027-mein-holi-kab-hai/ missing from sitemap.xml")
    for loc in locs:
        fp = url_to_file(loc)
        if not fp.is_file():
            errors.append(f"Sitemap URL missing on disk: {loc} -> {fp}")

    if errors:
        print("MULTILINGUAL CHECK FAILED:")
        for e in errors:
            print("  -", e)
        return 1

    print(f"OK: ALL MULTILINGUAL & HINGLISH CHECKS PASSED ({len(locs)} sitemap URLs).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
