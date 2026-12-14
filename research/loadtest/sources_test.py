"""Every row of the R1 table in README.md cites a source listed in sources.csv (task 722)."""

import csv
import re
from pathlib import Path

HERE = Path(__file__).parent


def _ids() -> set[str]:
    with (HERE / "sources.csv").open(newline="") as f:
        return {row["id"] for row in csv.DictReader(f)}


def _table_rows() -> list[list[str]]:
    text = (HERE / "README.md").read_text()
    table = text.split("## Table (R1, R2, R4)")[1].split("\n## ")[0]
    rows = [line for line in table.splitlines() if line.startswith("| ")][1:]
    return [[cell.strip() for cell in row.strip("|").split("|")] for row in rows]


def test_sources_complete() -> None:
    with (HERE / "sources.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            for col in ("title", "url", "how_read"):
                assert row[col].strip(), (row["id"], col)
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date_read"]), row["id"]


def test_every_row_has_a_listed_source() -> None:
    ids = _ids()
    rows = _table_rows()
    assert len(rows) >= 10
    for row in rows:
        cited = set(re.findall(r"L\d{2}", row[3]))
        assert cited and cited <= ids, row[0]
        assert row[4], row[0]


def test_r2_and_gate_sections_present() -> None:
    text = (HERE / "README.md").read_text()
    assert "## R2: bonding after loading in UL 2703" in text
    assert "## What gate the evidence supports" in text
