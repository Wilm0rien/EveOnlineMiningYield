"""Phase 0 parity for the residue simulation (Perl reference: tests/golden/residue_19.11.json)."""

import json
import math
import random
import statistics
from pathlib import Path

import pytest

from eve_mining_yield import residue

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = json.loads((ROOT / "tests" / "golden" / "residue_19.11.json").read_text())
RANDOM_CRYSTALS = ("Crystal_Type_A_II", "Crystal_Type_B_II")
N_PYTHON_SEEDS = 10


@pytest.fixture(scope="module")
def python_runs():
    runs = []
    for seed in range(1, N_PYTHON_SEEDS + 1):
        time_line, (a, b, s) = residue.simulate(random.Random(seed))
        runs.append({"time_line": time_line, "Crystal_Type_A_II": a, "Crystal_Type_B_II": b, "strip_miner_I": s})
    return runs


def test_residue_free_run_is_bit_identical_to_perl(python_runs):
    gold = GOLDEN["strip_miner_I"]
    for run in python_runs:
        s = run["strip_miner_I"]
        assert run["time_line"] == GOLDEN["time_line"]
        assert s.last_time == gold["last_time"]
        assert s.mining_hold == gold["mining_hold"]
        assert s.anomaly_storage == gold["anomaly_storage"]
        assert s.mining_hold_over_time == gold["mining_hold_over_time"]


@pytest.mark.parametrize("crystal", RANDOM_CRYSTALS)
@pytest.mark.parametrize("metric", ("last_time", "mining_hold"))
def test_random_runs_match_perl_statistically(python_runs, crystal, metric):
    perl = [r[crystal][metric] for r in GOLDEN["random_runs"]]
    py = [getattr(r[crystal], metric) for r in python_runs]
    sd = statistics.stdev(perl)
    # difference of two sample means; allow 4 standard errors
    tolerance = 4 * math.sqrt(sd ** 2 / len(perl) + sd ** 2 / len(py))
    assert abs(statistics.mean(py) - statistics.mean(perl)) < tolerance


def test_readme_numbers_inside_python_spread(python_runs):
    # README (19.11): Type A depleted after 133 min / 2.626M m3, Type B after 88 min / 2.174M m3
    readme = {"Crystal_Type_A_II": (133 * 60, 2.626e6), "Crystal_Type_B_II": (88 * 60, 2.174e6)}
    for crystal, (t, hold) in readme.items():
        times = [r[crystal].last_time for r in python_runs]
        holds = [r[crystal].mining_hold for r in python_runs]
        sd_t, sd_h = statistics.stdev(times), statistics.stdev(holds)
        assert min(times) - 2 * sd_t <= t <= max(times) + 2 * sd_t
        assert min(holds) - 2 * sd_h <= hold <= max(holds) + 2 * sd_h


def test_report_format(python_runs):
    run = python_runs[0]
    text = residue.render_report(run["Crystal_Type_A_II"], run["Crystal_Type_B_II"], run["strip_miner_I"])
    lines = text.splitlines()
    assert lines[0] == "|Crystal Type|Cluster Depleted|Ore Mined|"
    assert lines[2] == "|strip_miner_I|263 min| 3.598 m3|"  # deterministic row, same as Perl/README
    assert len(lines) == 12


def test_plot_writes_png(python_runs, tmp_path):
    pytest.importorskip("matplotlib")
    run = python_runs[0]
    out = residue.plot(run["time_line"], run["Crystal_Type_A_II"], run["Crystal_Type_B_II"],
                       run["strip_miner_I"], tmp_path / "graph.png")
    assert Path(out).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
