#!/usr/bin/env python3
"""Draw the SFIA 9 skill-level chart, Figure 2 in part 2 of the DBA role series.

Used for: part 2, "Hiring and Growing DBAs Across Platforms"
  - sfia-dba-skill-levels.svg (Figure 2)

The level ranges in SKILLS below were typed in by hand from each skill's SFIA 9
page (checked December 2026). Only the levels with skill-specific descriptions
count; a level with only SFIA's generic essence statement is left out. The
grouping into core, supporting, and beyond-Level-5 skills is the author's.
Only skill and level names are used, not SFIA's skill descriptions.

Run from the dba-job-titles folder (standard library only, no network):

    python3 scripts/build_sfia_levels_chart.py

It writes data/images/sfia-dba-skill-levels.svg, replacing any earlier copy.
To publish, copy it to ../../static/images/dba-roles/ (the site's static folder).

Written with Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import html
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "images"
SVG = OUT / "sfia-dba-skill-levels.svg"
SKILL_URL = "https://sfia-online.org/en/sfia-9/skills/"

LEVELS = {
    1: ("Follow",),
    2: ("Assist",),
    3: ("Apply",),
    4: ("Enable",),
    5: ("Ensure,", "advise"),
    6: ("Initiate,", "influence"),
    7: ("Set strategy,", "inspire, mobilize"),
}

# Groups in display order: key, heading, bar fill.
GROUPS = {
    "core": ("Core data skills", "#21574c"),
    "support": ("Supporting skills", "#6f8c83"),
    "beyond": ("Steps beyond Level 5", "#a8571e"),
}

# Skill name, SFIA code, page slug, group, lowest and highest defined level.
# beyond_from marks where a core skill's range becomes a step beyond Level 5.
SKILLS = [
    ("Data modeling and design", "DTAN", "data-modelling-and-design", "core", 2, 5, None),
    ("Database design", "DBDS", "database-design", "core", 2, 5, None),
    ("Database administration", "DBAD", "database-administration", "core", 2, 5, None),
    ("Data management", "DATM", "data-management", "core", 2, 6, 6),
    ("Identity and access management", "IAMT", "identity-and-access-management", "support", 1, 6, None),
    ("Programming/software development", "PROG", "programming-software-development", "support", 2, 6, None),
    ("Change control", "CHMG", "change-control", "support", 2, 6, None),
    ("Deployment", "DEPL", "deployment", "support", 2, 6, None),
    ("Incident management", "USUP", "incident-management", "support", 1, 6, None),
    ("Problem management", "PBMG", "problem-management", "support", 2, 5, None),
    ("Solution architecture", "ARCH", "solution-architecture", "beyond", 4, 6, None),
    ("Enterprise and business architecture", "STPL", "enterprise-and-business-architecture", "beyond", 5, 7, None),
]

WIDTH = 1610
X0, STEP, PAD = 640, 140, 22  # Level 1 x, distance between levels, bar overhang
HEADER_RULE, GROUP_H, ROW_H, BAR_H = 196, 44, 40, 18
TEXT, MUTED, RULE, GRID = "#202827", "#52655e", "#97a59f", "#dfe5e2"


def esc(text):
    return html.escape(text, quote=False)


def x(level):
    return X0 + (level - 1) * STEP


def bar(low, high, fill, y):
    left, right = x(low) - PAD, x(high) + PAD
    return f'<rect x="{left}" y="{y}" width="{right - left}" height="{BAR_H}" rx="4" fill="{fill}"/>'


def desc():
    parts = ["SFIA 9 level ranges for the skills a DBA uses, from Level 1 (Follow) to Level 7 (Set strategy, inspire, mobilize)."]
    for key, (heading, _) in GROUPS.items():
        items = []
        for name, _, _, group, low, high, beyond in SKILLS:
            if group == key:
                note = f", with Level {beyond} marked as a step beyond Level 5" if beyond else ""
                items.append(f"{name}, Levels {low} to {high}{note}")
        parts.append(f"{heading}: {'; '.join(items)}.")
    parts.append("The design and administration skills stop at Level 5. Supporting skills reach Level 6 in their own fields, not as DBA growth paths.")
    return " ".join(parts)


def svg():
    rows, top = [], HEADER_RULE + 8
    for key, (heading, fill) in GROUPS.items():
        rows.append(f'    <text x="20" y="{top + 30}" font-weight="bold" fill="{MUTED}">{esc(heading)}</text>')
        top += GROUP_H
        for name, _, slug, group, low, high, beyond in SKILLS:
            if group != key:
                continue
            y = top + (ROW_H - BAR_H) // 2
            label = f'<a href="{SKILL_URL}{slug}"><text x="40" y="{top + 26}">{esc(name)}</text></a>'
            if beyond:
                bars = bar(low, beyond - 1, fill, y) + bar(beyond, high, GROUPS["beyond"][1], y)
            else:
                bars = bar(low, high, fill, y)
            rows.append(f"    {label}{bars}")
            top += ROW_H
    bottom = top + 8
    divider = (x(5) + x(6)) // 2
    height = bottom + 90

    headers = []
    for level, names in LEVELS.items():
        texts = f'<text x="{x(level)}" y="124" font-weight="bold" font-size="22">{level}</text>'
        texts += "".join(f'<text x="{x(level)}" y="{150 + 22 * i}">{esc(n)}</text>' for i, n in enumerate(names))
        headers.append(f"      {texts}")

    grid = "".join(f"M{x(level)} {HEADER_RULE} V{bottom} " for level in LEVELS)
    legend, lx = [], 20
    for heading, fill in GROUPS.values():
        legend.append(f'    <rect x="{lx}" y="56" width="16" height="16" rx="3" fill="{fill}"/><text x="{lx + 24}" y="70">{esc(heading)}</text>')
        lx += 24 + len(heading) * 10 + 40

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
        '  <title id="title">SFIA 9 levels for the skills a DBA uses</title>',
        f'  <desc id="desc">{esc(desc())}</desc>',
        f'  <rect width="{WIDTH}" height="{height}" fill="white"/>',
        f'  <g font-family="Arial, Helvetica, sans-serif" font-size="20" fill="{TEXT}">',
        "    <text x=\"20\" y=\"38\" font-family=\"Georgia, 'Times New Roman', serif\" font-size=\"32\">SFIA 9 levels for the skills a DBA uses</text>",
        *legend,
        f'    <g id="levels" text-anchor="middle" font-size="18" fill="{TEXT}">',
        *headers,
        "    </g>",
        '    <text x="20" y="180" font-weight="bold">Skill</text>',
        f'    <path d="{grid.strip()}" fill="none" stroke="{GRID}"/>',
        f'    <path d="M20 {HEADER_RULE} H{WIDTH - 20} M20 {bottom} H{WIDTH - 20}" fill="none" stroke="{RULE}"/>',
        '    <g id="skills">',
        *rows,
        "    </g>",
        f'    <path d="M{divider} {HEADER_RULE} V{bottom + 6}" fill="none" stroke="{MUTED}" stroke-width="2" stroke-dasharray="7 5"/>',
        f'    <text x="{divider}" y="{bottom + 34}" text-anchor="middle">Design and administration stop at Level 5</text>',
        f'    <text x="20" y="{bottom + 70}" fill="{MUTED}">Supporting skills reach Level 6 in their own fields, not as DBA growth paths.</text>',
        "  </g>",
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    SVG.write_text(svg(), encoding="utf-8")
    print(f"Wrote {SVG.name}")


if __name__ == "__main__":
    main()
