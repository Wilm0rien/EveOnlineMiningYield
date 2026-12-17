"""Phase 0 parity: the Python port must reproduce the Perl tables byte for byte."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from eve_mining_yield.tables import render_all

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden" / "tables_19.11.txt"
PERL_SCRIPT = ROOT / "EveOnlineMiningYield.pl"


def golden_text():
    return GOLDEN.read_bytes().decode("utf-8")


def test_render_all_matches_golden():
    assert render_all() == golden_text()


def test_cli_output_matches_golden_bytes():
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    result = subprocess.run(
        [sys.executable, "-m", "eve_mining_yield", "tables"],
        cwd=ROOT, capture_output=True, check=True, env=env,
    )
    assert result.stdout == GOLDEN.read_bytes()


@pytest.mark.skipif(shutil.which("perl") is None or not PERL_SCRIPT.exists(),
                    reason="perl or the original Perl script is not available")
def test_live_perl_matches_python():
    result = subprocess.run(["perl", str(PERL_SCRIPT)], cwd=ROOT, capture_output=True, check=True)
    assert result.stdout.decode("utf-8") == render_all()
