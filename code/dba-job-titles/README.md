# DBA role series: scripts and data

The scripts and data behind the measured figures in my
[DBA role series](https://www.grobauskas.com/blog/2026/dba-roles-series/). The
[methods page](https://www.grobauskas.com/blog/2026/hiring-dbas-methods/)
explains the approach in plain language; this file has the exact rules and the
commands to reproduce each piece.

**AI-generated code.** The Python scripts were written with GitHub Copilot and
Claude Code from my requirements. I reviewed the code and its output. Each
script says so in its header.

To get a copy, clone the repository and change to this folder:

```sh
git clone https://github.com/chrisgrobauskas/chrisgrobauskas.github.io.git
cd chrisgrobauskas.github.io/code/dba-job-titles
```

Run every command from this folder (the one that holds `scripts/` and `data/`).
The scripts use only the Python standard library, so there's nothing to install.
They were last run with Python 3.15.

## What each published figure comes from

| Post | Figure or table | Kind | Built by | From |
| :--- | :--- | :--- | :--- | :--- |
| Part 1 | Figure 1, `dba-vs-data-engineer-term-share.svg` | Measured | `build_term_share_chart.py` | `data/linkedin-postings.json`, `data/himalayas-postings.json` |
| Part 1 | Count tables, `posting-theme-counts.html` | Measured | `build_term_share_chart.py` | Same two snapshots |
| Part 1 | "Work area / Role titles" table | Framework titles, my grouping | `shortlist_database_roles.py` | `data/frameworks/matched_titles.csv` |
| Part 1, methods | Analytics spot check (8 of 20) and Mainframe count (7 of 154) | AI-labeled sample, regex counts | `check_theme_precision.py` | Kaggle ZIP, `data/theme-precision-linkedin.json` |
| Part 2 | Figure 1, `database-skill-layers.svg` | Illustration | No script; drawn from my description | Product documentation linked in the post |
| Part 2 | Figure 2, `sfia-dba-skill-levels.svg` | Reference | `build_sfia_levels_chart.py` | Level ranges typed in from each skill's SFIA 9 page |
| Part 3 | Figure 1, `horizontal-data-teams.svg` | Illustration | No script; drawn from my description | My recommendation |
| Part 4 | Figure 1, `database-role-spectrum.svg` | Opinion | `build_role_charts.py` | The `MATRIX` typed into the script |

The two illustrations have no script or data behind them. I described what
they should show, and GitHub Copilot and Claude Code drew the SVGs. They show
examples and recommendations, not data.

## What's here

| Path | What it is |
| :--- | :--- |
| `scripts/sample_postings.py` | Collects ads from one source into a snapshot of counts (needs the Kaggle ZIP or network access) |
| `scripts/test_sample_postings.py` | Regression tests for the title rules and filters |
| `scripts/build_term_share_chart.py` | Draws Figure 1 and its count tables from the snapshots, offline |
| `scripts/test_measured_figures.py` | Checks a redraw against the snapshots |
| `scripts/check_theme_precision.py` | Spot-checks keyword matches and counts platform mentions in the LinkedIn sample |
| `scripts/fetch_framework_roles.py` | Collects O\*NET, ESCO and SFIA titles that contain "data" (needs network access) |
| `scripts/shortlist_database_roles.py` | Picks and groups the operational database titles, offline |
| `scripts/build_role_charts.py` | Draws the part 4 role matrix from a hand-typed table |
| `scripts/build_sfia_levels_chart.py` | Draws the part 2 SFIA skill-level chart from hand-typed level ranges |
| `data/linkedin-postings.json`, `data/himalayas-postings.json` | The two posting snapshots: group sizes and theme counts |
| `data/theme-precision-linkedin.json` | Spot-check counts and platform mention counts for LinkedIn |
| `data/frameworks/manifest.json` | When the framework titles were collected, and from which versions |
| `data/frameworks/matched_titles.csv` | Every framework title that matched `\bdata` |
| `data/frameworks/operational_titles.csv` | The titles I kept, with their source records |
| `data/frameworks/grouped_operational_titles.csv` | The part 1 table, by work area |

### What's not here

- **Ad text.** Only counts are published. The snapshots can redraw Figure 1
  and check its arithmetic, but they can't reclassify titles or test new
  keywords. For that, rerun the collector.
- **Framework descriptions and skills.** The fetcher saves titles only. No
  published figure uses the rest, and SFIA's text is copyright the SFIA
  Foundation.

## 1. Redraw Figure 1 (offline)

```sh
python3 scripts/build_term_share_chart.py --output-dir redraw
python3 scripts/test_measured_figures.py --figures redraw
```

The chart script won't overwrite files, so use a new folder each time. The
output should match the site's copies in `../../static/images/dba-roles/`
byte for byte.

## 2. Rebuild the role-title table (offline)

```sh
python3 scripts/shortlist_database_roles.py
```

This rewrites `operational_titles.csv` and `grouped_operational_titles.csv` in
`data/frameworks/` from `matched_titles.csv`. Which titles to keep, and the seven work areas, are my
editorial choices in the script's lists, not framework classifications.

Three titles in the part 1 table come from me, not from a framework: Database
System Administrator, Database System Programmer and Database Reliability
Engineer. In `grouped_operational_titles.csv` they have an
empty `framework_titles` column.

To refresh the framework titles first (needs network access, and replaces
`matched_titles.csv` and `manifest.json`):

```sh
python3 scripts/fetch_framework_roles.py
python3 scripts/shortlist_database_roles.py
```

The fetcher checks each title and its alternate or example titles for the
case-insensitive pattern `\bdata`, which also matches "database". It caches
downloads under `data/frameworks/cache/`; `--refresh` ignores the cache. The
published list came from O\*NET release 31.0, the ESCO API and SFIA 9 on
November 22, 2026 (see `manifest.json`). Newer releases may add or drop titles.

## 3. Redraw the role matrix (offline)

```sh
python3 scripts/build_role_charts.py
```

This writes `data/images/database-role-spectrum.svg`. Copy it to
`../../static/images/dba-roles/` to publish. The marks come from the `MATRIX` text
in the script, which is my recommendation.

### Redraw the SFIA skill-level chart (offline)

```sh
python3 scripts/build_sfia_levels_chart.py
```

This writes `data/images/sfia-dba-skill-levels.svg`. Copy it to
`../../static/images/dba-roles/` to publish. The level ranges in `SKILLS` were
typed in from each skill's SFIA 9 page in December 2026; only levels with
skill-specific descriptions count. The grouping is mine.

## 4. Collect a new posting sample

```sh
python3 scripts/test_sample_postings.py
python3 scripts/sample_postings.py --linkedin-zip /path/to/kaggle-v13.zip --output linkedin-new.json
python3 scripts/sample_postings.py --himalayas --output himalayas-new.json
python3 scripts/build_term_share_chart.py --snapshots linkedin-new.json himalayas-new.json --output-dir new-figures
```

- **LinkedIn:** download the
  [Kaggle v13 ZIP](https://api.kaggle.com/v1/datasets/download/arshkon/linkedin-job-postings?datasetVersionNumber=13).
  The collector checks its SHA-256 and reads `postings.csv` in file order, so a
  rerun reproduces `data/linkedin-postings.json`. I confirmed this on
  December 8, 2026: a fresh download had the pinned hash, and the rerun matched
  the published file byte for byte.
- **Himalayas:** the API is live and unversioned. A new run gives a new sample;
  it can't reproduce the December 2, 2026 one.

### The rules, exactly

These are in `sample_postings.py`:

1. **Title groups.** Case-insensitive, word-bounded matches on the job title:
   - Database Administrator: `database administrator` or `DBA`
   - Database Engineer: `database engineer`
   - Data Engineer: `data engineer`
   - Database Reliability Engineer: `database reliability engineer`,
     `database site reliability engineer`, `database SRE` or `DBRE`

   A title must match exactly one group. Titles with manager, director, head,
   VP, vice president, chief or executive are skipped. These are specific
   phrases, so "Site Reliability Engineer, Database" isn't counted. The
   LinkedIn sample has no Database Reliability Engineer titles.
2. **Filters.** Strip HTML, then require at least 80 words, at least 12% of
   them from a short list of common English words. Within each source, keep
   only the first ad for each title and employer pair, and drop any ad whose
   first 60 words match an earlier ad.
3. **Themes.** An ad counts toward a theme if its lowercased text matches the
   theme's regex at least once, anywhere in the ad (including benefits and
   company boilerplate). The regexes are in `THEMES` and saved in each
   snapshot.
4. **Himalayas searches.** Results are read in API order, up to 25 pages each
   for `database administrator` and `DBA`, 30 each for `database engineer`
   and `data engineer`, 15 for `database reliability engineer` and 5 for
   `DBRE`. The search term only finds candidates; the title rules above decide
   the group. `pages_read` in the snapshot shows where each search ended.

Group sizes are sample sizes, not counts of openings.

## 5. Spot-check the keyword matches

A theme count says an ad matched a keyword, not that the job does that work.
`check_theme_precision.py` checks this on LinkedIn only, because the Himalayas
snapshot keeps no ad text.

It rebuilds the accepted LinkedIn ads, confirms they match
`data/linkedin-postings.json`, then draws (with a fixed seed) up to 20 matching
ads per theme for the Database Administrator and Data Engineer groups. For
each one it keeps about 25 words around the first match. Write that review file
**outside this repo**, label each row `RELEVANT` or `NOT` using the rubric
saved in the output, then tally:

```sh
python3 scripts/check_theme_precision.py --linkedin-zip /path/to/kaggle-v13.zip --write-review ~/review.csv
python3 scripts/check_theme_precision.py --linkedin-zip /path/to/kaggle-v13.zip --labels ~/review.csv --output precision-new.json
```

**The published labels were assigned by an AI assistant (Claude Code) and I
haven't reviewed them one by one.** Most themes held up. "Analytics and
reporting" didn't for DBA ads: only 8 of 20 sampled matches were real reporting
or BI work, and many of the rest were phrases like "strong analytical skills".
Read the DBA analytics share as an upper bound.

The same file counts ads in each title group that mention Db2
(`\bdb2\b|\budb\b`), Mainframe or z/OS (`mainframe|z/os|\bzos\b`), Oracle,
SQL Server (`sql server|mssql`), PostgreSQL (`postgres`) and MySQL. These are
regex counts, not reviewed labels. For example, 7 of the 154 LinkedIn DBA ads
matched the Mainframe pattern. A rerun reproduces these counts; it also lists
the Database Reliability Engineer group with zero ads, which the published file
leaves out.

## Sources and licensing

- [LinkedIn Job Postings (2023-2024), Kaggle version 13](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/versions/13),
  by Arsh Koneru and contributors, including `zoeyyuzou`. The LinkedIn counts
  here are an adaptation under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [Himalayas job search API](https://himalayas.app/jobs/api/search?q=database%20administrator&page=1).
- [O\*NET database](https://www.onetcenter.org/database.html), release 31.0,
  National Center for O\*NET Development, under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [ESCO API](https://ec.europa.eu/esco/api/doc/esco_api_doc.html), European
  Commission; reuse requires attribution.
- SFIA 9 [skills JSON](https://sfia-online.org/en/tools-and-resources/prompt-gallery/data/skills.json/@@download/file),
  [levels JSON](https://sfia-online.org/en/tools-and-resources/prompt-gallery/data/levels.json/@@download/file)
  and [role-family page](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles).
  SFIA content is copyright the SFIA Foundation; check its
  [licensing terms](https://sfia-online.org/en/about-sfia/licensing-sfia)
  before reuse. Only SFIA titles are included here, not skill descriptions.
