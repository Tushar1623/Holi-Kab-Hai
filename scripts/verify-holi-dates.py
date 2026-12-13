#!/usr/bin/env python3
"""
Automated Holi date & weekday verification for CI and local pre-deploy checks.
Exit 1 and print file:line: message on any failure.
"""
import datetime
import html as html_mod
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, SCRIPT_DIR)
import sync_holi_calendar as syncer

SKIP_DIRS = {".git", "node_modules", "scripts", "__pycache__"}
SCAN_EXTS = {".html", ".md", ".js"}

WEEKDAYS_FULL = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
}
WEEKDAYS_SHORT = {
    "mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6,
}
MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
    "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
}

WKD_PAT = r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun)"
MON_PAT = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)"

TIME_TAG_RE = re.compile(r'<time\s+datetime="(\d{4}-\d{2}-\d{2})"[^>]*>(.*?)</time>', re.IGNORECASE | re.DOTALL)
PROSE_DATE_RE = re.compile(rf"(?<![–\-])\b({WKD_PAT}),\s+({MON_PAT})\s+(\d{{1,2}}),\s+(20\d{{2}})\b", re.IGNORECASE)
YEARLESS_WKD_MON_RE = re.compile(rf"(?<![–\-])\b({WKD_PAT}),\s+({MON_PAT})\s+(\d{{1,2}})\b(?!,\s*20\d{{2}})", re.IGNORECASE)
YEARLESS_MON_WKD_RE = re.compile(rf"\b({MON_PAT})\s+(\d{{1,2}}),\s+({WKD_PAT})\b", re.IGNORECASE)
LEGACY_RE = re.compile(r"hd\s*:\s*'|label\s*:\s*'|HOLI_SCHEDULE\s*=\s*\[")


def wkd_index(token: str) -> int:
    k = token.lower()
    return WEEKDAYS_FULL.get(k, WEEKDAYS_SHORT.get(k, -1))


def iter_files():
    for dp, dn, fns in os.walk(ROOT):
        dn[:] = sorted(d for d in dn if d not in SKIP_DIRS)
        for fn in sorted(fns):
            if os.path.splitext(fn)[1].lower() in SCAN_EXTS:
                yield os.path.join(dp, fn)


def check_calendar_and_canaries(errors: list[str]) -> None:
    try:
        data = syncer.load_and_validate()
    except Exception as e:
        errors.append(f"data/holi-calendar.json:1: {e}")
        return

    by_year = {r["year"]: r for r in data}
    canaries = {
        2027: ("2027-03-21", "2027-03-22"),
        2028: ("2028-03-10", "2028-03-11"),
        2030: ("2030-03-19", "2030-03-20"),
    }
    for y, (exp_hd, exp_rw) in canaries.items():
        row = by_year.get(y)
        if not row or row["holikaDahan"] != exp_hd or row["rangwaliHoli"] != exp_rw:
            errors.append(f"data/holi-calendar.json:1: Canary {y} failed (got {row}, expected {exp_hd}/{exp_rw})")

    # Drift check
    new_js = syncer.generate_js(data)
    if not os.path.exists(syncer.JS_PATH):
        errors.append("assets/holi-calendar.js:1: Missing generated file")
    else:
        with open(syncer.JS_PATH, "r", encoding="utf-8", newline="") as f:
            if f.read() != new_js:
                errors.append("assets/holi-calendar.js:1: Out of sync with data/holi-calendar.json")

    with open(syncer.INDEX_PATH, "r", encoding="utf-8", newline="") as f:
        orig_html = f.read()
    nl = "\r\n" if "\r\n" in orig_html else "\n"
    new_html = syncer.replace_block(orig_html, "<!-- HOLI-HERO:START -->", "<!-- HOLI-HERO:END -->", syncer.generate_hero_html(data, nl), nl)
    new_html = syncer.replace_block(new_html, "<!-- HOLI-TABLE:START -->", "<!-- HOLI-TABLE:END -->", syncer.generate_table_html(data, nl), nl)
    if orig_html != new_html:
        errors.append("index.html:1: HOLI-HERO or HOLI-TABLE out of sync with data/holi-calendar.json")


def check_time_tags(rel: str, text: str, errors: list[str]) -> None:
    for m in TIME_TAG_RE.finditer(text):
        iso_s = m.group(1)
        inner = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        lineno = text.count("\n", 0, m.start()) + 1
        try:
            d = datetime.date.fromisoformat(iso_s)
        except ValueError:
            errors.append(f"{rel}:{lineno}: Invalid ISO date in <time datetime=\"{iso_s}\">")
            continue

        for wm in re.finditer(rf"\b({WKD_PAT})\b", inner, re.IGNORECASE):
            if wkd_index(wm.group(1)) != d.weekday():
                errors.append(
                    f"{rel}:{lineno}: <time datetime=\"{iso_s}\"> ({d.strftime('%a')}) has mismatched weekday '{wm.group(1)}' in '{inner}'"
                )
        for mm in re.finditer(rf"\b({MON_PAT})\s+(\d{{1,2}})\b", inner, re.IGNORECASE):
            mon_num = MONTHS[mm.group(1).lower()]
            day_num = int(mm.group(2))
            if mon_num != d.month or day_num != d.day:
                errors.append(
                    f"{rel}:{lineno}: <time datetime=\"{iso_s}\"> has mismatched month/day '{mm.group(0)}' in '{inner}'"
                )


def check_prose_and_legacy(rel: str, text: str, errors: list[str]) -> None:
    for lineno, line in enumerate(text.splitlines(), 1):
        if LEGACY_RE.search(line):
            errors.append(f"{rel}:{lineno}: Legacy hardcoded schedule pattern found: {line.strip()[:100]}")

        for m in PROSE_DATE_RE.finditer(line):
            wkd_s, mon_s, day_s, yr_s = m.groups()
            try:
                d = datetime.date(int(yr_s), MONTHS[mon_s.lower()], int(day_s))
            except ValueError:
                errors.append(f"{rel}:{lineno}: Invalid calendar date '{m.group(0)}'")
                continue
            if wkd_index(wkd_s) != d.weekday():
                errors.append(f"{rel}:{lineno}: Wrong weekday in '{m.group(0)}' (real weekday is {d.strftime('%A')})")

        # Year-less weekday+month forms inside JS/JSON-LD or lines with a nearby 20xx year (excluding ISO dates)
        year_matches = list(re.finditer(r"(?<!-)\b(20\d{2})\b(?!-\d{2})", line))
        if year_matches and not PROSE_DATE_RE.search(line):
            def nearest_year(pos: int) -> int:
                return int(min(year_matches, key=lambda ym: abs(ym.start() - pos)).group(1))

            for m in YEARLESS_WKD_MON_RE.finditer(line):
                wkd_s, mon_s, day_s = m.groups()
                yr = nearest_year(m.start())
                try:
                    d = datetime.date(yr, MONTHS[mon_s.lower()], int(day_s))
                    if wkd_index(wkd_s) != d.weekday():
                        errors.append(f"{rel}:{lineno}: Wrong weekday in '{m.group(0)}' for {yr} (real weekday is {d.strftime('%A')})")
                except ValueError:
                    pass
            for m in YEARLESS_MON_WKD_RE.finditer(line):
                mon_s, day_s, wkd_s = m.groups()
                yr = nearest_year(m.start())
                try:
                    d = datetime.date(yr, MONTHS[mon_s.lower()], int(day_s))
                    if wkd_index(wkd_s) != d.weekday():
                        errors.append(f"{rel}:{lineno}: Wrong weekday in '{m.group(0)}' for {yr} (real weekday is {d.strftime('%A')})")
                except ValueError:
                    pass

        # Flag "Holi YYYY" paired with a different year's ISO date in the same single-line heading/card/JSON-LD string
        hm = re.search(r"\bHoli\s+(20\d{2})\b", line)
        if hm and ("dcard" in line or '"@type":"Question"' in line or re.search(r"<h[1-6][^>]*>", line)):
            hy = hm.group(1)
            for dm in re.finditer(r"\b(20\d{2})-\d{2}-\d{2}\b", line):
                if dm.group(1) != hy:
                    errors.append(f"{rel}:{lineno}: 'Holi {hy}' paired with date from {dm.group(1)}")


def main() -> int:
    errors: list[str] = []
    check_calendar_and_canaries(errors)

    for fp in iter_files():
        rel = os.path.relpath(fp, ROOT)
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        if rel.endswith(".html"):
            check_time_tags(rel, text, errors)
        check_prose_and_legacy(rel, text, errors)

    if errors:
        print(f"FAIL: {len(errors)} Holi date verification issue(s) found:")
        for err in errors:
            print(f"  {err}")
        return 1

    print("OK: All Holi dates, weekdays, and generated calendar artifacts verified (0 issues).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
