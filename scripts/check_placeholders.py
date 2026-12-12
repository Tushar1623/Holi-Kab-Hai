import argparse
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRUST_PAGES = [
    os.path.join(ROOT, "about", "index.html"),
    os.path.join(ROOT, "contact", "index.html"),
    os.path.join(ROOT, "privacy-policy", "index.html"),
    os.path.join(ROOT, "terms-of-service", "index.html"),
    os.path.join(ROOT, "disclaimer", "index.html"),
]

# Matches explicit placeholder prefixes or generic [Title Case] / [ALL CAPS] tokens,
# while ignoring Markdown links like [text](url).
PLACEHOLDER_RE = re.compile(
    r"\[(?:"
    r"(?:Operator|Postal Address|Contact Email|Date of|Effective Date|Grievance Officer|City / State|YOUR |NAME|EMAIL|FULL POSTAL|YYYY-MM-DD|AUTHOR|DATE|VERIFY)[^\]]*"
    r"|[A-Z][A-Za-z0-9 /\-,]{2,}"
    r")\](?!\()",
)


def scan_files(paths: list[str]) -> list[tuple[str, int, str]]:
    findings: list[tuple[str, int, str]] = []
    for path in paths:
        if not os.path.exists(path):
            continue
        rel = os.path.relpath(path, ROOT)
        with open(path, "r", encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                for m in PLACEHOLDER_RE.finditer(line):
                    findings.append((rel, lineno, m.group(0)))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fail CI if unfilled template placeholders remain in trust pages."
    )
    parser.add_argument(
        "--include-config",
        action="store_true",
        help="Also scan assets/site-legal-config.js for unfilled config values.",
    )
    args = parser.parse_args()

    targets = list(TRUST_PAGES)
    if args.include_config:
        targets.append(os.path.join(ROOT, "assets", "site-legal-config.js"))

    findings = scan_files(targets)
    if findings:
        print(f"ERROR: Found {len(findings)} unfilled placeholder(s):")
        for rel, lineno, token in findings:
            print(f"  {rel}:{lineno}: {token}")
        return 1

    print(f"OK: 0 unfilled placeholders across {len(targets)} file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
