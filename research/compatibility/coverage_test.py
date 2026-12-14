"""Checks coverage.py runs, that README.md carries its tables verbatim, and that every README
table row and CSV row names its basis (a source read on a date, ours, or derived)."""

import csv
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
README = (HERE / "README.md").read_text(encoding="utf-8")


def run_script() -> str:
    out = subprocess.run(
        [sys.executable, "-I", str(HERE / "coverage.py")],
        check=True,
        capture_output=True,
        text=True,
    )
    return out.stdout


def table_rows(text: str) -> list[str]:
    return [ln for ln in text.splitlines() if ln.startswith("|") and not ln.startswith("|---")]


def test_script_tables_are_in_readme() -> None:
    rows = table_rows(run_script())
    assert len(rows) > 20
    missing = [r for r in rows if r not in README]
    assert not missing, missing


def test_every_readme_table_row_has_a_basis() -> None:
    headers = set()
    lines = README.splitlines()
    for i, ln in enumerate(lines[:-1]):
        if ln.startswith("|") and lines[i + 1].startswith("|---"):
            headers.add(ln)
    bad = [
        r
        for r in table_rows(README)
        if r not in headers and not re.search(r"\[C\d+\]|\bours\b|\bderived\b", r)
    ]
    assert not bad, bad


def test_every_cited_source_is_listed_with_its_date_read() -> None:
    listed = dict(re.findall(r"^- \[(C\d+)\] .*?(read 20\d\d-\d\d-\d\d)", README, re.M))
    texts = [README] + [
        (HERE / f).read_text(encoding="utf-8")
        for f in ("modules.csv", "trackers.csv", "envelopes.csv")
    ]
    cited = {c for t in texts for c in re.findall(r"\b(C\d+)\b", t)}
    assert cited, "no sources cited"
    assert cited <= set(listed), sorted(cited - set(listed))


def test_every_csv_row_names_basis_and_sources() -> None:
    for name, basis in (("modules.csv", "share_basis"), ("trackers.csv", "share_basis")):
        with (HERE / name).open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                assert row[basis] and row["sources"], (name, row["id"])
    total = 0.0
    with (HERE / "modules.csv").open(newline="", encoding="utf-8") as f:
        total = sum(float(r["share_pct"]) for r in csv.DictReader(f))
    assert abs(total - 100) < 1e-6


def test_an_m8_body_does_not_pass_a_7_mm_slot() -> None:
    out = run_script()
    assert "| E3 M8 class |" in out
    assert re.search(r"\| E3 M8 class \|[^\n]*\| 0\.0 \| 0\.0 \| 0\.0 \|", out)


def test_first_solar_shares_are_printed_three_ways() -> None:
    out = run_script()
    assert "| Installed (thin film, LBNL) | 21.0 | 14.0 |" in out
    assert "| Modules sold to the US / utility installs | 31.7 | 48.3 |" in out
    assert "Coverage, First Solar at the central 17.6 %" in out
    assert "Coverage, First Solar at its upper estimate of 48.3 %" in out


def test_horizontal_envelopes_reach_series_7_only() -> None:
    out = run_script()
    tables = out.split("Coverage, ")[1:]
    assert len(tables) == 3
    for t in tables:
        # A round 1/4-in body does not pass the Series 7 web slot (4 high, ours): 0 everywhere.
        assert re.search(r"\| E4 [^\n]*\| 0\.0 \| 0\.0 \| 0\.0 \|", t)
        # The strip reaches Series 7 (half of First Solar, ours) on the three trackers.
        m = re.search(r"\| E5 [^\n]*\| ([\d.]+) \| 90\.0 \| ([\d.]+) \|", t)
        assert m and float(m.group(1)) > 0
    # Series 6 Plus has 3.5 mm above the slot centre inside the frame: no blind side fits.
    assert "| M6 First Solar | T1 Nextpower (Nextracker) | 3.0 wall; no tracker wall" in out


def test_two_variants_hold_a_majority_at_every_share() -> None:
    out = run_script()
    pairs = re.findall(r"\| E2 \+ E5 two variants \|[^\n]*\| ([\d.]+) \| derived", out)
    assert len(pairs) == 3
    assert min(float(p) for p in pairs) > 50
