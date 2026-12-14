# HoliKabHai.co.in — Step 1 Keyword Stuffing Audit (`main` Baseline)

- **Branch:** `fix/remove-keyword-stuffing` (from `main` at `71144e1ec2de2ed887570d65ce410d39a5af92d7`)
- **`/blog/holika-dahan-2027-muhurat-timings/` on `main`:** **Does not exist** (`main` only has the `90` markdown-generated posts from `content/`).

## 1. Search Results (`scripts/build_blog.py`, `content/`, `index.html`)
| File | Line | Matched Text | Classification |
|---|---:|---|---|
| `index.html` | 10 | `<meta name="keywords" content="Holi 2027 date, ...">` | `<head>` meta tag (not body HTML) |
| `index.html` | 603 | `<strong>Holika Dahan Muhurat 2027:</strong> ...` | Legitimate Quick Answer heading |
| `content/bengali/04-holika-dahan-2027-shubho-muhurto.md` | 5 | `english_equivalent: holika dahan 2027 date and time` | YAML frontmatter (not printed to HTML) |
| `content/hindi/04-holika-dahan-2027-muhurat.md` | 5 | `english_equivalent: holika dahan 2027 date and time` | YAML frontmatter (not printed to HTML) |
| `content/hindi/05-holika-dahan-2027-samay.md` | 5 | `english_equivalent: holika dahan 2027 date and time` | YAML frontmatter (not printed to HTML) |

## 2. Root Cause & Affected Post Counts
- **`scripts/build_blog.py`:** `0` references to `keywords`, `tags`, or `meta_keywords` in body templates.
- **Hidden keyword blocks (`display:none`, `visibility:hidden`, `sr-only`, `text-indent:-9999`, `aria-hidden` near term lists):** `0` in `content/`, `scripts/build_blog.py`, and `index.html` (all `display:none` / `aria-hidden` hits in `index.html` are responsive nav/sidebar/modal/decorative icon rules).
- **Affected posts on `main`:** `0` EN, `0` HI, `0` BN. (If `/blog/holika-dahan-2027-muhurat-timings/` exists on an unmerged pack branch such as `fix/placeholders`, it is not present on `main`.)
