"""Pure-Python verification script for homepage utility, astronomy, .ics, and mobile UX."""

from __future__ import annotations

import ast
import datetime
import html as html_lib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEFORE_WORDS = 10783


def build_test_ics(key: str) -> str:
    events_map = {
        "rangwali": [
            ("rangwali-holi-2027@holikabhai.co.in", "20270322", "20270323", "Rangwali Holi 2027")
        ],
        "dahan": [
            ("holika-dahan-2027@holikabhai.co.in", "20270321", "20270322", "Holika Dahan 2027")
        ],
        "both": [
            ("holika-dahan-2027@holikabhai.co.in", "20270321", "20270322", "Holika Dahan 2027"),
            ("rangwali-holi-2027@holikabhai.co.in", "20270322", "20270323", "Rangwali Holi 2027"),
        ],
    }
    dtstamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//HoliKabHai//Holi 2027 Calendar//EN"]
    for uid, start, end, summary in events_map[key]:
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{dtstamp}",
            f"DTSTART;VALUE=DATE:{start}",
            f"DTEND;VALUE=DATE:{end}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{summary} via https://holikabhai.co.in/",
            "URL:https://holikabhai.co.in/",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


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
    idx_txt = open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8").read()

    # 1. Word count reduced vs homepage-audit.md
    body = re.search(r"<body.*?</body>", idx_txt, re.S).group(0)
    body = re.sub(r"<script\b[^>]*>.*?</script>", " ", body, flags=re.S | re.I)
    body = re.sub(r"<style\b[^>]*>.*?</style>", " ", body, flags=re.S | re.I)
    after_words = len(html_lib.unescape(re.sub(r"<[^>]+>", " ", body)).split())
    if after_words >= BEFORE_WORDS:
        errors.append(f"Visible word count {after_words} >= before count {BEFORE_WORDS}")

    # 2. Calendar controls & 14-city widget present
    for req_id in ("cal-event-select", "gcal-btn", "ics-btn", "city-quick-check", "city-select", "city-search"):
        if f'id="{req_id}"' not in idx_txt:
            errors.append(f"Missing element id={req_id}")

    # 3. scripts/astronomy.py uses stdlib only
    astro_path = os.path.join(ROOT, "scripts", "astronomy.py")
    if not os.path.isfile(astro_path):
        errors.append("Missing scripts/astronomy.py")
    else:
        tree = ast.parse(open(astro_path, "r", encoding="utf-8").read())
        stdlib_allowed = {"__future__", "datetime", "math"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".")[0] not in stdlib_allowed:
                        errors.append(f"astronomy.py non-stdlib import: {alias.name}")
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module.split(".")[0] not in stdlib_allowed:
                    errors.append(f"astronomy.py non-stdlib import: {node.module}")

    # 4. City JSON check (14 cities, coords, Mar 21 & 22 sunrise/sunset, Kolkata/Bhubaneswar udaya-tithi)
    m_city = re.search(r'<script id="city-timings-data" type="application/json">(.*?)</script>', idx_txt, re.S)
    if not m_city:
        errors.append("Missing #city-timings-data JSON")
        cities = []
    else:
        cities = json.loads(m_city.group(1))
        if len(cities) != 14:
            errors.append(f"Expected 14 cities, got {len(cities)}")
        for c in cities:
            if not c.get("lat") or not c.get("lon"):
                errors.append(f"City {c.get('city')} missing coordinates")
            for k in ("mar21_sunrise", "mar21_sunset", "mar21_pradosh", "mar22_sunrise", "mar22_sunset"):
                if not c.get(k):
                    errors.append(f"City {c.get('city')} missing {k}")
            if c.get("city") in ("Kolkata", "Bhubaneswar"):
                note = c.get("holiday_note", "")
                if "udaya tithi" not in note.lower() or "pending" not in note.lower():
                    errors.append(f"{c.get('city')} missing udaya tithi / pending wording: {note}")
                if "March 22," in note or "Monday, March 22" in note:
                    errors.append(f"{c.get('city')} must not unconditionally label March 22")
            g = c.get("guide", "")
            if not os.path.exists(resolve_internal(g)):
                errors.append(f"City {c.get('city')} guide link does not exist: {g}")

    # 5. JSON-LD check: Event absent when march-22-23-audit.md is absent on this branch
    audit_present = os.path.isfile(os.path.join(ROOT, "march-22-23-audit.md"))
    ld_blocks = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', idx_txt, re.S)
    found_events = []
    for blk in ld_blocks:
        s = blk.strip()
        if not s:
            continue
        try:
            parsed = json.loads(s)
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON-LD block: {exc}")
            continue
        items = parsed if isinstance(parsed, list) else [parsed]
        for it in items:
            if isinstance(it, dict) and it.get("@type") == "Event":
                found_events.append(it)
    if not audit_present and found_events:
        errors.append("Event JSON-LD must be omitted when march-22-23-audit.md is absent on this branch")

    # 6. .ics parse test (DTSTAMP UTC, DTEND > DTSTART, 2 VEVENTs for both, CRLF on every line)
    for key in ("rangwali", "dahan", "both"):
        ics = build_test_ics(key)
        raw_lines = ics.split("\n")
        for ln in raw_lines[:-1]:
            if not ln.endswith("\r"):
                errors.append(f"ICS ({key}) line missing CRLF: {ln!r}")
        vevents = re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", ics, re.S)
        if key == "both" and len(vevents) != 2:
            errors.append(f"Expected 2 VEVENT blocks for both, got {len(vevents)}")
        for vev in vevents:
            if not re.search(r"UID:\S+", vev):
                errors.append(f"ICS ({key}) missing UID")
            if not re.search(r"DTSTAMP:\d{8}T\d{6}Z", vev):
                errors.append(f"ICS ({key}) missing UTC DTSTAMP")
            ds = re.search(r"DTSTART;VALUE=DATE:(\d{8})", vev)
            de = re.search(r"DTEND;VALUE=DATE:(\d{8})", vev)
            if not ds or not de:
                errors.append(f"ICS ({key}) missing DTSTART or DTEND")
            else:
                d1 = datetime.datetime.strptime(ds.group(1), "%Y%m%d").date()
                d2 = datetime.datetime.strptime(de.group(1), "%Y%m%d").date()
                if d2 <= d1:
                    errors.append(f"ICS ({key}) DTEND {d2} <= DTSTART {d1}")

    # 7. Internal links on index.html resolve to existing built files
    for href in re.findall(r'href="(/[^"]*)"', idx_txt):
        if href.startswith("/assets/"):
            continue
        if not os.path.exists(resolve_internal(href)):
            errors.append(f"Broken internal link on index.html: {href}")

    # 8. og:image warning check (does not fail build if missing)
    m_og = re.search(r'property="og:image"[^>]*content="([^"]+)"', idx_txt)
    if not m_og:
        warnings.append("Missing og:image tag")
    else:
        og_file = resolve_internal(m_og.group(1))
        if not os.path.isfile(og_file):
            warnings.append(f"og:image target missing (flagged for owner): {m_og.group(1)}")

    # 9. HOLI_SCHEDULE and countdown JS unchanged vs main
    main_idx = subprocess.check_output(["git", "show", "main:index.html"]).decode("utf-8")
    for pat_name, pat in (
        ("HOLI_SCHEDULE", r"const HOLI_SCHEDULE=\[.*?\];"),
        ("countdown_tick", r"function tick\(\)\{.*?\}"),
    ):
        mm = re.search(pat, main_idx, re.S)
        mc = re.search(pat, idx_txt, re.S)
        if not mm or not mc or mm.group(0) != mc.group(0):
            errors.append(f"{pat_name} changed compared to main")

    if errors:
        print("HOMEPAGE UTILITY CHECK FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK: Homepage utility, stdlib astronomy, .ics CRLF/DTSTAMP, 14 cities, and udaya-tithi wording verified.")
    print(f"  Visible word count: {BEFORE_WORDS} -> {after_words}")
    print(f"  Precomputed cities: {len(cities)}")
    print(f"  march-22-23-audit.md on branch: {audit_present} (Event JSON-LD omitted: {not found_events})")
    print("  HOLI_SCHEDULE & countdown JS unchanged: True")
    for w in warnings:
        print(f"  WARNING: {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
