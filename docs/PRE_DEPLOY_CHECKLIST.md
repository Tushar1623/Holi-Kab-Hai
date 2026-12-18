# Pre-Deploy Checklist — HoliKabHai.co.in

## Completed Items
- [x] **Fake AdSense slots purged:** Removed `1111111111`, `2222222222`, `4444444444`, `5555555555`, `has-anchor`, and `infeed-ad-row` from `index.html`; configured `ADSENSE_MODE: "AUTO_ADS_ONLY"` in `site.config.json`.
- [x] **Dead third-party / form stubs removed:** Removed `OneSignal`, `YOUR_FORM_ID`, and `alert()`; wired `/contact/` with `MAILTO_FALLBACK` (`mailto:contact@holikabhai.co.in`).
- [x] **Legal & trust pages populated (`site.config.json`):** Replaced all bracketed operator, email, grievance officer, jurisdiction, effective date, and postal address placeholders across `about/`, `contact/`, `privacy-policy/`, `terms-of-service/`, and `disclaimer/`.
- [x] **Accuracy fixes:** Removed unverified TCF v2.2 CMP claim from `privacy-policy/index.html`; updated language claim on `index.html` to English, Hindi, and Bengali; fixed `HoliKabHai` brand name in `data/author.json`.
- [x] **Assets & `.htaccess`:** Added `assets/logo.png` (512×512), `assets/favicon.svg`, `assets/og-holi-2027.jpg`, `404.html`, and cleaned `.htaccess` (HTTPS/non-www 301s, `ErrorDocument 404 /404.html`, security headers, `/embed/` framing exemption).

## Remaining Manual Launch Steps
- [ ] Perform a 60-second manual browser check on desktop & mobile (`375px`) after deployment.
- [ ] Open and merge PR from `feat/holi-2027-complete-seo-overhaul` into `ux-improvements` (and fast-forward `main` if deploying from `main`).
- [ ] Submit `https://holikabhai.co.in/sitemap.xml` in Google Search Console.
- [ ] *(Optional later)* Replace `MAILTO_FALLBACK` in `site.config.json` with a Formspree ID or add manual AdSense slot IDs once approved.
