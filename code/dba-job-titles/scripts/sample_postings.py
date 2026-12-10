"""Collect job ads from one source and save a NEW snapshot of counts (never ad text).

Used for: part 1 of the DBA role series. It wrote data/linkedin-postings.json and
data/himalayas-postings.json, which build_term_share_chart.py turns into Figure 1.

What it does, in order:
  1. Read ads from the pinned Kaggle LinkedIn ZIP (version 13) or the Himalayas API.
  2. Sort each ad into one of four title groups by its job title (title_group).
  3. Drop short, non-English and duplicate ads (select).
  4. For each group, count the ads that match each theme regex at least once
     (summarize). The snapshot keeps those counts and the group sizes.

Standard library only. Run from the dba-job-titles folder:

    python scripts/sample_postings.py --linkedin-zip /path/to/kaggle-v13.zip --output linkedin-new.json
    python scripts/sample_postings.py --himalayas --output himalayas-new.json

The Himalayas API is live and unversioned, so a new run will not reproduce the
published December 2, 2026 sample.

Written with GitHub Copilot and Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import html
import http.client
import io
import json
from pathlib import Path
import re
import time
import urllib.parse
import urllib.request
import zipfile

# SHA-256 of the Kaggle v13 ZIP the published snapshot came from.
KAGGLE_V13_SHA256 = "4890ecccfdbd6b7ec0e57af6012cae2e960ba74c10702f5957be365469acc7a4"
# Himalayas search terms and the most result pages to read for each.
QUERIES = {"database administrator": 25, "DBA": 25, "database engineer": 30, "data engineer": 30,
           "database reliability engineer": 15, "DBRE": 5}
# Title groups. A title must match exactly one pattern (case-insensitive).
TITLE_PATTERNS = {
    "Database Administrator": r"\bdatabase administrator\b|\bdba\b",
    "Database Engineer": r"\bdatabase engineer\b",
    "Data Engineer": r"\bdata engineer\b",
    "Database Reliability Engineer": (r"\bdatabase (?:site )?reliability engineer\b|\bdatabase sre\b"
                                      r"|\bdbre\b"),
}
# Titles with these words are leadership roles and are skipped.
LEADERSHIP = r"\b(?:manager|director|head|vp|vice president|chief|executive)\b"
# Common English words; an ad needs at least 12% of these to count as English.
ENGLISH_HINT = set("the and to of with you our will a in for".split())
# Work themes. An ad "mentions" a theme if its lowercased text matches the regex
# anywhere, including benefits or company boilerplate.
THEMES = {
    "Backup and recovery": r"backup|back-up|restore|recovery",
    "High availability and DR": r"high availability|disaster recovery|failover|\bha\b|\bdr\b",
    "Patching and upgrades": r"\bpatch|upgrade",
    "Database security and access": r"security|access control|privilege|permission|\bgrants?\b",
    "Performance tuning": r"tuning|query optimi|execution plan|\bindex",
    "Monitoring": r"monitor",
    "Data modeling and schema": r"data model|schema",
    "Pipelines": r"pipeline",
    "ETL / ELT": r"\betl\b|\belt\b",
    "Spark, Databricks, Snowflake": r"\bspark\b|databricks|snowflake",
    "Analytics and reporting": r"analytic|business intelligence|\bbi\b|reporting|dashboard",
    "Python": r"\bpython\b",
}


def title_group(title):
    """Return the one title group a job title belongs to, or None to skip the ad."""
    if re.search(LEADERSHIP, title, re.I):
        return None
    matches = [group for group, pattern in TITLE_PATTERNS.items() if re.search(pattern, title, re.I)]
    return matches[0] if len(matches) == 1 else None


def select(rows):
    """Return accepted lowercased texts per group, listed dates (UTC) and rows scanned.

    rows yields (title, company, description, listed_time in ms or None).
    """
    groups = {name: [] for name in TITLE_PATTERNS}
    seen_keys, seen_text = set(), set()
    dates = []
    scanned = 0
    for title, company, description, listed_date in rows:
        scanned += 1
        group = title_group(title)
        if group is None:
            continue
        # Strip HTML tags, then require 80+ words and enough common English words.
        text = html.unescape(re.sub(r"<[^>]+>", " ", description)).lower()
        words = re.findall(r"[a-z']+", text)
        if len(words) < 80 or sum(w in ENGLISH_HINT for w in words) / len(words) < 0.12:
            continue
        # Duplicate: same title and employer, or same first 60 words, as an earlier ad.
        key, fingerprint = (title.strip().lower(), company.strip().lower()), tuple(words[:60])
        if key in seen_keys or fingerprint in seen_text:
            continue
        seen_keys.add(key)
        seen_text.add(fingerprint)
        groups[group].append(text)
        if listed_date:
            dates.append(datetime.fromtimestamp(float(listed_date) / 1000, timezone.utc).date().isoformat())
    return groups, dates, scanned


def summarize(rows, metadata):
    """Select ads, then build the snapshot: group sizes and theme counts."""
    groups, dates, scanned = select(rows)
    if dates:
        metadata["listed_dates_utc"] = [min(dates), max(dates)]
    result = {}
    for group, texts in groups.items():
        result[group] = {
            "n": len(texts),
            # Theme counts: ads with at least one regex match.
            "mentions": {label: sum(bool(re.search(p, t)) for t in texts) for label, p in THEMES.items()},
        }
    return {**metadata, "rows_scanned": scanned, "themes": THEMES, "groups": result}


def linkedin(archive):
    """Yield ads from postings.csv in the Kaggle ZIP after checking its SHA-256."""
    sha = hashlib.sha256()
    with archive.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(block)
    if sha.hexdigest() != KAGGLE_V13_SHA256:
        raise ValueError("Expected the pinned Kaggle v13 ZIP (SHA-256 mismatch).")
    csv.field_size_limit(10_000_000)
    with zipfile.ZipFile(archive) as z, z.open("postings.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline="")):
            yield r["title"], r["company_name"], r["description"], r["listed_time"]


def himalayas(page_counts):
    """Yield ads from the Himalayas search API, query by query, page by page.

    Records the last page read for each query in page_counts. Retries a page up
    to six times and pauses between pages to be polite to the API.
    """
    for query, cap in QUERIES.items():
        for page in range(1, cap + 1):
            url = f"https://himalayas.app/jobs/api/search?q={urllib.parse.quote(query)}&page={page}"
            req = urllib.request.Request(url, headers={"User-Agent": "research-script"})
            for attempt in range(6):
                try:
                    with urllib.request.urlopen(req, timeout=90) as response:
                        data = json.load(response)
                    jobs = data["jobs"]
                    if data["offset"] != (page - 1) * data["limit"] or not isinstance(jobs, list):
                        raise ValueError(f"Unexpected pagination: {url}")
                    if not jobs and data["offset"] < data["totalCount"]:
                        raise ValueError(f"Missing results: {url}")
                    break
                except (KeyError, OSError, http.client.HTTPException, ValueError):
                    if attempt == 5:
                        raise
                    time.sleep(3 * (attempt + 1))
            page_counts[query] = page
            for job in jobs:
                yield job["title"], job.get("companyName", ""), job.get("description", ""), None
            time.sleep(1.2)
            if not jobs or data["offset"] + len(jobs) >= data["totalCount"]:
                break


def main():
    p = argparse.ArgumentParser(description="Collect one source into a new snapshot of counts.")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--linkedin-zip", type=Path)
    mode.add_argument("--himalayas", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if args.output.exists():
        p.error("output already exists; choose a fresh path")
    if args.linkedin_zip:
        data = summarize(linkedin(args.linkedin_zip), {"source": "LinkedIn via Kaggle v13",
                         "sha256": KAGGLE_V13_SHA256})
    else:
        pages = {}
        meta = {"source": "Himalayas remote jobs", "fetched_utc": datetime.now(timezone.utc).date().isoformat(),
                "query_page_caps": QUERIES, "pages_read": pages}
        data = summarize(himalayas(pages), meta)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
