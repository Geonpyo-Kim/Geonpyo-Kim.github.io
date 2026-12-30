# AGENTS.md — Portfolio Maintenance Guide (`https://geonpyo-kim.github.io`)

This repository is the personal academic portfolio & technical blog for **Geonpyo Kim** (`김건표`), targeting graduate school admissions in **Robot Learning / Physical AI**.

## 1. Architecture & Tech Stack
- **Zero-dependency static site generator**: Python 3.12 (`build.py`) using standard library only — **no `node_modules`, no `npm`, no framework**.
- **Design & layout**: `styles/site.css` (engineering-notebook aesthetic inspired by `keunhong.com`).
- **Structured content**: `data/*.json`
  - `data/profile.json`: Hero bio, affiliation links, social/Scholar/Zotero buttons, `cvPath`, and Google Analytics 4 (`gaMeasurementId`: `G-4K1Q0D026V`).
  - `data/news.json`: Chronological milestones (`initialVisible`, optional `photo` with lightbox + hover peek).
  - `data/publications.json`: `international` (`[P1]`, `[P2]`) and `domestic` (`[D1]`) entries with `Kyung-Joon Park†` corresponding author mark and bullet drawers.
  - `data/cv_sections.json`: `experience`, `education` (3-column aligned GPA rail), `awards`, `scholarships` (wordless `▾` chevron drawer only when `detail` exists).
  - `data/side_builds.json`: `Side Projects` section (`recentCount: 3` on Home, full archive at `/projects/`).
- **Blog**: `content/blog/YYYY-MM-DD-slug.md` (custom math-safe Markdown parser in `build.py` with KaTeX `$...$` / `$$...$$` and pipe-table support).
- **Assets**: `assets/cv.pdf`, `assets/images/{profile-main.jpg, profile-hover.jpg, news/, pubs/, builds/, projects/, blog/}`, `assets/videos/projects/`.
- **Deployment**: `.github/workflows/deploy.yml` runs `python build.py` on every push to `main` and publishes `./dist` to GitHub Pages (`dist/` is gitignored).

---

## 2. Hard Design & Editorial Rules (User Preferences)
Follow these strictly unless the user explicitly asks to change them:

1. **Restraint ("덜어냄의 미학")**:
   - No AI-sounding filler/TMI prose (e.g., avoid `"centers on"`, `"leverage"`, `"Prospective graduate applicant"`, helper hints like `"Hover to expand"`, or unnecessary em-dashes).
   - Keep descriptions concise, factual, and direct.
2. **100% English UI**:
   - All navigation, headings, buttons, dates, and descriptions must be in English.
   - Exception: original Korean blog post titles/bodies and the small Korean name beside the Hero `h1` (`김건표`).
3. **Color & Typography (Zero AI-Blue)**:
   - Keep the notebook paper palette (`#f6f6f9` desk, `#ffffff` sheet, `#b8262f` crimson margin rail/markers, `#e0601f` burnt orange, `#0a6c80` teal). Never introduce generic AI-blue accents.
   - Keep `Source Serif 4` (display H1), `IBM Plex Sans` + `Noto Sans KR` (body), `IBM Plex Mono` (UI/metadata), and `1140px` max sheet width.
4. **Navigation & Links**:
   - Top-right nav only (`Home`, `CV ↗`, `Blog`) + Home-only numbered TOC strip below the header double rule. Do not add a top-left logo or duplicate `CV` link.
   - Every external link (`http://`, `https://`, `assets/cv.pdf`) must open in a new tab (`target="_blank" rel="noopener noreferrer"`).
   - Footer stays minimal (`© Geonpyo Kim` only — no location text).
5. **Publications Integrity**:
   - Do **not** list tech-stack keyword rows (`stack`) under publications; keep only verified personal contributions in `bullets`.
   - Never fabricate URLs, venues, or results, and never commit unsubmitted private paper PDFs to this public repo.
6. **Blog & Media Permanence**:
   - **Never hotlink** external CDN images (e.g., Tistory/Kakao CDN or Notion signed S3 URLs expire). Always download images locally into `assets/images/blog/<slug>/` and reference them relatively (`assets/images/blog/<slug>/fig1.png`).
   - Posts without meaningful figures should have `thumbnail: ""` (text card on `/blog/`).
   - Do not include `Original Tistory` links in blog post headers.
   - Videos added to `assets/videos/projects/` must be web-compatible **H.264 MP4** (not HEVC), kept compact (< ~5 MB), with a `.jpg` poster.

---

## 3. Local Build, Verification & Windows Environment Notes
- **Python**: `python build.py` (Python 3.12 with `Pillow` installed).
- **Local preview**: `python -m http.server 8000 --directory dist`
- **Windows `git` gotcha**: Bare `git` may hit an `Access is denied` shim in `System32`. Use `& "C:\Program Files\Git\cmd\git.exe"` if `git` fails.
- **No Node.js**: `node` / `npm` are not installed on this machine; keep `build.py` pure Python stdlib.
- **Always verify before pushing**:
  1. Run `python build.py` and confirm zero errors.
  2. Check that all local `src`/`href`/`poster` paths in `dist/` resolve to real files and external links include `target="_blank"`.
  3. Commit source files (`data/`, `content/`, `assets/`, `build.py`, `styles/`, etc.) — never commit `dist/`.
  4. Push to `main` and confirm the `Deploy to GitHub Pages` GitHub Actions workflow succeeds.
