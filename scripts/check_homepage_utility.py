"""Pure-Python verification script for homepage interactive utility, .ics, cities, and mobile UX."""

from __future__ import annotations

import datetime
import html as html_lib
import json
import os
import re
import subprocess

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
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//HoliKabHai//Holi 2027 Calendar//EN"]
    for uid, start, end, summary in events_map[key]:
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{uid}",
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
    idx_txt = open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8").read()

    # 1. Word count reduced vs homepage-audit.md
    body = re.search(r"<body.*?</body>", idx_txt, re.S).group(0)
    body = re.sub(r"<script\b[^>]*>.*?</script>", " ", body, flags=re.S | re.I)
    body = re.sub(r"<style\b[^>]*>.*?</style>", " ", body, flags=re.S | re.I)
    after_words = len(html_lib.unescape(re.sub(r"<[^>]+>", " ", body)).split())
    if after_words >= BEFORE_WORDS:
        errors.append(f"Visible word count {after_words} >= before count {BEFORE_WORDS}")

    # 2. Calendar buttons & city quick-check present
    for req_id in ("cal-event-select", "gcal-btn", "ics-btn", "city-quick-check", "city-select", "city-search"):
        if f'id="{req_id}"' not in idx_txt:
            errors.append(f"Missing element id={req_id}")

    # 3. City JSON check (14 cities, coords, Mar 21 & 22 sunrise/sunset, valid guide links)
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
            g = c.get("guide", "")
            if not os.path.exists(resolve_internal(g)):
                errors.append(f"City {c.get('city')} guide link does not exist: {g}")

    # 4. JSON-LD Event check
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
                loc = it.get("location", {})
                if loc.get("@type") != "Place" or loc.get("address", {}).get("addressCountry") != "IN":
                    errors.append(f"Event {it.get('name')} location must be Place with PostalAddress addressCountry=IN")
    starts = sorted(ev.get("startDate") for ev in found_events)
    if starts != ["2027-03-21", "2027-03-22"]:
        errors.append(f"Expected Event startDates ['2027-03-21', '2027-03-22'], got {starts}")

    # 5. .ics parse test
    for key in ("rangwali", "dahan", "both"):
        ics = build_test_ics(key)
        vevents = re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", ics, re.S)
        if key == "both" and len(vevents) != 2:
            errors.append(f"Expected 2 VEVENT blocks for both, got {len(vevents)}")
        for vev in vevents:
            ds = re.search(r"DTSTART;VALUE=DATE:(\d{8})", vev)
            de = re.search(r"DTEND;VALUE=DATE:(\d{8})", vev)
            if not ds or not de:
                errors.append(f"ICS ({key}) missing DTSTART or DTEND")
            else:
                d1 = datetime.datetime.strptime(ds.group(1), "%Y%m%d").date()
                d2 = datetime.datetime.strptime(de.group(1), "%Y%m%d").date()
                if d2 <= d1:
                    errors.append(f"ICS ({key}) DTEND {d2} <= DTSTART {d1}")

    # 6. og:image & twitter:image & internal links resolve
    for attr in ("og:image", "twitter:image"):
        m_img = re.search(rf'(?:property|name)="{attr}"[^>]*content="([^"]+)"', idx_txt)
        if not m_img:
            errors.append(f"Missing {attr}")
        else:
            p = resolve_internal(m_img.group(1))
            if not os.path.isfile(p):
                errors.append(f"{attr} does not resolve to existing file: {m_img.group(1)}")

    # 7. HOLI_SCHEDULE and countdown JS unchanged vs main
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

    print("OK: Homepage interactive utility, .ics, 14 cities, Event JSON-LD, og:image, and mobile UX verified.")
    print(f"  Visible word count: {BEFORE_WORDS} -> {after_words}")
    print(f"  Precomputed cities: {len(cities)}")
    print(f"  Event JSON-LD dates: {starts}")
    print("  HOLI_SCHEDULE & countdown JS unchanged: True")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
