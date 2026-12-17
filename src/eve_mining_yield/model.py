"""Yield calculations: modules, drones and boosts for a given skill profile."""

import json
import math
from dataclasses import dataclass

from . import gamedata as g


class Skills(dict):
    """Skill levels by EVE skill name; every skill not listed is at level 5."""

    DEFAULT_LEVEL = 5

    def __missing__(self, name):
        return self.DEFAULT_LEVEL

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        for name, level in data.items():
            if not (isinstance(level, int) and 0 <= level <= 5):
                raise ValueError("skill %r: level must be 0..5, got %r" % (name, level))
        return cls(data)


ALL_V = Skills()


def _product(bonuses, skills):
    f = 1.0
    for b in bonuses:
        f *= b.factor(skills)
    return f


# --- boosts -------------------------------------------------------------------
def burst_strength(boost, skills):
    """Multiplier on the Mining Foreman charge values (T2 burst, mindlink, skills, ship, core)."""
    if boost.hull is None:
        return 0.0
    s = g.BURST_T2_VALUE * g.MINDLINK_BONUS.factor(skills) * g.SKILL_MINING_DIRECTOR.factor(skills)
    if boost.ship_bonus is not None:  # e.g. Odysseus: can run bursts, but no Mining Foreman bonus
        s *= boost.ship_bonus.factor(skills)
    if boost.core is not None:
        s *= 1 + boost.core.burst_strength / 100
    return s


def laser_duration_factor(boost, skills):
    """Cycle-time multiplier from the Mining Laser Optimization charge."""
    return 1 + g.LASER_OPTIMIZATION_DURATION / 100 * burst_strength(boost, skills)


def efficiency_crit_factor(boost, skills):
    """Crit-chance multiplier from the Mining Laser Efficiency charge.

    Assumes the booster runs it in a second burst module next to Laser
    Optimization, so boosters with a single burst (Outrider) give none.
    Scales with burst strength like every Mining Foreman buff (Pyfa's model;
    the in-game check is in the backlog, UPDATE_PLAN.md R3a).
    """
    if boost.burst_modules < 2:
        return 1.0
    return 1 + g.LASER_EFFICIENCY_CRIT_CHANCE / 100 * burst_strength(boost, skills)


# --- critical successes ---------------------------------------------------------
@dataclass(frozen=True)
class CritSetup:
    """Fitting choices that only affect critical successes (skills come from the profile)."""
    chipset: bool = True   # Mining Survey Chipset II in a mid slot
    booster: str = None    # Imperial Electronics Booster "I"/"II"/"III" or None

    def chance_bonuses(self):
        out = []
        if self.chipset:
            out.append(g.SURVEY_CHIPSET_II_CRIT_CHANCE)
        if self.booster:
            out.append(g.ELECTRONICS_BOOSTERS[self.booster])
        return out

    def yield_bonuses(self):
        return [g.SURVEY_CHIPSET_II_CRIT_YIELD] if self.chipset else []


DEFAULT_CRITS = CritSetup()


def _crit(fit, boost, skills, crits):
    chance = (fit.module.crit_chance
              * g.SKILL_MINING_PRECISION.factor(skills)
              * _product(crits.chance_bonuses(), skills)
              * _product(fit.crit_chance_bonuses, skills)
              * efficiency_crit_factor(boost, skills))
    bonus = (fit.module.crit_bonus_yield
             * g.SKILL_MINING_EXPLOITATION.factor(skills)
             * _product(crits.yield_bonuses(), skills)
             * _product(fit.crit_yield_bonuses, skills))
    return min(chance, 1.0), bonus


# --- ships --------------------------------------------------------------------
@dataclass(frozen=True)
class ModuleCycle:
    amount: float    # m3 per cycle
    duration: float  # seconds per cycle
    modules: int
    crit_chance: float = 0.0       # per cycle
    crit_bonus_yield: float = 0.0  # extra yield of a crit, as a fraction of the cycle's yield

    @property
    def per_module(self):
        return self.amount / self.duration

    @property
    def per_ship(self):
        return self.per_module * self.modules

    @property
    def crit_factor(self):
        """Expected yield multiplier from critical successes (as Pyfa: 1 + chance x bonus)."""
        return 1 + self.crit_chance * self.crit_bonus_yield

    @property
    def per_ship_expected(self):
        return self.per_ship * self.crit_factor


def ore_cycle(ship, boost, skills=ALL_V, crystal=g.CRYSTAL_B_II, crits=DEFAULT_CRITS):
    """Cycle of one ore module; crystal=None for modules without crystals (Strip Miner I)."""
    fit = ship.ore
    if fit is None:
        return None
    if crystal is None:
        crystal = NO_CRYSTAL
    amount = (fit.module.amount * crystal.yield_multiplier
              * g.SKILL_MINING.factor(skills) * g.SKILL_ASTROGEOLOGY.factor(skills)
              * _product(fit.yield_bonuses, skills)
              * g.HIGHWALL_MX1005.factor(skills)
              * g.MINING_LASER_UPGRADE_II.factor(skills) ** fit.upgrades)
    duration = (fit.module.duration * crystal.duration_multiplier
                * _product(fit.duration_bonuses, skills)
                * laser_duration_factor(boost, skills))
    return ModuleCycle(amount, duration, fit.modules, *_crit(fit, boost, skills, crits))


def ice_cycle(ship, boost, skills=ALL_V, crits=DEFAULT_CRITS):
    fit = ship.ice
    if fit is None:
        return None
    duration = (fit.module.duration
                * _product(fit.duration_bonuses, skills)
                * g.SKILL_ICE_HARVESTING.factor(skills)
                * (g.ICE_HARVESTER_ACCELERATOR_I.factor(skills) if fit.accelerator_rig else 1)
                * g.ICE_HARVESTER_UPGRADE_II.factor(skills) ** fit.upgrades
                * g.YETI_IH1005.factor(skills)
                * laser_duration_factor(boost, skills))
    return ModuleCycle(fit.module.amount, duration, fit.modules, *_crit(fit, boost, skills, crits))


# --- residue ------------------------------------------------------------------
NO_CRYSTAL = g.Crystal("no crystal", yield_multiplier=1.0, duration_multiplier=1.0, residue_bonus=0.0)


def stacking_penalized(factors):
    """Combine multipliers that are stacking-penalized against each other.

    EVE/Pyfa rule: bonuses and penalties are ranked separately by size; the i-th
    one (0-based) only counts with weight exp(-i^2 / 7.1289).
    """
    total = 1.0
    for group in ([f for f in factors if f > 1], [f for f in factors if f < 1]):
        group.sort(key=lambda f: -abs(f - 1))
        for i, f in enumerate(group):
            total *= 1 + (f - 1) * math.exp(-i ** 2 / 7.1289)
    return total


def efficiency_residue_factor(boost, skills):
    """Residue multiplier from the Mining Laser Efficiency charge (second burst, see efficiency_crit_factor)."""
    if boost.burst_modules < 2:
        return 1.0
    return 1 + g.LASER_EFFICIENCY_RESIDUE / 100 * burst_strength(boost, skills)


def residue_volume(module, crystal=None):
    """Residue volume as a multiple of the mined amount (the crystal adds to the module's value)."""
    return module.residue_volume + (crystal.residue_volume_bonus if crystal else 0)


def residue_chance(module, boost, skills=ALL_V, crystal=None, crits=DEFAULT_CRITS):
    """Residue probability per cycle (0..1).

    The crystal adds percentage points to the module's base chance, then the
    Survey Chipset and the burst reduce it; those two are stacking-penalized
    against each other (Pyfa effect 12761 and warfare buff 2517).
    """
    base = module.residue_chance + (crystal.residue_bonus if crystal else 0)
    factors = [efficiency_residue_factor(boost, skills)]
    if crits.chipset:
        factors.append(g.SURVEY_CHIPSET_II_RESIDUE.factor(skills))
    return max(0.0, min(1.0, base / 100 * stacking_penalized(factors)))


# --- drones -------------------------------------------------------------------
def drone_count(ship, drone):
    if drone.volume > 1000 and not ship.excavators:  # 'Excavator'/'Pluto' drones need a Rorqual
        return 0
    if drone.bandwidth > ship.drone_bandwidth or drone.volume > ship.drone_capacity:
        return 0
    return int(min(ship.drone_bandwidth // drone.bandwidth,
                   ship.drone_capacity // drone.volume,
                   g.MAX_ACTIVE_DRONES))


def _rig_factor(rigs, t2, t1, skills):
    f = 1.0
    for rig in rigs:
        f *= (t2 if rig == "T2" else t1).factor(skills)
    return f


@dataclass(frozen=True)
class DroneCycle:
    amount: float
    duration: float
    drones: int

    @property
    def per_ship(self):
        return self.amount / self.duration * self.drones


def ore_drone_cycle(ship, drone, skills=ALL_V):
    fit = ship.ore_drones
    n = drone_count(ship, drone)
    if fit is None or n == 0:
        return None
    amount = (drone.amount
              * g.SKILL_DRONE_INTERFACING.factor(skills)
              * g.SKILL_MINING_DRONE_OPERATION.factor(skills)
              * (g.SKILL_MINING_DRONE_SPECIALIZATION.factor(skills) if drone.specialization else 1)
              * _product(fit.bonuses, skills)
              * (1 + ship.core.drone_ore / 100 if ship.core else 1)
              * _rig_factor(fit.rigs, g.DRONE_RIG_T2_YIELD, g.DRONE_RIG_T1_YIELD, skills))
    return DroneCycle(amount, drone.duration, n)


def ice_drone_cycle(ship, drone, skills=ALL_V):
    fit = ship.ice_drones
    n = drone_count(ship, drone)
    if fit is None or n == 0:
        return None
    duration = (drone.duration
                * g.SKILL_ICE_DRONE_OPERATION.factor(skills)
                * (g.SKILL_ICE_DRONE_SPECIALIZATION.factor(skills) if drone.specialization else 1)
                * _product(fit.bonuses, skills)
                * (1 + ship.core.drone_ice / 100 if ship.core else 1)
                * _rig_factor(fit.rigs, g.DRONE_RIG_T2_ICE, g.DRONE_RIG_T1_ICE, skills))
    return DroneCycle(drone.amount, duration, n)
