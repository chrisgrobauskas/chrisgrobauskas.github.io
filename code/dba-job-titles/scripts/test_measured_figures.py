"""Check a fresh redraw of Figure 1 and its count tables against the saved snapshots.

Used for: part 1 of the DBA role series, Figure 1
(dba-vs-data-engineer-term-share.svg) and posting-theme-counts.html.

Redraw the figures first, then point this test at that folder. From the
dba-job-titles folder:

    python3 scripts/build_term_share_chart.py --output-dir redraw
    python3 scripts/test_measured_figures.py --figures redraw

It re-derives every share, label and line length from the two JSON snapshots
and compares them with what the chart and table actually contain. Standard
library only; no network access.

Written with GitHub Copilot and Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import argparse
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from build_term_share_chart import BAR_WIDTH, FILENAME, GROUPS, NO_ADS, SMALL_N, SNAPSHOTS


class TableReader(HTMLParser):
    """Collect the text of every data row in posting-theme-counts.html."""

    def __init__(self, path):
        super().__init__()
        self.rows = []
        self.row, self.cell = [], None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        if tag in ("td", "th"):
            self.cell = []

    def handle_data(self, text):
        if self.cell is not None:
            self.cell.append(text)

    def handle_endtag(self, tag):
        if tag in ("th", "td"):
            self.row.append("".join(self.cell))
            self.cell = None
        # Skip each table's header row; keep the data rows.
        if tag == "tr" and self.row[0] != "Theme":
            self.rows.append(self.row)


def check(figures):
    samples = [json.loads(p.read_text(encoding="utf-8")) for p in SNAPSHOTS]
    ns = {"s": "http://www.w3.org/2000/svg"}
    # Each theme-by-title cell in the chart is its own <g> inside the outer <g>.
    cells = iter(ET.parse(figures / FILENAME).findall("./s:g/s:g", ns))
    expected_rows, cell_count = [], 0

    for s in samples:
        # The count tables list one table per title, theme by theme.
        for g in GROUPS:
            row = s["groups"][g]
            if not row["n"]:
                assert not any(row["mentions"].values())
                continue
            for theme in s["themes"]:
                c = row["mentions"][theme]
                expected_rows.append([theme, str(c), f"{100 * c / row['n']:.0f}%"])

        # The chart draws theme rows, with one cell per title.
        for theme in s["themes"]:
            for g in GROUPS:
                c, n = s["groups"][g]["mentions"][theme], s["groups"][g]["n"]
                cell = next(cells)
                cell_count += 1
                if not n:
                    assert cell.find("s:title", ns).text == f"{theme} · {g}: {NO_ADS.lower()}"
                    assert cell.find("s:text", ns).text == "—"
                    assert cell.find("s:path", ns) is None
                    continue
                label = f"{100 * c / n:.0f}%"
                assert cell.find("s:title", ns).text == f"{theme} · {g}: {c}/{n} ({label})"
                texts = [t.text for t in cell.findall("s:text", ns)]
                assert texts == ([label, f"{c}/{n}"] if n < SMALL_N else [label])
                # The path looks like "M<x> <y>h<length>": check the share line.
                bar, = cell.findall("s:path", ns)
                assert math.isclose(float(bar.attrib["d"].split("h")[1]), BAR_WIDTH * c / n, abs_tol=0.00051)

    assert next(cells, None) is None, "chart has more cells than the snapshots"
    assert TableReader(figures / "posting-theme-counts.html").rows == expected_rows
    print(f"All {cell_count} chart cells and {len(expected_rows)} table rows match the snapshots.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Check a redraw of Figure 1 against the saved snapshots.")
    p.add_argument("--figures", required=True, type=Path, help="folder written by build_term_share_chart.py")
    check(p.parse_args().figures)
