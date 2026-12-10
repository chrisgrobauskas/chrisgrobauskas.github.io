"""Spot-check whether theme keyword matches describe real work, and count platforms.

Used for: the methods page and part 1 of the DBA role series. It wrote
data/theme-precision-linkedin.json, the source for:
  - "8 of 20 sampled DBA analytics matches were real reporting or BI work"
  - "7 of the 154 LinkedIn DBA ads mentioned the Mainframe or z/OS"

How it works (LinkedIn only; the Himalayas snapshot keeps no ad text):
  1. Rebuild the accepted LinkedIn ads with sample_postings.select() and confirm
     the counts match data/linkedin-postings.json.
  2. With a fixed seed, sample up to 20 matching ads per theme for the Database
     Administrator and Data Engineer groups, keeping ~25 words around the match.
  3. --write-review saves those snippets to a CSV for labeling, OUTSIDE this
     repo. A reviewer marks each row RELEVANT or NOT using RUBRIC below.
  4. --labels reads the labeled CSV and saves only counts per theme and group,
     plus regex counts of platform mentions (Db2, Mainframe, Oracle, ...).

The published labels were assigned by an AI coding assistant (Claude Code)
using RUBRIC. The author has not reviewed them label by label.

Needs the Kaggle v13 ZIP. Standard library only.

Written with GitHub Copilot and Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import argparse
import csv
import json
from pathlib import Path
import random
import re

import sample_postings as sp

DATA = Path(__file__).resolve().parents[1] / "data"
SNAPSHOT = DATA / "linkedin-postings.json"
SEED = 20261201
PER_CELL = 20
# Fixed seed and cap, so the same snippets are drawn every run.
HALF_WINDOW = 12  # words each side of the first match, about 25 words in all
GROUPS = ("Database Administrator", "Data Engineer")
CODES = {"Database Administrator": "DBA", "Database Engineer": "DBE", "Data Engineer": "DE",
         "Database Reliability Engineer": "DBRE"}
LABELS = ("RELEVANT", "NOT")
CLASSIFIER = "labels assigned by an AI coding assistant, not yet reviewed by the author"
RUBRIC = (
    "Read the ~25-word window around the first regex match. RELEVANT: the matched term "
    "describes work, tools or responsibilities of the advertised job in that theme (for "
    "example, recovery means restoring data or systems; security means securing systems, "
    "data or access; monitoring means watching systems, jobs or data; reporting means "
    "producing or supporting reports or BI; a pipeline is a data or deployment pipeline). "
    "Required or preferred skills count. NOT: the match is boilerplate or unrelated to the "
    "job's work, such as Social Security, job security, security clearance as a hiring "
    "condition, 'privilege to join', cost or revenue recovery, EEO or benefits text, "
    "company or client descriptions, sales or talent pipelines, or another team's work. "
    "When the window alone is ambiguous, label NOT."
)
PLATFORMS = {
    "Db2": r"\bdb2\b|\budb\b",
    "Mainframe or z/OS": r"mainframe|z/os|\bzos\b",
    "Oracle": r"oracle",
    "SQL Server": r"sql server|mssql",
    "PostgreSQL": r"postgres",
    "MySQL": r"mysql",
}
FIELDS = ("theme", "group", "sample_id", "window", "label")


def accepted(zip_path):
    """Recover the accepted ads with the collector's own selection, then check the snapshot."""
    groups, _, _ = sp.select(sp.linkedin(zip_path))
    snapshot = json.loads(SNAPSHOT.read_text())
    if snapshot["themes"] != sp.THEMES:
        raise ValueError("Theme regexes differ from the snapshot")
    for name, texts in groups.items():
        expected = snapshot["groups"][name]
        mentions = {t: sum(bool(re.search(p, x)) for x in texts) for t, p in sp.THEMES.items()}
        if len(texts) != expected["n"] or mentions != expected["mentions"]:
            raise ValueError(f"{name} does not match the snapshot")
    return groups


def window(text, pattern):
    """Return about 25 words of text centered on the first match of pattern."""
    match = re.search(pattern, text)
    words = [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    at = next(i for i, (_, end) in enumerate(words) if end > match.start())
    lo, hi = max(0, at - HALF_WINDOW), min(len(words), at + HALF_WINDOW + 1)
    return text[words[lo][0]:words[hi - 1][1]].replace("\n", " ")


def samples(groups):
    """Yield the review rows: a seeded random sample of matching ads per theme and group."""
    rng = random.Random(SEED)
    for theme, pattern in sp.THEMES.items():
        for group in GROUPS:
            texts = groups[group]
            hits = [i for i, t in enumerate(texts) if re.search(pattern, t)]
            for i in sorted(rng.sample(hits, min(PER_CELL, len(hits)))):
                yield {"theme": theme, "group": group, "sample_id": f"{CODES[group]}-{i:03d}",
                       "window": " ".join(window(texts[i], pattern).split()), "label": ""}


def coverage(groups):
    """Count ads per group that match each platform regex (no human labels)."""
    return {name: {"n": len(texts),
                   "mentions": {k: sum(bool(re.search(p, t)) for t in texts) for k, p in PLATFORMS.items()}}
            for name, texts in groups.items()}


def precision(expected, labels_path):
    """Tally RELEVANT and NOT labels, refusing a file that doesn't match the sample."""
    with labels_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    key = lambda r: (r["theme"], r["group"], r["sample_id"], r["window"])
    if sorted(map(key, rows)) != sorted(map(key, expected)):
        raise ValueError("Labels file does not match the deterministic sample")
    bad = [r["sample_id"] for r in rows if r["label"].strip().upper() not in LABELS]
    if bad:
        raise ValueError(f"Missing or invalid labels: {bad[:5]}")
    result = {}
    for theme in sp.THEMES:
        result[theme] = {}
        for group in GROUPS:
            cell = [r["label"].strip().upper() for r in rows if r["theme"] == theme and r["group"] == group]
            result[theme][group] = {"sampled": len(cell), "relevant": cell.count("RELEVANT"),
                                    "not_relevant": cell.count("NOT")}
    return result


def main():
    p = argparse.ArgumentParser(description="Spot-check theme keyword matches in the LinkedIn sample.")
    p.add_argument("--linkedin-zip", type=Path, required=True)
    step = p.add_mutually_exclusive_group(required=True)
    step.add_argument("--write-review", type=Path, metavar="CSV", help="fresh path outside the repo")
    step.add_argument("--labels", type=Path, metavar="CSV", help="the labeled review file")
    p.add_argument("--output", type=Path, help="fresh aggregate JSON path (with --labels)")
    args = p.parse_args()
    if args.labels and not args.output:
        p.error("--labels needs --output")
    target = args.write_review or args.output
    if target.exists():
        p.error(f"{target} already exists; choose a fresh path")
    groups = accepted(args.linkedin_zip)
    rows = list(samples(groups))
    if args.write_review:
        with args.write_review.open("x", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return
    data = {"source": "LinkedIn via Kaggle v13", "sha256": sp.KAGGLE_V13_SHA256,
            "seed": SEED, "per_cell_cap": PER_CELL, "window_words": 2 * HALF_WINDOW + 1,
            "classifier": CLASSIFIER, "rubric": RUBRIC, "themes": sp.THEMES,
            "precision": precision(rows, args.labels),
            "platform_patterns": PLATFORMS, "platform_coverage": coverage(groups)}
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
