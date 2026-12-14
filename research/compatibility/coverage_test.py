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
