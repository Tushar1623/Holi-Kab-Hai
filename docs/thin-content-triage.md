# Thin Content & Cannibalization Triage (`feat/adsense-thin-content-overhaul`)

Audited **134 sitemap URLs** (`scripts/audit_thin_content.py`, excluding `<nav>`, `<footer>`, `<script>`, `<style>`, and Author Bio Box):
- **29 Pack Pages:** All `>= 450` words (`KEEP`).
- **6 Programmatic State Pages:** All `>= 450` words (`KEEP`).
- **Utility / Directory Hubs:** `/`, `/blog/`, `/hi/`, `/bn/`, `/press/`, `/about/`, `/contact/` (`EXEMPT_HUB`).
- **10 Redundant / Cannibalizing Micro-Posts (`CONSOLIDATE_301`):**
  1. `/blog/holi-2027-kab-hai/` (`171w`) → `301` to `/hi/holi-kab-hai-2027/`
  2. `/blog/holika-dahan-2027-samay/` (`165w`) → `301` to `/blog/holika-dahan-2027-muhurat/`
  3. `/blog/holi-2027-din-aur-tarikh/` (`104w`) → `301` to `/blog/holi-2027-calendar/`
  4. `/blog/holi-purnima-2027/` (`161w`) → `301` to `/blog/holi-2027-tithi/`
  5. `/blog/holi-kobe-hobe-2027/` (`160w`) → `301` to `/blog/holi-kobe-2027/`
  6. `/blog/holi-2027-din-tarikh/` (`89w`) → `301` to `/blog/holi-calendar-2027/`
  7. `/blog/purnima-tithi-2027/` (`94w`) → `301` to `/blog/holi-tithi-2027/`
  8. `/blog/holi-2027-paschimbanga/` (`123w`) → `301` to `/blog/dol-jatra-2027/`
  9. `/blog/kolkata-holi-2027/` (`156w`) → `301` to `/blog/dol-jatra-2027/`
  10. `/blog/holi-in-kolkata/` (`271w`) → `301` to `/blog/dol-jatra-2027-west-bengal/`
- **80 Kept Posts Under 450 Words (`EXPAND` to 500–750+ words, strict >= 450w floor):**
  - `/hi/holi-kab-hai-2027/` (`104w` → `EXPAND`)
  - `49` English posts in `content/blog/` (excluding `47-holi-in-kolkata.md`, `EXPAND`)
  - `16` Hindi posts in `content/hindi/` (after 4 consolidations, `EXPAND`)
  - `15` Bengali posts in `content/bengali/` (after 5 consolidations, `EXPAND`)
