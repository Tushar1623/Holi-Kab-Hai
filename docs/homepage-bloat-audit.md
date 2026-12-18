# Homepage Bloat Audit (`index.html`) — Baseline

**Branch:** `feat/homepage-debloat-and-deploy-preflight`  
**Measured by:** `python scripts/audit_homepage_bloat.py`

## Baseline Metrics
- **Raw file size:** `194.8 KB`
- **HTML DOM nodes:** `1,120`
- **Full-page visible words:** `8,106`
- **Inline `<style>`:** `32.7 KB`
- **Inline executable `<script>`:** `51.5 KB` (`T`: `9.33 KB`, `HOLI_SCHEDULE`: `2.39 KB`)
- **Visible FAQs vs `#schema-faq`:** `10` visible vs `4` in JSON-LD (parity mismatch)

## Section-by-Section Breakdown & Classification

| Section / Container | Words | Classification | Action |
| :--- | ---: | :--- | :--- |
| `#hero` (Quick Answer, Countdown, Calendar bar) | 148w | `KEEP_CORE` | Keep intact (`#scent-match-bar`, `.ics`, WhatsApp/Copy) |
| `#scent-match-bar` | 50w | `KEEP_CORE` | Keep intact (links to `/blog/why-some-calendars-say-holi-23-march-2027/`) |
| `#city-quick-check` | 5w | `KEEP_CORE` | Keep intact (14-city pre-computed astronomy selector) |
| `#dates` (5-yr preview + schedule controls) | 264w | `KEEP_CORE` | Keep compact 5-yr preview (`2026–2030`) + link to `/blog/holi-calendar-2026-2046/` |
| `#city-muhurat` (6-city Drik Ganita table) | 114w | `KEEP_CORE` | Keep intact (Lucknow `6:08 AM`, verified note) |
| `#why` (Why Holi Is Celebrated essays) | 670w | `CONDENSE_TO_CARD` | Condense to short answer + 4 concise 2-sentence cards linking to spoke guides |
| `#astro` (Astronomy & Tithi timeline) | 688w | `CONDENSE_TO_CARD` | Keep verified 2027 Tithi timeline + 6 concise cards linking to astronomy/Panchang spokes |
| `#regional` (Regional essays + 6-state grid) | 2,423w | `CONDENSE_TO_CARD` | Condense 6 sprawling essays to crisp 2-sentence cards + keep 6-state & `/hi/`/`/bn/`/`2027-mein-holi-kab-hai` hub grid |
| `#health` (Safety cards + 463w DIY color table) | 1,238w | `CONDENSE_TO_CARD` | Preserve 8-color DIY recipe table in `content/blog/11-safe-holi-colours-checklist.md`; keep compact 6-card safety summary + disclaimer (`data-nosnippet`) linking to safety spokes |
| `#blog` (4 long `.bc-detail` cards w/ 2026 text) | 756w | `CONDENSE_TO_CARD` | Remove verbose `.bc-detail` walls (including stale 2026 Lathmar text); keep crisp 2-sentence cards linking to canonical spokes |
| `#shop` | 199w | `KEEP_CORE` | Keep compact |
| `#mood` | 88w | `KEEP_CORE` | Keep compact |
| `#remind` | 45w | `KEEP_CORE` | Keep compact |
| `#faq` (10 items w/ stale 2026 & wrong 2028–2043 dates) | 1,157w | `CONDENSE_TO_CARD` | Trim to 7 verified 2027–2030 core FAQs synced 1:1 with `#schema-faq` (`FAQPage` JSON-LD) |
| `#about` | 157w | `KEEP_CORE` | Keep compact |
| `#cookieBanner` | 50w | `KEEP_CORE` | Keep intact (`data-nosnippet`) |
