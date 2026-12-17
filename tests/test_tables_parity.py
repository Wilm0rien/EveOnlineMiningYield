"""The tables must match the reviewed reference output in tests/golden/tables.txt.

Changing the output is a deliberate act: run ``UPDATE_GOLDEN=1 python -m pytest``,
review the diff of tests/golden/tables.txt and commit it together with the code
change that caused it. tests/golden/tables_19.11.txt is the original Perl output
(the state before the 2026 update) and is never regenerated.
"""

import os
import subprocess
import sys
from pathlib import Path

from eve_mining_yield.tables import render_all

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden" / "tables.txt"


def test_render_all_matches_golden():
    text = render_all()
    if os.environ.get("UPDATE_GOLDEN") == "1":
        GOLDEN.write_bytes(text.encode("utf-8"))
    assert text == GOLDEN.read_bytes().decode("utf-8")


def test_cli_output_matches_golden_bytes():
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    result = subprocess.run(
        [sys.executable, "-m", "eve_mining_yield", "tables"],
        cwd=ROOT, capture_output=True, check=True, env=env,
    )
    assert result.stdout == GOLDEN.read_bytes()
