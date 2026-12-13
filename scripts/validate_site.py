#!/usr/bin/env python3
"""
Phase 0 validation stub for HoliKabHai.co.in.
Extended in Phases 2, 4, 8, and 9 to enforce config, dates, placeholders,
links, JSON-LD, and sitemap consistency.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT, "site.config.json")


def check_config() -> list[str]:
    if not os.path.exists(CONFIG_PATH):
        return ["site.config.json is missing"]
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    missing = []
    for k, v in cfg.items():
        if isinstance(v, dict):
            for sub_k, sub_v in v.items():
                if not sub_v or str(sub_v).strip() == "REQUIRED":
                    missing.append(f"{k}.{sub_k}")
        elif not v or str(v).strip() == "REQUIRED":
            missing.append(k)
    return missing


def main() -> int:
    missing = check_config()
    if missing:
        print("WARN (Phase 0 stub): site.config.json has REQUIRED fields:")
        for m in missing:
            print(f"  - {m}")
        return 0
    print("OK: site.config.json has all fields populated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
