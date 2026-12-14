"""Pure-Python verification script for the 6 programmatic state Holi 2027 pages."""

from __future__ import annotations

import html as html_lib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import astronomy

ROOT = os.path.dirname(SCRIPT_DIR)
STATES_DATA_PATH = os.path.join(ROOT, "data", "states_holi_2027.json")
BASE_URL = "https://holikabhai.co.in"


def strip_tags(raw_html: str) -> str:
    text = re.sub(r"<script\b[^>]*>.*?</script>", " ", raw_html, flags=re.S | re.I)
    text = re.sub(r"<style\b[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return html_lib.unescape(re.sub(r"\s+", " ", text)).strip()


def main() -> int:
    errors: list[str] = []

    try:
        astronomy.verify_2027_weekdays()
    except Exception as exc:
        errors.append(f"Weekday check failed: {exc}")

    # Confirm no duplicate West Bengal page exists
    dup_wb_path = os.path.join(ROOT, "blog", "holi-2027-date-west-bengal", "index.html")
    if os.path.exists(dup_wb_path):
        errors.append(f"Duplicate West Bengal page exists: {dup_wb_path}")

    with open(STATES_DATA_PATH, "r", encoding="utf-8") as f:
        states = json.load(f)

    if len(states) != 6:
        errors.append(f"Expected 6 states in dataset, found {len(states)}")

    # Parse sitemap.xml
    sitemap_path = os.path.join(ROOT, "sitemap.xml")
    tree = ET.parse(sitemap_path)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text.strip() for el in tree.getroot().findall("sm:url/sm:loc", ns) if el.text]
    if len(locs) != len(set(locs)):
        errors.append("Duplicate URLs found in sitemap.xml")
    loc_set = set(locs)

    index_html = open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8").read()
    blog_index_html = open(os.path.join(ROOT, "blog", "index.html"), "r", encoding="utf-8").read()

    for s in states:
        slug = s["slug"]
        page_path = os.path.join(ROOT, "blog", slug, "index.html")
        if not os.path.isfile(page_path):
            errors.append(f"Missing generated state page: {page_path}")
            continue

        content = open(page_path, "r", encoding="utf-8").read()

        # Title and meta description lengths
        if len(s["title"]) >= 60:
            errors.append(f"{slug}: title length {len(s['title'])} >= 60")
        if len(s["meta_description"]) >= 155:
            errors.append(f"{slug}: meta_description length {len(s['meta_description'])} >= 155")

        # Coordinates check
        coords = f"{s['lat']:.4f}° N, {s['lon']:.4f}° E"
        if coords not in content:
            errors.append(f"{slug}: missing coordinates {coords}")

        # Astronomy check
        timings = astronomy.compute_state_holi_2027_timings(s["lat"], s["lon"])
        for key in ("holika_dahan", "rangwali_holi"):
            t = timings[key]
            for field in ("sunrise", "sunset", "rahu_kaal", "pradosh_kaal"):
                if t[field] not in content:
                    errors.append(f"{slug}: missing {key}.{field} ({t[field]})")

        # Gazette disclaimer check
        if "Subject to official state gazette confirmation for 2027" not in content:
            errors.append(f"{slug}: missing unverified holiday status disclaimer")

        # JSON-LD FAQPage & BreadcrumbList check
        ld_blocks = re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', content, flags=re.S
        )
        found_types = set()
        for blk in ld_blocks:
            try:
                parsed = json.loads(blk)
                if isinstance(parsed, dict) and "@type" in parsed:
                    found_types.add(parsed["@type"])
            except json.JSONDecodeError as exc:
                errors.append(f"{slug}: invalid JSON-LD: {exc}")
        for req_type in ("FAQPage", "BreadcrumbList"):
            if req_type not in found_types:
                errors.append(f"{slug}: missing JSON-LD @type={req_type}")

        # Word count >= 300 in article
        art_match = re.search(r'<article class="card">(.*?)</article>', content, flags=re.S)
        if not art_match:
            errors.append(f"{slug}: missing <article class=\"card\">")
        else:
            words = strip_tags(art_match.group(1)).split()
            if len(words) < 300:
                errors.append(f"{slug}: article word count {len(words)} < 300")

        # Internal link resolution on state page
        for href in re.findall(r'href="(/[^"]*)"', content):
            rel_path = href.lstrip("/")
            if not rel_path:
                target = os.path.join(ROOT, "index.html")
            elif rel_path.endswith("/"):
                target = os.path.join(ROOT, rel_path, "index.html")
            else:
                target = os.path.join(ROOT, rel_path)
            if not os.path.exists(target):
                errors.append(f"{slug}: broken internal link {href}")

        # Homepage, blog index, and sitemap checks
        expected_href = f"/blog/{slug}/"
        if f'href="{expected_href}">{s["link_text"]}</a>' not in index_html:
            errors.append(f"index.html: missing exact-match link for {slug} ({s['link_text']})")
        if expected_href not in blog_index_html:
            errors.append(f"blog/index.html: missing link {expected_href}")
        if f"{BASE_URL}{expected_href}" not in loc_set:
            errors.append(f"sitemap.xml: missing {BASE_URL}{expected_href}")

    if errors:
        print("REGIONAL PAGE CHECK FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"OK: All {len(states)} state pages, astronomy values, JSON-LD, links, and sitemap verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
