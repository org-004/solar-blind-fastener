"""Every row of research/bonding/*.csv names a source listed in sources.csv, or is marked ours."""

import csv
import re
from pathlib import Path

HERE = Path(__file__).parent


def _rows(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(newline="") as f:
        return list(csv.DictReader(f))


def test_sources_have_url_and_date_read() -> None:
    for row in _rows("sources.csv"):
        assert row["url"].startswith("http"), row["id"]
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date_read"]), row["id"]


def test_every_figure_row_cites_a_known_source() -> None:
    known = {row["id"] for row in _rows("sources.csv")}
    for name in ("ul_tests.csv", "barrier.csv", "contact_data.csv"):
        for row in _rows(name):
            cited = set(re.findall(r"S\d{2}", row["source"]))
            ours = "ours" in row["source"] or "not found" in " ".join(row.values())
            assert cited or ours, (name, row)
            assert cited <= known, (name, cited - known)
