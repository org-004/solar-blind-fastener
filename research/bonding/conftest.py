"""Puts the repository root on sys.path so tests here import `research.bonding.criterion`."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
