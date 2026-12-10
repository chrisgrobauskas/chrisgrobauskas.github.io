"""Draw Figure 1 in part 1 of the DBA role series, and its count tables.

Used for: part 1 of the DBA role series, "DBA, Database Engineer, or Data Engineer?"
  - dba-vs-data-engineer-term-share.svg  (Figure 1)
  - posting-theme-counts.html            (the "See the counts" link)

Inputs: the two saved posting snapshots, data/linkedin-postings.json and
data/himalayas-postings.json, written by sample_postings.py. They hold only
counts, never ad text.

Run from the dba-job-titles folder (standard library only, no network):

    python3 scripts/build_term_share_chart.py --output-dir redraw

The script refuses to overwrite files, so pick a new output folder. To publish,
copy the two files to ../../static/images/dba-roles/ (the site's static folder).

Each share is (ads in the title group that mention the theme) / (ads in the
group). Groups under 30 ads also show the count and denominator, such as 6/16,
so small groups are easy to spot.

Written with GitHub Copilot and Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import argparse
from html import escape
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
SNAPSHOTS = [DATA / "linkedin-postings.json", DATA / "himalayas-postings.json"]
GROUPS = ("Database Administrator", "Database Engineer", "Data Engineer", "Database Reliability Engineer")
NO_ADS = "No ads in sample"
SMALL_N = 30  # columns with fewer ads also print the raw count beside each share
FILENAME = "dba-vs-data-engineer-term-share.svg"
# Shorter labels for the chart; the HTML tables keep the full theme names.
SHORT = {"High availability and DR": "High availability / DR",
         "Database security and access": "Security and access",
         "Data modeling and schema": "Modeling and schema",
         "Spark, Databricks, Snowflake": "Spark / Databricks / Snowflake"}

# Chart layout, in SVG pixels.
FIRST_COLUMN_X = 225  # left edge of the first title column
COLUMN_STEP = 108     # distance between title columns
BAR_WIDTH = 84        # a share of 100% draws a line this long
ROW_STEP = 29         # distance between theme rows


def period(sample):
    """Describe when a snapshot's ads were listed (LinkedIn) or fetched (Himalayas)."""
    if "listed_dates_utc" in sample:
        return "Listed " + " to ".join(sample["listed_dates_utc"]) + " (UTC)"
    return "Fetched " + sample["fetched_utc"] + " (UTC)"


def share(count, n):
    """Format count/n as a whole percent, or a dash when the group has no ads."""
    if not 0 <= count <= n:
        raise ValueError(f"Invalid document count: {count} of {n}")
    return f"{100 * count / n:.0f}%" if n else "—"


def ads(n):
    return f"{n} ads" if n else NO_ADS


def save(path, text):
    """Write a new file; mode "x" fails rather than overwrite a published figure."""
    with path.open("x", encoding="utf-8") as f:
        f.write(text)


def page(title, body):
    """Wrap an HTML body in a minimal standalone page."""
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{escape(title)}</title><style>body{{max-width:62rem;margin:2rem auto;'
            'padding:0 1rem;font:1rem/1.45 system-ui,sans-serif;color:#222}'
            '</style></head><body><main>\n' + body + '\n</main></body></html>\n')


def chart(samples):
    """Return the SVG for Figure 1: one panel per snapshot, themes down, titles across."""
    themes = list(samples[0]["themes"])
    if any(s["themes"] != samples[0]["themes"] for s in samples):
        raise ValueError("Snapshots use different theme definitions")
    panel_h = 128 + ROW_STEP * len(themes)
    height = 79 + len(samples) * panel_h
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="670" height="{height}" '
             f'viewBox="0 0 670 {height}" role="img" aria-labelledby="title desc">',
             '<title id="title">Share of ads mentioning each work theme</title>',
             '<desc id="desc">Two independent samples. Columns compare Database Administrator, '
             'Database Engineer, Data Engineer and Database Reliability Engineer. Each line\'s '
             'length shows the labeled share on a common zero to 100 percent scale. Titles with '
             f'fewer than {SMALL_N} ads also show the count. A dash marks a title with no ads '
             'in that sample.</desc>',
             '<metadata>LinkedIn counts adapted from Arsh Koneru and contributors, LinkedIn Job '
             'Postings (2023–2024), Kaggle v13, CC BY-SA 4.0. Other source: Himalayas job search API.</metadata>',
             '<rect width="100%" height="100%" fill="white"/>',
             '<g font-family="Arial, Helvetica, sans-serif" fill="#202827">']

    def text(x, y, value, size=15, bold=False, fill=None):
        weight = ' font-weight="bold"' if bold else ''
        color = f' fill="{fill}"' if fill else ''
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}"{weight}{color}>{escape(str(value))}</text>')

    text(10, 25, "Share of ads mentioning each theme", 23, True)
    for j, s in enumerate(samples):
        # Panel heading: source name, date range, then the title columns.
        y = 55 + j * panel_h
        text(10, y, s["source"], 19, True)
        text(10, y + 20, period(s), 14)
        for k, g in enumerate(GROUPS):
            x = FIRST_COLUMN_X + k * COLUMN_STEP
            words = g.split()  # one word per line, bottom-aligned
            for i, word in enumerate(words):
                text(x, y + 77 - 17 * (len(words) - 1 - i), word, 15, True)
            n = s["groups"][g]["n"]
            text(x, y + 95, ads(n), 14, fill=None if n else "#5f6b68")
        # One row per theme; each cell is its own <g> with a hover title.
        for i, t in enumerate(themes):
            row_y = y + 123 + i * ROW_STEP
            text(10, row_y, SHORT.get(t, t))
            for k, g in enumerate(GROUPS):
                group = s["groups"][g]
                n, count = group["n"], group["mentions"][t]
                x = FIRST_COLUMN_X + k * COLUMN_STEP
                label = share(count, n)
                if n:
                    parts.append(f'<g><title>{escape(t)} · {g}: {count}/{n} ({label})</title>')
                    text(x, row_y, label, 16)
                    if n < SMALL_N:
                        text(x + 48, row_y, f"{count}/{n}", 12, fill="#5f6b68")
                    parts.append(f'<path d="M{x} {row_y + 5}h{BAR_WIDTH * count / n:.3f}" '
                                 'stroke="#37665b" stroke-width="2.5"/>')
                else:
                    parts.append(f'<g><title>{escape(t)} · {g}: {NO_ADS.lower()}</title>')
                    text(x, row_y, label, 16, fill="#5f6b68")
                parts.append("</g>")
    text(10, height - 29, "Each ad counts once per theme. Compare titles within each sample.", 14)
    text(10, height - 11, f"Line length: share. Under {SMALL_N} ads, the count is shown too.", 14)
    return "\n".join(parts + ["</g></svg>", ""])


def tables(samples):
    """Return an HTML page with one count table per title per snapshot."""
    body = ['<h1>Ads mentioning each work theme</h1>',
            '<p>Each table compares titles within one source, not a change over time. '
            'Each ad counts at most once per theme. Some groups are small, so read their '
            'shares as rough. Database Reliability Engineer also covers Database Site '
            'Reliability Engineer, Database SRE and DBRE titles.</p>']
    for s in samples:
        body.append(f'<h2>{escape(s["source"])}</h2><p>{escape(period(s))}</p>')
        for name in GROUPS:
            g = s["groups"][name]
            if not g["n"]:
                body.append(f'<h3>{name} · {NO_ADS.lower()}</h3><p>No accepted ad in this sample had '
                            'this title, so there are no shares to report (not 0%).</p>')
                continue
            body.append(f'<h3>{name} · {ads(g["n"])}</h3><table style="text-align:left">'
                        '<thead><tr><th>Theme</th><th>Ads</th><th>Share</th></tr>'
                        '</thead><tbody>')
            for t in s["themes"]:
                c = g["mentions"][t]
                body.append(f'<tr><th scope="row">{escape(t)}</th><td>{c}</td>'
                            f'<td>{share(c, g["n"])}</td></tr>')
            body.append("</tbody></table>")
    body.append('<p>LinkedIn counts adapted from Arsh Koneru and contributors, '
                '<a href="https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/versions/13">'
                'Kaggle v13</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>). '
                'Remote sample: <a href="https://himalayas.app/jobs/api/search">Himalayas</a>.</p>')
    return page("Posting theme counts and shares", "\n".join(body))


def main():
    p = argparse.ArgumentParser(description="Draw Figure 1 and its count tables from the posting snapshots.")
    p.add_argument("--snapshots", type=Path, nargs=2, default=SNAPSHOTS, metavar=("LINKEDIN", "HIMALAYAS"),
                   help="snapshot JSON files (default: the two published snapshots in data/)")
    p.add_argument("--output-dir", type=Path, required=True, help="new folder for the SVG and HTML")
    args = p.parse_args()
    samples = [json.loads(f.read_text(encoding="utf-8")) for f in args.snapshots]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    save(args.output_dir / FILENAME, chart(samples))
    save(args.output_dir / "posting-theme-counts.html", tables(samples))


if __name__ == "__main__":
    main()
