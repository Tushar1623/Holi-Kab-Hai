# HoliKabHai.co.in — Phase 0 Technical & Content Audit

Generated on branch `fix/phase-0-audit` (`2026-12-14`). Every finding below is verified against the current workspace files.

---

## 1. Configuration, Legal & Placeholder Blockers (AdSense / DPDP)
- **`site.config.json`**: Created in Phase 0 with `"REQUIRED"` for all unconfirmed operator, email, address, Formspree, and AdSense fields.
- **`assets/site-legal-config.js:10`**: `postalAddress` still contains `"REPLACE_WITH_FULL_STREET_AND_PINCODE, Kolkata, West Bengal, India"`.
- **Standalone legal pages (`about/`, `contact/`, `privacy-policy/`, `terms-of-service/`, `disclaimer/`)**: Depend on `assets/site-legal-config.js` runtime DOM hydration (`data-legal`) instead of build-time substitution from `site.config.json`.
- **`privacy-policy/index.html`**: Claims a Google-certified CMP implementing IAB TCF v2.2; no TCF v2.2 CMP script is loaded, and cookie consent gating for personalized ads is not wired.
- **`index.html:1530-1552`**: Inline `#disc-privacy` and `#disc-terms` accordions duplicate the standalone `/privacy-policy/` and `/terms-of-service/` pages.
- **`content/hindi/*.md` & `content/bengali/*.md` (plus built `blog/*/index.html`)**: `142` lines still contain unfilled placeholders (`[लेखक का नाम]`, `[लेखকের নাম]`, `[তারিখ]`, `[तारीख]`, `[जाँचें]`, `[যাচাই করুন]`), and empty `[जाँचें]`/`[যাচাই করুন]` muhurat/tithi tables.

## 2. Repo Hygiene, `.htaccess` & Error Handling
- **`.htaccess:9-37`**: Still contains `# BEGIN LSCACHE` / `# END LSCACHE` (LiteSpeed WordPress Cache Plugin directives on a static HTML site). Missing `ErrorDocument 404 /404.html`, gzip/brotli compression, security headers (`X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`), and trailing-slash normalization.
- **`/404.html`**: Missing (does not exist at repo root).
- **`scripts/build_blog.py` (`parse_post`)**: Assumes YAML front-matter is always present; files without front-matter would raise a parse error.
- **Note**: Duplicate folders `holi_blogs_all_50/`, `holi_blogs_hindi_20/`, `bengali_blogs_20/`, and `00-*-keyword-map.md` are no longer present in the repo root/`content/`.

## 3. Dates & Single Source of Truth
- **Already implemented in prior commits on this branch**: `data/holi-calendar.json`, `scripts/sync_holi_calendar.py`, `assets/holi-calendar.js`, `assets/festival-timings.js`, and `scripts/verify-holi-dates.py` (`2026–2031` confirmed; `2032–2046` marked `projected`).
- **Still open**:
  - `data/holi-calendar.json` uses camelCase keys (`holikaDahan`, `rangwaliHoli`) and `status: "confirmed" | "projected"`; align naming/verification status for `2032–2046` (`approximate` vs Panchang-verified) per owner decision.
  - `index.html:1434`: FAQ still asks `"When is Shigmo 2026?"`.
  - `index.html:2117-2118`: `W.hi` wish pool still contains `"होली 2026"`.
  - `index.html:1210` vs `index.html:1884`: Lathmar Holi 2027 dates (`March 15–16`) need confirmation against an authoritative Braj/UP Tourism source.

## 4. Homepage (`index.html`) SEO, Schema & Performance
- **`index.html:26, 36, 1699`**: `og:image`, `twitter:image`, and `absImg` point to `/assets/og-holi-2026.webp`, which does not exist (`assets/og-holi-2026.webp` and `assets/og-holi-2027.webp` are both missing).
- **`index.html:21, 26, 36, 1691-1709`**: `og:url` (`/`) and `og:image`/`twitter:image` are relative in static HTML and rewritten at runtime by `injectDomain()` (social crawlers do not execute JS).
- **`index.html:55-60, 1715-1990`**: JSON-LD tags (`schema-faq`, `schema-breadcrumb`, `schema-events`, `schema-website`, `schema-howto`) are empty in static HTML and injected via JS; `Event` schemas still include `"offers"` (`price: "0"`) and `"performer"`.
- **`index.html:570` vs `L2035`**: Static H2 `"Next 10 Years Holi List: Dates from 2026 to 2046"` mismatches `T.en.tblT` (`"Holi Dates 2026–2046: 20-Year Calendar"`).
- **`index.html:2026-2114, 2355-2396`**: Language switcher (`en`/`hi`/`bn`/`mr`/`gu`) translates ~20 UI strings while flipping `<html lang>`, leaving body prose in English.
- **`index.html:10`**: `<meta name="keywords">` is still present (unused by modern search engines).
- **`index.html:8`, `hi/holi-kab-hai-2027/index.html:6`**: Zero-click `<title>` tags currently lead with the date only (`Holi 2027 Date: 22 March (Mon) | Holika Dahan 21 March`); in Phase 3(i), replace with a utility-driven `<title>` (and localized `/hi/` and `/bn/` equivalents) gated strictly on verified Phase 2/7 on-page sections (Muhurat, Bhadra, city timings, 20-year list, or regional calendar — only including terms whose verified sections are actually present), and log the final `<title>` swap in `docs/CHANGELOG.md`.
- **Monolith size**: `index.html` is `~2,570` lines with inline `<style>` and `<script>` not yet extracted to `assets/css/home.css` and `assets/js/app.js`.

## 5. Unsupported / Unverified Claims & AdSense Policy (`index.html`)
- **`index.html:884-885`**: Surya Siddhanta precision & Swiss Ephemeris claims need source verification or softening.
- **`index.html:1040`**: `"Studies indexed by the U.S. National Institutes of Health (NIH / PubMed)"` and health/skin advice attributions need verified citations or neutral phrasing.
- **`index.html:162-175`**: `.infeed-ad-row` and `.anchor-ad` CSS rules remain in `<style>` (note: `data-ad-slot` `<ins>` tags, `OneSignal`, `YOUR_FORM_ID`, and `bhang` recipe text are already absent from `index.html`).

## 6. Blog Generator (`scripts/build_blog.py`) & Content Quality
- **`scripts/build_blog.py`**:
  - `inline_md()` (`L162+`) breaks bold containing italics (`**...*...*...**`) and does not render `- [ ]` task-list checkboxes (`holi-day-checklist`).
  - `write_sitemap()` (`L686+`) sets `<lastmod>` to today for every URL on every build.
  - Duplicates ~4 KB inline CSS in every generated HTML file instead of linking a shared cacheable stylesheet.
  - Lacks `Article` / `BreadcrumbList` JSON-LD, `og:image`, Twitter cards, `<meta name="author">`, and `hreflang` links between `en`/`hi`/`bn` equivalents.
  - Uses three separate renderers (`render_post_page`, `render_bengali_post_page`, `render_hindi_post_page`) instead of one unified parameterized renderer; lacks `--check` mode.
- **Content cannibalization & thin pages**: Multiple overlapping "Holi 2027 date" posts per language and short posts under ~350 words require a consolidation/thin-content plan (`docs/CONSOLIDATION_PLAN.md`, `docs/THIN_CONTENT.md`) in Phase 6.
- **Native-language review**: Suspected Bengali/Hindi typos (e.g. `বুরাই ও ভালোর জয়` in `holi-utsav-ki`, `ভক্তরা গান গান` in `dol-purnima-2027`, `কোলকাতা`/`কলকাতা` inconsistency) to be logged in `docs/NATIVE_REVIEW.md` in Phase 6.
