"""Ships, their assumed max-yield fits, and the boosting ships.

Bonus values carry the dogma attribute they come from (see gamedata.Bonus);
tests/test_gamedata.py checks them against data/pyfa_snapshot.json.
"""

from dataclasses import dataclass

from . import gamedata as g
from .gamedata import Bonus

MB, EXH = "Mining Barge", "Exhumers"
MF, EF = "Mining Frigate", "Expedition Frigates"
ICS, CIS = "Industrial Command Ships", "Capital Industrial Ships"


@dataclass(frozen=True)
class OreFit:
    module: g.MiningModule
    modules: int                 # number of mining lasers / strip miners
    upgrades: int                # Mining Laser Upgrade II
    yield_bonuses: tuple = ()    # ship bonuses to mining amount
    duration_bonuses: tuple = ()  # ship bonuses to cycle time
    crit_chance_bonuses: tuple = ()
    crit_yield_bonuses: tuple = ()


@dataclass(frozen=True)
class IceFit:
    module: g.MiningModule
    modules: int
    upgrades: int                # Ice Harvester Upgrade II
    accelerator_rig: bool        # Medium Ice Harvester Accelerator I
    duration_bonuses: tuple = ()
    crit_chance_bonuses: tuple = ()
    crit_yield_bonuses: tuple = ()


@dataclass(frozen=True)
class DroneFit:
    rigs: tuple                  # drone mining augmentor rigs, "T2"/"T1"
    bonuses: tuple = ()          # ship bonuses (ore: yield, ice: cycle time)


@dataclass(frozen=True)
class Ship:
    name: str                    # row name in the tables
    hull: str                    # item name in the game data
    drone_bandwidth: float
    drone_capacity: float
    ore: OreFit = None
    ice: IceFit = None
    ore_drones: DroneFit = None
    ice_drones: DroneFit = None
    core: g.IndustrialCore = None  # active industrial core (drone bonuses)
    excavators: bool = False       # can operate 'Excavator' drones


@dataclass(frozen=True)
class BoostSource:
    name: str                    # column header
    hull: str = None
    ship_bonus: Bonus = None     # Mining Foreman burst strength per level
    core: g.IndustrialCore = None
    burst_modules: int = 0


def _b(percent, skill, attribute, source=None):
    return Bonus(percent, skill, attribute, source)


T2, T1 = "T2", "T1"

# --- ships --------------------------------------------------------------------
VENTURE = Ship(
    "Venture", "Venture", drone_bandwidth=10, drone_capacity=10,
    ore=OreFit(g.DEEP_CORE_MINER_II, 2, 1, yield_bonuses=(
        _b(5, MF, "miningFrigatesBonusOreMiningYield"),
        _b(100, None, "miningAmountMultiplier"))),
    ore_drones=DroneFit((T2, T2, T1)))

VENTURE_CI = Ship(
    "Venture CI", "Venture Consortium Issue", drone_bandwidth=10, drone_capacity=40,
    ore=OreFit(g.DEEP_CORE_MINER_II, 2, 1, yield_bonuses=(
        _b(5, MF, "miningFrigatesBonusOreMiningYield"),
        _b(100, None, "miningAmountMultiplier")),
        crit_chance_bonuses=(_b(50, None, "shipRoleBonusOREExecutiveIssueMiningCriticalHitChance"),)),
    ore_drones=DroneFit((T2, T2, T1)))

ENDURANCE = Ship(
    "Endurance", "Endurance", drone_bandwidth=15, drone_capacity=30,
    ore=OreFit(g.DEEP_CORE_MINER_II, 1, 3, yield_bonuses=(
        _b(5, MF, "miningFrigatesBonusOreMiningYield"),
        _b(300, None, "shipRoleBonusOreMiningYield"))),
    ice=IceFit(g.ICE_MINING_LASER_II, 1, 3, False, duration_bonuses=(
        _b(-50, None, "shipRoleBonusIceHarvestingDuration"),
        _b(-5, MF, "miningFrigateBonusIceHarvestingDuration"),
        _b(-5, EF, "expeditionFrigateBonusIceHarvestingDuration"))),
    ore_drones=DroneFit((T2, T2)))

PROSPECT = Ship(
    "Prospect", "Prospect", drone_bandwidth=0, drone_capacity=0,
    ore=OreFit(g.DEEP_CORE_MINER_II, 2, 4, yield_bonuses=(
        _b(5, MF, "miningFrigatesBonusOreMiningYield"),
        _b(5, EF, "expeditionFrigateBonusOreMiningYield"),
        _b(100, None, "shipRoleBonusOreMiningYield"))),
    ice=IceFit(g.ICE_MINING_LASER_II, 2, 4, False))

MD = "Mining Destroyer"

PIONEER = Ship(
    "Pioneer", "Pioneer", drone_bandwidth=20, drone_capacity=40,
    ore=OreFit(g.DEEP_CORE_MINER_II, 3, 2, yield_bonuses=(
        _b(10, MD, "shipBonusOreDestroyer1"),
        _b(50, None, "shipMiningBonusYieldOreDestroyerRoleBonus"))),
    ore_drones=DroneFit((T2, T2, T1)))

PIONEER_CI = Ship(
    "Pioneer CI", "Pioneer Consortium Issue", drone_bandwidth=20, drone_capacity=80,
    ore=OreFit(g.DEEP_CORE_MINER_II, 3, 2, yield_bonuses=(
        _b(10, MD, "shipBonusOreDestroyer1"),
        _b(50, None, "shipMiningBonusYieldOreDestroyerRoleBonus")),
        crit_chance_bonuses=(_b(50, None, "shipRoleBonusOREExecutiveIssueMiningCriticalHitChance"),)),
    ore_drones=DroneFit((T2, T2, T1)))

# Outrider: 3 mining lasers next to its single command burst (5 high slots)
OUTRIDER = Ship(
    "Outrider", "Outrider", drone_bandwidth=25, drone_capacity=100,
    ore=OreFit(g.DEEP_CORE_MINER_II, 3, 3, yield_bonuses=(
        _b(15, MD, "shipBonusOreDestroyer1"),)),
    ore_drones=DroneFit((T2, T2)))

# Perseverance: ice mining destroyer (Ice Mining Laser II); its bonuses are all on
# critical successes, so its base ice yield has no ship bonus. No small ice rig exists.
PERSEVERANCE = Ship(
    "Perseverance", "Perseverance", drone_bandwidth=20, drone_capacity=60,
    ice=IceFit(g.ICE_MINING_LASER_II, 3, 2, False,
               crit_chance_bonuses=(_b(100, None, "shipRoleBonusPerseveranceIceMiningCriticalHitChance"),
                                    _b(10, MD, "shipBonusOreDestroyer1")),
               crit_yield_bonuses=(_b(5, MD, "shipBonusOreDestroyer2"),)),
    ore_drones=DroneFit((T2, T2, T1)))

PROCURER = Ship(
    "Procurer", "Procurer", drone_bandwidth=50, drone_capacity=100,
    ore=OreFit(g.STRIP_MINER_II, 2, 3, yield_bonuses=(
        _b(2, MB, "miningBargeBonusOreMiningYield"),)),
    ice=IceFit(g.ICE_HARVESTER_II, 2, 3, True, duration_bonuses=(
        _b(-2, MB, "miningBargeBonusIceHarvestingDuration"),)),
    ore_drones=DroneFit((T2, T2, T1)), ice_drones=DroneFit((T2,)))

RETRIEVER = Ship(
    "Retriever", "Retriever", drone_bandwidth=50, drone_capacity=50,
    ore=OreFit(g.STRIP_MINER_II, 2, 3, yield_bonuses=(
        _b(3, MB, "miningBargeBonusOreMiningYield"),
        _b(10, None, "shipRoleBonusOreMiningYield"))),
    ice=IceFit(g.ICE_HARVESTER_II, 2, 3, True, duration_bonuses=(
        _b(-12.5, None, "shipRoleBonusIceHarvestingDuration"),
        _b(-2, MB, "miningBargeBonusIceHarvestingDuration"))),
    ore_drones=DroneFit((T2, T2, T1)), ice_drones=DroneFit((T2,)))

COVETOR = Ship(
    "Covetor", "Covetor", drone_bandwidth=50, drone_capacity=50,
    ore=OreFit(g.STRIP_MINER_II, 2, 3,
               yield_bonuses=(_b(3, MB, "miningBargeBonusOreMiningYield"),),
               duration_bonuses=(_b(-25, None, "shipRoleBonusOreMiningDuration"),)),
    ice=IceFit(g.ICE_HARVESTER_II, 2, 3, True, duration_bonuses=(
        _b(-30, None, "shipRoleBonusIceHarvestingDuration"),
        _b(-3, MB, "miningBargeBonusIceHarvestingDuration"))),
    # CPU only allows 1x T2 + 1x T1 drone rig (ore fit) and no drone rig next to the ice rig
    ore_drones=DroneFit((T2, T1)), ice_drones=DroneFit(()))

SKIFF = Ship(
    "Skiff", "Skiff", drone_bandwidth=50, drone_capacity=100,
    ore=OreFit(g.STRIP_MINER_II, 2, 3, yield_bonuses=(
        _b(2, MB, "miningBargeBonusOreMiningYield"),
        _b(2, EXH, "exhumersBonusOreMiningYield"))),
    ice=IceFit(g.ICE_HARVESTER_II, 2, 3, True, duration_bonuses=(
        _b(-4, MB, "miningBargeBonusIceHarvestingDuration"),)),
    ore_drones=DroneFit((T2, T2)), ice_drones=DroneFit((T2,)))

MACKINAW = Ship(
    "Mackinaw", "Mackinaw", drone_bandwidth=50, drone_capacity=50,
    ore=OreFit(g.STRIP_MINER_II, 2, 3,
               yield_bonuses=(_b(3, MB, "miningBargeBonusOreMiningYield"),
                              _b(4, EXH, "exhumersBonusOreMiningYield")),
               duration_bonuses=(_b(-10, None, "shipRoleBonusOreMiningDuration"),)),
    ice=IceFit(g.ICE_HARVESTER_II, 2, 3, True, duration_bonuses=(
        _b(-12.5, None, "shipRoleBonusIceHarvestingDuration"),
        _b(-4, MB, "miningBargeBonusIceHarvestingDuration"))),
    ore_drones=DroneFit((T2, T2)), ice_drones=DroneFit((T2,)))

HULK = Ship(
    "Hulk", "Hulk", drone_bandwidth=50, drone_capacity=50,
    ore=OreFit(g.STRIP_MINER_II, 2, 3,
               yield_bonuses=(_b(3, MB, "miningBargeBonusOreMiningYield"),
                              _b(6, EXH, "exhumersBonusOreMiningYield")),
               duration_bonuses=(_b(-3, EXH, "exhumersBonusOreMiningDuration"),
                                 _b(-15, None, "shipRoleBonusOreMiningDuration"))),
    ice=IceFit(g.ICE_HARVESTER_II, 2, 3, True, duration_bonuses=(
        _b(-30, None, "shipRoleBonusIceHarvestingDuration"),
        _b(-3, MB, "miningBargeBonusIceHarvestingDuration"),
        _b(-4, EXH, "exhumersBonusIceHarvestingDuration"))),
    ore_drones=DroneFit((T2, T2)), ice_drones=DroneFit((T2,)))

_PORPOISE_DRONES = dict(
    ore_drones=DroneFit((T2, T2, T1), (_b(10, ICS, "industrialCommandBonusDroneOreMiningYield", "Porpoise"),)),
    ice_drones=DroneFit((T2, T2, T1), (_b(-5, ICS, "industrialCommandBonusDroneIceHarvestingCycleTime", "Porpoise"),)))
PORPOISE = Ship("Porpoise", "Porpoise", drone_bandwidth=50, drone_capacity=125, **_PORPOISE_DRONES)
PORPOISE_ICT1 = Ship("Porpoise ICT1", "Porpoise", drone_bandwidth=50, drone_capacity=125,
                     core=g.MEDIUM_CORE_I, **_PORPOISE_DRONES)
PORPOISE_ICT2 = Ship("Porpoise ICT2", "Porpoise", drone_bandwidth=50, drone_capacity=125,
                     core=g.MEDIUM_CORE_II, **_PORPOISE_DRONES)

_ORCA_DRONES = dict(
    ore_drones=DroneFit((T2, T2, T1), (_b(15, ICS, "industrialCommandBonusDroneOreMiningYield", "Orca"),)),
    ice_drones=DroneFit((T2, T2, T1), (_b(-5, ICS, "industrialCommandBonusDroneIceHarvestingCycleTime", "Orca"),)))
ORCA = Ship("Orca", "Orca", drone_bandwidth=50, drone_capacity=200, **_ORCA_DRONES)
ORCA_ICT1 = Ship("Orca ICT1", "Orca", drone_bandwidth=50, drone_capacity=200, core=g.LARGE_CORE_I, **_ORCA_DRONES)
ORCA_ICT2 = Ship("Orca ICT2", "Orca", drone_bandwidth=50, drone_capacity=200, core=g.LARGE_CORE_II, **_ORCA_DRONES)

_RORQUAL_DRONES = dict(
    ore_drones=DroneFit((T2, T2, T1), (_b(10, CIS, "capitalIndustrialShipBonusDroneOreMiningYield", "Rorqual"),)),
    ice_drones=DroneFit((T2, T2, T1), (_b(-6, CIS, "capitalIndustrialShipBonusDroneIceCycleTime", "Rorqual"),)),
    excavators=True)
RORQUAL = Ship("Rorqual", "Rorqual", drone_bandwidth=125, drone_capacity=8800, **_RORQUAL_DRONES)
RORQUAL_ICT1 = Ship("Rorqual ICT1", "Rorqual", drone_bandwidth=125, drone_capacity=8800,
                    core=g.CAPITAL_CORE_I, **_RORQUAL_DRONES)
RORQUAL_ICT2 = Ship("Rorqual ICT2", "Rorqual", drone_bandwidth=125, drone_capacity=8800,
                    core=g.CAPITAL_CORE_II, **_RORQUAL_DRONES)

SHIPS = [VENTURE, VENTURE_CI, ENDURANCE, PROSPECT, PIONEER, PIONEER_CI, OUTRIDER, PERSEVERANCE,
         PROCURER, RETRIEVER, COVETOR, SKIFF, MACKINAW, HULK,
         PORPOISE, PORPOISE_ICT1, PORPOISE_ICT2, ORCA, ORCA_ICT1, ORCA_ICT2,
         RORQUAL, RORQUAL_ICT1, RORQUAL_ICT2]

# --- boosting ships (columns) -----------------------------------------------------
_OUTRIDER_BURST = _b(2, "Command Destroyers", "eliteBonusCommandDestroyer1", "Outrider")
_PORPOISE_BURST = _b(2, ICS, "shipBonusICS2", "Porpoise")
_ORCA_BURST = _b(3, ICS, "shipBonusICS2", "Orca")
_RORQUAL_BURST = _b(5, CIS, "shipBonusORECapital2", "Rorqual")

BOOSTS = [
    BoostSource("no Boost"),
    BoostSource("Outrider Boost", "Outrider", _OUTRIDER_BURST, None, 1),
    BoostSource("Odysseus Boost", "Odysseus", None, None, 2),
    BoostSource("Porpoise Boost", "Porpoise", _PORPOISE_BURST, None, 2),
    BoostSource("Porpoise ICT1 Boost", "Porpoise", _PORPOISE_BURST, g.MEDIUM_CORE_I, 2),
    BoostSource("Porpoise ICT2 Boost", "Porpoise", _PORPOISE_BURST, g.MEDIUM_CORE_II, 2),
    BoostSource("Orca Boost", "Orca", _ORCA_BURST, None, 3),
    BoostSource("Orca ICT1 Boost", "Orca", _ORCA_BURST, g.LARGE_CORE_I, 3),
    BoostSource("Orca ICT2 Boost", "Orca", _ORCA_BURST, g.LARGE_CORE_II, 3),
    BoostSource("Rorqual Boost", "Rorqual", _RORQUAL_BURST, None, 3),
    BoostSource("Rorqual ICT1 Boost", "Rorqual", _RORQUAL_BURST, g.CAPITAL_CORE_I, 3),
    BoostSource("Rorqual ICT2 Boost", "Rorqual", _RORQUAL_BURST, g.CAPITAL_CORE_II, 3),
]
