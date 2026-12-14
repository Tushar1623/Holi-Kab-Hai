#!/usr/bin/env python3
"""
Reads data/holi-calendar.json, validates it, and generates:
  1. assets/holi-calendar.js
  2. Static fallback HTML between <!-- HOLI-HERO:START/END --> and
     <!-- HOLI-TABLE:START/END --> in index.html (preserving CRLF).

Usage:
  python scripts/sync_holi_calendar.py          # write generated files
  python scripts/sync_holi_calendar.py --check  # verify no drift (CI)
"""
import argparse
import calendar
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "data", "holi-calendar.json")
JS_PATH = os.path.join(ROOT, "assets", "holi-calendar.js")
INDEX_PATH = os.path.join(ROOT, "index.html")


def load_and_validate():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list) or not data:
        raise ValueError("data/holi-calendar.json must be a non-empty array")
    seen_years = set()
    for i, row in enumerate(data):
        y = row.get("year")
        hd_s = row.get("holikaDahan")
        rw_s = row.get("rangwaliHoli")
        status = row.get("status")
        if not isinstance(y, int) or y in seen_years:
            raise ValueError(f"Row {i}: invalid or duplicate year {y!r}")
        seen_years.add(y)
        hd = datetime.date.fromisoformat(hd_s)
        rw = datetime.date.fromisoformat(rw_s)
        if hd.year != y or rw.year != y:
            raise ValueError(f"Year {y}: ISO dates {hd_s}/{rw_s} do not match year")
        if rw != hd + datetime.timedelta(days=1):
            raise ValueError(f"Year {y}: rangwaliHoli ({rw_s}) != holikaDahan ({hd_s}) + 1 day")
        if status not in ("confirmed", "projected"):
            raise ValueError(f"Year {y}: invalid status {status!r}")
    return data


def fmt_short_day_first(d: datetime.date) -> str:
    # e.g. "Mar 22, Mon"
    return f"{d.strftime('%b')} {d.day}, {d.strftime('%a')}"


def fmt_short_wkd_first(d: datetime.date) -> str:
    # e.g. "Sun, Mar 21"
    return f"{d.strftime('%a')}, {d.strftime('%b')} {d.day}"


def fmt_long_table(d: datetime.date) -> str:
    # e.g. "Sun, March 21, 2027"
    return f"{d.strftime('%a')}, {d.strftime('%B')} {d.day}, {d.year}"


def generate_js(data) -> str:
    years_json = json.dumps(data, indent=2)
    return f"""/* GENERATED from data/holi-calendar.json — DO NOT EDIT DIRECTLY.
 * Edit data/holi-calendar.json then run: python scripts/sync_holi_calendar.py
 */
(function () {{
  "use strict";

  var years = {years_json};

  function parseISO(iso) {{
    var p = String(iso).split("-");
    return new Date(Date.UTC(parseInt(p[0], 10), parseInt(p[1], 10) - 1, parseInt(p[2], 10)));
  }}

  function fmt(iso, opts) {{
    opts = opts || {{}};
    var d = parseISO(iso);
    var locale = opts.locale || "en-IN";
    var fmtOpts = {{ timeZone: "Asia/Kolkata" }};
    if (opts.weekday) fmtOpts.weekday = opts.weekday;
    if (opts.month) fmtOpts.month = opts.month;
    fmtOpts.day = "numeric";
    if (opts.year) fmtOpts.year = "numeric";
    return new Intl.DateTimeFormat(locale, fmtOpts).format(d);
  }}

  function weekday(iso, style, locale) {{
    var d = parseISO(iso);
    return new Intl.DateTimeFormat(locale || "en-IN", {{
      timeZone: "Asia/Kolkata",
      weekday: style || "long"
    }}).format(d);
  }}

  function targetTimestamp(year) {{
    var entry = years.find(function (r) {{ return r.year === year; }});
    if (!entry) return null;
    return entry.rangwaliHoli + "T00:00:00+05:30";
  }}

  function upcoming(now) {{
    var ref = now instanceof Date ? now : new Date();
    var idx = years.findIndex(function (r) {{
      return new Date(r.rangwaliHoli + "T00:00:00+05:30") > ref;
    }});
    if (idx === -1) idx = years.length - 1;
    var next = years[idx];
    var after = idx + 1 < years.length ? years[idx + 1] : null;
    return {{ next: next, after: after }};
  }}

  window.holiCalendar = {{
    years: years,
    parseISO: parseISO,
    fmt: fmt,
    weekday: weekday,
    targetTimestamp: targetTimestamp,
    upcoming: upcoming
  }};
}})();
"""


def generate_hero_html(data, nl: str) -> str:
    # Default static fallback highlights 2027 (next) and 2028 (after)
    nxt = next((r for r in data if r["year"] == 2027), data[0])
    nxt_idx = data.index(nxt)
    aft = data[nxt_idx + 1] if nxt_idx + 1 < len(data) else None

    hd1 = datetime.date.fromisoformat(nxt["holikaDahan"])
    rw1 = datetime.date.fromisoformat(nxt["rangwaliHoli"])
    lines = [
        f'      <div class="dcard prime">',
        f'        <div class="dlabel" id="card-l1">Next Holi (Rangwali)</div>',
        f'        <div class="dyear" id="next-year">{nxt["year"]}</div>',
        f'        <div class="ddate" id="next-date"><time datetime="{nxt["rangwaliHoli"]}">{fmt_short_day_first(rw1)}</time></div>',
        f'        <div class="dsub" id="card-s1">Holika Dahan: <time datetime="{nxt["holikaDahan"]}">{fmt_short_wkd_first(hd1)}</time></div>',
        f'      </div>',
    ]
    if aft:
        hd2 = datetime.date.fromisoformat(aft["holikaDahan"])
        rw2 = datetime.date.fromisoformat(aft["rangwaliHoli"])
        lines += [
            f'      <div class="dcard">',
            f'        <div class="dlabel" id="card-l2">Holi {aft["year"]} Date</div>',
            f'        <div class="dyear" id="after-year">{aft["year"]}</div>',
            f'        <div class="ddate" id="after-date"><time datetime="{aft["rangwaliHoli"]}">{fmt_short_day_first(rw2)}</time></div>',
            f'        <div class="dsub" id="card-s2">Holika Dahan: <time datetime="{aft["holikaDahan"]}">{fmt_short_wkd_first(hd2)}</time></div>',
            f'      </div>',
        ]
    return nl.join(lines)


def generate_table_html(data, nl: str) -> str:
    preview = [r for r in data if 2026 <= r["year"] <= 2030]
    rows = []
    for idx, r in enumerate(preview, 1):
        y = r["year"]
        hd = datetime.date.fromisoformat(r["holikaDahan"])
        rw = datetime.date.fromisoformat(r["rangwaliHoli"])
        is_leap = calendar.isleap(y)
        is_feb29 = hd.month == 2 and hd.day == 29

        tags = []
        if y == 2027:
            tags.append('<span class="tag t-next">Next ↑</span>')
        if r["status"] == "confirmed":
            tags.append('<span class="tag t-conf">Confirmed ✓</span>')
        else:
            tags.append('<span class="tag t-approx">Approx</span>')
        if y == 2026:
            tags.append('<span class="tag" style="background:#e0e0e0;color:#666">Passed</span>')
        if is_leap:
            tags.append('<span class="tag t-leap">Leap Year</span>')
        if is_feb29:
            tags.append('<span class="tag t-leapday">Feb 29 ✦</span>')

        tr_open = '              <tr class="hl">' if y == 2027 else '              <tr>'
        feb29_mark = ' ✦' if is_feb29 else ''
        comment = f"              <!-- ROW {idx}: {y} -->"
        rows.extend([
            comment,
            tr_open,
            f'                <td><span class="ybadge">{y}</span></td>',
            f'                <td class="hdahan"><time datetime="{r["holikaDahan"]}">{fmt_long_table(hd)}</time>{feb29_mark}</td>',
            f'                <td class="hrangwali"><time datetime="{r["rangwaliHoli"]}"><strong>{fmt_long_table(rw)}</strong></time></td>',
            f'                <td>{rw.strftime("%A")}</td>',
            f'                <td>{" ".join(tags)}</td>',
            f'              </tr>',
        ])
    return nl.join(rows)


def replace_block(html: str, start_marker: str, end_marker: str, body: str, nl: str) -> str:
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        re.DOTALL,
    )
    if not pattern.search(html):
        raise ValueError(f"Markers {start_marker} ... {end_marker} not found in index.html")
    indent = "      " if "HERO" in start_marker else "              "
    replacement = f"{start_marker}{nl}{body}{nl}{indent}{end_marker}"
    return pattern.sub(lambda _: replacement, html, count=1)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Verify generated files without writing")
    args = parser.parse_args()

    data = load_and_validate()
    new_js = generate_js(data)

    with open(INDEX_PATH, "r", encoding="utf-8", newline="") as f:
        orig_html = f.read()

    nl = "\r\n" if "\r\n" in orig_html else "\n"
    hero_body = generate_hero_html(data, nl)
    table_body = generate_table_html(data, nl)

    new_html = replace_block(orig_html, "<!-- HOLI-HERO:START -->", "<!-- HOLI-HERO:END -->", hero_body, nl)
    new_html = replace_block(new_html, "<!-- HOLI-TABLE:START -->", "<!-- HOLI-TABLE:END -->", table_body, nl)

    if args.check:
        drift = []
        if not os.path.exists(JS_PATH):
            drift.append("assets/holi-calendar.js is missing")
        else:
            with open(JS_PATH, "r", encoding="utf-8", newline="") as f:
                if f.read() != new_js:
                    drift.append("assets/holi-calendar.js is out of sync with data/holi-calendar.json")
        if orig_html != new_html:
            drift.append("index.html HOLI-HERO or HOLI-TABLE block is out of sync with data/holi-calendar.json")
        if drift:
            for d in drift:
                print(f"FAIL: {d}")
            return 1
        print("OK: holi-calendar.js and index.html are in sync with data/holi-calendar.json.")
        return 0

    with open(JS_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_js)
    with open(INDEX_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(new_html)
    print(f"Synced {len(data)} years -> assets/holi-calendar.js and index.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
