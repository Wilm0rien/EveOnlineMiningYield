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


# --- Catalyst critical successes -----------------------------------------------------
def test_crit_expected_value_unboosted_hulk():
    c = model.ore_cycle(s.HULK, s.BOOSTS[0])
    # 1 % base x Mining Precision V (1.5) x Survey Chipset II (1.2)
    assert c.crit_chance == pytest.approx(0.018)
    # +200 % base x Mining Exploitation V (1.25) x Survey Chipset II (1.2)
    assert c.crit_bonus_yield == pytest.approx(3.0)
    assert c.crit_factor == pytest.approx(1.054)
    assert c.per_ship_expected == pytest.approx(c.per_ship * 1.054)


def test_crit_disabled_without_chipset_and_skills():
    skills = Skills({g.SKILL_MINING_PRECISION.skill: 0, g.SKILL_MINING_EXPLOITATION.skill: 0})
    c = model.ore_cycle(s.HULK, s.BOOSTS[0], skills, crits=model.CritSetup(chipset=False))
    assert c.crit_chance == pytest.approx(0.01)
    assert c.crit_bonus_yield == pytest.approx(2.0)


def test_electronics_booster_adds_crit_chance():
    plain = model.ore_cycle(s.HULK, s.BOOSTS[0])
    boosted = model.ore_cycle(s.HULK, s.BOOSTS[0], crits=model.CritSetup(booster="III"))
    assert boosted.crit_chance == pytest.approx(plain.crit_chance * 1.12)


def test_efficiency_charge_needs_a_second_burst():
    # the Outrider fits a single burst (Laser Optimization), so no crit buff
    assert model.efficiency_crit_factor(_boost("Outrider Boost"), model.ALL_V) == 1
    porpoise = _boost("Porpoise Boost")
    strength = model.burst_strength(porpoise, model.ALL_V)
    assert model.efficiency_crit_factor(porpoise, model.ALL_V) == pytest.approx(1 + 0.5 * strength)


def test_consortium_issue_crit_bonus_is_ore_only():
    base = model.ore_cycle(s.VENTURE, s.BOOSTS[0])
    ci = model.ore_cycle(s.VENTURE_CI, s.BOOSTS[0])
    assert ci.crit_chance == pytest.approx(base.crit_chance * 1.5)
    assert s.PIONEER_CI.ice is None or model.ice_cycle(s.PIONEER_CI, s.BOOSTS[0]).crit_chance == \
        pytest.approx(model.ice_cycle(s.PIONEER, s.BOOSTS[0]).crit_chance)


def test_perseverance_ice_crit_bonuses():
    c = model.ice_cycle(s.PERSEVERANCE, s.BOOSTS[0])
    # role +100 %, Mining Destroyer V +50 %, Precision V, chipset
    assert c.crit_chance == pytest.approx(0.01 * 2 * 1.5 * 1.5 * 1.2)
    # Mining Destroyer V +25 % crit yield on top of Exploitation V and chipset
    assert c.crit_bonus_yield == pytest.approx(2 * 1.25 * 1.25 * 1.2)


def test_drones_do_not_crit():
    c = model.ore_drone_cycle(s.HULK, next(iter(g.ORE_DRONES.values())))
    assert not hasattr(c, "crit_factor")
