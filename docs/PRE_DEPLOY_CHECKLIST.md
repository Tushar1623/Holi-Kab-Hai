# Pre-Deploy Checklist — HoliKabHai.co.in

All technical SEO, schema, astronomy, brand entity, and `.htaccess` cleanup items are complete. Complete the following owner-supplied items before deploying to production:

## 1. Removed Fake AdSense Placeholder Slots (`index.html`)
The following placeholder AdSense `<ins>` blocks were removed so zero fake slot requests are sent in production. Re-insert only with your real AdSense unit IDs:
- Slot 1 (`data-ad-slot="1111111111"`): Sticky bottom anchor ad (`#anchorAd`)
- Slot 2 (`data-ad-slot="2222222222"`): Top banner ad (`.ad-banner-wrap`)
- Slot 4 (`data-ad-slot="4444444444"`): Sidebar 300×250 rectangle (`#dates`)
- Slot 5 (`data-ad-slot="5555555555"`): In-article native ad (`.in-article-ad`)

## 2. Removed Dead Third-Party / Form Snippets (`index.html`)
- **OneSignal:** Removed `subscribeReminder()` (no `YOUR_ONESIGNAL_APP_ID` configured).
- **Contact Modal Form:** Replaced `FORMSPREE_ID = 'YOUR_FORM_ID'` + `alert()` with an inline notice until a real Formspree endpoint is supplied.

## 3. Legal & Trust Pages — Unfilled Owner Placeholders
Do not deploy until you replace these bracketed tokens with your real legal details:
- `about/index.html`:
  - L53: `[Date of Last Update]`, `[Operator / Legal Entity Name]`
  - L62: `[Operator / Legal Entity Name]`, `[Postal Address]`
  - L65: `[Contact Email Address]`
  - L71: `[Operator / Legal Entity Name]`
- `contact/index.html`:
  - L57: `[Date of Last Update]`
  - L62: `[Operator / Legal Entity Name]`
  - L63: `[Contact Email Address]`
  - L64: `[Postal Address]`
  - L69: `[Form Handler Endpoint]`
  - L101: `[Operator / Legal Entity Name]`
- `privacy-policy/index.html`:
  - L53: `[Effective Date]`, `[Date of Last Update]`, `[Operator / Legal Entity Name]`
  - L72: `[Grievance Officer Name]`
  - L74: `[Grievance Email Address]`
  - L75: `[Postal Address]`
  - L88: `[Operator / Legal Entity Name]`
- `terms-of-service/index.html`:
  - L52: `[Effective Date]`, `[Date of Last Update]`, `[Operator / Legal Entity Name]`
  - L55, L61, L67, L79: `[Operator / Legal Entity Name]`
  - L70: `[City / State, India]`
  - L73: `[Contact Email Address]`, `[Postal Address]`
- `disclaimer/index.html`:
  - L52: `[Date of Last Update]`, `[Operator / Legal Entity Name]`
  - L61, L73: `[Operator / Legal Entity Name]`
  - L67: `[Contact Email Address]`, `[Postal Address]`
