import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRUST_ROUTES = [
    "about",
    "contact",
    "privacy-policy",
    "terms-of-service",
    "disclaimer",
]

SCAN_TARGETS = [os.path.join(ROOT, r, "index.html") for r in TRUST_ROUTES] + [
    os.path.join(ROOT, "assets", "site-legal-config.js"),
    os.path.join(ROOT, "index.html"),
]

# Matches placeholder tokens while ignoring Markdown links [text](url),
# numeric footnotes [1], and empty brackets [].
TOKEN_RE = re.compile(
    r"\[(?:"
    r"(?:Operator|Postal|Contact|Date|Effective|Grievance|City|INSERT|YOUR|NAME|EMAIL|FULL POSTAL|YYYY-MM-DD)[^\]]*"
    r")\](?!\()"
    r"|\{\{[^}]+\}\}"
    r"|\b(?:TBD|TODO)\b"
    r"|example\.com|123 Main St|REPLACE_WITH_[A-Z0-9_]+|pub-X{4,}",
    re.IGNORECASE,
)

# Editorial draft markers, unapproved attributions, and numeric audit refs
EDITORIAL_RE = re.compile(
    r"\[(?:VERIFY|CHECK|TBD|TODO|DRAFT|CONFIRM|SOURCE|FIX)(?::[^\]]*)?\]"
    r"|\[DATE\]"
    r"|HinduTone|hindutone\.com"
    r"|FAQ states"
    r"|\bplaceholder\b(?!=)"
    r"|\[\d+\.\d+\.\d+\]",
    re.IGNORECASE,
)

SKIP_DIRS = {".git", "node_modules", "scripts", "__pycache__"}
CONTENT_EXTS = {".html", ".md", ".js"}


def iter_content_files(root: str) -> list[str]:
    files: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            if os.path.splitext(fn)[1].lower() in CONTENT_EXTS:
                files.append(os.path.join(dirpath, fn))
    return files


def parse_legal_config(cfg_path: str) -> dict[str, str]:
    vals: dict[str, str] = {}
    if not os.path.exists(cfg_path):
        return vals
    with open(cfg_path, "r", encoding="utf-8") as f:
        text = f.read()
    for m in re.finditer(r'(\w+)\s*:\s*"([^"]*)"', text):
        vals[m.group(1)] = m.group(2)
    return vals


def main() -> int:
    errors: list[str] = []
    cfg_path = os.path.join(ROOT, "assets", "site-legal-config.js")
    cfg = parse_legal_config(cfg_path)

    # 1. Verify all 5 trust page routes exist, have non-empty content, and reference config
    for route in TRUST_ROUTES:
        fp = os.path.join(ROOT, route, "index.html")
        rel = os.path.relpath(fp, ROOT)
        if not os.path.exists(fp):
            errors.append(f"{rel}:1: Missing trust page route /{route}/")
            continue
        with open(fp, "r", encoding="utf-8") as f:
            content = f.read()
        if "<main" not in content or len(content.strip()) < 200:
            errors.append(f"{rel}:1: Trust page /{route}/ has empty or missing <main> content")
        if "/assets/site-legal-config.js" not in content:
            errors.append(f"{rel}:1: Missing /assets/site-legal-config.js script reference")
        if 'data-legal="operatorLegalName"' not in content:
            errors.append(f"{rel}:1: Missing data-legal=\"operatorLegalName\" binding")

    # 2. Verify configured operatorLegalName and contactEmail are real (non-placeholder) values
    for key in ("operatorLegalName", "contactEmail"):
        val = cfg.get(key, "").strip()
        if not val or val.startswith("["):
            errors.append(f"assets/site-legal-config.js:1: {key} is unfilled ({val or 'EMPTY'})")

    # 3. Scan trust pages, config, and global layout/footer for placeholder/dummy tokens
    for fp in SCAN_TARGETS:
        if not os.path.exists(fp):
            continue
        rel = os.path.relpath(fp, ROOT)
        with open(fp, "r", encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                for m in TOKEN_RE.finditer(line):
                    errors.append(f"{rel}:{lineno}: {line.strip()}")

    # 4. Scan all rendered HTML, Markdown, and JS files for editorial draft markers,
    #    unapproved attributions, and numeric audit references
    for fp in iter_content_files(ROOT):
        rel = os.path.relpath(fp, ROOT)
        with open(fp, "r", encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                if EDITORIAL_RE.search(line):
                    errors.append(f"{rel}:{lineno}: {line.strip()}")

    if errors:
        print(f"FAIL: {len(errors)} pre-deploy content verification issue(s) found:")
        for err in errors:
            print(f"  {err}")
        return 1

    print(f"OK: All {len(TRUST_ROUTES)} trust pages and content files verified cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
