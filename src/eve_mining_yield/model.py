"""Yield calculations: modules, drones and boosts for a given skill profile."""

import json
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


# --- ships --------------------------------------------------------------------
@dataclass(frozen=True)
class ModuleCycle:
    amount: float    # m3 per cycle
    duration: float  # seconds per cycle
    modules: int

    @property
    def per_module(self):
        return self.amount / self.duration

    @property
    def per_ship(self):
        return self.per_module * self.modules


def ore_cycle(ship, boost, skills=ALL_V, crystal=g.CRYSTAL_B_II):
    fit = ship.ore
    if fit is None:
        return None
    amount = (fit.module.amount * crystal.yield_multiplier
              * g.SKILL_MINING.factor(skills) * g.SKILL_ASTROGEOLOGY.factor(skills)
              * _product(fit.yield_bonuses, skills)
              * g.HIGHWALL_MX1005.factor(skills)
              * g.MINING_LASER_UPGRADE_II.factor(skills) ** fit.upgrades)
    duration = (fit.module.duration * crystal.duration_multiplier
                * _product(fit.duration_bonuses, skills)
                * laser_duration_factor(boost, skills))
    return ModuleCycle(amount, duration, fit.modules)


def ice_cycle(ship, boost, skills=ALL_V):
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
    return ModuleCycle(fit.module.amount, duration, fit.modules)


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
