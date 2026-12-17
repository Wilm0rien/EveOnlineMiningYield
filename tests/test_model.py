"""Behaviour of the yield model beyond the golden tables."""

import json

import pytest

from eve_mining_yield import gamedata as g
from eve_mining_yield import model
from eve_mining_yield import ships as s
from eve_mining_yield.model import Skills

NO_BOOST = s.BOOSTS[0]
RORQUAL_ICT2 = s.BOOSTS[-1]


def test_unlisted_skills_default_to_level_5():
    assert Skills({"Mining": 3})["Exhumers"] == 5


def test_skill_profile_lowers_yield_proportionally():
    full = model.ore_cycle(s.HULK, NO_BOOST)
    weak = model.ore_cycle(s.HULK, NO_BOOST, Skills({"Exhumers": 0}))
    # Exhumers V: +30 % yield (6 %/level) and -15 % cycle time (3 %/level)
    assert full.per_module / weak.per_module == pytest.approx(1.30 / 0.85)


def test_skill_profile_file(tmp_path):
    path = tmp_path / "skills.json"
    path.write_text(json.dumps({"Mining Barge": 4}))
    assert Skills.load(path)["Mining Barge"] == 4
    path.write_text(json.dumps({"Mining Barge": 6}))
    with pytest.raises(ValueError):
        Skills.load(path)


def test_catalyst_cycle_split_keeps_yield_per_second():
    # 19.11: 480 m3 / 180 s, since Catalyst: 120 m3 / 45 s -> same m3/s, 4x more cycles
    c = model.ore_cycle(s.HULK, RORQUAL_ICT2)
    assert c.per_module == pytest.approx(68.55, abs=0.01)
    assert g.STRIP_MINER_II.amount / g.STRIP_MINER_II.duration == pytest.approx(480 / 180)


def test_drone_counts_follow_bandwidth_and_bay():
    assert model.drone_count(s.VENTURE, g.ORE_DRONES["Mining Drone II"]) == 2
    assert model.drone_count(s.VENTURE, g.ORE_DRONES["Harvester Mining Drone"]) == 1
    assert model.drone_count(s.ENDURANCE, g.ORE_DRONES["Mining Drone II"]) == 3
    assert model.drone_count(s.PROSPECT, g.ORE_DRONES["Mining Drone II"]) == 0
    assert model.drone_count(s.HULK, g.ICE_DRONES["Ice Harvesting Drone II"]) == 1
    assert model.drone_count(s.RORQUAL, g.ICE_DRONES["Ice Harvesting Drone II"]) == 2
    assert model.drone_count(s.RORQUAL, g.ORE_DRONES["Excavator Mining Drone"]) == 5
    assert model.drone_count(s.ORCA, g.ORE_DRONES["Excavator Mining Drone"]) == 0


def _boost(name):
    return next(b for b in s.BOOSTS if b.name == name)


def test_outrider_boost_equals_porpoise_boost():
    # both: +2 %/level Mining Foreman strength (Command Destroyers / Industrial Command Ships)
    assert model.burst_strength(_boost("Outrider Boost"), model.ALL_V) == \
        model.burst_strength(_boost("Porpoise Boost"), model.ALL_V)


def test_odysseus_boost_is_unbonused():
    # T2 burst 1.25 x mindlink 1.25 x Mining Director V 1.5
    assert model.burst_strength(_boost("Odysseus Boost"), model.ALL_V) == pytest.approx(2.34375)


def test_pluto_drones_need_a_rorqual():
    pluto = g.ORE_DRONES["Pluto Mining Drone"]
    assert model.drone_count(s.ORCA, pluto) == 0
    assert model.drone_count(s.RORQUAL, pluto) == 5
