---
title: Site Guide
author: Maintainers
layout: "single"
---

# Site Guide

This guide describes the current [Hugo](https://gohugo.io/) + [PaperMod](https://github.com/adityatelange/hugo-PaperMod) layout, maintenance scripts, blog generation flow, and publishing behavior.

## Source of Truth

- Edit source files in `content/`.
- `public/` is generated output only (`hugo --minify`).
- Run backup before non-trivial updates:

```bash
bash scripts/backup-site.sh
```

## Current Structure

- `content/blog/YYYY/*.md` → blog post source files grouped by year
- `content/about.md` → about page
- `content/resume.md` → resume page
- `content/site-guide.md` → this guide
- `content/search.md` → search page (PaperMod Fuse.js)
- `content/_index.md` → homepage
- `content/blog/_index.md` → blog section page
- `hugo.toml` → site configuration (menu, params, taxonomies)
- `assets/css/extended/custom.css` → theme colour overrides
- `assets/css/extended/syntax.css` → code syntax token colours
- `layouts/` → Hugo template overrides and render hooks
- `layouts/_default/_markup/render-link.html` → link hook: external links open in a new tab; links to unpublished posts show as "Coming soon"
- `layouts/_default/_markup/render-codeblock-mermaid.html` → Mermaid diagram support
- `layouts/partials/extend_head.html` → favicon + fonts
- `layouts/partials/extend_footer.html` → site footer + Mermaid JS
- `layouts/404.html` → custom 404 page
- `archetypes/blog.md` → new post template
- `static/favicon.svg` → site favicon. `favicon.ico`, `favicon-16x16.png`, `favicon-32x32.png`, and `apple-touch-icon.png` are rendered from it for the theme's icon links. `hugo.toml` points the Safari pinned-tab icon at the SVG.
- `static/images/grobauskas-profile.jpg` → default social-share image (600x600 square, used with the X "summary" card)
- `code/<project>/` → scripts and data behind posts, each with a README; not built into the site
- `themes/PaperMod/` → PaperMod theme (git submodule)
- `alignment/` → AI writing style alignment (not site content)

## Scripts

- Create a new blog post:

```bash
hugo new blog/2026/my-post-title.md
```

This creates a post from `archetypes/blog.md` with pre-filled front matter and `draft: true`.

- Local development server (includes drafts):

```bash
hugo server -D
```

- Production build:

```bash
hugo --minify
```

- Backup source:

```bash
bash scripts/backup-site.sh
```

- Audit `<!-- more -->` excerpt markers across all posts:

```bash
python scripts/audit-more-tags.py
```

- Audit non-ASCII characters:

```bash
python scripts/audit-unicode.py [--fix]
```

## Blog Post Requirements

Each post file should include front matter similar to `archetypes/blog.md`.

Recommended fields:

- `title`
- `description`
- `author`
- `date` (`YYYY-MM-DD`)
- `started` (`YYYY-MM-DD`, optional: the day I started writing; `hugo new` fills it in. Hugo ignores it, and no template shows it.)
- `updated` (`YYYY-MM-DD`, optional — Hugo reads this as `lastmod`)
- `tags` (list)
- `draft` (`true` or `false`)

Tags:

- Capitalize each tag ("Database", not "database"), and reuse an existing tag before making a new one.
- Give every post in a series one shared series tag (such as "DBA Roles"), so `/tags/<series>/` lists the whole series.
- Posts in a series share the same base tags, then add topic tags only where they fit the post.

Behavior:

- `draft: true` posts are excluded from production builds (visible with `hugo server -D`).
- Posts are sorted by `date` descending.
- Excerpt is content above `<!-- more -->` (Hugo's native `.Summary` split).
- If `updated` is present, Hugo displays it as the last modified date.
- RSS feed generated automatically at `/index.xml`.
- Tags taxonomy at `/tags/`.

Closing lines (from December 2026 on):

- End each post with a `## Links` section, then these two lines:

```markdown
**Disclosure:** Generative AI tools were used to edit this article. The author has reviewed the final copy and takes full responsibility for its content.

**Disclaimer:** This article is based on my _personal_ observations. The views are my own, not those of my employer.
```

- Every post has them, including posts from before December 2026 (added December 2026 without changing their `updated` dates).

What goes in `## Links`, in this order:

1. **Series posts** (if the post is part of a series): every other post in the series, in reading order, ending with any methods page. Use each post's real title and the same description in every post, such as "part 2, hiring, transferable skills, and career paths". Posts that aren't live yet show as "Coming soon", so list them all.
2. **My other posts and files**: ones the body links to or clearly builds on, plus any scripts and data for the post.
3. **External sources**: every source the body links to or relies on for a claim, plus relevant further reading. Label them "Title - Source" (site or author), such as "Conway's Law - Martin Fowler". Skip the suffix when the title already names the source, such as "SFIA 9 Levels of Responsibility".

- One link per line, with " - " and a short description after it. Several pages from one source can share a line, such as related SFIA skill pages.
- Leave out images, figure data files, and in-page anchors; a "Scripts and data" link covers the data files.

## Route and Link Behavior

- Blog post URLs: `/blog/YYYY/post-slug/`
- About: `/about/`
- Resume: `/resume/`
- Tags: `/tags/`
- Search: `/search/`
- RSS: `/index.xml`
- Scripts and data live in `code/<project>/`, outside the site build. Link to them on GitHub: `https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/tree/main/code/<project>` for the folder (GitHub shows its README) and `https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/blob/main/code/<project>/<file>` for one file. These links work only after the files are pushed.
- Links to `/blog/` posts that aren't in the build (draft or future-dated) render as plain text with a "Coming soon" hover tip (`layouts/_default/_markup/render-link.html`, `.link-pending` in `custom.css`). Each one logs a Hugo warning, so a warning in a `hugo -D -F` build means a typo.

## Staggered Series Releases

- Commit the whole series at once with `draft: false` and future dates in reading order.
- Give each date a time and a `Z` (UTC); `hugo.toml` sets no time zone.
- The daily deploy at 10:17 UTC (5:17 a.m. US Eastern, 2:17 a.m. Pacific) publishes anything dated before it, so date posts 10:00 UTC or earlier.
- Earlier posts link to later ones as normal; those links switch on the day the target goes live.
- Preview the full series with `hugo server -D -F` (`-D` alone hides future posts).
- To release a whole series on one day instead, give every post the same date and space the times a minute apart in reverse reading order: the intro gets the latest time, the last part the earliest. The home page lists newest first, so it then reads top to bottom in series order. The theme's next and previous links run backward through the series, but they show post titles. Then promote one post a day on social media.

## CI / Deploy

- `.github/workflows/deploy.yml` runs `hugo --minify` and publishes on every push to `main`, on manual trigger, and daily at 10:17 UTC (so future-dated posts go live on their date).
- GitHub Pages publishes from `public/` via the `actions/deploy-pages` action.
- PaperMod theme is a git submodule — the workflow checks out submodules automatically.
- CNAME file is copied into `public/` during build.
- Enable publishing in the repo under **Settings → Pages → Source → GitHub Actions**.

## Editing Standards

- Keep CSS and theme changes in `assets/css/extended/custom.css`.
- Keep syntax highlighting in `assets/css/extended/syntax.css`.
- Preserve accessibility (contrast, readable type, visible focus states).
- For figures, label the comparison directly. Use a common scale for measured values, identify the source and denominator, and distinguish editorial examples from measurements. Include the takeaway in text so it doesn't depend on color or on opening an image.
- Put long platform-specific detail (such as Db2 utility steps) in a `<details>` block with a `<summary>` line, after a short plain-language version in the text. Leave a blank line after `<summary>` and before `</details>` so the Markdown inside renders. The block is styled in `custom.css`.
- Avoid run-on sentences. Split two full sentences joined by ", and". Split chains of three or more full sentences or long clauses too. Short ", but" contrasts and ", so" cause-and-effect pairs are fine.
- Use blockquotes for takeaways only. Examples, caveats, and definitions go in plain text; give a long example (like a sample job ad) its own small heading instead.
- For a callout, such as a dated update note at the top of a post, use GitHub alert syntax: `> [!NOTE] Update (Month YYYY)` on the first line, then the text on `>` lines. The title is optional. `layouts/_default/_markup/render-blockquote.html` renders it as a boxed note, styled in `custom.css`. Plain blockquotes are unaffected.
- Update this guide if structure, scripts, or route behavior changes.

## Style Review Sandbox

Use this collapsible block when testing content rendering during style changes.

<details>
  <summary>Markdown cheat sheet</summary>

### Headings

# H1 Heading

## H2 Heading

### H3 Heading

#### H4 Heading

### Text styles

Regular text, **bold text**, _italic text_, and ~~strikethrough~~.

Inline code example: `hugo server -D`

### Links

- Standard link: [Hugo Project](https://gohugo.io/)
- Auto-style check: [Chris Grobauskas Site](https://www.grobauskas.com)

### Lists

- Unordered item 1
  - Nested item 1.1
  - Nested item 1.2
- Unordered item 2

1. Ordered item 1
2. Ordered item 2
3. Ordered item 3

### Task list

- [x] Completed item
- [ ] Pending item

### Blockquote

> This is a blockquote for spacing, border, and contrast checks.
>
> It can span multiple lines.

### Callout

> [!NOTE] Callout title
> This is a callout for spacing, border, and contrast checks.

### Horizontal rule

---

### Table

| Left | Center | Right |
| :--- | :----: | ----: |
| A    |   B    |     C |
| 10   |   20   |    30 |

### Code blocks

```bash
bash scripts/backup-site.sh
hugo --minify
```

```python
def hello(name: str) -> str:
    return f"Hello, {name}"
```

```json
{
  "site": "hugo",
  "theme": "PaperMod"
}
```

### HTML block

<div style="padding:0.5rem; border:1px dashed currentColor; border-radius:6px;">
  HTML preview block for rendering checks.
</div>

### Escaped markdown (literal)

\# Literal heading text

\- Literal list item

</details>

## References

- Hugo: https://gohugo.io/
- PaperMod theme: https://github.com/adityatelange/hugo-PaperMod/
