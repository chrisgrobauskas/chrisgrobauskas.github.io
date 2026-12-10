#!/usr/bin/env python3
"""Collect O*NET, ESCO and SFIA role titles that match a pattern.

A role matches when its title, or any alternate or example job title, matches
--pattern (default r"\\bdata", so "data", "database", and "datacenter" all match).
The script checks the available title labels, not a keyword search.

  O*NET  current database release (CSV tables): occupation titles, alternate
         titles, and sample reported titles. https://www.onetcenter.org/database.html
  ESCO   public REST API. Every occupation is paged through for its preferred and
         alternative labels. https://ec.europa.eu/esco/api/doc/esco_api_doc.html
  SFIA   Role groups and their example job titles come from the role-family page;
         job titles associated with skills come from the official skills.json.
         https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/

Output goes to data/frameworks/: matched_titles.csv (every title that matched,
one row per title) and manifest.json (when, which releases, how many records
were scanned). Cached downloads in data/frameworks/cache/ are reused unless
--refresh is given; a cache miss requires network access. Standard library only.
From the dba-job-titles folder:

    python3 scripts/fetch_framework_roles.py
    python3 scripts/fetch_framework_roles.py --refresh

Used for: part 1 of the DBA role series. shortlist_database_roles.py reads
matched_titles.csv to build the post's role-title table.

Licensing: O*NET is CC BY 4.0, ESCO is reusable with attribution to the European
Commission, and SFIA content is copyright the SFIA Foundation (see its terms
before redistributing the text). Only titles are saved, not descriptions.

Written with GitHub Copilot and Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import argparse
import csv
import html
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "frameworks"
CACHE = OUT / "cache"
UA = {"User-Agent": "Mozilla/5.0 (research-script; data role titles)"}

ONET_DB_PAGE = "https://www.onetcenter.org/database.html"
ONET_CSV = "https://www.onetcenter.org/dl_files/database/db_{v}_csv/{table}.csv"

ESCO_API = "https://ec.europa.eu/esco/api"

SFIA_ROLES_PAGE = ("https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/"
                   "sfia-9-skills-for-role-families-job-titles")
SFIA_DATA = "https://sfia-online.org/en/tools-and-resources/prompt-gallery/data/{name}.json/@@download/file"

REFRESH = False


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def fetch(url, cache_path, delay=0.0, retries=3):
    """Return the body of url as text, using cache_path when given and present."""
    cache_path = Path(cache_path) if cache_path else None
    if cache_path and cache_path.exists() and not REFRESH:
        return cache_path.read_text(encoding="utf-8")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            body = urllib.request.urlopen(req, timeout=120).read().decode("utf-8-sig")
            break
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt == retries - 1:
                raise RuntimeError(f"{url}: {err}") from err
            time.sleep(2 ** attempt)
    if cache_path:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(body, encoding="utf-8")
    if delay:
        time.sleep(delay)
    return body


def strip_tags(fragment):
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", fragment, flags=re.S | re.I)
    text = re.sub(r"<li\b[^>]*>", "\n- ", text, flags=re.I)
    text = re.sub(r"</(p|div|li|ul|h\d)>|<br\s*/?>", "\n", text, flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    lines = (re.sub(r"[ \t ]+", " ", ln).strip() for ln in text.splitlines())
    return "\n".join(ln for ln in lines if ln and ln != "-")


def title_hits(labeled, pattern):
    """labeled is [(title, where it came from)]; returns matches, first source wins."""
    hits = {}
    for title, matched_on in labeled:
        title = (title or "").strip()
        if title and pattern.search(title) and title.lower() not in hits:
            hits[title.lower()] = {"title": title, "matched_on": matched_on}
    return sorted(hits.values(), key=lambda h: h["title"].lower())


def role(source, kind, role_id, title, hits):
    return {"source": source, "kind": kind, "id": role_id, "title": title, "title_matches": hits}


# ---------------------------------------------------------------- O*NET

def onet_version():
    page = fetch(ONET_DB_PAGE, CACHE / "onet" / "database.html")
    found = re.findall(r"db_(\d+_\d+)_csv", page)
    if not found:
        raise RuntimeError("could not find the O*NET release on database.html")
    return max(found, key=lambda v: tuple(int(x) for x in v.split("_")))


def onet_table(version, table):
    text = fetch(ONET_CSV.format(v=version, table=table), CACHE / "onet" / version / f"{table}.csv")
    return list(csv.DictReader(io.StringIO(text)))


def pull_onet(pattern):
    version = onet_version()
    log(f"O*NET release {version.replace('_', '.')}")
    code_key = "O*NET-SOC Code"
    occupations = {r[code_key]: r for r in onet_table(version, "occupation_data")}

    alt_titles = {}
    for table, column, label in (("job_titles", "Job Title", "alternate title"),
                                 ("sample_of_reported_titles", "Reported Job Title", "reported title")):
        for r in onet_table(version, table):
            if r.get(column):
                alt_titles.setdefault(r[code_key], []).append((r[column], label))

    roles = []
    for code in sorted(occupations):
        title = occupations[code]["Title"]
        hits = title_hits([(title, "occupation title"), *alt_titles.get(code, ())], pattern)
        if hits:
            roles.append(role("O*NET", "occupation", code, title, hits))
    log(f"O*NET: {len(roles)} of {len(occupations)} occupations matched")
    meta = {"release": version.replace("_", "."), "url": ONET_DB_PAGE, "license": "CC BY 4.0",
            "occupations_scanned": len(occupations)}
    return roles, meta


# ---------------------------------------------------------------- ESCO

def esco_id(uri):
    return uri.rstrip("/").rsplit("/", 1)[-1]


def en(field):
    if isinstance(field, dict):
        value = field.get("en") or field.get("en-us")
        if isinstance(value, dict):
            return value.get("literal", "")
        return value if value is not None else ""
    return field or ""


def esco_get(path, params, cache_path=None):
    return json.loads(fetch(f"{ESCO_API}/{path}?{urllib.parse.urlencode(params)}", cache_path))


def esco_occupation(uri):
    params = {"uri": uri, "language": "en"}
    cache_path = CACHE / "esco" / "occupation" / f"{esco_id(uri)}.json"
    try:
        return esco_get("resource/occupation", params, cache_path)
    except RuntimeError:
        # A few records fail on the occupation endpoint; the concept endpoint still has their labels.
        log(f"ESCO: occupation endpoint failed for {uri}; using concept endpoint")
        return esco_get("resource/concept", params, cache_path)


def esco_slim(occ):
    return {"uri": occ["uri"],
            "title": en(occ.get("preferredLabel")) or occ.get("title", ""),
            "alt": (occ.get("alternativeLabel") or {}).get("en", []) or []}


def esco_index(workers):
    """Preferred and alternative English labels for every ESCO occupation."""
    path = CACHE / "esco" / "occupation_index.json"
    if path.exists() and not REFRESH:
        return json.loads(path.read_text(encoding="utf-8"))
    base = {"type": "occupation", "language": "en"}
    total = esco_get("search", {**base, "limit": 1, "offset": 0, "full": "false"})["total"]

    def page(offset, size, full="true"):
        params = {**base, "limit": size, "offset": offset, "full": full}
        return esco_get("search", params)["_embedded"]["results"]

    # A few records make full=true pages fail with HTTP 500, so narrow the page,
    # then fall back to fetching those occupations one at a time.
    def hundred(i):
        try:
            return [esco_slim(x) for x in page(i, 100)]
        except RuntimeError:
            out = []
            for j in range(i * 10, i * 10 + 10):
                try:
                    out += [esco_slim(x) for x in page(j, 10)]
                except RuntimeError:
                    for x in page(j, 10, full="false"):
                        out.append(esco_slim(esco_occupation(x["uri"])))
            return out

    with ThreadPoolExecutor(min(workers, 3)) as pool:
        pages = list(pool.map(hundred, range(-(-total // 100))))
    index = list({o["uri"]: o for pg in pages for o in pg}.values())
    if len(index) != total:
        log(f"ESCO: expected {total} occupations, indexed {len(index)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    return index


def pull_esco(pattern, workers):
    index = esco_index(workers)
    roles = []
    for occ in sorted(index, key=lambda o: o["uri"]):
        labeled = [(occ["title"], "preferred label")] + [(a, "alternative label") for a in occ["alt"]]
        hits = title_hits(labeled, pattern)
        if hits:
            roles.append(role("ESCO", "occupation", esco_id(occ["uri"]), occ["title"], hits))
    roles.sort(key=lambda r: r["title"].lower())
    log(f"ESCO: {len(roles)} of {len(index)} occupations matched")
    meta = {"api": ESCO_API, "method": "all occupations paged; preferred and alternative labels checked",
            "occupations_scanned": len(index),
            "license": "ESCO, European Commission; reuse with attribution"}
    return roles, meta


# ---------------------------------------------------------------- SFIA

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def parse_sfia_roles(page):
    """Return (family anchor, role group title, example job titles) from the role-family page."""
    groups = []
    # Family headings are <h2 id=...>; accordion headers are <h2 class="accordion-header" ...>.
    for block in re.split(r"(?=<h2 id=\"[^\"]+\")", page):
        head = re.match(r"<h2 id=\"([^\"]+)\"[^>]*>(.*?)</h2>", block, flags=re.S)
        if not head or 'class="accordion' not in block:
            continue
        for item in re.split(r'class="accordion-item\b', block)[1:]:
            name = re.search(r"<h3\b[^>]*>(.*?)</h3>", item, flags=re.S)
            if not name:
                continue
            titles = []
            for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", item, flags=re.S)[1:]:
                cells = re.findall(r"<td\b[^>]*>(.*?)</td>", row, flags=re.S)
                if len(cells) >= 3:
                    titles += [strip_tags(t) for t in re.findall(r"<li\b[^>]*>(.*?)</li>", cells[0], flags=re.S)]
            groups.append((head.group(1), strip_tags(name.group(1)), titles))
    return groups


def pull_sfia(pattern):
    skills_json = json.loads(fetch(SFIA_DATA.format(name="skills"), CACHE / "sfia" / "skills.json"))
    page = fetch(SFIA_ROLES_PAGE, CACHE / "sfia" / "role-families.html")
    all_groups = parse_sfia_roles(page)
    if not all_groups:
        raise RuntimeError("no SFIA role groups parsed; the page layout may have changed")
    roles = []
    for anchor, title, examples in all_groups:
        hits = title_hits([(title, "role group"), *((t, "example job title") for t in examples)], pattern)
        if hits:
            roles.append(role("SFIA", "role group", f"{anchor}/{slug(title)}", title, hits))
    log(f"SFIA: {len(roles)} of {len(all_groups)} role groups matched")

    # Some skills list associated job titles; matching titles become separate records.
    named = {}
    for skill in skills_json["skills"]:
        for title in skill.get("jobs_roles") or []:
            if pattern.search(title):
                named.setdefault(title.strip().lower(), title.strip())
    for title in sorted(named.values(), key=str.lower):
        roles.append(role("SFIA", "skill job title", f"job-title/{slug(title)}", title,
                          [{"title": title, "matched_on": "skill job title"}]))
    log(f"SFIA: {len(named)} job titles listed by skills matched")

    meta = {"version": f"SFIA {skills_json['_meta'].get('version')}",
            "skills_data": SFIA_DATA.format(name="skills"),
            "skills_data_generated": skills_json["_meta"].get("generated"),
            "role_groups_page": SFIA_ROLES_PAGE,
            "role_groups_scanned": len(all_groups),
            "license": "Copyright SFIA Foundation; personal use permitted, see sfia-online.org licensing terms"}
    return roles, meta


# ---------------------------------------------------------------- output

def main():
    global REFRESH
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pattern", default=r"\bdata", help="case-insensitive regex for role titles (default: %(default)s)")
    ap.add_argument("--refresh", action="store_true", help="ignore the download cache")
    ap.add_argument("--workers", type=int, default=6, help="parallel ESCO requests (default: %(default)s)")
    args = ap.parse_args()
    REFRESH = args.refresh
    pattern = re.compile(args.pattern, re.I)

    manifest = {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "pattern": args.pattern, "sources": {}}
    all_roles = []
    for name, pull in (("onet", lambda: pull_onet(pattern)),
                       ("esco", lambda: pull_esco(pattern, args.workers)),
                       ("sfia", lambda: pull_sfia(pattern))):
        roles, meta = pull()
        all_roles += roles
        manifest["sources"][name] = {**meta, "roles": len(roles)}

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "matched_titles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "kind", "role_id", "role_title", "matched_title", "matched_on"])
        for r in all_roles:
            for h in r["title_matches"]:
                w.writerow([r["source"], r["kind"], r["id"], r["title"], h["title"], h["matched_on"]])
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{sum(len(r['title_matches']) for r in all_roles)} titles from {len(all_roles)} records "
          f"-> {OUT.relative_to(ROOT) / 'matched_titles.csv'}")


if __name__ == "__main__":
    main()
