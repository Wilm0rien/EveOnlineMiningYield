"""Residue simulation: how crystal choice affects clearing an ore site (data state: Catalyst).

Three Hulks with a Rorqual ICT2 boost mine a Colossal Asteroid Cluster with
four setups: Strip Miner I and ORE Strip Miner (no crystals, no residue), and
Modulated Strip Miner II with Type A II crystals and with Type B II crystals.
A fifth setup clears the cluster with Type C II crystals: their residue
destroys 29x the mined amount, so they empty a site fast but keep little ore.
That only works with the full residue chance, so this setup fits no Survey
Chipset and its booster runs only the Laser Optimization charge. Cycle time, amount, residue chance and crit
chance all come from the yield model (``model.py``), so they follow the skill
profile and the game data snapshot.

Per laser cycle:
* the laser mines ``amount`` m3 (or what is left in the cluster),
* with the residue chance ``amount x residue volume`` is destroyed in the
  cluster (miningWastedVolumeMultiplier: 1 for T2 strip miners, +28 with Type C),
* with the crit chance ``amount x crit bonus`` extra ore lands in the hold
  without depleting the cluster (Pyfa: depletion uses the base yield only).

All lasers start together and run back-to-back cycles. The cluster is one pool of
ore (its volume is the 19.11 example's, not re-verified since). Each setup draws
from its own random stream seeded from ``seed`` and the setup name, so a run is
reproducible and setups do not influence each other.
"""

from bisect import bisect_right
from dataclasses import dataclass, field, replace
import math
import random

from . import gamedata as g
from . import model
from . import ships

M3_IN_ANOM = (12171 + 13157 + 14802 + 9868 + 15734 + 18548 + 20467 + 21106 + 21746 + 23025
              + 25584 + 25584 + 362 + 445 + 501 + 557 + 612 + 724) * 16
NUMBER_OF_SHIPS = 3
BOOST_NAME = "Rorqual ICT2 Boost"
DEFAULT_SEED = 1
CLEARING_NAME = "Crystal Type C II (clearing)"
IMAGE_NAME = "residue_graph.png"


@dataclass(frozen=True)
class Setup:
    name: str
    amount: float          # m3 per laser and cycle
    cycle_time: float      # seconds
    lasers: int            # lasers in the whole fleet
    residue_chance: float  # 0..1 per laser cycle
    crit_chance: float     # 0..1 per laser cycle
    crit_bonus_yield: float
    residue_volume: float = 1.0  # residue destroys amount x residue_volume
    clearing: bool = False       # meant to empty the site, not to mine it

    @property
    def rate(self):
        """Fleet yield in m3/s without crits."""
        return self.amount / self.cycle_time * self.lasers

    @property
    def expected_rate(self):
        """Fleet yield in m3/s including the expected value of crits."""
        return self.rate * (1 + self.crit_chance * self.crit_bonus_yield)


@dataclass
class Result:
    setup: Setup
    mined: float = 0.0     # ore taken from the cluster
    crit_ore: float = 0.0  # extra ore from crits
    last_time: float = 0.0
    cycles: int = 0
    residue_events: int = 0
    crits: int = 0
    history: list = field(default_factory=list)  # (time s, hold m3) after each cycle

    @property
    def hold(self):
        return self.mined + self.crit_ore

    def hold_at(self, time_s):
        i = bisect_right([t for t, _ in self.history], time_s)
        return self.history[i - 1][1] if i else 0.0


def _boost(name=BOOST_NAME):
    return next(b for b in ships.BOOSTS if b.name == name)


def make_setup(name, module, crystal, boost, skills=model.ALL_V, crits=model.DEFAULT_CRITS, clearing=False):
    hulk = replace(ships.HULK, ore=replace(ships.HULK.ore, module=module))
    c = model.ore_cycle(hulk, boost, skills, crystal=crystal, crits=crits)
    return Setup(name=name, amount=c.amount, cycle_time=c.duration, lasers=c.modules * NUMBER_OF_SHIPS,
                 residue_chance=model.residue_chance(module, boost, skills, crystal, crits),
                 crit_chance=c.crit_chance, crit_bonus_yield=c.crit_bonus_yield,
                 residue_volume=model.residue_volume(module, crystal), clearing=clearing)


def without_residue_reduction(boost, crits):
    """Same booster with only the Laser Optimization charge, and no Survey Chipset."""
    return (replace(boost, name=boost.name + " (Laser Optimization only)", burst_modules=min(boost.burst_modules, 1)),
            replace(crits, chipset=False))


def default_setups(skills=model.ALL_V, crits=model.DEFAULT_CRITS, boost_name=BOOST_NAME):
    """The setups of the README example, computed from the yield model."""
    boost = _boost(boost_name)
    setups = [make_setup(name, module, crystal, boost, skills, crits)
              for name, module, crystal in (("Strip Miner I", g.STRIP_MINER_I, None),
                                            ("ORE Strip Miner", g.ORE_STRIP_MINER, None),
                                            ("Crystal Type A II", g.STRIP_MINER_II, g.CRYSTAL_A_II),
                                            ("Crystal Type B II", g.STRIP_MINER_II, g.CRYSTAL_B_II))]
    clear_boost, clear_crits = without_residue_reduction(boost, crits)
    setups.append(make_setup(CLEARING_NAME, g.STRIP_MINER_II, g.CRYSTAL_C_II, clear_boost, skills, clear_crits,
                             clearing=True))
    return setups


def simulate_setup(setup, rng, cluster=M3_IN_ANOM):
    r = Result(setup)
    while cluster > 0:
        r.cycles += 1
        t = r.cycles * setup.cycle_time
        for _ in range(setup.lasers):
            if cluster <= 0:
                break
            got = min(setup.amount, cluster)
            cluster -= got
            r.mined += got
            r.last_time = t
            if rng.random() < setup.residue_chance:
                cluster -= min(got * setup.residue_volume, cluster)
                r.residue_events += 1
            if rng.random() < setup.crit_chance:
                r.crit_ore += got * setup.crit_bonus_yield
                r.crits += 1
        r.history.append((t, r.hold))
    return r


def simulate(seed=DEFAULT_SEED, setups=None):
    """Run every setup. Returns (time_line in minutes, results)."""
    if setups is None:
        setups = default_setups()
    results = [simulate_setup(s, random.Random("%s/%s" % (seed, s.name))) for s in setups]
    minutes = math.ceil(max(r.last_time for r in results) / 60)
    return list(range(minutes + 1)), results


def render_report(results):
    """Markdown report: one row per setup, the mining setups compared with the fastest one, then clearing."""
    out = ["|Setup|Residue Probability|Residue Volume|Crit Chance|Cluster Depleted|Ore Mined|incl. Crits|\n",
           "|:-|:-|:-|:-|:-|:-|:-|\n"]
    for r in results:
        s = r.setup
        out.append("|%s|%.1f %%|x%g|%.1f %%|%d min|%.3fM m3|%.3fM m3|\n"
                   % (s.name, s.residue_chance * 100, s.residue_volume, s.crit_chance * 100,
                      r.last_time / 60, r.mined / 1e6, r.hold / 1e6))
    mining = [r for r in results if not r.setup.clearing]
    fastest = min(mining, key=lambda r: r.last_time)
    for r in sorted(mining, key=lambda r: r.last_time):
        if r is fastest:
            continue
        x_time = r.last_time - fastest.last_time
        x_ore = r.hold - fastest.hold
        elsewhere = x_time * fastest.setup.expected_rate
        out.append("\nChoosing _%s_ over %s results in:\n" % (r.setup.name, fastest.setup.name))
        out.append("1. Additional time needed to deplete the ore site: %d min (%.2f%%)\n"
                   % (x_time / 60, x_time / r.last_time * 100))
        out.append("2. Additional ore gathered after completing the mining operation: %.3fM m3 (%.2f%%)\n"
                   % (x_ore / 1e6, x_ore / r.hold * 100))
        out.append("3. Ore that would have been gathered in the same time (%d min) with %s "
                   "in another cluster: %.3fM m3 (%.2f%%)\n"
                   % (x_time / 60, fastest.setup.name, elsewhere / 1e6, elsewhere / fastest.hold * 100))
    for r in results:
        if r.setup.clearing:
            out.append(render_clearing(r, fastest))
    return "".join(out)


def break_even_value(clearing, mining):
    """Value per m3 of the destroyed ore (relative to the ore mined instead) below which clearing pays.

    Clearing the site instead of mining it saves (t_mine - t_clear); in that time the
    fleet mines other ore at the mining rate. Mining the site keeps O_mine, clearing
    keeps O_clear. Clearing pays when v x O_mine < saved time x rate + v x O_clear.
    """
    saved = 1 - clearing.last_time / mining.last_time
    return saved / (1 - clearing.hold / mining.hold)


def render_clearing(r, fastest):
    saved = fastest.last_time - r.last_time
    return ("\nClearing the ore site with _%s_ instead of mining it with %s:\n"
            "1. Ore site depleted %d min (%.2f%%) earlier\n"
            "2. Ore gathered: %.3fM m3 (%.2f%% of %s)\n"
            "3. This only pays off if the cleared ore is worth less than %.0f%% per m3 of the ore mined with %s "
            "in the saved time, and if the site has to be emptied for a respawn\n"
            % (r.setup.name, fastest.setup.name, saved / 60, saved / fastest.last_time * 100,
               r.hold / 1e6, r.hold / fastest.hold * 100, fastest.setup.name,
               break_even_value(r, fastest) * 100, fastest.setup.name))


def plot(time_line, results, path=IMAGE_NAME):
    """Write the mining-hold-over-time chart."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"Strip Miner I": "red", "ORE Strip Miner": "darkorange",
              "Crystal Type A II": "limegreen", "Crystal Type B II": "blue", CLEARING_NAME: "purple"}
    fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
    for r in results:
        ax.plot(time_line, [r.hold_at(m * 60) for m in time_line], label=r.setup.name,
                color=colors.get(r.setup.name), linewidth=1)
    lasers = results[0].setup.lasers
    ax.set_title("%.1fM m3 Colossal Asteroid Cluster: %d Hulks, %s, %d strip miners (incl. crits)"
                 % (M3_IN_ANOM / 1e6, NUMBER_OF_SHIPS, BOOST_NAME, lasers), fontsize=10)
    ax.set_xlabel("time in minutes")
    ax.set_ylabel("ore in mining hold (m3)")
    ax.set_ylim(bottom=0)
    ax.set_xlim(left=0)
    ax.ticklabel_format(axis="y", style="plain")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=3, frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def run(seed=DEFAULT_SEED, image_path=IMAGE_NAME):
    time_line, results = simulate(seed)
    if image_path:
        plot(time_line, results, image_path)
    return render_report(results)
