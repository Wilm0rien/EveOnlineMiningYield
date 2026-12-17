"""Markdown yield tables.

The expected output is tests/golden/tables.txt (the original Perl output is kept
in tests/golden/tables_19.11.txt). Output changes are made deliberately, one
commit at a time: regenerate the golden file with ``UPDATE_GOLDEN=1 pytest``.
"""

from . import gamedata as g
from . import model
from .ships import BOOSTS, SHIPS

BLANK = "%8.8s" % ""


def _num(value):
    return BLANK if not value else "% 8.2f" % value


def _table(columns, rows):
    """rows: [(ship name, [cell strings])]; rows without any value are left out."""
    rows = [(name, cells) for name, cells in rows if not all(c == BLANK for c in cells)]
    width = max(12, *(len(name) for name, _ in rows)) if rows else 12
    out = ["|Ship" + "".join("|%s" % c for c in columns) + "|\n",
           "|:-" * (len(columns) + 1) + "|\n"]
    for name, cells in rows:
        out.append("|%*s" % (width, name) + "".join("|%s" % c for c in cells) + "|\n")
    return "".join(out)


SHIP_YIELD_TYPES = ("in_game_value", "m3_per_second", "m3_per_second_with_crits")


def ship_table(mining_type, yield_type, skills=model.ALL_V, crits=model.DEFAULT_CRITS,
               ships=SHIPS, boosts=BOOSTS):
    cycle_fn = model.ore_cycle if mining_type == "ORE" else model.ice_cycle
    rows = []
    for ship in ships:
        cells = []
        for boost in boosts:
            c = cycle_fn(ship, boost, skills, crits=crits)
            if c is None:
                cells.append(BLANK)
            elif yield_type == "in_game_value":
                cells.append(_num(c.per_module))
            elif yield_type == "m3_per_second":
                cells.append(_num(c.per_ship))
            else:
                cells.append(_num(c.per_ship_expected))
        rows.append((ship.name, cells))
    return _table([b.name for b in boosts], rows)


def drone_table(mining_type, yield_type, skills=model.ALL_V, ships=SHIPS):
    if mining_type == "ORE":
        drones, cycle_fn = g.ORE_DRONES, model.ore_drone_cycle
    else:
        drones, cycle_fn = g.ICE_DRONES, model.ice_drone_cycle
    rows = []
    for ship in ships:
        cells = []
        for drone in drones.values():
            c = cycle_fn(ship, drone, skills)
            if c is None:
                cells.append(BLANK)
            elif yield_type == "m3_per_second":
                cells.append(_num(c.per_ship))
            elif mining_type == "ORE":
                cells.append(_num(c.amount))      # m3 per drone cycle
            else:
                cells.append(_num(c.duration))    # ice drone cycle time
        rows.append((ship.name, cells))
    return _table(list(drones), rows)


def _rigs(rigs):
    return " + ".join("%dx%s" % (rigs.count(kind), kind) for kind in ("T2", "T1") if kind in rigs)


def drone_fit_table(mining_type, skills=model.ALL_V, ships=SHIPS):
    """Drone rigs per ship and how many drones of each type it can launch."""
    drones = g.ORE_DRONES if mining_type == "ORE" else g.ICE_DRONES
    rows, hulls = [], set()
    for ship in ships:
        fit = ship.ore_drones if mining_type == "ORE" else ship.ice_drones
        if fit is None or ship.hull in hulls:  # core variants share the hull's fit
            continue
        hulls.add(ship.hull)
        counts = [model.drone_count(ship, d) for d in drones.values()]
        if not any(counts):
            continue
        rows.append((ship.hull, ["%-11s" % _rigs(fit.rigs)] + ["%4d" % n if n else BLANK for n in counts]))
    return _table(["Drone Rigs"] + list(drones), rows)


def burst_table(skills=model.ALL_V, boosts=BOOSTS):
    """What each booster does: burst strength and the resulting charge effects."""
    rows = []
    for boost in boosts:
        if boost.hull is None:
            continue
        rows.append((boost.name, [
            "%8.3f" % model.burst_strength(boost, skills),
            "%6d" % boost.burst_modules,
            "%+7.1f %%" % ((model.laser_duration_factor(boost, skills) - 1) * 100),
            "%+7.1f %%" % ((model.efficiency_crit_factor(boost, skills) - 1) * 100),
            "%+7.1f %%" % ((model.efficiency_residue_factor(boost, skills) - 1) * 100),
        ]))
    table = _table(["Burst Strength", "Bursts", "Cycle Time", "Crit Chance", "Residue Chance"], rows)
    return table.replace("|Ship|", "|Boost|", 1)


def render_all(skills=model.ALL_V, crits=model.DEFAULT_CRITS):
    parts = []
    for mining_type in ("ORE", "ICE"):
        for yield_type in SHIP_YIELD_TYPES:
            parts += ["\n%s %s\n" % (mining_type, yield_type), ship_table(mining_type, yield_type, skills, crits)]
        for yield_type in ("in_game_value", "m3_per_second"):
            parts += ["\n%s DRONE %s\n" % (mining_type, yield_type), drone_table(mining_type, yield_type, skills)]
    return "".join(parts)
