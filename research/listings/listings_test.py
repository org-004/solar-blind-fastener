"""Every R1 product of task 710 has a row in listings.csv with status, bonding means, source."""

import csv
import re
from pathlib import Path

HERE = Path(__file__).parent
R1 = {"P01", "P04", "P05", "P07", "P08", "P10", "P11", "P12", "P13", "P14", "P16", "P17"}


def _rows() -> list[dict[str, str]]:
    with (HERE / "listings.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def test_every_r1_product_has_a_row() -> None:
    assert {row["prior_art_id"] for row in _rows()} >= R1


def test_required_fields_filled() -> None:
    for row in _rows():
        for col in ("listing_status", "bonding_means", "source", "source_kind"):
            assert row[col].strip(), (row["id"], col)
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date_read"]), row["id"]
        if "not reached" in row["listing_status"]:
            assert row["sources_tried"].strip(), row["id"]
