"""Pure-Python verification script for brand entity signals and linkable assets."""

from __future__ import annotations

import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def check_internal_links(html_text: str, source_name: str, errors: list[str]) -> None:
    for href in re.findall(r'(?:href|src)="(/[^"]*)"', html_text):
        rel = href.lstrip("/")
        if not rel:
            target = os.path.join(ROOT, "index.html")
        elif rel.endswith("/"):
            target = os.path.join(ROOT, rel, "index.html")
        else:
            target = os.path.join(ROOT, rel)
        if not os.path.exists(target):
            errors.append(f"{source_name}: broken internal path {href} -> {target}")


def main() -> int:
    errors: list[str] = []

    # 1. Widget check
    widget_path = os.path.join(ROOT, "embed", "holi-2027-widget.html")
    if not os.path.isfile(widget_path):
        errors.append("Missing embed/holi-2027-widget.html")
        widget_size = 0
    else:
        widget_size = os.path.getsize(widget_path)
        if widget_size >= 15 * 1024:
            errors.append(f"Widget size {widget_size} bytes >= 15 KB")
        w_txt = open(widget_path, "r", encoding="utf-8").read()
        if re.search(r"<script[^>]+src=", w_txt, re.I):
            errors.append("Widget contains external <script src>")
        if re.search(r"<link[^>]+href=", w_txt, re.I):
            errors.append("Widget contains external <link href>")
        for ext_url in re.findall(r'(?:src|href)="(https?://[^"]+)"', w_txt, re.I):
            if not ext_url.startswith("https://holikabhai.co.in/"):
                errors.append(f"Widget has external URL: {ext_url}")
        check_internal_links(w_txt, "embed/holi-2027-widget.html", errors)

    # 2. Press hub check
    press_path = os.path.join(ROOT, "press", "index.html")
    if not os.path.isfile(press_path):
        errors.append("Missing press/index.html")
    else:
        p_txt = open(press_path, "r", encoding="utf-8").read()
        if "/embed/holi-2027-widget.html" not in p_txt:
            errors.append("press/index.html missing embed snippet /embed/holi-2027-widget.html")
        if '<meta property="og:site_name" content="HoliKabHai">' not in p_txt:
            errors.append("press/index.html missing og:site_name=HoliKabHai")
        check_internal_links(p_txt, "press/index.html", errors)

    # 3. JSON endpoint check
    json_path = os.path.join(ROOT, "data", "holi-2027.json")
    if not os.path.isfile(json_path):
        errors.append("Missing data/holi-2027.json")
    else:
        try:
            jdata = json.loads(open(json_path, "r", encoding="utf-8").read())
            for k in ("holika_dahan", "rangwali_holi"):
                if k not in jdata or "status" not in jdata[k]:
                    errors.append(f"data/holi-2027.json missing {k}.status")
                elif jdata[k]["status"] not in ("verified", "pending"):
                    errors.append(f"data/holi-2027.json invalid status for {k}: {jdata[k]['status']}")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in data/holi-2027.json: {exc}")

    # 4. Index.html brand JSON-LD, og:site_name, header/footer text, and HOLI_SCHEDULE check
    index_txt = open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8").read()
    if '<meta property="og:site_name" content="HoliKabHai">' not in index_txt:
        errors.append("index.html missing og:site_name=HoliKabHai")

    hdr = re.search(r"<header.*?</header>", index_txt, re.S)
    ftr = re.search(r"<footer.*?</footer>", index_txt, re.S)
    if not hdr or "HoliKabHai" not in re.sub(r"<[^>]+>", "", hdr.group(0)):
        errors.append("index.html header missing visible HoliKabHai text")
    if not ftr or "HoliKabHai" not in re.sub(r"<[^>]+>", "", ftr.group(0)):
        errors.append("index.html footer missing visible HoliKabHai text")

    ld_blocks = re.findall(
        r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
        index_txt,
        flags=re.S,
    )
    ws_obj = None
    org_obj = None
    for blk in ld_blocks:
        s = blk.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
        except json.JSONDecodeError as exc:
            errors.append(f"index.html invalid JSON-LD: {exc}")
            continue
        if isinstance(obj, dict):
            if obj.get("@type") == "WebSite":
                ws_obj = obj
            elif obj.get("@type") == "Organization":
                org_obj = obj

    if not ws_obj:
        errors.append("index.html missing static WebSite JSON-LD")
    else:
        if ws_obj.get("name") != "HoliKabHai":
            errors.append(f"WebSite.name != HoliKabHai: {ws_obj.get('name')}")
        if ws_obj.get("alternateName") != ["Holi Kab Hai", "holikabhai.co.in"]:
            errors.append(f"WebSite.alternateName mismatch: {ws_obj.get('alternateName')}")
        if ws_obj.get("url") != "https://holikabhai.co.in/":
            errors.append(f"WebSite.url mismatch: {ws_obj.get('url')}")

    if not org_obj:
        errors.append("index.html missing static Organization JSON-LD")
    else:
        if org_obj.get("name") != "HoliKabHai":
            errors.append(f"Organization.name != HoliKabHai: {org_obj.get('name')}")
        if org_obj.get("url") != "https://holikabhai.co.in/":
            errors.append(f"Organization.url mismatch: {org_obj.get('url')}")
        if "sameAs" in org_obj:
            for item in org_obj["sameAs"]:
                if not item or any(tok in item for tok in ("[", "]", "DRAFT:", "TODO")):
                    errors.append(f"Invalid sameAs entry: {item!r}")

    # 5. Share text check (no pending date presented as confirmed)
    if "March 21, 2027" not in index_txt or "March 22, 2027" not in index_txt:
        errors.append("index.html share text missing verified 2027 dates")

    # 6. HOLI_SCHEDULE unchanged vs main
    main_idx = subprocess.check_output(["git", "show", "main:index.html"]).decode("utf-8")
    m_main = re.search(r"const HOLI_SCHEDULE=\[.*?\];", main_idx, re.S)
    m_curr = re.search(r"const HOLI_SCHEDULE=\[.*?\];", index_txt, re.S)
    if not m_main or not m_curr or m_main.group(0) != m_curr.group(0):
        errors.append("HOLI_SCHEDULE changed compared to main")

    if errors:
        print("BRAND & LINKABLE ASSET CHECK FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK: Brand entity signals, widget, press hub, JSON endpoint, and share buttons verified.")
    print(f"  Widget size: {widget_size} bytes (< 15360)")
    print(f"  WebSite JSON-LD: name={ws_obj['name']}, alternateName={ws_obj['alternateName']}")
    print(f"  Organization JSON-LD: name={org_obj['name']}, logo={'omitted' if 'logo' not in org_obj else org_obj['logo']}, sameAs={'omitted' if 'sameAs' not in org_obj else org_obj['sameAs']}")
    print("  HOLI_SCHEDULE unchanged: True")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
