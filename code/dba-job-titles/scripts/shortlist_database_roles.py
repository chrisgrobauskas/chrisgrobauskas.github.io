#!/usr/bin/env python3
"""Pick the operational database titles from the framework title list and group them.

Used for: part 1 of the DBA role series, the "Work area / Role titles" table.
  - data/frameworks/grouped_operational_titles.csv is that table's source.

Input: data/frameworks/matched_titles.csv, every O*NET, ESCO and SFIA title that
fetch_framework_roles.py found containing "data".

What it does:
  1. Keep only titles listed in CORE, SPECIALISTS and CONDITIONAL below, and
     only under the parent records in PARENTS. These lists are the author's
     editorial choices, not framework classifications.
  2. Write the kept rows to operational_titles.csv.
  3. Normalize each title (drop "Senior", "Cloud" and similar qualifiers, fix
     spelling variants and plurals) and assign it to one of the seven work
     areas in GROUP_PROFILES.
  4. Add the titles in ARTICLE_ROLES, which the posts use but no framework
     lists. In the CSV these have an empty framework_titles column and a
     filled article_titles column, so they can be told apart.

Run from the dba-job-titles folder (standard library only, no network):

    python3 scripts/shortlist_database_roles.py

It overwrites operational_titles.csv and grouped_operational_titles.csv in
data/frameworks/.

Written with GitHub Copilot and Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import csv
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "frameworks"

# Editorial families, not new occupations asserted by the frameworks.
# Each entry is (profile, ownership test, accepted source titles).
CORE = [
    ("Data Architect / Database Architect", "Sets domain boundaries or owns the database architecture.",
     "Data Architect|Database Architect|Database Architects|Enterprise Data Architect|Master Data Architect|"
     "Cloud Data Architect|Senior Data Architect|Lead Data Architect|Data Architecture Practitioners"),
    ("Data Designer / Modeler", "Translates the domain into logical models, physical schemas, keys and constraints.",
     "Database Designer|Database Designers|Data Model Designer|Data Modeler|Data Modeller|Database Modeler|"
     "Data Modeling Specialist|Data Modelling Specialist|Database Design Engineer|Database Design Analyst|"
     "Database Design Specialist|Data Administrator"),
    ("Database Developer", "Builds and changes schemas, SQL and other code that runs in the database.",
     "Database Developer|Database Developers|Database Development Engineer|Database Coder|Database Programmer"),
    ("Database Engineer", "Engineers the database itself: schema deployment, automation, maintenance or scaling.",
     "Database Engineer|Cloud Database Engineer"),
    ("Database Administrator (DBA)", "Administers production databases. Junior and Senior DBA are scopes within this family.",
     "Database Administrator|Database Administrators|Cloud Database Administrator|SQL DBA|SQL Database Administrator|"
     "Relational Database Administrator|Database Administration Associate"),
    ("Database integration / migration / replication", "Moves live data between systems and keeps copies consistent.",
     "Database Integrator|Database Integrators|Data Integrator|Data Integration Engineer|Data Integration Architect|"
     "Data Integration Specialist|Database Migration Engineer|Data Migration Engineer|Data Migration Specialist|"
     "Database Replication Engineer"),
]
SPECIALISTS = [
    ("Database Performance Analyst", "Diagnoses query plans, indexes, contention and database resource limits.",
     "Performance DBA|Database Performance Analyst|Database Optimization Engineer"),
    ("Database System Administrator (DBSA) / Database System Programmer",
     "Installs, patches and supports the DBMS and its host integration, not just its schemas.",
     "Database System Administrator|Database Systems Administrator|Database System Programmer|"
     "Database Support Engineer|Database Maintenance Engineer|Database Management System Specialist|DBMS Specialist"),
    ("Database Reliability Engineer (DBRE / DBSRE)", "Owns database availability, incident response and tested recovery.",
     "Database Reliability Engineer|Database Site Reliability Engineer|Database Monitoring Specialist|"
     "Database Troubleshooting Specialist|Database Backup and Recovery Specialist|Data Recovery Planner"),
    ("Database Security Administrator", "Implements access controls on the database, rather than setting corporate policy.",
     "Database Security Administrator|Cyber Database Administrator|Database Access Manager"),
]
CONDITIONAL = [
    ("Data Engineer", "Keep when responsible for production ingestion, data movement or pipelines. "
     "Reporting and warehouse-only pipelines are outside this shortlist.",
     "Data Engineer|Cloud Data Engineer|Data Engineering Practitioners|Data Pipeline Engineer|Data Orchestration Engineer"),
    ("Data Platform / Data Operations Engineer", "Keep when the platform carries production database workloads, "
     "not just BI or general infrastructure.",
     "Data Platform Engineer|Data Operations Engineer|Data Production Engineer|Data Infrastructure Engineer|"
     "Data Operations Practitioners"),
]
SECTIONS = [("Core roles", CORE), ("Operational specializations", SPECIALISTS),
            ("Include when the remit is operational", CONDITIONAL)]

# Specialist profiles where the frameworks have related titles but not the title itself.
# Distinguish evidence of a specialist's duties from evidence of the job title itself.
GAPS = {
    "Database Performance Analyst": ({"database performance analyst"},
        "Database Optimization Engineer names related tuning work without using the Database Performance Analyst title."),
    "Database System Administrator (DBSA) / Database System Programmer": (
        {"database system administrator", "database systems administrator", "database system programmer"},
        "Database Support Engineer and DBMS Specialist are neighbors, not proof of responsibility for DBMS installs or Mainframe upgrades."),
    "Database Reliability Engineer (DBRE / DBSRE)": (
        {"database reliability engineer", "database site reliability engineer"},
        "Monitoring, troubleshooting, replication and recovery titles cover pieces of the job. None establishes end-to-end ownership of availability."),
}

# Restrict source parent records; SFIA's direct skill-job-title records are handled separately.
PARENTS = {
    "O*NET": {"Database Architects", "Database Administrators", "Computer Programmers",
              "Computer Systems Analysts", "Computer Systems Engineers/Architects", "Information Security Analysts"},
    "ESCO": {"database administrator", "database designer", "database developer", "database integrator"},
    "SFIA": {"Data architecture practitioners", "Data engineering practitioners", "Data operations practitioners"},
}

GROUP_PROFILES = {
    "Architecture and design": (
        "Data Architect / Database Architect", "Data Designer / Modeler"),
    "Database development and engineering": ("Database Developer", "Database Engineer"),
    "Database administration and platform": (
        "Database Administrator (DBA)", "Database System Administrator (DBSA) / Database System Programmer"),
    "Performance, reliability and recovery": (
        "Database Performance Analyst", "Database Reliability Engineer (DBRE / DBSRE)"),
    "Security and access": ("Database Security Administrator",),
    "Data engineering, integration and movement": (
        "Data Engineer", "Database integration / migration / replication"),
    "Data platform and operations": ("Data Platform / Data Operations Engineer",),
}
PROFILE_GROUP = {profile: group for group, profiles in GROUP_PROFILES.items() for profile in profiles}

# These role names appear in the post; the frameworks list only related titles.
ARTICLE_ROLES = {
    "Database Reliability Engineer (DBRE / DBSRE)": (
        "Database Reliability Engineer", "Database Site Reliability Engineer"),
    "Database System Administrator (DBSA) / Database System Programmer": (
        "Database System Administrator", "Database System Programmer"),
    "Database Performance Analyst": ("Database Performance Analyst",),
}
ALIASES = {
    "data model designer": "data modeler",
    "data modeling specialist": "data modeler",
    "database coder": "database developer",
    "database development engineer": "database developer",
    "database programmer": "database developer",
    "performance database administrator": "database performance analyst",
    "database site reliability engineer": "database reliability engineer",
}
ANNOTATION = re.compile(
    r"\s*\((?:dba|data admin|cyber dba|dbms specialist|"
    r"database management system specialist|structured query language database administrator|"
    r"us:\s*data modeler)\)\s*$"
)
QUALIFIER = re.compile(
    r"\b(?:cloud|mainframe|cyber|enterprise|lead|senior|junior|principal|"
    r"staff|relational|master)\b"
)
PLURAL_ROLE = re.compile(
    r"\b(administrators|architects|designers|developers|integrators|modelers|"
    r"specialists|analysts|engineers|programmers|managers|coders|planners)\b$"
)


def title_key(title):
    """Loose key for matching a framework title against the accepted lists."""
    return title.casefold().split(" (", 1)[0].replace("data base ", "database ").strip()


def normalize_title(title):
    """Reduce a framework title to the plain role name shown in the post's table."""
    text = ANNOTATION.sub("", title.strip().casefold())
    text = re.sub(r"\bdata\s+base\b", "database", text)
    text = re.sub(r"\bmodellers?\b", lambda m: "modelers" if m.group().endswith("s") else "modeler", text)
    text = re.sub(r"\bmodelling\b", "modeling", text)
    text = re.sub(r"\boptimisation\b", "optimization", text)
    text = QUALIFIER.sub("", text)
    text = re.sub(r"\s*\(\s*\)", "", text)
    text = " ".join(text.split())
    text = re.sub(r"\bsql\s+(?=(?:database administrator|dba)\b)", "", text)
    text = PLURAL_ROLE.sub(lambda match: match.group(1)[:-1], text)
    text = re.sub(r"\bdbms\b", "database management system", text)
    text = re.sub(r"\bdba\b", "database administrator", text)
    if text == "database administration associate":
        text = "database administrator"
    text = ALIASES.get(text, text)
    if not text:
        raise ValueError(f"Title is empty after normalization: {title!r}")
    return re.sub(r"\b(?:Sql|Dba)\b", lambda m: m.group().upper(), text.title().replace(" And ", " and "))


def group_roles(rows):
    """Group kept titles by normalized name and work area, adding ARTICLE_ROLES."""
    roles, present_profiles = {}, set()

    def add(profile, original, origin):
        if profile not in PROFILE_GROUP:
            raise ValueError(f"No role group for profile {profile!r}")
        title = normalize_title(original)
        # A cyber DBA normalizes to the general DBA role, not a separate security role.
        group = ("Database administration and platform" if title == "Database Administrator"
                 else PROFILE_GROUP[profile])
        entry = roles.setdefault(title, {"group": group, "profiles": set(),
                                         "framework_titles": set(), "article_titles": set()})
        if entry["group"] != group:
            raise ValueError(f"Conflicting groups for {title!r}: {entry['group']!r} and {group!r}")
        entry["profiles"].add(profile)
        entry[origin].add(original)

    for row in rows:
        profile = row["profile"]
        if profile not in PROFILE_GROUP:
            raise ValueError(f"No role group for profile {profile!r}")
        present_profiles.add(profile)
        if row["kind"] == "role group" and row["matched_on"] == "role group":
            continue
        add(profile, row["matched_title"].strip(), "framework_titles")
    if not roles:
        raise ValueError("No role titles to group")
    for profile, titles in ARTICLE_ROLES.items():
        if profile in present_profiles:
            for title in titles:
                add(profile, title, "article_titles")
    return roles


def write_grouped_roles(roles):
    order = {group: index for index, group in enumerate(GROUP_PROFILES)}
    with (OUT / "grouped_operational_titles.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["group", "role_title", "framework_titles", "article_titles", "profiles"])
        for title, entry in sorted(roles.items(), key=lambda item: (order[item[1]["group"]], item[0].casefold())):
            values = [entry[key] for key in ("framework_titles", "article_titles", "profiles")]
            writer.writerow([entry["group"], title,
                             *("; ".join(sorted(value, key=lambda s: (s.casefold(), s))) for value in values)])


def main():
    # Step 1: keep matched titles that are on an accepted list and under an accepted parent.
    aliases = {title_key(t): family for _, profiles in SECTIONS
               for family, _, titles in profiles for t in titles.split("|")}
    matched = {family: [] for _, profiles in SECTIONS for family, _, _ in profiles}
    with (OUT / "matched_titles.csv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        if not fields or not {"source", "kind", "role_id", "role_title", "matched_title", "matched_on"} <= set(fields):
            raise ValueError("Expected the title-level export from fetch_framework_roles.py in matched_titles.csv")
        scanned = 0
        for row in reader:
            scanned += 1
            family = aliases.get(title_key(row["matched_title"]))
            if family and (row["role_title"] in PARENTS[row["source"]] or
                           (row["source"], row["kind"]) == ("SFIA", "skill job title")):
                matched[family].append(row)

    # Step 2: write the kept rows.
    with (OUT / "operational_titles.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["profile", "evidence", *fields])
        writer.writeheader()
        for family, rows in matched.items():
            for row in rows:
                related = family in GAPS and title_key(row["matched_title"]) not in GAPS[family][0]
                writer.writerow({"profile": family, "evidence": "related work" if related else "title match", **row})

    # Steps 3 and 4: normalize, group and add the post-only titles.
    with (OUT / "operational_titles.csv").open(newline="", encoding="utf-8") as file:
        write_grouped_roles(group_roles(csv.DictReader(file)))


if __name__ == "__main__":
    main()
