"""
Static site generator for Geonpyo Kim's academic portfolio (https://geonpyo-kim.github.io).
Uses Python 3 standard library only — zero npm / node_modules required.

Usage:
    python build.py
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
BLOG_DIR = ROOT / "content" / "blog"
ASSETS_DIR = ROOT / "assets"
STYLES_DIR = ROOT / "styles"
DIST_DIR = ROOT / "dist"


# =============================================================================
# Pixel-art SVG sprites (matching keunhong.com notebook visual grammar)
# =============================================================================
ICONS = {
    "home": '<svg width="12" height="12" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><rect x="5" y="1" width="2" height="1" fill="#e0601f"/><rect x="3" y="2" width="6" height="1" fill="#e0601f"/><rect x="1" y="3" width="10" height="2" fill="#e0601f"/><rect x="2" y="5" width="8" height="6" fill="#23232d"/><rect x="5" y="7" width="2" height="4" fill="#ffffff"/></svg>',
    "cv": '<svg width="12" height="12" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><rect x="2" y="1" width="6" height="10" fill="#23232d"/><rect x="8" y="3" width="2" height="8" fill="#23232d"/><rect x="8" y="1" width="2" height="2" fill="#e0601f"/><rect x="4" y="4" width="4" height="1" fill="#ffffff"/><rect x="4" y="6" width="4" height="1" fill="#ffffff"/><rect x="4" y="8" width="3" height="1" fill="#ffffff"/></svg>',
    "blog": '<svg width="12" height="12" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><rect x="9" y="1" width="2" height="1" fill="#e0601f"/><rect x="8" y="2" width="3" height="1" fill="#e0601f"/><rect x="9" y="3" width="1" height="1" fill="#e0601f"/><rect x="7" y="3" width="2" height="1" fill="#23232d"/><rect x="6" y="4" width="3" height="1" fill="#23232d"/><rect x="5" y="5" width="3" height="1" fill="#23232d"/><rect x="4" y="6" width="3" height="1" fill="#23232d"/><rect x="3" y="7" width="3" height="1" fill="#23232d"/><rect x="2" y="8" width="3" height="1" fill="#23232d"/><rect x="1" y="9" width="2" height="1" fill="#e0601f"/><rect x="2" y="10" width="1" height="1" fill="#e0601f"/><rect x="1" y="10" width="1" height="1" fill="#23232d"/></svg>',
    "email": '<svg width="11" height="11" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><rect x="1" y="2" width="10" height="8" fill="none" stroke="#e0601f" stroke-width="1.5"/><path d="M1 3l5 4 5-4" fill="none" stroke="#23232d" stroke-width="1.2"/></svg>',
    "scholar": '<svg width="11" height="11" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><rect x="1" y="4" width="10" height="2" fill="#e0601f"/><rect x="3" y="2" width="6" height="2" fill="#23232d"/><rect x="3" y="6" width="6" height="4" fill="#23232d"/></svg>',
    "github": '<svg width="11" height="11" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><rect x="3" y="2" width="6" height="7" fill="#23232d"/><rect x="2" y="4" width="8" height="4" fill="#23232d"/><rect x="4" y="4" width="1" height="2" fill="#e0601f"/><rect x="7" y="4" width="1" height="2" fill="#e0601f"/></svg>',
    "linkedin": '<svg width="11" height="11" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><rect x="1" y="1" width="10" height="10" fill="none" stroke="#23232d" stroke-width="1.4"/><rect x="3" y="5" width="1.5" height="4" fill="#e0601f"/><rect x="3" y="3" width="1.5" height="1.2" fill="#e0601f"/><rect x="6" y="5" width="3" height="4" fill="#23232d"/></svg>',
    "zotero": '<span class="zotero-grass" aria-hidden="true"><span style="background:#f3cbb2"></span><span style="background:#e0601f"></span><span style="background:#b8262f"></span></span>',
    "trophy": '<svg width="14" height="14" viewBox="0 0 14 14" shape-rendering="crispEdges" aria-hidden="true"><rect x="3" y="2" width="8" height="5" fill="#e0601f"/><rect x="1" y="3" width="2" height="3" fill="#23232d"/><rect x="11" y="3" width="2" height="3" fill="#23232d"/><rect x="4" y="7" width="6" height="2" fill="#e0601f"/><rect x="6" y="9" width="2" height="2" fill="#23232d"/><rect x="4" y="11" width="6" height="2" fill="#23232d"/></svg>',
    "scroll": '<svg width="14" height="14" viewBox="0 0 14 14" shape-rendering="crispEdges" aria-hidden="true"><rect x="3" y="2" width="8" height="8" fill="#23232d"/><rect x="5" y="4" width="4" height="1" fill="#ffffff"/><rect x="5" y="6" width="4" height="1" fill="#ffffff"/><rect x="4" y="10" width="2" height="3" fill="#e0601f"/><rect x="8" y="10" width="2" height="3" fill="#e0601f"/></svg>',
    "robot": '<svg width="14" height="14" viewBox="0 0 14 14" shape-rendering="crispEdges" aria-hidden="true"><rect x="6" y="1" width="2" height="2" fill="#e0601f"/><rect x="2" y="3" width="10" height="8" fill="#23232d"/><rect x="4" y="5" width="2" height="2" fill="#ffffff"/><rect x="8" y="5" width="2" height="2" fill="#ffffff"/><rect x="5" y="9" width="4" height="1" fill="#e0601f"/></svg>',
    "robot_teal": '<svg width="14" height="14" viewBox="0 0 14 14" shape-rendering="crispEdges" aria-hidden="true"><rect x="6" y="1" width="2" height="2" fill="#0a6c80"/><rect x="2" y="3" width="10" height="8" fill="#23232d"/><rect x="4" y="5" width="2" height="2" fill="#ffffff"/><rect x="8" y="5" width="2" height="2" fill="#ffffff"/><rect x="5" y="9" width="4" height="1" fill="#0a6c80"/></svg>',
    "star": '<svg width="14" height="14" viewBox="0 0 14 14" shape-rendering="crispEdges" aria-hidden="true"><rect x="6" y="1" width="2" height="2" fill="#e0601f"/><rect x="4" y="3" width="6" height="2" fill="#e0601f"/><rect x="2" y="5" width="10" height="2" fill="#23232d"/><rect x="4" y="7" width="6" height="2" fill="#23232d"/><rect x="3" y="9" width="3" height="3" fill="#e0601f"/><rect x="8" y="9" width="3" height="3" fill="#e0601f"/></svg>',
    "shield": '<svg width="14" height="14" viewBox="0 0 14 14" shape-rendering="crispEdges" aria-hidden="true"><rect x="3" y="2" width="8" height="6" fill="#23232d"/><rect x="4" y="8" width="6" height="2" fill="#23232d"/><rect x="5" y="10" width="4" height="2" fill="#23232d"/><rect x="5" y="4" width="4" height="1" fill="#e0601f"/><rect x="4" y="6" width="6" height="1" fill="#e0601f"/></svg>',
    "chevron": '<svg width="11" height="11" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true"><path d="M2.5 4.5L6 8l3.5-3.5"/></svg>',
}


def load_json(name: str) -> dict:
    with open(DATA_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


def esc(text: str) -> str:
    return html.escape(text, quote=True)


# =============================================================================
# Lightweight Math-Safe Markdown Parser (preserves $...$ and $$...$$ for KaTeX)
# =============================================================================
def parse_frontmatter(raw: str) -> tuple[dict, str]:
    raw = raw.lstrip("\ufeff")
    if not raw.startswith("---"):
        return {}, raw
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw
    meta_block, body = parts[1], parts[2].lstrip("\r\n")
    meta: dict[str, str] = {}
    for line in meta_block.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            v = v[1:-1]
        meta[k.strip()] = v
    return meta, body


def render_inline(text: str, prefix: str) -> str:
    # Protect inline code & LaTeX math tokens before formatting
    tokens: list[str] = []

    def stash(val: str) -> str:
        idx = len(tokens)
        tokens.append(val)
        return f"\x00T{idx}\x00"

    # Inline code
    text = re.sub(r"`([^`]+)`", lambda m: stash(f"<code>{esc(m.group(1))}</code>"), text)
    # Inline math $...$ (single line, not $$)
    text = re.sub(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", lambda m: stash(f"${esc(m.group(1))}$"), text)

    # Escape remaining HTML safely
    text = esc(text)

    # Images inline ![alt](src)
    def repl_img(m: re.Match) -> str:
        alt, src = m.group(1), m.group(2)
        if not src.startswith(("http://", "https://", "/")):
            src = prefix + src
        return f'<img src="{src}" alt="{alt}" loading="lazy" />'

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, text)

    # Links [label](url)
    def repl_link(m: re.Match) -> str:
        label, url = m.group(1), m.group(2)
        ext = ' target="_blank" rel="noopener noreferrer"' if url.startswith(("http://", "https://")) else ""
        return stash(f'<a href="{url}"{ext}>{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Bare URLs
    text = re.sub(
        r"(https?://[^\s<]+)",
        lambda m: stash(f'<a href="{m.group(1)}" target="_blank" rel="noopener noreferrer">{m.group(1)}</a>'),
        text,
    )

    # Bold and italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)

    # Restore tokens
    for i, val in enumerate(tokens):
        text = text.replace(f"\x00T{i}\x00", val)
    return text


def render_markdown(md: str, prefix: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block ```
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{esc(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{esc(chr(10).join(code_lines))}</code></pre>")
            continue

        # Display math block $$ ... $$
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                out.append(f"<p>{esc(stripped)}</p>")
                i += 1
                continue
            math_lines = [stripped]
            i += 1
            while i < n:
                math_lines.append(lines[i])
                if lines[i].strip().endswith("$$"):
                    i += 1
                    break
                i += 1
            out.append("<p>" + esc("\n".join(math_lines)) + "</p>")
            continue

        # Markdown pipe table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            def split_row(row_str: str) -> list[str]:
                inner = row_str.strip()
                if inner.startswith("|"):
                    inner = inner[1:]
                if inner.endswith("|"):
                    inner = inner[:-1]
                return [c.strip() for c in inner.split("|")]

            headers = split_row(stripped)
            i += 2
            body_rows = []
            while i < n and lines[i].strip().startswith("|"):
                body_rows.append(split_row(lines[i].strip()))
                i += 1
            ths = "".join(f"<th>{render_inline(h, prefix)}</th>" for h in headers)
            trs = []
            for r in body_rows:
                while len(r) < len(headers):
                    r.append("")
                tds = "".join(f"<td>{render_inline(c, prefix)}</td>" for c in r[: len(headers)])
                trs.append(f"<tr>{tds}</tr>")
            out.append(
                f'<div class="nb-table-wrap"><table><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'
            )
            continue

        # Headings
        m_head = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if m_head:
            level = min(4, max(2, len(m_head.group(1))))
            out.append(f"<h{level}>{render_inline(m_head.group(2), prefix)}</h{level}>")
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^[-*_]{3,}$", stripped):
            out.append('<hr style="border:none;border-top:1px solid var(--nb-line);margin:24px 0;" />')
            i += 1
            continue

        # Standalone image figure ![caption](src)
        m_fig = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_fig:
            alt, src = m_fig.group(1), m_fig.group(2)
            if not src.startswith(("http://", "https://", "/")):
                src = prefix + src
            cap = f"<figcaption>{esc(alt)}</figcaption>" if alt else ""
            out.append(f'<figure><img src="{esc(src)}" alt="{esc(alt)}" loading="lazy" />{cap}</figure>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            q_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote>{render_inline(' '.join(q_lines), prefix)}</blockquote>")
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            items = []
            while i < n and re.match(r"^[-*+]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*+]\s+", "", lines[i].strip()))
                i += 1
            lis = "".join(f"<li>{render_inline(it, prefix)}</li>" for it in items)
            out.append(f"<ul>{lis}</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            lis = "".join(f"<li>{render_inline(it, prefix)}</li>" for it in items)
            out.append(f"<ol>{lis}</ol>")
            continue

        # Paragraph
        para = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", ">", "```", "$$", "|"))
                or re.match(r"^[-*+]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
                or re.match(r"^!\[[^\]]*\]\([^)]+\)$", nxt)
            ):
                break
            para.append(nxt)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para), prefix)}</p>")

    return "\n".join(out)


def load_blog_posts() -> list[dict]:
    posts = []
    if not BLOG_DIR.exists():
        return posts
    for path in sorted(BLOG_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        slug = meta.get("slug") or path.stem
        posts.append(
            {
                "slug": slug,
                "title": meta.get("title", slug),
                "date": meta.get("date", "2026-01-01"),
                "category": meta.get("category", "Notes"),
                "lang": meta.get("lang", "KR"),
                "summary": meta.get("summary", ""),
                "thumbnail": meta.get("thumbnail", ""),
                "thumbnailLabel": meta.get("thumbnailLabel", "Note"),
                "sourceUrl": meta.get("sourceUrl", ""),
                "body": body,
            }
        )
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


# =============================================================================
# Shared HTML Layout
# =============================================================================
def render_layout(
    *,
    title: str,
    description: str,
    active_nav: str,
    prefix: str,
    cv_path: str,
    body_html: str,
    ga_id: str = "",
    og_url: str = "",
    og_image: str = "",
    og_image_dims: tuple[int, int] | None = None,
    og_type: str = "website",
    sub_header_html: str = "",
    include_katex: bool = False,
    extra_script: str = "",
) -> str:
    og_lines = [
        f'  <meta property="og:type" content="{esc(og_type)}" />',
        f'  <meta property="og:title" content="{esc(title)}" />',
        f'  <meta property="og:description" content="{esc(description)}" />',
    ]
    if og_url:
        og_lines.append(f'  <meta property="og:url" content="{esc(og_url)}" />')
    if og_image:
        og_lines.append(f'  <meta property="og:image" content="{esc(og_image)}" />')
        if og_image_dims:
            og_lines.append(f'  <meta property="og:image:width" content="{og_image_dims[0]}" />')
            og_lines.append(f'  <meta property="og:image:height" content="{og_image_dims[1]}" />')
        og_lines.append('  <meta name="twitter:card" content="summary_large_image" />')
        og_lines.append(f'  <meta name="twitter:image" content="{esc(og_image)}" />')
    else:
        og_lines.append('  <meta name="twitter:card" content="summary" />')
    og_lines.append(f'  <meta name="twitter:title" content="{esc(title)}" />')
    og_lines.append(f'  <meta name="twitter:description" content="{esc(description)}" />')
    og_head = "\n" + "\n".join(og_lines)

    ga_head = ""
    if ga_id:
        ga_esc = esc(ga_id)
        ga_head = f"""
  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={ga_esc}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{ga_esc}');
  </script>"""

    katex_head = ""
    if include_katex:
        katex_head = """
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"
    onload="renderMathInElement(document.body, {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}], throwOnError:false});"></script>"""

    home_href = f"{prefix}index.html" if prefix else "./"
    # On GitHub Pages, clean relative directory links work both locally and on GitHub Pages
    home_link = prefix if prefix else "./"
    blog_link = f"{prefix}blog/"
    cv_link = f"{prefix}{cv_path}"

    nav_home_cls = "nb-nav-item is-active" if active_nav == "home" else "nb-nav-item"
    nav_blog_cls = "nb-nav-item is-active" if active_nav == "blog" else "nb-nav-item"
    header_cls = "nb-header nb-header--with-toc" if sub_header_html else "nb-header"
    sub_header_block = f"\n{sub_header_html}" if sub_header_html else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />{og_head}{ga_head}
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&family=Noto+Sans+KR:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,400;8..60,500;8..60,600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{prefix}styles/site.css" />{katex_head}
</head>
<body>
  <div class="nb-wrap">
    <div class="nb-sheet">
      <header class="{header_cls}">
        <nav class="nb-nav" aria-label="Primary">
          <a href="{home_link}" id="nav-home" class="{nav_home_cls}">{ICONS["home"]}<span>Home</span></a>
          <a href="{cv_link}" target="_blank" rel="noopener noreferrer" class="nb-nav-item">{ICONS["cv"]}<span>CV</span><span class="nb-nav-ext" aria-hidden="true">↗</span></a>
          <a href="{blog_link}" id="nav-blog" class="{nav_blog_cls}">{ICONS["blog"]}<span>Blog</span></a>
        </nav>
      </header>{sub_header_block}

      <main>
{body_html}
      </main>

      <footer class="nb-footer">
        <span>© Geonpyo Kim</span>
      </footer>
    </div>
  </div>

  <!-- Lightbox Modal (supports both images and videos) -->
  <div id="nb-lightbox" class="nb-lightbox" role="dialog" aria-modal="true" aria-hidden="true">
    <div id="nb-lightbox-box" class="nb-lightbox-box">
      <img id="nb-lightbox-img" src="" alt="" />
      <video id="nb-lightbox-video" controls autoplay loop muted playsinline style="display:none;"></video>
      <div class="nb-lightbox-foot">
        <span id="nb-lightbox-cap"></span>
        <button type="button" id="nb-lightbox-close" class="nb-btn nb-btn--sm">Close</button>
      </div>
    </div>
  </div>

  <script>
    (function () {{
      // Ensure every external link opens in a new tab safely
      document.querySelectorAll('a[href^="http://"], a[href^="https://"]').forEach(function (a) {{
        if (a.hostname && a.hostname !== window.location.hostname) {{
          a.setAttribute('target', '_blank');
          a.setAttribute('rel', 'noopener noreferrer');
        }}
      }});

      // Expandable click-to-pin toggle (works smoothly alongside desktop hover)
      document.querySelectorAll('[data-expandable]').forEach(function (el) {{
        el.addEventListener('click', function (e) {{
          if (e.target.closest('a, button')) return;
          el.classList.toggle('is-pinned');
        }});
      }});

      // Lightbox (images + videos)
      var lb = document.getElementById('nb-lightbox');
      var lbBox = document.getElementById('nb-lightbox-box');
      var lbImg = document.getElementById('nb-lightbox-img');
      var lbVideo = document.getElementById('nb-lightbox-video');
      var lbCap = document.getElementById('nb-lightbox-cap');
      var lbClose = document.getElementById('nb-lightbox-close');

      function closeLb() {{
        if (!lb) return;
        lb.classList.remove('is-open');
        lb.setAttribute('aria-hidden', 'true');
        if (lbBox) lbBox.classList.remove('nb-lightbox-box--video');
        if (lbVideo) {{
          lbVideo.pause();
          lbVideo.removeAttribute('src');
          lbVideo.load();
          lbVideo.style.display = 'none';
        }}
        if (lbImg) lbImg.style.display = 'block';
      }}

      document.querySelectorAll('[data-lightbox-src]').forEach(function (btn) {{
        btn.addEventListener('click', function (e) {{
          e.stopPropagation();
          if (lbBox) lbBox.classList.remove('nb-lightbox-box--video');
          if (lbVideo) {{
            lbVideo.pause();
            lbVideo.removeAttribute('src');
            lbVideo.style.display = 'none';
          }}
          lbImg.style.display = 'block';
          lbImg.src = btn.getAttribute('data-lightbox-src');
          lbImg.alt = btn.getAttribute('data-lightbox-cap') || '';
          lbCap.textContent = btn.getAttribute('data-lightbox-cap') || '';
          lb.classList.add('is-open');
          lb.setAttribute('aria-hidden', 'false');
        }});
      }});

      document.querySelectorAll('[data-lightbox-video-src]').forEach(function (btn) {{
        btn.addEventListener('click', function (e) {{
          e.stopPropagation();
          if (lbBox) lbBox.classList.add('nb-lightbox-box--video');
          if (lbImg) {{
            lbImg.style.display = 'none';
            lbImg.removeAttribute('src');
          }}
          if (lbVideo) {{
            lbVideo.style.display = 'block';
            lbVideo.src = btn.getAttribute('data-lightbox-video-src');
            lbVideo.currentTime = 0;
            var playPromise = lbVideo.play();
            if (playPromise && playPromise.catch) playPromise.catch(function () {{}});
          }}
          lbCap.textContent = btn.getAttribute('data-lightbox-cap') || '';
          lb.classList.add('is-open');
          lb.setAttribute('aria-hidden', 'false');
        }});
      }});

      if (lb) {{
        lb.addEventListener('click', function (e) {{
          if (e.target === lb) closeLb();
        }});
      }}
      if (lbClose) lbClose.addEventListener('click', closeLb);
      document.addEventListener('keydown', function (e) {{
        if (e.key === 'Escape') closeLb();
      }});
    }})();
    {extra_script}
  </script>
</body>
</html>
"""


# =============================================================================
# Component Renderers
# =============================================================================
def render_build_media(item: dict, prefix: str, allow_lightbox: bool = False) -> str:
    media = item.get("media", "")
    mtype = item.get("mediaType", "")
    if media:
        src = media if media.startswith(("http://", "https://")) else f"{prefix}{media}"
        bg = item.get("mediaBg", "#ffffff")
        fit = item.get("mediaFit", "cover")
        if media.lower().endswith((".mp4", ".webm")):
            poster = item.get("poster", "")
            poster_attr = ""
            if poster:
                p_src = poster if poster.startswith(("http://", "https://")) else f"{prefix}{poster}"
                poster_attr = f' poster="{esc(p_src)}"'
            lb_attrs = (
                f' data-lightbox-video-src="{esc(src)}" data-lightbox-cap="{esc(item["title"])}" style="background:{esc(bg)};cursor:zoom-in;" title="Click to enlarge video"'
                if allow_lightbox
                else f' style="background:{esc(bg)}"'
            )
            return f'<div class="build-media"{lb_attrs}><video src="{esc(src)}"{poster_attr} style="object-fit:{esc(fit)};pointer-events:none;" autoplay loop muted playsinline></video></div>'
        lb_attrs = f' data-lightbox-src="{esc(src)}" data-lightbox-cap="{esc(item["title"])}" style="background:{esc(bg)};cursor:zoom-in;"' if allow_lightbox else f' style="background:{esc(bg)}"'
        return f'<div class="build-media"{lb_attrs}><img src="{esc(src)}" alt="{esc(item["title"])}" style="object-fit:{esc(fit)}" loading="lazy" /></div>'

    if mtype == "placeholder-ros2":
        return """<div class="build-media"><div class="mock-ros2">
          <div class="mock-ros2-top"><span>ROS 2 Jazzy</span><span style="color:#ffb28a">Video soon</span></div>
          <div class="mock-ros2-body">
            <div>$ ros2 launch</div>
            <div style="color:#ffffff">leader → follower</div>
          </div>
        </div></div>"""

    if mtype == "placeholder-widget":
        return """<div class="build-media"><div class="mock-widget">
          <div class="mock-widget-top"><span>AI Quota</span><span style="color:#ffb28a">64%</span></div>
          <div class="mock-widget-bars">
            <div class="mock-bar"><span style="width:64%;background:#e0601f"></span></div>
            <div class="mock-bar"><span style="width:38%;background:#32b5cc"></span></div>
          </div>
        </div></div>"""

    return """<div class="build-media"><div class="mock-zotero">
      <span>Zotero Log</span>
      <div class="mock-grass-grid">
        <span style="background:#f2f2f6"></span><span style="background:#f7d5bf"></span><span style="background:#e0601f"></span><span style="background:#b8262f"></span><span style="background:#f7d5bf"></span><span style="background:#ee9d6d"></span><span style="background:#e0601f"></span>
        <span style="background:#f7d5bf"></span><span style="background:#f2f2f6"></span><span style="background:#ee9d6d"></span><span style="background:#e0601f"></span><span style="background:#b8262f"></span><span style="background:#f7d5bf"></span><span style="background:#e0601f"></span>
      </div>
    </div></div>"""


def render_project_card(item: dict, prefix: str, archive: bool = False) -> str:
    cls = "build-card build-card--archive" if archive else "build-card"
    badge = ""
    if archive and item.get("featured"):
        cls += " build-card--featured"
        badge = '<span class="build-badge">★ Featured</span>'

    meta_parts = [p for p in [item.get("year", "").strip(), item.get("context", "").strip()] if p]
    meta_html = f'<div class="build-meta">{esc(" · ".join(meta_parts))}</div>' if meta_parts else ""
    status_html = f' <span class="build-status">({esc(item["status"])})</span>' if item.get("status") else ""

    links_html = "".join(
        f'<a href="{esc(lk["url"])}" target="_blank" rel="noopener noreferrer" class="nb-btn nb-btn--sm">{esc(lk["label"])}</a>'
        for lk in item.get("links", [])
        if lk.get("url")
    )
    links_block = f'<div class="pub-btn-group build-actions">{links_html}</div>' if links_html else ""
    tag = "h2" if archive else "h3"

    return f"""            <article class="{cls}">
              {render_build_media(item, prefix, allow_lightbox=True)}
              <div style="min-width:0">
                {meta_html}
                <div class="build-title-row">
                  <{tag} class="build-title">{esc(item["title"])}{status_html}</{tag}>
                  {badge}
                </div>
                <p class="build-desc">{esc(item["description"])}</p>
                {links_block}
              </div>
            </article>"""


def render_pub_card(pub: dict) -> str:
    code_cls = "pub-code--rail" if pub.get("codeColor", "rail") == "rail" else "pub-code--current"
    bg = pub.get("mediaBg", "#ffffff")
    links_html = "".join(
        f'<a href="{esc(lk["url"])}" target="_blank" rel="noopener noreferrer" class="nb-btn nb-btn--sm">{esc(lk["label"])}</a>'
        for lk in pub.get("links", [])
        if lk.get("url")
    )
    bullets_html = "".join(f"<li>{esc(b)}</li>" for b in pub.get("bullets", []))
    stack_html = f'<p class="pub-stack">{esc(pub["stack"])}</p>' if pub.get("stack") else ""

    return f"""          <article class="pub-card nb-dim-item" data-expandable>
            <div class="pub-media" style="background:{esc(bg)}">
              <img src="{esc(pub["media"])}" alt="{esc(pub.get("mediaAlt", pub["title"]))}" loading="lazy" />
            </div>
            <div class="pub-body">
              <h3 class="pub-title"><span class="pub-code {code_cls}">[{esc(pub["code"])}]</span>{esc(pub["title"])}</h3>
              <p class="pub-authors">{pub["authorsHtml"]}</p>
              <p class="pub-venue">{pub["venueHtml"]}</p>
              <div class="pub-actions">
                <div class="pub-btn-group">{links_html}</div>
                <span class="nb-chevron-btn" aria-label="Toggle details">{ICONS["chevron"]}</span>
              </div>
              <div class="nb-drawer">
                <div class="nb-drawer-inner">
                  <div class="nb-drawer-body pub-detail">
                    <ul>{bullets_html}</ul>
                    {stack_html}
                  </div>
                </div>
              </div>
            </div>
          </article>"""


def build_home(profile: dict, news: dict, pubs: dict, cv_sec: dict, builds: dict, posts: list[dict]) -> str:
    # Hero
    bio_html = "".join(f"<p>{p}</p>" for p in profile["bio"])
    links_parts = []
    for lk in profile["links"]:
        icon = ICONS.get(lk.get("icon", ""), "")
        cls = "nb-btn"
        if lk.get("accent"):
            cls += " nb-btn--accent"
        note_html = f' <span class="nb-btn-note">({esc(lk["note"])})</span>' if lk.get("note") else ""
        if lk.get("url"):
            ext = ' target="_blank" rel="noopener noreferrer"' if lk["url"].startswith("http") else ""
            links_parts.append(f'<a href="{esc(lk["url"])}"{ext} class="{cls}">{icon}<span>{esc(lk["label"])}{note_html}</span></a>')
        else:
            cls += " nb-btn--muted"
            links_parts.append(f'<span class="{cls}" title="Coming soon">{icon}<span>{esc(lk["label"])}{note_html}</span></span>')

    hero_html = f"""        <section class="nb-hero">
          <div class="nb-portrait" onclick="this.classList.toggle('is-swapped')" title="Hover or tap">
            <img src="{esc(profile["portraitMain"])}" alt="{esc(profile["name"])}" class="portrait-main" />
            <img src="{esc(profile["portraitHover"])}" alt="{esc(profile["name"])} alternate" class="portrait-alt" />
          </div>
          <div>
            <div class="nb-name-row">
              <h1 class="nb-h1">{esc(profile["name"])}</h1>
              <span class="nb-kr-name">{esc(profile.get("koreanName", ""))}</span>
            </div>
            <div class="nb-bio">{bio_html}</div>
            <div class="nb-links">{''.join(links_parts)}</div>
          </div>
        </section>"""

    # 1. News (Uniform Rail + Compact Cards)
    initial_n = int(news.get("initialVisible", 4))
    news_items = news.get("items", [])
    news_rows = []
    for idx, item in enumerate(news_items):
        is_extra = idx >= initial_n
        row_cls = "news-row"
        if is_extra:
            row_cls += " news-extra is-hidden"
        if idx == initial_n - 1 or idx == len(news_items) - 1:
            row_cls += " is-last-visible"
        row_id = ' id="news-cutoff-row"' if idx == initial_n - 1 else ""
        marker_cls = "news-marker news-marker--accent" if item.get("accent") else "news-marker"
        icon_svg = ICONS.get(item.get("icon", "scroll"), ICONS["scroll"])

        photo_html = ""
        card_cls = "news-card"
        if item.get("photo"):
            card_cls += " news-card--photo"
            pos = item.get("photoPosition", "center center")
            cap = item.get("photoCaption", "")
            photo_html = f"""<div class="news-photo-wrap">
                  <button type="button" class="news-photo-thumb" data-lightbox-src="{esc(item["photo"])}" data-lightbox-cap="{esc(cap)}" aria-label="View image: {esc(cap)}">
                    <img src="{esc(item["photo"])}" alt="{esc(cap)}" style="object-position:{esc(pos)};" loading="lazy" />
                  </button>
                  <div class="news-photo-peek"><img src="{esc(item["photo"])}" alt="" /></div>
                </div>"""

        news_rows.append(f"""            <li class="{row_cls}"{row_id}>
              <time class="news-date">{esc(item["date"])}</time>
              <div class="news-marker-cell"><div class="{marker_cls}">{icon_svg}</div></div>
              <div class="{card_cls}">
                <p>{item["html"]}</p>
                {photo_html}
              </div>
            </li>""")

    extra_count = max(0, len(news_items) - initial_n)
    news_toggle_html = (
        f'<div class="news-more-wrap"><button type="button" id="news-toggle" class="nb-btn nb-btn--sm" data-extra="{extra_count}">More ({extra_count})</button></div>'
        if extra_count > 0
        else ""
    )

    news_sec = f"""        <section class="nb-sec" id="news">
          <h2 class="nb-h2"><span class="nb-h2-title"><span class="nb-h2-num">1</span>News</span></h2>
          <ol class="news-list">
{chr(10).join(news_rows)}
          </ol>
          {news_toggle_html}
        </section>"""

    # 2. Publications
    intl_cards = "\n".join(render_pub_card(p) for p in pubs.get("international", []))
    dom_cards = "\n".join(render_pub_card(p) for p in pubs.get("domestic", []))
    dom_block = (
        f"""          <div class="pub-divider"><span>Domestic Conference</span></div>
{dom_cards}"""
        if dom_cards
        else ""
    )

    pubs_sec = f"""        <section class="nb-sec" id="publications">
          <h2 class="nb-h2" style="margin-bottom:10px;">
            <span class="nb-h2-title"><span class="nb-h2-num">2</span>Publications</span>
            <span class="nb-h2-meta">* equal contribution · † corresponding author</span>
          </h2>
          <p class="pub-legend">
            <strong>P</strong> Preprint / Under Review · <strong>C</strong> Conference · <strong>J</strong> Journal · <strong>D</strong> Domestic Conference
          </p>
          <div class="pub-list nb-dim-group">
{intl_cards}
{dom_block}
          </div>
        </section>"""

    # 3. Research Experience
    exp_rows = []
    for ex in cv_sec.get("experience", []):
        bullets = "".join(f"<li>{esc(b)}</li>" for b in ex.get("bullets", []))
        exp_rows.append(f"""            <div class="nb-expand-row nb-dim-item" data-expandable>
              <div class="nb-row-grid">
                <span class="nb-row-date">{esc(ex["period"])}</span>
                <div class="nb-row-main"><strong>{esc(ex["org"])}</strong><span class="nb-row-sub">{esc(ex["role"])}</span></div>
                <span class="nb-chevron-btn" aria-label="Toggle details">{ICONS["chevron"]}</span>
              </div>
              <div class="nb-drawer"><div class="nb-drawer-inner"><div class="nb-drawer-body nb-row-detail"><ul>{bullets}</ul></div></div></div>
            </div>""")

    exp_sec = f"""        <section class="nb-sec" id="experience">
          <h2 class="nb-h2"><span class="nb-h2-title"><span class="nb-h2-num">3</span>Research Experience</span></h2>
          <div class="nb-rows nb-dim-group">
{chr(10).join(exp_rows)}
          </div>
        </section>"""

    # 4. Education (3-col aligned GPA rail)
    edu_rows = []
    for ed in cv_sec.get("education", []):
        gpa_lines = []
        for gi, g in enumerate(ed.get("gpa", [])):
            cls = ' class="edu-gpa-sub"' if gi > 0 else ""
            gpa_lines.append(f"<div{cls}>{esc(g)}</div>")
        edu_rows.append(f"""            <div class="edu-row">
              <span class="nb-row-date">{esc(ed["period"])}</span>
              <div>
                <div class="edu-inst">{esc(ed["institution"])}</div>
                <div class="edu-deg">{esc(ed["degree"])}</div>
              </div>
              <div class="edu-gpa">{''.join(gpa_lines)}</div>
            </div>""")

    edu_sec = f"""        <section class="nb-sec" id="education">
          <h2 class="nb-h2"><span class="nb-h2-title"><span class="nb-h2-num">4</span>Education</span></h2>
          <div class="edu-list">
{chr(10).join(edu_rows)}
          </div>
        </section>"""

    # Helper for Awards / Scholarships (icon-only chevron ONLY when detail exists)
    def render_honor_rows(items: list[dict]) -> str:
        out = []
        for it in items:
            if it.get("detail"):
                out.append(f"""            <div class="nb-expand-row nb-dim-item" data-expandable>
              <div class="nb-row-grid">
                <span class="nb-row-date">{esc(it["date"])}</span>
                <div class="nb-row-main"><strong>{esc(it["title"])}</strong><span class="nb-row-sub">· {esc(it["org"])}</span></div>
                <span class="nb-chevron-btn" aria-label="Toggle details">{ICONS["chevron"]}</span>
              </div>
              <div class="nb-drawer"><div class="nb-drawer-inner"><div class="nb-drawer-body nb-row-detail"><p>{esc(it["detail"])}</p></div></div></div>
            </div>""")
            else:
                out.append(f"""            <div class="nb-static-row">
              <div class="nb-row-grid nb-row-grid--static">
                <span class="nb-row-date">{esc(it["date"])}</span>
                <div class="nb-row-main"><strong>{esc(it["title"])}</strong><span class="nb-row-sub">· {esc(it["org"])}</span></div>
              </div>
            </div>""")
        return "\n".join(out)

    awards_sec = f"""        <section class="nb-sec" id="awards">
          <h2 class="nb-h2"><span class="nb-h2-title"><span class="nb-h2-num">5</span>Awards</span></h2>
          <div class="nb-rows nb-dim-group">
{render_honor_rows(cv_sec.get("awards", []))}
          </div>
        </section>"""

    schol_sec = f"""        <section class="nb-sec" id="scholarships">
          <h2 class="nb-h2"><span class="nb-h2-title"><span class="nb-h2-num">6</span>Scholarships</span></h2>
          <div class="nb-rows nb-dim-group">
{render_honor_rows(cv_sec.get("scholarships", []))}
          </div>
        </section>"""

    # 7. Recent Posts
    recent_posts = posts[:3]
    post_items_html = []
    for p in recent_posts:
        if p["thumbnail"]:
            thumb_src = p["thumbnail"]
            post_items_html.append(f"""            <a href="blog/{esc(p["slug"])}/" class="post-preview">
              <div class="post-thumb-sm"><img src="{esc(thumb_src)}" alt="" loading="lazy" /></div>
              <div style="min-width:0">
                <div class="post-preview-title">{esc(p["title"])}</div>
                <div class="post-preview-meta">{esc(p["category"])} · {esc(p["lang"])}</div>
              </div>
              <time class="post-preview-date">{esc(p["date"])}</time>
            </a>""")
        else:
            post_items_html.append(f"""            <a href="blog/{esc(p["slug"])}/" class="post-preview post-preview--no-thumb">
              <div style="min-width:0">
                <div class="post-preview-title">{esc(p["title"])}</div>
                <div class="post-preview-meta">{esc(p["category"])} · {esc(p["lang"])}</div>
              </div>
              <time class="post-preview-date">{esc(p["date"])}</time>
            </a>""")

    posts_sec = f"""        <section class="nb-sec" id="recent-posts">
          <h2 class="nb-h2">
            <span class="nb-h2-title"><span class="nb-h2-num">7</span>Recent Posts</span>
            <a href="blog/" class="nb-h2-link" data-save-posts-scroll>All posts ({len(posts)}) →</a>
          </h2>
          <div class="post-preview-list">
{chr(10).join(post_items_html)}
          </div>
        </section>"""

    # 8. Recent Side Projects
    all_projects = builds.get("items", [])
    recent_projects = all_projects[: int(builds.get("recentCount", 3))]
    project_cards = [render_project_card(p, "", archive=False) for p in recent_projects]

    builds_sec = f"""        <section class="nb-sec" id="side-projects">
          <h2 class="nb-h2">
            <span class="nb-h2-title"><span class="nb-h2-num">8</span>Recent Side Projects</span>
            <a href="projects/" class="nb-h2-link" data-save-projects-scroll>All ({len(all_projects)}) →</a>
          </h2>
          <div class="build-list">
{chr(10).join(project_cards)}
          </div>
        </section>"""

    home_script = """
    (function () {
      // News More / Less toggle
      var btn = document.getElementById('news-toggle');
      var open = false;
      if (btn) {
        var extraCount = btn.getAttribute('data-extra');
        btn.addEventListener('click', function () {
          open = !open;
          document.querySelectorAll('.news-extra').forEach(function (el) {
            el.classList.toggle('is-hidden', !open);
          });
          var cutoff = document.getElementById('news-cutoff-row');
          if (cutoff) cutoff.classList.toggle('is-last-visible', !open);
          btn.textContent = open ? 'Less' : ('More (' + extraCount + ')');
        });
      }

      // Save scroll Y when entering Side Projects or Blog from Home sections
      document.querySelectorAll('[data-save-projects-scroll]').forEach(function (a) {
        a.addEventListener('click', function () {
          try { sessionStorage.setItem('nb_projects_scroll_y', String(window.scrollY)); } catch (e) {}
        });
      });
      document.querySelectorAll('[data-save-posts-scroll]').forEach(function (a) {
        a.addEventListener('click', function () {
          try {
            sessionStorage.setItem('nb_posts_scroll_y', String(window.scrollY));
            sessionStorage.setItem('nb_entered_blog_from_home', '1');
          } catch (e) {}
        });
      });
      var topNavBlog = document.getElementById('nav-blog');
      if (topNavBlog) {
        topNavBlog.addEventListener('click', function () {
          try { sessionStorage.removeItem('nb_entered_blog_from_home'); } catch (e) {}
        });
      }

      // Restore exact scroll Y when returning from /projects/ or /blog/
      try {
        if (sessionStorage.getItem('nb_return_from_projects') === '1') {
          sessionStorage.removeItem('nb_return_from_projects');
          var savedY = parseInt(sessionStorage.getItem('nb_projects_scroll_y') || '', 10);
          if (!isNaN(savedY)) {
            window.scrollTo({ top: savedY, behavior: 'instant' });
          } else {
            var sec = document.getElementById('side-projects');
            if (sec) sec.scrollIntoView({ behavior: 'instant' });
          }
        } else if (sessionStorage.getItem('nb_return_from_posts') === '1') {
          sessionStorage.removeItem('nb_return_from_posts');
          var savedPostY = parseInt(sessionStorage.getItem('nb_posts_scroll_y') || '', 10);
          if (!isNaN(savedPostY)) {
            window.scrollTo({ top: savedPostY, behavior: 'instant' });
          } else {
            var psec = document.getElementById('recent-posts');
            if (psec) psec.scrollIntoView({ behavior: 'instant' });
          }
        }
      } catch (e) {}
    })();
    """

    toc_html = """      <nav class="nb-toc" aria-label="Page sections">
        <a href="#news"><span class="nb-toc-num">1</span>News</a>
        <a href="#publications"><span class="nb-toc-num">2</span>Publications</a>
        <a href="#experience"><span class="nb-toc-num">3</span>Experience</a>
        <a href="#education"><span class="nb-toc-num">4</span>Education</a>
        <a href="#awards"><span class="nb-toc-num">5</span>Awards</a>
        <a href="#scholarships"><span class="nb-toc-num">6</span>Scholarships</a>
        <a href="#recent-posts"><span class="nb-toc-num">7</span>Posts</a>
        <a href="#side-projects"><span class="nb-toc-num">8</span>Side Projects</a>
      </nav>"""

    site_url = profile.get("siteUrl", "").rstrip("/")
    og_img_rel = profile.get("ogImage", "").lstrip("/")
    og_img_abs = f"{site_url}/{og_img_rel}" if (site_url and og_img_rel) else ""
    body = "\n\n".join([hero_html, news_sec, pubs_sec, exp_sec, edu_sec, awards_sec, schol_sec, posts_sec, builds_sec])
    return render_layout(
        title=profile["siteTitle"],
        description=profile["siteDescription"],
        active_nav="home",
        prefix="",
        cv_path=profile["cvPath"],
        body_html=body,
        ga_id=profile.get("gaMeasurementId", ""),
        og_url=f"{site_url}/" if site_url else "",
        og_image=og_img_abs,
        og_image_dims=(1200, 630) if og_img_abs else None,
        sub_header_html=toc_html,
        extra_script=home_script,
    )


def build_blog_index(profile: dict, posts: list[dict]) -> str:
    categories: list[str] = []
    for p in posts:
        if p["category"] not in categories:
            categories.append(p["category"])

    filter_btns = [f'<button type="button" class="blog-filter-btn is-active" data-cat="ALL">All ({len(posts)})</button>']
    for cat in categories:
        cnt = sum(1 for p in posts if p["category"] == cat)
        filter_btns.append(f'<button type="button" class="blog-filter-btn" data-cat="{esc(cat)}">{esc(cat)} ({cnt})</button>')

    cards = []
    for p in posts:
        summary_html = f'<p class="blog-card-summary">{esc(p["summary"])}</p>' if p["summary"] else ""
        if p["thumbnail"]:
            thumb_src = p["thumbnail"] if p["thumbnail"].startswith(("http://", "https://")) else f'../{p["thumbnail"]}'
            cards.append(f"""          <a href="{esc(p["slug"])}/" class="blog-card" data-category="{esc(p["category"])}">
            <div class="blog-card-thumb" style="padding:0"><img src="{esc(thumb_src)}" alt="{esc(p["title"])}" loading="lazy" /></div>
            <div>
              <div class="post-preview-meta">{esc(p["date"])} · {esc(p["category"])} · {esc(p["lang"])}</div>
              <h2 class="blog-card-title">{esc(p["title"])}</h2>
              {summary_html}
            </div>
          </a>""")
        else:
            cards.append(f"""          <a href="{esc(p["slug"])}/" class="blog-card blog-card--no-thumb" data-category="{esc(p["category"])}">
            <div>
              <div class="post-preview-meta">{esc(p["date"])} · {esc(p["category"])} · {esc(p["lang"])}</div>
              <h2 class="blog-card-title">{esc(p["title"])}</h2>
              {summary_html}
            </div>
          </a>""")

    body = f"""        <section>
          <div class="nb-page-head">
            <h1 class="nb-h1">Blog</h1>
            <a href="../" id="blog-back" class="nb-back-btn"><span class="nb-back-arrow" aria-hidden="true">←</span><span>Back to Home</span></a>
          </div>
          <div class="blog-filters">{''.join(filter_btns)}</div>
          <div class="blog-card-list">
{chr(10).join(cards)}
          </div>
        </section>"""

    filter_script = """
    (function () {
      var btns = document.querySelectorAll('.blog-filter-btn');
      var cards = document.querySelectorAll('.blog-card');
      btns.forEach(function (b) {
        b.addEventListener('click', function () {
          var cat = b.getAttribute('data-cat');
          btns.forEach(function (x) { x.classList.toggle('is-active', x === b); });
          cards.forEach(function (c) {
            c.style.display = (cat === 'ALL' || c.getAttribute('data-category') === cat) ? '' : 'none';
          });
        });
      });

      var back = document.getElementById('blog-back');
      if (back) {
        back.addEventListener('click', function () {
          try {
            if (sessionStorage.getItem('nb_entered_blog_from_home') === '1') {
              sessionStorage.removeItem('nb_entered_blog_from_home');
              sessionStorage.setItem('nb_return_from_posts', '1');
            }
          } catch (e) {}
        });
      }
    })();
    """

    site_url = profile.get("siteUrl", "").rstrip("/")
    og_img_rel = profile.get("ogImage", "").lstrip("/")
    og_img_abs = f"{site_url}/{og_img_rel}" if (site_url and og_img_rel) else ""
    return render_layout(
        title=f"Blog — {profile['siteTitle']}",
        description=f"Paper notes and technical blog by {profile['name']}.",
        active_nav="blog",
        prefix="../",
        cv_path=profile["cvPath"],
        body_html=body,
        ga_id=profile.get("gaMeasurementId", ""),
        og_url=f"{site_url}/blog/" if site_url else "",
        og_image=og_img_abs,
        og_image_dims=(1200, 630) if og_img_abs else None,
        extra_script=filter_script,
    )


def build_blog_post(profile: dict, post: dict) -> str:
    prefix = "../../"
    body_html_rendered = render_markdown(post["body"], prefix)

    body = f"""        <article>
          <div class="post-header">
            <a href="../" class="nb-back-btn nb-back-btn--sm" style="margin-bottom:16px;"><span class="nb-back-arrow" aria-hidden="true">←</span><span>All posts</span></a>
            <h1 class="post-article-title">{esc(post["title"])}</h1>
            <div class="post-article-meta">{esc(post["date"])} · {esc(post["category"])} · {esc(post["lang"])}</div>
          </div>
          <div class="nb-prose">
{body_html_rendered}
          </div>
        </article>"""

    site_url = profile.get("siteUrl", "").rstrip("/")
    og_img_rel = profile.get("ogImage", "").lstrip("/")
    post_thumb = post.get("thumbnail", "").strip()
    if post_thumb:
        og_img_abs = post_thumb if post_thumb.startswith(("http://", "https://")) else (f"{site_url}/{post_thumb.lstrip('/')}" if site_url else "")
        og_dims = None
    else:
        og_img_abs = f"{site_url}/{og_img_rel}" if (site_url and og_img_rel) else ""
        og_dims = (1200, 630) if og_img_abs else None

    return render_layout(
        title=f"{post['title']} — {profile['siteTitle']}",
        description=post.get("summary") or post["title"],
        active_nav="blog",
        prefix=prefix,
        cv_path=profile["cvPath"],
        body_html=body,
        ga_id=profile.get("gaMeasurementId", ""),
        og_url=f"{site_url}/blog/{post['slug']}/" if site_url else "",
        og_image=og_img_abs,
        og_image_dims=og_dims,
        og_type="article",
        include_katex=True,
    )


def build_side_projects_page(profile: dict, builds: dict) -> str:
    prefix = "../"
    # Sort featured first in the archive while keeping newest order within each group
    items = sorted(builds.get("items", []), key=lambda x: (0 if x.get("featured") else 1))
    cards = [render_project_card(b, prefix, archive=True) for b in items]

    body = f"""        <section>
          <div class="nb-page-head">
            <h1 class="nb-h1">Side Projects</h1>
            <a href="../#side-projects" id="projects-back" class="nb-back-btn"><span class="nb-back-arrow" aria-hidden="true">←</span><span>Back to Home</span></a>
          </div>
          <div class="build-list">
{chr(10).join(cards)}
          </div>
        </section>"""

    projects_script = """
    (function () {
      function markReturn() {
        try { sessionStorage.setItem('nb_return_from_projects', '1'); } catch (e) {}
      }
      var back = document.getElementById('projects-back');
      var navHome = document.getElementById('nav-home');
      if (back) back.addEventListener('click', markReturn);
      if (navHome) {
        navHome.href = '../#side-projects';
        navHome.addEventListener('click', markReturn);
      }
    })();
    """

    site_url = profile.get("siteUrl", "").rstrip("/")
    og_img_rel = profile.get("ogImage", "").lstrip("/")
    og_img_abs = f"{site_url}/{og_img_rel}" if (site_url and og_img_rel) else ""
    return render_layout(
        title=f"Side Projects — {profile['siteTitle']}",
        description=f"Side projects, robotics builds, and coursework by {profile['name']}.",
        active_nav="home",
        prefix=prefix,
        cv_path=profile["cvPath"],
        body_html=body,
        ga_id=profile.get("gaMeasurementId", ""),
        og_url=f"{site_url}/projects/" if site_url else "",
        og_image=og_img_abs,
        og_image_dims=(1200, 630) if og_img_abs else None,
        extra_script=projects_script,
    )


def main() -> None:
    profile = load_json("profile.json")
    news = load_json("news.json")
    pubs = load_json("publications.json")
    cv_sec = load_json("cv_sections.json")
    builds = load_json("side_builds.json")
    posts = load_blog_posts()

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)

    # Copy static styles & assets
    shutil.copytree(STYLES_DIR, DIST_DIR / "styles")
    shutil.copytree(ASSETS_DIR, DIST_DIR / "assets")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # Home
    (DIST_DIR / "index.html").write_text(build_home(profile, news, pubs, cv_sec, builds, posts), encoding="utf-8")

    # Blog index & posts
    blog_out = DIST_DIR / "blog"
    blog_out.mkdir(parents=True, exist_ok=True)
    (blog_out / "index.html").write_text(build_blog_index(profile, posts), encoding="utf-8")

    for post in posts:
        post_dir = blog_out / post["slug"]
        post_dir.mkdir(parents=True, exist_ok=True)
        (post_dir / "index.html").write_text(build_blog_post(profile, post), encoding="utf-8")

    # Side Projects archive (+ clean redirect from legacy /builds/)
    projects_out = DIST_DIR / "projects"
    projects_out.mkdir(parents=True, exist_ok=True)
    (projects_out / "index.html").write_text(build_side_projects_page(profile, builds), encoding="utf-8")

    builds_redirect = DIST_DIR / "builds"
    builds_redirect.mkdir(parents=True, exist_ok=True)
    (builds_redirect / "index.html").write_text(
        '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8" /><meta http-equiv="refresh" content="0; url=../projects/" /><link rel="canonical" href="../projects/" /><title>Redirecting…</title></head><body><p>Redirecting to <a href="../projects/">Side Projects</a>…</p></body></html>',
        encoding="utf-8",
    )

    print(f"Built site into {DIST_DIR} ({len(posts)} blog posts).")


if __name__ == "__main__":
    main()
