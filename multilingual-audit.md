# HoliKabHai.co.in — Step 1 Multilingual & `hreflang` Audit (`main` Baseline)

- **Branch:** `fix/multilingual-hreflang-hinglish-seo` (from `main` at `71144e1ec2de2ed887570d65ce410d39a5af92d7`)

## 1. Current Language Switcher (`index.html`)
- **Mechanism:** Inline JS `<button class="lang-btn" data-lang="en|hi|bn|mr|gu">` (`index.html:526–532`) + `T` dictionary (`index.html:2125–2215`) + `applyLang()` (`index.html:2455–2495`).
- **Completeness:** Partial UI labels only (`T.en`: `22` strings, `T.hi`: `24` strings, `T.bn`: `22` strings, `T.mr`: `22` strings, `T.gu`: `22` strings). Body prose, tables, regional sections, safety guide, and FAQs remain English while `<html lang>` flips.
- **Marathi (`mr`) & Gujarati (`gu`):** Only `22` UI strings each in `T` (with stale 2026 strings inside `W.hi`/`T`); `0` dedicated pages or blog posts exist (`mr/index.html`: missing; `gu/index.html`: missing).
- **Existing `/hi/holi-kab-hai-2027/`:**
  - `<title>`: `होली कब है 2027: 22 मार्च (सोमवार) | होलिका दहन 21 मार्च`
  - `<h1>`: `होली कब है 2027? तारीख, दिन और होलिका दहन की पूरी जानकारी`
  - `canonical`: `https://holikabhai.co.in/hi/holi-kab-hai-2027/`
  - Links: `/`, `/about/`, `/contact/`, `/privacy-policy/`, `/terms-of-service/`, `/disclaimer/` (acts as the full Hindi Holi 2027 article; `/hi/index.html` serves as the Hindi hub linking to it).

## 2. Existing Translated Content Inventory
- **Hindi (`hi`):**
  - Static page: `/hi/holi-kab-hai-2027/` (`<html lang="hi">`, complete Holi 2027 guide)
  - Blog posts (`20` in `content/hindi/*.md` + `4` `HINDI_SLUGS` in `content/blog/`): e.g. `/blog/holi-2027-kab-hai/`, `/blog/2027-mein-holi-kab-hai/` (Devanagari Hindi), `/blog/holika-dahan-2027-muhurat/`, `/blog/holi-2027-tithi/`
  - Missing: `/hi/index.html`
- **Bengali (`bn`):**
  - Blog posts (`20` in `content/bengali/*.md`): e.g. `/blog/holi-kobe-2027/`, `/blog/dol-jatra-2027/`, `/blog/dol-purnima-2027/`, `/blog/kolkata-holi-2027/`
  - Missing: `/bn/index.html`
- **Hinglish (Roman-script Hindi):**
  - `content/hindi/02-2027-mein-holi-kab-hai.md` uses a Hinglish slug (`/blog/2027-mein-holi-kab-hai/`) but is written in Devanagari Hindi. No Roman-script Hinglish guide exists on `main`.

## 3. Existing Canonical, `hreflang`, and Sitemap State
- `index.html`: `<html lang="en-IN">`, self-canonical, `hreflang="en"` (`/`), `hreflang="hi"` (`/hi/holi-kab-hai-2027/`), `hreflang="x-default"` (`/`). No `hreflang="bn"`.
- `hi/holi-kab-hai-2027/index.html`: `<html lang="hi">`, self-canonical, reciprocal `en` / `hi` / `x-default`.
- `blog/*/index.html`: self-canonical; `<html lang="en-IN">` / `hi` / `bn-IN`; no `hreflang` tags.
- `sitemap.xml`: `98` URLs (`/` + `/hi/holi-kab-hai-2027/` + `/blog/` + `5` trust pages + `90` blog posts).
