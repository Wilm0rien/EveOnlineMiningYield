"""Residue simulation (Catalyst data).

tests/golden/residue.txt is the report for DEFAULT_SEED (``UPDATE_GOLDEN=1`` rewrites
it). tests/golden/residue_19.11.json is the output of the original Perl script,
kept as the 19.11 reference.
"""

import json
import os
import random
import statistics
from pathlib import Path

import pytest

from eve_mining_yield import model, residue

ROOT = Path(__file__).resolve().parents[1]
GOLDEN_REPORT = ROOT / "tests" / "golden" / "residue.txt"
PERL_19_11 = json.loads((ROOT / "tests" / "golden" / "residue_19.11.json").read_text())
SEEDS = range(1, 21)


@pytest.fixture(scope="module")
def setups():
    return {s.name: s for s in residue.default_setups()}


@pytest.fixture(scope="module")
def runs(setups):
    return {name: [residue.simulate_setup(s, random.Random(seed)) for seed in SEEDS]
            for name, s in setups.items()}


def test_setups_are_the_19_11_values_split_by_catalyst(setups):
    # 19.11 README example: 2744.32 m3 per 50.04 s (A), 40.03 s (B), 1905.77 m3 (Strip Miner I)
    a, b, s = setups["Crystal Type A II"], setups["Crystal Type B II"], setups["Strip Miner I"]
    assert a.amount == pytest.approx(2744.32 / 4, abs=0.02)
    assert a.cycle_time == pytest.approx(50.04 / 4, abs=0.01)
    assert b.cycle_time == pytest.approx(40.03 / 4, abs=0.01)
    assert s.amount == pytest.approx(1905.77 / 4, abs=0.02)
    assert all(x.lasers == 6 for x in setups.values())


def test_ore_strip_miner_setup(setups):
    ore, t1 = setups["ORE Strip Miner"], setups["Strip Miner I"]
    assert ore.amount == pytest.approx(t1.amount * 200 / 150)  # same bonuses, 200 vs 150 m3 base
    assert ore.cycle_time == t1.cycle_time
    assert ore.residue_chance == 0
    assert ore.crit_chance == t1.crit_chance


def test_residue_chance_with_chipset_and_burst(setups):
    strength = model.burst_strength(residue._boost(), model.ALL_V)
    burst = 1 - 0.15 * strength
    chipset = 1 - 0.20 * model.math.exp(-1 / 7.1289)  # the smaller reduction is stacking-penalized
    assert setups["Crystal Type A II"].residue_chance == pytest.approx((0.34 + 0.036) * burst * chipset)
    assert setups["Crystal Type B II"].residue_chance == pytest.approx((0.34 + 0.30) * burst * chipset)
    assert setups["Strip Miner I"].residue_chance == 0
    assert setups["ORE Strip Miner"].residue_chance == 0


def test_no_chipset_and_no_boost_leave_the_base_residue():
    no_boost = residue._boost("no Boost")
    plain = model.CritSetup(chipset=False)
    from eve_mining_yield import gamedata as g
    assert model.residue_chance(g.STRIP_MINER_II, no_boost, crystal=g.CRYSTAL_B_II, crits=plain) == \
        pytest.approx(0.64)


def test_stacking_penalty():
    assert model.stacking_penalized([0.8]) == pytest.approx(0.8)
    assert model.stacking_penalized([0.8, 0.5]) == pytest.approx(0.5 * (1 - 0.2 * 0.8691), abs=1e-4)
    assert model.stacking_penalized([1.1, 0.9]) == pytest.approx(1.1 * 0.9)


@pytest.mark.parametrize("name", ("Strip Miner I", "ORE Strip Miner"))
def test_residue_free_runs_are_deterministic(setups, runs, name):
    s = setups[name]
    first = runs[name][0]
    for r in runs[name]:
        assert r.mined == pytest.approx(residue.M3_IN_ANOM)
        assert r.last_time == first.last_time
    assert first.cycles == -(-residue.M3_IN_ANOM // (s.amount * s.lasers))


def test_strip_miner_i_matches_19_11(runs):
    first = runs["Strip Miner I"][0]
    # same yield per second as 19.11, so the cluster is empty at the same time (one 19.11 cycle tolerance)
    assert abs(first.last_time - PERL_19_11["strip_miner_I"]["last_time"]) <= 50.04


@pytest.mark.parametrize("name", ("Crystal Type A II", "Crystal Type B II"))
def test_residue_runs_match_expectation(setups, runs, name):
    s = setups[name]
    mined = [r.mined for r in runs[name]]
    # each laser cycle removes amount x (1 + p) on average
    expected = residue.M3_IN_ANOM / (1 + s.residue_chance)
    sem = statistics.stdev(mined) / len(mined) ** 0.5
    assert abs(statistics.mean(mined) - expected) < 4 * sem + 0.002 * expected


@pytest.mark.parametrize("name", ("Strip Miner I", "ORE Strip Miner", "Crystal Type A II", "Crystal Type B II"))
def test_crits_add_ore_without_depleting(setups, runs, name):
    s = setups[name]
    ratio = [r.crit_ore / r.mined for r in runs[name]]
    expected = s.crit_chance * s.crit_bonus_yield
    sem = statistics.stdev(ratio) / len(ratio) ** 0.5
    assert abs(statistics.mean(ratio) - expected) < 4 * sem
    # crits never shorten the run: same cycle count as without them
    no_crit = residue.simulate_setup(residue.Setup(**{**s.__dict__, "crit_chance": 0.0}), random.Random(1))
    if s.residue_chance == 0:
        assert no_crit.last_time == runs[name][0].last_time


def test_crystal_ranking(runs):
    mean_time = {n: statistics.mean(r.last_time for r in rs) for n, rs in runs.items()}
    mean_hold = {n: statistics.mean(r.hold for r in rs) for n, rs in runs.items()}
    assert (mean_time["Crystal Type B II"] < mean_time["Crystal Type A II"] < mean_time["ORE Strip Miner"]
            < mean_time["Strip Miner I"])
    assert mean_hold["Crystal Type A II"] < mean_hold["ORE Strip Miner"]
    assert mean_hold["Crystal Type B II"] < mean_hold["Crystal Type A II"] < mean_hold["Strip Miner I"]


def test_seeded_run_is_reproducible():
    assert residue.simulate(7)[1][1].history == residue.simulate(7)[1][1].history


def test_report_matches_golden():
    text = residue.run(image_path=None)
    if os.environ.get("UPDATE_GOLDEN"):
        GOLDEN_REPORT.write_bytes(text.encode("utf-8"))
    assert text == GOLDEN_REPORT.read_bytes().decode("utf-8")


def test_plot_writes_png(tmp_path):
    pytest.importorskip("matplotlib")
    time_line, results = residue.simulate()
    out = residue.plot(time_line, results, tmp_path / "graph.png")
    assert Path(out).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
