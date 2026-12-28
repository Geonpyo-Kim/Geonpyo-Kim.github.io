# Geonpyo Kim — Academic Portfolio (`geonpyo-kim.github.io`)

Minimal academic portfolio & technical blog built with a zero-dependency Python 3 static generator (`build.py`) and automatically deployed to **GitHub Pages** on every push to `main`.

## Local Preview

```powershell
python build.py
python -m http.server 8000 --directory dist
```

Then open `http://localhost:8000` in your browser.

## How to Update Content

All content is separated from design (`styles/site.css` / `build.py`):

- **Profile, Bio, Scholar/Zotero links** → edit `data/profile.json`
- **News** → edit `data/news.json` (drop photos into `assets/images/news/`)
- **Publications** → edit `data/publications.json` (drop figures/GIFs into `assets/images/pubs/`)
- **Experience / Education / Awards / Scholarships** → edit `data/cv_sections.json`
- **Side Projects** → edit `data/side_builds.json` (drop screenshots/MP4s into `assets/images/projects/` or `assets/videos/projects/`)
- **Blog Posts (Markdown + KaTeX Math)** → add a new `.md` file in `content/blog/` (e.g., `2026-12-28-my-note.md`)
- **CV PDF** → overwrite `assets/cv.pdf`

After editing, commit and push to `main`:

```powershell
git add .
git commit -m "Update portfolio"
git push
```

GitHub Actions automatically runs `python build.py` and updates `https://geonpyo-kim.github.io` within ~30–60 seconds.
