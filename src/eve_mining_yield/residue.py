"""Residue simulation: a 1:1 port of gen_residue_graph.pl (data state: patch 19.11).

Three Hulks (6 mining lasers) with Rorqual boost mine a Colossal Asteroid Cluster
with three different crystal setups. Each laser cycle may destroy extra ore
(residue). The simulation advances in 0.1 s steps exactly like the Perl original,
so the residue-free run (Strip Miner I) is bit-identical to Perl. Runs with
residue depend on the random number generator, which is injected (``rng``) so a
seed makes a run reproducible. (Perl's and Python's generators differ, so
those runs are compared statistically in the tests.)
"""

from dataclasses import dataclass, field
import random

M3_IN_ANOM = (12171 + 13157 + 14802 + 9868 + 15734 + 18548 + 20467 + 21106 + 21746 + 23025
              + 25584 + 25584 + 362 + 445 + 501 + 557 + 612 + 724) * 16
NUMBER_OF_MINING_LASERS = 6
SAMPLE_EVERY_STEPS = 600  # one sample per simulated minute (600 x 0.1 s)
IMAGE_NAME = "residue_graph.png"


@dataclass
class Crystal:
    name: str
    cycle_time: float
    miner_amount: float
    residue_prob: float
    anomaly_storage: float = M3_IN_ANOM
    mining_hold: float = 0
    cycle_cnt: float = 0
    last_time: float = 0
    mining_hold_over_time: list = field(default_factory=list)


def default_crystals():
    """Crystal setups of the 19.11 README example (Hulk + Rorqual ICT2 boost)."""
    crystal_type_a = Crystal(name="Crystal_Type_A_II", cycle_time=50.04, miner_amount=2744.32, residue_prob=0.376)
    crystal_type_b = Crystal(name="Crystal_Type_B_II", cycle_time=40.03, miner_amount=2744.32, residue_prob=0.64)
    strip_miner_i = Crystal(name="strip_miner_I", cycle_time=50.04, miner_amount=1905.77, residue_prob=0.0)
    return crystal_type_a, crystal_type_b, strip_miner_i


def process_yield(c, time, rng):
    c.cycle_cnt += 0.1
    if c.cycle_cnt >= c.cycle_time:
        c.cycle_cnt = 0
        for _ in range(NUMBER_OF_MINING_LASERS):
            if c.anomaly_storage >= c.miner_amount:
                c.last_time = time
                c.anomaly_storage -= c.miner_amount
                c.mining_hold += c.miner_amount
                # Perl: int(rand(100) < (residue_prob * 100))
                if rng.random() * 100 < c.residue_prob * 100:
                    c.anomaly_storage -= c.miner_amount


def simulate(rng=None):
    """Run the simulation. Returns (time_line, (type_a, type_b, strip_miner_i))."""
    if rng is None:
        rng = random.Random()
    crystal_type_a, crystal_type_b, strip_miner_i = default_crystals()
    time_s = 0
    time_line = []
    counter = 0
    while (crystal_type_a.anomaly_storage > crystal_type_a.miner_amount
           or crystal_type_b.anomaly_storage > crystal_type_b.miner_amount
           or strip_miner_i.anomaly_storage > strip_miner_i.miner_amount):
        time_s += 0.1
        process_yield(crystal_type_a, time_s, rng)
        process_yield(crystal_type_b, time_s, rng)
        process_yield(strip_miner_i, time_s, rng)
        if counter % SAMPLE_EVERY_STEPS == 0:
            time_line.append(int(time_s / 60))
            crystal_type_a.mining_hold_over_time.append(crystal_type_a.mining_hold)
            crystal_type_b.mining_hold_over_time.append(crystal_type_b.mining_hold)
            strip_miner_i.mining_hold_over_time.append(strip_miner_i.mining_hold)
        counter += 1
    return time_line, (crystal_type_a, crystal_type_b, strip_miner_i)


def ore_preserved(ref_obj, comp_obj):
    preserved = (comp_obj.mining_hold - ref_obj.mining_hold) / 1000000
    preserved_per = (1 - (ref_obj.mining_hold / comp_obj.mining_hold)) * 100
    return preserved, preserved_per


def extra_time(ref_obj, comp_obj):
    x_time = comp_obj.last_time - ref_obj.last_time
    x_time_per = (1 - (ref_obj.last_time / comp_obj.last_time)) * 100
    return x_time, x_time_per


def render_report(crystal_type_a, crystal_type_b, strip_miner_i):
    """Text report, formatted exactly like the Perl script's stdout."""
    out = ["|Crystal Type|Cluster Depleted|Ore Mined|\n", "|:-|:-|:-|\n"]
    for elem in (strip_miner_i, crystal_type_a, crystal_type_b):
        out.append("|%s|%d min| %3.3f m3|\n" % (elem.name, elem.last_time / 60, elem.mining_hold / 1000000))
    out.append("\n")
    for elem in (crystal_type_a, strip_miner_i):
        x_time_s, x_time_per = extra_time(crystal_type_b, elem)
        x_time_min = x_time_s / 60
        x_ore_m3, x_ore_per = ore_preserved(crystal_type_b, elem)
        out.append("Additional time needed to deplete the ore site with %s: %d min (%3.2f%%)\n"
                   % (elem.name, x_time_min, x_time_per))
        out.append("Additional ore gathered after completing the mining operation with %s: %3.3fM (%3.2f%%)\n"
                   % (elem.name, x_ore_m3, x_ore_per))
        type_b_gathered = (x_time_s * (crystal_type_b.miner_amount / crystal_type_b.cycle_time)
                           * NUMBER_OF_MINING_LASERS)
        out.append("Ore that would have been gathered in the same time (%d min) with Crystal_Type_B_II "
                   "in another cluster %3.3fM (%3.2f%%)\n"
                   % (x_time_min, type_b_gathered / 1000000,
                      (type_b_gathered / crystal_type_b.mining_hold) * 100))
    return "".join(out)


def plot(time_line, crystal_type_a, crystal_type_b, strip_miner_i, path=IMAGE_NAME):
    """Write the mining-hold-over-time chart (replaces GD::Graph::lines)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 6), dpi=100)  # 800 x 600 like the Perl version
    for elem, label, color in ((strip_miner_i, "Strip_Miner_I", "red"),
                               (crystal_type_a, "Crystal_Type_A_II", "limegreen"),
                               (crystal_type_b, "Crystal_Type_B_II", "blue")):
        ax.plot(time_line, elem.mining_hold_over_time, label=label, color=color, linewidth=1)
    ax.set_title("%3.1fM m3 Colossal Asteroid Cluster. 3 Hulks + Rorq Boost with 6 Mining lasers  "
                 % (M3_IN_ANOM / 1000000), fontsize=10)
    ax.set_xlabel("time in minutes")
    ax.set_ylabel("ore in m3")
    ax.set_ylim(0, M3_IN_ANOM)
    ax.set_xlim(left=0)
    ax.ticklabel_format(axis="y", style="plain")
    # legend below the plot area, like GD::Graph's 'BL' placement
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=3, frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def run(seed=None, image_path=IMAGE_NAME):
    time_line, (a, b, s) = simulate(random.Random(seed))
    if image_path:
        plot(time_line, a, b, s, image_path)
    return render_report(a, b, s)
