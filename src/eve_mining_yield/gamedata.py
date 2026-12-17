"""Game constants used by the yield model.

Every value names the item ("source") and dogma attribute it comes from, so
tests/test_gamedata.py can check it against data/pyfa_snapshot.json. After a
game patch: re-run tools/pyfa_extract.py, run the tests, update the values
that fail, and review the table diff.

Units: durations in seconds, amounts in m3, bonuses in percent as in the game
data (negative = reduction).
"""

from dataclasses import dataclass

# The game data these constants were checked against (meta of data/pyfa_snapshot.json).
DATA_SOURCE = {"pyfa_version": "v2.71.0", "client_build": 3798390, "dump_date": "2026-12-08"}


@dataclass(frozen=True)
class MiningModule:
    source: str
    amount: float           # miningAmount (m3 per cycle; ice: one 1000 m3 block)
    duration: float         # duration / 1000
    residue_chance: float   # miningWasteProbability (percent)
    crit_chance: float      # miningCritChance (fraction)
    crit_bonus_yield: float  # miningCritBonusYield (fraction of the cycle's yield)
    residue_volume: float = 1.0  # miningWastedVolumeMultiplier (residue destroys amount x this)


@dataclass(frozen=True)
class Crystal:
    source: str
    yield_multiplier: float     # specializationAsteroidYieldMultiplier
    duration_multiplier: float  # specializationAsteroidDurationMultiplier
    residue_bonus: float        # specializationCrystalMiningWasteProbabilityBonus (percent points)
    residue_volume_bonus: float = 0.0  # specializationCrystalMiningWastedVolumeMultiplierBonus


@dataclass(frozen=True)
class Drone:
    source: str
    amount: float          # miningAmount (ore drones, m3 per cycle; ice drones: 1000)
    duration: float        # duration / 1000
    bandwidth: float       # droneBandwidthUsed
    volume: float          # type volume (drone bay space)
    specialization: bool   # requires Mining/Ice Harvesting Drone Specialization (gets its bonus)
    residue_chance: float  # miningWasteProbability (percent)


@dataclass(frozen=True)
class Bonus:
    """A percentage bonus, either per skill level (skill set) or flat (skill None).

    ``attribute`` names where the value lives in the game data: on the ``source``
    item (defaults to the ship/item the bonus belongs to).
    """
    percent: float
    skill: str = None
    attribute: str = None
    source: str = None

    def factor(self, skills):
        level = 1 if self.skill is None else skills[self.skill]
        return 1 + self.percent / 100 * level


# --- mining modules -----------------------------------------------------------
STRIP_MINER_II = MiningModule("Modulated Strip Miner II", amount=120, duration=45,
                              residue_chance=34, crit_chance=0.01, crit_bonus_yield=2.0)
DEEP_CORE_MINER_II = MiningModule("Modulated Deep Core Miner II", amount=30, duration=45,
                                  residue_chance=34, crit_chance=0.01, crit_bonus_yield=2.0)
STRIP_MINER_I = MiningModule("Strip Miner I", amount=150, duration=45,
                             residue_chance=0, crit_chance=0.01, crit_bonus_yield=2.0, residue_volume=0)
ORE_STRIP_MINER = MiningModule("ORE Strip Miner", amount=200, duration=45,  # faction, no crystals, no residue
                               residue_chance=0, crit_chance=0.01, crit_bonus_yield=2.0, residue_volume=0)
ICE_HARVESTER_II = MiningModule("Ice Harvester II", amount=1000, duration=200,
                                residue_chance=34, crit_chance=0.01, crit_bonus_yield=2.0)
ICE_MINING_LASER_II = MiningModule("Ice Mining Laser II", amount=1000, duration=300,
                                   residue_chance=34, crit_chance=0.01, crit_bonus_yield=2.0)

# --- crystals -------------------------------------------------------------------
CRYSTAL_A_II = Crystal("Simple Asteroid Mining Crystal Type A II", 1.8, 1.0, 3.6)
CRYSTAL_B_II = Crystal("Simple Asteroid Mining Crystal Type B II", 1.8, 0.8, 30)
CRYSTAL_C_II = Crystal("Simple Asteroid Mining Crystal Type C II", 0.2, 1.0, 59, residue_volume_bonus=28)

# --- fitting --------------------------------------------------------------------
MINING_LASER_UPGRADE_II = Bonus(9, attribute="miningAmountBonus", source="Mining Laser Upgrade II")
ICE_HARVESTER_UPGRADE_II = Bonus(-9, attribute="iceHarvestCycleBonus", source="Ice Harvester Upgrade II")
ICE_HARVESTER_ACCELERATOR_I = Bonus(-12, attribute="iceHarvestCycleBonus", source="Medium Ice Harvester Accelerator I")
HIGHWALL_MX1005 = Bonus(5, attribute="miningAmountBonus", source="Inherent Implants 'Highwall' Mining MX-1005")
YETI_IH1005 = Bonus(-5, attribute="iceHarvestCycleBonus", source="Inherent Implants 'Yeti' Ice Harvesting IH-1005")

# drone mining augmentor rigs: ore yield bonus and ice drone cycle bonus (same for all rig sizes)
DRONE_RIG_T1_YIELD = Bonus(10, attribute="miningAmountBonus", source="Medium Drone Mining Augmentor I")
DRONE_RIG_T2_YIELD = Bonus(15, attribute="miningAmountBonus", source="Medium Drone Mining Augmentor II")
DRONE_RIG_T1_ICE = Bonus(-10, attribute="rofBonus", source="Medium Drone Mining Augmentor I")
DRONE_RIG_T2_ICE = Bonus(-15, attribute="rofBonus", source="Medium Drone Mining Augmentor II")

# Mining Survey Chipset II: crit chance, crit bonus yield, residue reduction
SURVEY_CHIPSET_II_CRIT_CHANCE = Bonus(20, attribute="miningCritChanceBonus", source="Mining Survey Chipset II")
SURVEY_CHIPSET_II_CRIT_YIELD = Bonus(20, attribute="miningCritBonusYieldBonus", source="Mining Survey Chipset II")
SURVEY_CHIPSET_II_RESIDUE = Bonus(-20, attribute="miningWasteProbabilityBonus", source="Mining Survey Chipset II")

# Imperial Electronics Booster I/II/III: mining crit chance (side effects not modelled)
ELECTRONICS_BOOSTERS = {
    "I": Bonus(4, attribute="boosterMiningCriticalHitChanceBonus", source="Imperial Electronics Booster I"),
    "II": Bonus(8, attribute="boosterMiningCriticalHitChanceBonus", source="Imperial Electronics Booster II"),
    "III": Bonus(12, attribute="boosterMiningCriticalHitChanceBonus", source="Imperial Electronics Booster III"),
}

# --- skills ---------------------------------------------------------------------
SKILL_MINING = Bonus(5, "Mining", "miningAmountBonus", "Mining")
SKILL_ASTROGEOLOGY = Bonus(5, "Astrogeology", "miningAmountBonus", "Astrogeology")
SKILL_ICE_HARVESTING = Bonus(-5, "Ice Harvesting", "iceHarvestCycleBonus", "Ice Harvesting")
SKILL_MINING_PRECISION = Bonus(10, "Mining Precision", "miningCritChanceBonus", "Mining Precision")
SKILL_MINING_EXPLOITATION = Bonus(5, "Mining Exploitation", "miningCritBonusYieldBonus", "Mining Exploitation")
SKILL_DRONE_INTERFACING = Bonus(10, "Drone Interfacing", "miningAmountBonus", "Drone Interfacing")
SKILL_MINING_DRONE_OPERATION = Bonus(5, "Mining Drone Operation", "miningAmountBonus", "Mining Drone Operation")
SKILL_MINING_DRONE_SPECIALIZATION = Bonus(2, "Mining Drone Specialization", "miningAmountBonus",
                                          "Mining Drone Specialization")
SKILL_ICE_DRONE_OPERATION = Bonus(-5, "Ice Harvesting Drone Operation", "rofBonus", "Ice Harvesting Drone Operation")
SKILL_ICE_DRONE_SPECIALIZATION = Bonus(-2, "Ice Harvesting Drone Specialization", "rofBonus",
                                       "Ice Harvesting Drone Specialization")
SKILL_MINING_DIRECTOR = Bonus(10, "Mining Director", "commandStrengthBonus", "Mining Director")

# --- boosting -------------------------------------------------------------------
BURST_T2_VALUE = 1.25        # Mining Foreman Burst II warfareBuff1Value (Burst I: 1.0)
MINDLINK_BONUS = Bonus(25, attribute="mindlinkBonus", source="Mining Foreman Mindlink")
LASER_OPTIMIZATION_DURATION = -15   # Mining Laser Optimization Charge warfareBuff1Multiplier
LASER_EFFICIENCY_CRIT_CHANCE = 50   # Mining Laser Efficiency Charge warfareBuff1Multiplier
LASER_EFFICIENCY_RESIDUE = -15      # Mining Laser Efficiency Charge warfareBuff3Multiplier


@dataclass(frozen=True)
class IndustrialCore:
    source: str
    burst_strength: float  # industrialCoreBonusMiningBurstStrength
    drone_ore: float       # industrialCoreBonusDroneMining
    drone_ice: float       # industrialCoreBonusDroneIceHarvesting


MEDIUM_CORE_I = IndustrialCore("Medium Industrial Core I", 5, 20, -18)
MEDIUM_CORE_II = IndustrialCore("Medium Industrial Core II", 7.5, 50, -35)
LARGE_CORE_I = IndustrialCore("Large Industrial Core I", 10, 25, -25)
LARGE_CORE_II = IndustrialCore("Large Industrial Core II", 15, 75, -50)
CAPITAL_CORE_I = IndustrialCore("Capital Industrial Core I", 30, 170, -75)
CAPITAL_CORE_II = IndustrialCore("Capital Industrial Core II", 40, 300, -85)

# --- drones (table name -> data) ------------------------------------------------
ORE_DRONES = {
    "Mining Drone I": Drone("Mining Drone I", 25, 60, 5, 5, False, 0),
    "Mining Drone II": Drone("Mining Drone II", 33, 60, 5, 5, True, 34),
    "Augmented Mining Drone": Drone("'Augmented' Mining Drone", 37, 60, 5, 5, True, 40),
    "Harvester Mining Drone": Drone("Harvester Mining Drone", 42, 60, 10, 10, False, 34),
    "Excavator Mining Drone": Drone("'Excavator' Mining Drone", 80, 60, 25, 1100, True, 60),
    "Pluto Mining Drone": Drone("'Pluto' Mining Drone", 64, 60, 25, 1100, True, 30),
}
ICE_DRONES = {
    "Ice Harvesting Drone I": Drone("Ice Harvesting Drone I", 1000, 360, 50, 50, False, 0),
    "Ice Harvesting Drone II": Drone("Ice Harvesting Drone II", 1000, 300, 50, 50, True, 34),
    "Augmented Ice Harvesting Drone": Drone("'Augmented' Ice Harvesting Drone", 1000, 280, 50, 50, True, 40),
    "Excavator Ice Harvesting Drone": Drone("'Excavator' Ice Harvesting Drone", 1000, 310, 25, 1100, True, 60),
    "Pluto Ice Harvesting Drone": Drone("'Pluto' Ice Harvesting Drone", 1000, 387.5, 25, 1100, True, 30),
}
MAX_ACTIVE_DRONES = 5
