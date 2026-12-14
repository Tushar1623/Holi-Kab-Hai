"""Pure-Python verification script for the homepage March 22 vs. March 23 hook."""

from __future__ import annotations

import datetime
import html as html_lib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    errors: list[str] = []

    # 1. Weekday verification
    d_dahan = datetime.date(2027, 3, 21)
    d_holi = datetime.date(2027, 3, 22)
    if d_dahan.weekday() != 6:
        errors.append(f"Expected 2027-03-21 to be Sunday, got {d_dahan.strftime('%A')}")
    if d_holi.weekday() != 0:
        errors.append(f"Expected 2027-03-22 to be Monday, got {d_holi.strftime('%A')}")

    index_path = os.path.join(ROOT, "index.html")
    content = open(index_path, "r", encoding="utf-8").read()

    # 2. Title length (50-60 chars)
    m_title = re.search(r"<title>(.*?)</title>", content, flags=re.S)
    if not m_title:
        errors.append("Missing <title> tag")
        title_text = ""
    else:
        title_text = html_lib.unescape(m_title.group(1)).strip()
        if not (50 <= len(title_text) <= 60):
            errors.append(f"<title> length {len(title_text)} not in 50-60: {title_text!r}")

    # 3. Meta description length (140-155 chars)
    m_desc = re.search(
        r'<meta\s+name="description"[^>]*content="([^"]*)"', content, flags=re.I
    )
    if not m_desc:
        errors.append('Missing <meta name="description">')
        desc_text = ""
    else:
        desc_text = html_lib.unescape(m_desc.group(1)).strip()
        if not (140 <= len(desc_text) <= 155):
            errors.append(
                f'<meta name="description"> length {len(desc_text)} not in 140-155: {desc_text!r}'
            )

    # 4. Callout spoke link resolves to an existing built HTML file
    m_verdict = re.search(
        r'<div id="march-22-23-verdict"[^>]*>(.*?)</div>', content, flags=re.S
    )
    if not m_verdict:
        errors.append("Missing #march-22-23-verdict callout box")
        spoke_href = ""
    else:
        m_href = re.search(r'href="(/[^"]+)"', m_verdict.group(1))
        if not m_href:
            errors.append("Missing spoke link inside #march-22-23-verdict")
            spoke_href = ""
        else:
            spoke_href = m_href.group(1)
            rel_path = spoke_href.lstrip("/")
            target = (
                os.path.join(ROOT, rel_path, "index.html")
                if rel_path.endswith("/")
                else os.path.join(ROOT, rel_path)
            )
            if not os.path.isfile(target):
                errors.append(f"Spoke link {spoke_href} does not resolve to {target}")

    # 5. JSON-LD blocks parse as valid JSON & FAQPage matches visible FAQs
    ld_scripts = re.findall(
        r'<script([^>]*)type="application/ld\+json"([^>]*)>(.*?)</script>',
        content,
        flags=re.S,
    )
    faq_questions_ld: list[str] = []
    for a1, a2, body in ld_scripts:
        attrs = a1 + a2
        stripped = body.strip()
        if not stripped:
            if 'id="schema-faq"' in attrs:
                errors.append("#schema-faq JSON-LD block is empty")
            continue
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON-LD block ({attrs.strip()}): {exc}")
            continue
        if isinstance(parsed, dict) and parsed.get("@type") == "FAQPage":
            faq_questions_ld = [q.get("name", "").strip() for q in parsed.get("mainEntity", [])]

    visible_faqs = [
        html_lib.unescape(q).strip()
        for q in re.findall(
            r'<button class="fq"[^>]*>\s*<span>(.*?)</span>', content, flags=re.S
        )
    ]

    if not faq_questions_ld:
        errors.append("No FAQPage JSON-LD questions found")
    elif faq_questions_ld != visible_faqs:
        errors.append(
            f"FAQPage JSON-LD questions ({len(faq_questions_ld)}) do not match visible FAQs ({len(visible_faqs)}): "
            f"LD_only={set(faq_questions_ld)-set(visible_faqs)}, VIS_only={set(visible_faqs)-set(faq_questions_ld)}"
        )

    if errors:
        print("HOMEPAGE HOOK CHECK FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK: Homepage hook verified.")
    print(f"  Title ({len(title_text)} chars): {title_text}")
    print(f"  Meta Description ({len(desc_text)} chars): {desc_text}")
    print(f"  Spoke link: {spoke_href}")
    print(f"  FAQPage JSON-LD == Visible FAQs: {len(visible_faqs)} questions match exactly")
    print(f"  Weekdays: {d_dahan} ({d_dahan.strftime('%A')}), {d_holi} ({d_holi.strftime('%A')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
