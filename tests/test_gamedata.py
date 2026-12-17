"""Check every model constant against the game-data snapshot (data/pyfa_snapshot.json).

When this fails after re-running tools/pyfa_extract.py, the game changed: update
the constant in gamedata.py / ships.py and review the resulting table diff.
"""

import json
from datetime import datetime, timezone
from dataclasses import fields
from pathlib import Path

import pytest

from eve_mining_yield import gamedata as g
from eve_mining_yield import ships as s
from eve_mining_yield.gamedata import Bonus

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = json.loads((ROOT / "data" / "pyfa_snapshot.json").read_text(encoding="utf-8"))
TYPES = SNAPSHOT["types"]


def attr(type_name, attribute):
    return TYPES[type_name]["attributes"][attribute]


def bonus_value(source, attribute):
    value = attr(source, attribute)
    if attribute == "miningAmountMultiplier":  # stored as a multiplier (2 = +100 %)
        return (value - 1) * 100
    return value


def test_snapshot_metadata():
    meta = SNAPSHOT["meta"]
    assert meta["client_build"] and meta["dump_time"]
    dump_date = datetime.fromtimestamp(meta["dump_time"], timezone.utc).strftime("%Y-%m-%d")
    assert g.DATA_SOURCE == {"pyfa_version": meta["pyfa_version"], "client_build": meta["client_build"],
                             "dump_date": dump_date}


# --- items --------------------------------------------------------------------
MODULES = [g.STRIP_MINER_II, g.DEEP_CORE_MINER_II, g.STRIP_MINER_I, g.ORE_STRIP_MINER, g.ICE_HARVESTER_II,
           g.ICE_MINING_LASER_II]


@pytest.mark.parametrize("module", MODULES, ids=lambda m: m.source)
def test_mining_module(module):
    a = TYPES[module.source]["attributes"]
    assert module.amount == a["miningAmount"]
    assert module.duration == a["duration"] / 1000
    assert module.residue_chance == a["miningWasteProbability"]
    assert module.crit_chance == a["miningCritChance"]
    assert module.crit_bonus_yield == a["miningCritBonusYield"]
    assert module.residue_volume == a["miningWastedVolumeMultiplier"]


@pytest.mark.parametrize("crystal", [g.CRYSTAL_A_II, g.CRYSTAL_B_II, g.CRYSTAL_C_II], ids=lambda c: c.source)
def test_crystal(crystal):
    a = TYPES[crystal.source]["attributes"]
    assert crystal.yield_multiplier == a["specializationAsteroidYieldMultiplier"]
    assert crystal.duration_multiplier == a["specializationAsteroidDurationMultiplier"]
    assert crystal.residue_bonus == a["specializationCrystalMiningWasteProbabilityBonus"]
    assert crystal.residue_volume_bonus == a["specializationCrystalMiningWastedVolumeMultiplierBonus"]


def test_ore_strip_miner_takes_ship_bonuses_but_no_crystals():
    # same required skill as Strip Miner I (Mining), so every 'requiresSkill("Mining")' bonus applies
    ore, t1 = TYPES["ORE Strip Miner"]["attributes"], TYPES["Strip Miner I"]["attributes"]
    assert ore["requiredSkill1"] == t1["requiredSkill1"]
    assert "chargeGroup1" not in ore and "chargeGroup1" not in t1
    assert ore["miningWastedVolumeMultiplier"] == 0


@pytest.mark.parametrize("letter", "AB")
def test_moon_crystals_equal_asteroid_crystals(letter):
    # the residue comparison applies to moon ore as well
    keys = ("specializationAsteroidYieldMultiplier", "specializationAsteroidDurationMultiplier",
            "specializationCrystalMiningWasteProbabilityBonus",
            "specializationCrystalMiningWastedVolumeMultiplierBonus")
    moon = TYPES["Ubiquitous Moon Mining Crystal Type %s II" % letter]["attributes"]
    asteroid = TYPES["Simple Asteroid Mining Crystal Type %s II" % letter]["attributes"]
    assert {k: moon[k] for k in keys} == {k: asteroid[k] for k in keys}


@pytest.mark.parametrize("drone", [*g.ORE_DRONES.values(), *g.ICE_DRONES.values()], ids=lambda d: d.source)
def test_drone(drone):
    t = TYPES[drone.source]
    a = t["attributes"]
    assert drone.amount == a["miningAmount"]
    assert drone.duration == a["duration"] / 1000
    assert drone.bandwidth == a["droneBandwidthUsed"]
    assert drone.volume == t["volume"]
    assert drone.residue_chance == a["miningWasteProbability"]
    # Mining Drone Specialization = 22541, Ice Harvesting Drone Specialization = 43703
    needs_spec = a.get("requiredSkill4") in (22541, 43703)
    assert drone.specialization == needs_spec


CORES = [g.MEDIUM_CORE_I, g.MEDIUM_CORE_II, g.LARGE_CORE_I, g.LARGE_CORE_II, g.CAPITAL_CORE_I, g.CAPITAL_CORE_II]


@pytest.mark.parametrize("core", CORES, ids=lambda c: c.source)
def test_industrial_core(core):
    a = TYPES[core.source]["attributes"]
    assert core.burst_strength == a["industrialCoreBonusMiningBurstStrength"]
    assert core.drone_ore == a["industrialCoreBonusDroneMining"]
    assert core.drone_ice == a["industrialCoreBonusDroneIceHarvesting"]


def test_burst_constants():
    assert g.BURST_T2_VALUE == attr("Mining Foreman Burst II", "warfareBuff1Value")
    assert g.LASER_OPTIMIZATION_DURATION == attr("Mining Laser Optimization Charge", "warfareBuff1Multiplier")
    assert g.LASER_EFFICIENCY_CRIT_CHANCE == attr("Mining Laser Efficiency Charge", "warfareBuff1Multiplier")
    assert g.LASER_EFFICIENCY_RESIDUE == attr("Mining Laser Efficiency Charge", "warfareBuff3Multiplier")


# --- every Bonus (module level of gamedata, ship fits, boosting ships) ---------
def _gamedata_bonuses():
    for name in dir(g):
        value = getattr(g, name)
        if isinstance(value, Bonus):
            yield name, value
        elif isinstance(value, dict):
            for key, item in value.items():
                if isinstance(item, Bonus):
                    yield "%s[%s]" % (name, key), item


def _ship_bonuses():
    for ship in s.SHIPS:
        for part in (ship.ore, ship.ice, ship.ore_drones, ship.ice_drones):
            if part is None:
                continue
            for f in fields(part):
                v = getattr(part, f.name)
                if isinstance(v, tuple):
                    for b in v:
                        if isinstance(b, Bonus):
                            yield "%s.%s" % (ship.name, f.name), b.source or ship.hull, b
    for boost in s.BOOSTS:
        if boost.ship_bonus is not None:
            yield boost.name, boost.ship_bonus.source or boost.hull, boost.ship_bonus


@pytest.mark.parametrize("name,bonus", list(_gamedata_bonuses()), ids=lambda x: x if isinstance(x, str) else "")
def test_gamedata_bonus(name, bonus):
    assert bonus.percent == bonus_value(bonus.source, bonus.attribute)


@pytest.mark.parametrize("where,source,bonus", list(_ship_bonuses()),
                         ids=lambda x: x if isinstance(x, str) else "")
def test_ship_bonus(where, source, bonus):
    assert bonus.percent == bonus_value(source, bonus.attribute), bonus.attribute


# --- fits must physically fit the hull ---------------------------------------------
@pytest.mark.parametrize("ship", s.SHIPS, ids=lambda x: x.name)
def test_fit_matches_hull(ship):
    a = TYPES[ship.hull]["attributes"]
    assert ship.drone_bandwidth == a.get("droneBandwidth", 0)
    assert ship.drone_capacity == a.get("droneCapacity", 0)
    for fit in (ship.ore, ship.ice):
        if fit is None:
            continue
        assert fit.modules <= a["hiSlots"]
        if a.get("turretSlotsLeft", 0) > 0:  # mining lasers are turrets, strip miners are not
            assert fit.modules <= a["turretSlotsLeft"]
        assert fit.upgrades <= a["lowSlots"]
    for drones in (ship.ore_drones, ship.ice_drones):
        if drones is not None:
            assert len(drones.rigs) <= a["rigSlots"]
