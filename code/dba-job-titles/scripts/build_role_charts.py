#!/usr/bin/env python3
"""Draw the "who does what" role matrix, Figure 1 in part 4 of the DBA role series.

Used for: part 4, "Where DBA Work Starts and Stops"
  - database-role-spectrum.svg (Figure 1)

This is an opinion chart, not data. The marks in MATRIX below are the author's
recommendation, typed in by hand; nothing is measured or derived from the
skills frameworks. Edit MATRIX to change the chart.

Run from the dba-job-titles folder (standard library only, no network):

    python3 scripts/build_role_charts.py

It writes data/images/database-role-spectrum.svg, replacing any earlier copy.
To publish, copy it to ../../static/images/dba-roles/ (the site's static folder).

Written with GitHub Copilot and Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import html
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "images"
MATRIX_SVG = OUT / "database-role-spectrum.svg"

# Input chart. H = hands-on, a = advice or review, . = blank (not a focus).
MATRIX = """
Dom Log Chg Lgc Tun Acc Mnt Bak Gov Ins Plt  Role
 H   a   .   .   .   .   .   .   .   .   .   Architect
 H   a   a   H   H   a   .   a   .   .   .   Product team
 a   H   H   H   H   H   H   H   a   .   .   Domain DBA
 .   H   H   H   H   H   H   H   H   .   .   Enterprise DBA team
 .   .   .   .   a   H   H   H   a   H   H   Platform team (DBSA, DBRE, system programmer)
"""

# Column key -> (header lines, x position, long name, phrase for the alt text).
# Columns run in lifecycle order: design, build, test, deploy, operate, govern, platform.
AREAS = {
    "Dom": (("Domain", "Design"), 340, "Domain Design", "domain design"),
    "Log": (("Logical and", "Physical", "Design"), 453, "Logical and Physical Design", "logical/physical design"),
    "Chg": (("Changes to", "Tables /", "Indexes /", "Keys"), 589, "Changes to Tables, Indexes, and Keys", "object changes"),
    "Lgc": (("Database", "Logic"), 708, "Database Logic", "database logic"),
    "Tun": (("Tune", "Queries"), 810, "Tune Queries", "query tuning"),
    "Acc": (("Grants /", "Access"), 912, "Grants and Access", "grants and access"),
    "Mnt": (("Database", "Maintenance"), 1036, "Database Maintenance", "maintenance"),
    "Bak": (("Backup /", "Recovery"), 1161, "Backup and Recovery", "backup and recovery"),
    "Gov": (("Governance /", "Standards /", "Guild"), 1291, "Governance, Standards, and Guild",
            "governance, standards and the DBA guild"),
    "Ins": (("Install /", "Upgrade", "Database"), 1427, "Install and Upgrade Database", "installation"),
    "Plt": (("Support", "Platform"), 1540, "Support Platform", "platform support"),
}
MATRIX_NOTES = {}
NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def esc(text):
    return html.escape(text, quote=False)


def join_words(items):
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


def split_name(name):
    """Split a long role name over two lines."""
    if name.endswith(" Database Administrator"):
        return tuple(name.rsplit(" ", 1))
    if " (" in name:
        first, second = name.split(" (", 1)
        return (first, f"({second}")
    if len(name) > 28 and " / " in name:
        first, second = name.split(" / ", 1)
        return (f"{first} /", second)
    return (name,)


def parse_matrix(text=MATRIX):
    """Turn the MATRIX text into {role: {area key: mark}}, checking headers and marks."""
    lines = [line.split() for line in text.splitlines() if line.strip()]
    keys = list(AREAS)
    if lines[0][: len(keys)] != keys:
        raise SystemExit("MATRIX header does not match AREAS")
    roles = {}
    for tokens in lines[1:]:
        marks, name = tokens[: len(keys)], " ".join(tokens[len(keys):])
        if set(marks) - {"H", "a", "."}:
            raise SystemExit(f"Unknown mark for {name}: {marks}")
        roles[name] = dict(zip(keys, marks))
    return roles


# Layout: y of the line under the headers, and row heights for one- and two-line names.
HEADER_RULE, ROW_H, TWO_LINE_ROW_H = 184, 44, 60
WIDTH = 1610


def matrix_desc(roles):
    """Write the screen-reader description from the same marks as the chart."""
    parts = [
        f"Matrix of {NUMBERS[len(roles)]} relational-database roles across {NUMBERS[len(AREAS)]} work areas. "
        "Filled circles show hands-on work, open circles show advice or review, and blank cells are not a focus."
    ]
    for name, marks in roles.items():
        work = [AREAS[key][3] for key, mark in marks.items() if mark == "H"]
        advice = [AREAS[key][3] for key, mark in marks.items() if mark == "a"]
        bits = ([f"hands-on {join_words(work)}"] if work else []) + ([f"advice on {join_words(advice)}"] if advice else [])
        bits += [MATRIX_NOTES[name]] if name in MATRIX_NOTES else []
        parts.append(f"{name}: {'; '.join(bits)}.")
    return " ".join(parts)


def matrix_svg(roles):
    """Return the SVG for the matrix."""
    rows, top = [], HEADER_RULE
    for name, marks in roles.items():
        lines = split_name(name)
        row_h = ROW_H if len(lines) == 1 else TWO_LINE_ROW_H
        center = top + row_h // 2
        label_y = (7,) if len(lines) == 1 else (-5, 19)
        uses = "".join(
            f'<use xlink:href="#{"work" if mark == "H" else "advise"}" x="{AREAS[key][1]}"/>'
            for key, mark in marks.items() if mark != "."
        )
        rows += [
            f'      <g transform="translate(0 {center})">',
            "        " + "".join(f'<text x="20" y="{y}">{esc(line)}</text>' for line, y in zip(lines, label_y)),
            f"        {uses}",
            "      </g>",
        ]
        top += row_h
    bottom = top
    height = bottom + 40

    headers = []
    for lines, x, _, _ in AREAS.values():
        texts = "".join(f'<text x="{x}" y="{170 - 23 * (len(lines) - 1 - i)}">{esc(line)}</text>' for i, line in enumerate(lines))
        headers += ["      <g>", f"        {texts}", "      </g>"]

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
        "  <title id=\"title\">Who does what in the domain DBA model</title>",
        f'  <desc id="desc">{esc(matrix_desc(roles))}</desc>',
        "  <defs>",
        '    <circle id="work" r="6.5" fill="#21574c"/>',
        '    <circle id="advise" r="6" fill="white" stroke="#52655e" stroke-width="1.8"/>',
        "  </defs>",
        f'  <rect width="{WIDTH}" height="{height}" fill="white"/>',
        '  <g font-family="Arial, Helvetica, sans-serif" font-size="20" fill="#202827">',
        "    <text x=\"20\" y=\"38\" font-family=\"Georgia, 'Times New Roman', serif\" font-size=\"32\">Who does what in the domain DBA model</text>",
        '    <use xlink:href="#work" x="27" y="61"/><text x="44" y="68">Hands-on work</text>',
        '    <use xlink:href="#advise" x="231" y="61"/><text x="248" y="68">Advice or review</text>',
        '    <text x="471" y="68">Blank: not a focus here</text>',
        "",
        '    <g id="work-areas" font-size="19" font-weight="bold" text-anchor="middle">',
        *headers,
        "    </g>",
        '    <text x="20" y="170" font-weight="bold">Role</text>',
        f'    <path d="M20 {HEADER_RULE} H{WIDTH - 20} M20 {bottom} H{WIDTH - 20}" fill="none" stroke="#97a59f"/>',
        "",
        '    <g id="role-profiles">',
        *rows,
        "    </g>",
        "  </g>",
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def main():
    roles = parse_matrix()
    OUT.mkdir(parents=True, exist_ok=True)
    MATRIX_SVG.write_text(matrix_svg(roles), encoding="utf-8")
    print(f"Wrote {MATRIX_SVG.name}")


if __name__ == "__main__":
    main()
