# EveOnlineMiningYield
This is a follow-up to a [reddit post](https://www.reddit.com/r/Eve/comments/5bp0sm/mining_yield_with_the_november_update/) which compares the mining yield of the different combinations of mining ships and boosts. All numbers on this page are computed from the game data by the code in this repository.

<!-- BEGIN GENERATED data-source -->

Game data: Pyfa v2.71.0 static data, EVE client build 3798390 (data dump 2026-12-08).

<!-- END GENERATED data-source -->

This page excludes Mercoxit and gas.

# What Changed Since Patch 19.11

* **Catalyst (November 2025):** mining lasers and strip miners cycle four times faster and mine a quarter of the amount per cycle, so the yield per second is unchanged. Ice harvesters keep their cycle time.
* **Critical successes (Catalyst):** every laser and harvester cycle has a chance (1 % base) to mine extra ore (+200 % of the cycle's yield, base). Mining Precision and Mining Exploitation, the Mining Survey Chipset, the Mining Laser Efficiency burst charge, the Imperial Electronics boosters and some ship bonuses raise them. Drones do not crit. The ship tables show the yield with and without the expected value of crits.
* **Residue:** the Mining Survey Chipset and the Mining Laser Efficiency burst charge reduce the residue probability (see below).
* **Ships and boosters added since 19.11:** Venture Consortium Issue, Pioneer, Pioneer Consortium Issue, Outrider, Perseverance (ice), the Porpoise with its industrial cores, the Odysseus as booster and the Pluto drones of the Rorqual.
* The Porpoise drone bonuses follow the current game data (+10 % ore drone yield and -5 % ice drone cycle time per Industrial Command Ships level).

# Assumed static values

The intention is to compare how much ore you get with each ship, so skills and fits per ship are always fixed as described below:

* **Skills:** all skills at level V.
* **Fits:** maximum yield fits with Mining Laser Upgrade II or Ice Harvester Upgrade II in the low slots, a Highwall Mining MX-1005 or Yeti Harvesting IH-1005 implant, Medium Ice Harvester Accelerator I rigs on barges and exhumers for ice, and the drone rigs listed in the drone tables. Mining frigates and destroyers use Modulated Deep Core Miner II, barges and exhumers Modulated Strip Miner II, always with Simple Asteroid Mining Crystal Type B II. The exact fits are in [ships.py](src/eve_mining_yield/ships.py).
* **Boosts:** Mining Foreman Burst II with a Mining Foreman Mindlink and Mining Director V, plus the boosting ship's bonus and industrial core. The first burst runs the Mining Laser Optimization charge (cycle time), the second the Mining Laser Efficiency charge (crit chance and residue). The Outrider fits only one burst; the Odysseus can run bursts but has no Mining Foreman bonus.
* **Burst strength** multiplies all values of a charge, as in Pyfa. This is not yet confirmed in game for the crit and residue values of the Mining Laser Efficiency charge.
* **Crits:** the tables "including crits" assume a Mining Survey Chipset II and no Imperial Electronics booster.
* **Drones:** the drone numbers do not consider the yield lost to drone travel time.
* **Screenshots** are from patch 19.11. The per-second values they show are still valid.

## Boosts

<!-- BEGIN GENERATED burst-strength -->

|Boost|Burst Strength|Bursts|Cycle Time|Crit Chance|Residue Chance|
|:-|:-|:-|:-|:-|:-|
|     Outrider Boost|   2.578|     1|  -38.7 %|   +0.0 %|   +0.0 %|
|     Odysseus Boost|   2.344|     2|  -35.2 %| +117.2 %|  -35.2 %|
|     Porpoise Boost|   2.578|     2|  -38.7 %| +128.9 %|  -38.7 %|
|Porpoise ICT1 Boost|   2.707|     2|  -40.6 %| +135.4 %|  -40.6 %|
|Porpoise ICT2 Boost|   2.771|     2|  -41.6 %| +138.6 %|  -41.6 %|
|         Orca Boost|   2.695|     3|  -40.4 %| +134.8 %|  -40.4 %|
|    Orca ICT1 Boost|   2.965|     3|  -44.5 %| +148.2 %|  -44.5 %|
|    Orca ICT2 Boost|   3.100|     3|  -46.5 %| +155.0 %|  -46.5 %|
|      Rorqual Boost|   2.930|     3|  -43.9 %| +146.5 %|  -43.9 %|
| Rorqual ICT1 Boost|   3.809|     3|  -57.1 %| +190.4 %|  -57.1 %|
| Rorqual ICT2 Boost|   4.102|     3|  -61.5 %| +205.1 %|  -61.5 %|

<!-- END GENERATED burst-strength -->

Burst strength = 1.25 (T2 burst) x 1.25 (mindlink) x 1.5 (Mining Director V) x ship bonus x industrial core. Each charge value is multiplied by the burst strength: Mining Laser Optimization -15 % cycle time, Mining Laser Efficiency +50 % crit chance and -15 % residue probability.

# Residue Mechanic

> Residue probability is the likelihood that the mining laser will [..] destroy some of the yet untapped resources in the asteroid each cycle [..]

-- <cite>[Patch Notes 19.11 #1](https://www.eveonline.com/news/view/patch-notes-version-19-11)</cite>

* Depending on the residue probability ore is removed from the asteroid additional to the mined ore amount.
* The waste is removed from the asteroid after mining happened, therefore this mechanic does not affect mining yield per cycle.
* The crystal adds percentage points to the module's residue probability (Type A II +3.6, Type B II +30). The Mining Survey Chipset (-20 % for T2) and the Mining Laser Efficiency burst charge (-15 % x burst strength) reduce it; both are stacking-penalized against each other.
* Since Catalyst, critical successes add extra ore to the hold without depleting the asteroid.

The residue probability affects:
1. the time needed to deplete the ore site
2. the overall ore gathered after completing the mining operation.

## Residue Crystal Type Comparison

This example scenario consists of three Hulks (Survey Chipset II fitted) with Rorqual ICT2 boost mining a Colossal Asteroid Cluster filled with 3.6M m3 (Bistot and Arkonor, volume as in the 19.11 example). In order to compare the crystal types the Rorqual drones are not used in this example. Residue and crits are random; the numbers below are the run with seed 1 (`python -m eve_mining_yield residue`).

The setups per strip miner slot:
* **Strip Miner I** and **ORE Strip Miner** (faction) take no crystals and have no residue. The ORE Strip Miner mines 200 m3 per base cycle instead of 150 m3.
* **Modulated Strip Miner II** with Simple Asteroid Mining Crystal **Type A II** (x1.8 yield, +3.6 residue points) or **Type B II** (x1.8 yield, x0.8 cycle time, +30 residue points).
* **Type C II (clearing):** x0.2 yield, but +59 residue points and a residue event destroys 29x the mined amount. It empties the site fast and keeps very little ore, e.g. to clear low-value ore and get a respawn. This only works with the full residue probability, so this setup fits no Survey Chipset and the booster runs only the Laser Optimization charge. With the chipset and the Mining Laser Efficiency charge, Type C clears the site slower than Type B.

The moon mining crystals (Type A II / Type B II) have the same values as the asteroid crystals, so the comparison also applies to moon ore; only the volume of the site differs.

<!-- BEGIN GENERATED residue-report -->

|Setup|Residue Probability|Residue Volume|Crit Chance|Cluster Depleted|Ore Mined|incl. Crits|
|:-|:-|:-|:-|:-|:-|:-|
|Strip Miner I|0.0 %|x0|5.5 %|262 min|3.600M m3|4.212M m3|
|ORE Strip Miner|0.0 %|x0|5.5 %|197 min|3.600M m3|4.153M m3|
|Crystal Type A II|12.0 %|x1|5.5 %|162 min|3.207M m3|3.779M m3|
|Crystal Type B II|20.3 %|x1|5.5 %|120 min|2.971M m3|3.424M m3|
|Crystal Type C II (clearing)|93.0 %|x29|1.5 %|58 min|0.128M m3|0.134M m3|

Choosing _Crystal Type A II_ over Crystal Type B II results in:
1. Additional time needed to deplete the ore site: 41 min (25.85%)
2. Additional ore gathered after completing the mining operation: 0.355M m3 (9.39%)
3. Ore that would have been gathered in the same time (41 min) with Crystal Type B II in another cluster: 1.207M m3 (35.25%)

Choosing _ORE Strip Miner_ over Crystal Type B II results in:
1. Additional time needed to deplete the ore site: 76 min (38.88%)
2. Additional ore gathered after completing the mining operation: 0.728M m3 (17.54%)
3. Ore that would have been gathered in the same time (76 min) with Crystal Type B II in another cluster: 2.202M m3 (64.31%)

Choosing _Strip Miner I_ over Crystal Type B II results in:
1. Additional time needed to deplete the ore site: 142 min (54.16%)
2. Additional ore gathered after completing the mining operation: 0.787M m3 (18.70%)
3. Ore that would have been gathered in the same time (142 min) with Crystal Type B II in another cluster: 4.090M m3 (119.44%)

Clearing the ore site with _Crystal Type C II (clearing)_ instead of mining it with Crystal Type B II:
1. Ore site depleted 61 min (51.35%) earlier
2. Ore gathered: 0.134M m3 (3.90% of Crystal Type B II)
3. This only pays off if the cleared ore is worth less than 53% per m3 of the ore mined with Crystal Type B II in the saved time, and if the site has to be emptied for a respawn

<!-- END GENERATED residue-report -->

The chart below shows the content of the mining hold filled by the three Hulks over time (including crits).

![residue_](residue_graph.png)

# Ore Mining Yield

*Only Simple Asteroid Mining Crystal Type B II is used for the numbers below.*

## Ship Yields

The show info window of a mining module lists its mining amount per cycle and its cycle time. A Hulk boosted to the maximum possible value (Rorqual ICT2) mines 686 m3 every 10.0 s with each strip miner, which is 68.6 m3/s. The screenshot from patch 19.11 shows the same 68.6 m3/s:

![in-game-mining-yield](HulkMaxBoost.jpg)

The following table shows the yield in m3/s per *mining laser* (in-game values):

<!-- BEGIN GENERATED ore-ship-in_game_value -->

|Ship|no Boost|Outrider Boost|Odysseus Boost|Porpoise Boost|Porpoise ICT1 Boost|Porpoise ICT2 Boost|Orca Boost|Orca ICT1 Boost|Orca ICT2 Boost|Rorqual Boost|Rorqual ICT1 Boost|Rorqual ICT2 Boost|
|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|
|     Venture|    6.71|   10.93|   10.34|   10.93|   11.29|   11.48|   11.26|   12.08|   12.53|   11.96|   15.64|   17.43|
|  Venture CI|    6.71|   10.93|   10.34|   10.93|   11.29|   11.48|   11.26|   12.08|   12.53|   11.96|   15.64|   17.43|
|   Endurance|   15.93|   25.98|   24.57|   25.98|   26.83|   27.27|   26.75|   28.70|   29.78|   28.43|   37.17|   41.41|
|    Prospect|   10.86|   17.70|   16.74|   17.70|   18.28|   18.58|   18.22|   19.55|   20.29|   19.37|   25.32|   28.21|
|     Pioneer|    6.58|   10.73|   10.15|   10.73|   11.08|   11.26|   11.04|   11.85|   12.30|   11.74|   15.35|   17.10|
|  Pioneer CI|    6.58|   10.73|   10.15|   10.73|   11.08|   11.26|   11.04|   11.85|   12.30|   11.74|   15.35|   17.10|
|    Outrider|    5.58|    9.09|    8.60|    9.09|    9.39|    9.55|    9.36|   10.04|   10.42|    9.95|   13.01|   14.50|
|    Procurer|   14.02|   22.87|   21.63|   22.87|   23.61|   24.00|   23.54|   25.25|   26.21|   25.02|   32.71|   36.44|
|   Retriever|   16.13|   26.29|   24.87|   26.29|   27.15|   27.60|   27.07|   29.04|   30.14|   28.77|   37.62|   41.91|
|     Covetor|   19.55|   31.87|   30.14|   31.87|   32.91|   33.45|   32.81|   35.20|   36.53|   34.87|   45.59|   50.80|
|       Skiff|   15.43|   25.15|   23.79|   25.15|   25.97|   26.40|   25.89|   27.78|   28.83|   27.52|   35.98|   40.09|
|    Mackinaw|   19.55|   31.87|   30.14|   31.87|   32.91|   33.45|   32.81|   35.20|   36.53|   34.87|   45.59|   50.80|
|        Hulk|   26.38|   43.01|   40.68|   43.01|   44.41|   45.15|   44.28|   47.50|   49.30|   47.06|   61.53|   68.56|

<!-- END GENERATED ore-ship-in_game_value -->

The following table shows the yield in m3/s per *ship* (all mining lasers):

<!-- BEGIN GENERATED ore-ship-m3_per_second -->

|Ship|no Boost|Outrider Boost|Odysseus Boost|Porpoise Boost|Porpoise ICT1 Boost|Porpoise ICT2 Boost|Orca Boost|Orca ICT1 Boost|Orca ICT2 Boost|Rorqual Boost|Rorqual ICT1 Boost|Rorqual ICT2 Boost|
|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|
|     Venture|   13.41|   21.87|   20.68|   21.87|   22.58|   22.96|   22.51|   24.15|   25.07|   23.93|   31.28|   34.86|
|  Venture CI|   13.41|   21.87|   20.68|   21.87|   22.58|   22.96|   22.51|   24.15|   25.07|   23.93|   31.28|   34.86|
|   Endurance|   15.93|   25.98|   24.57|   25.98|   26.83|   27.27|   26.75|   28.70|   29.78|   28.43|   37.17|   41.41|
|    Prospect|   21.71|   35.40|   33.48|   35.40|   36.55|   37.16|   36.45|   39.10|   40.58|   38.73|   50.64|   56.43|
|     Pioneer|   19.74|   32.18|   30.44|   32.18|   33.23|   33.78|   33.13|   35.54|   36.89|   35.21|   46.04|   51.29|
|  Pioneer CI|   19.74|   32.18|   30.44|   32.18|   33.23|   33.78|   33.13|   35.54|   36.89|   35.21|   46.04|   51.29|
|    Outrider|   16.73|   27.28|   25.80|   27.28|   28.17|   28.64|   28.09|   30.13|   31.27|   29.85|   39.03|   43.49|
|    Procurer|   28.05|   45.73|   43.25|   45.73|   47.22|   48.00|   47.08|   50.51|   52.42|   50.03|   65.42|   72.89|
|   Retriever|   32.25|   52.59|   49.74|   52.59|   54.30|   55.20|   54.14|   58.08|   60.28|   57.54|   75.23|   83.82|
|     Covetor|   39.09|   63.75|   60.29|   63.75|   65.82|   66.91|   65.63|   70.40|   73.06|   69.74|   91.19|  101.60|
|       Skiff|   30.85|   50.30|   47.58|   50.30|   51.94|   52.80|   51.79|   55.56|   57.66|   55.04|   71.96|   80.18|
|    Mackinaw|   39.09|   63.75|   60.29|   63.75|   65.82|   66.91|   65.63|   70.40|   73.06|   69.74|   91.19|  101.60|
|        Hulk|   52.76|   86.02|   81.36|   86.02|   88.82|   90.29|   88.56|   95.01|   98.60|   94.12|  123.06|  137.11|

<!-- END GENERATED ore-ship-m3_per_second -->

The following table shows the same yield per ship including the expected value of critical successes: yield x (1 + crit chance x crit bonus).

<!-- BEGIN GENERATED ore-ship-m3_per_second_with_crits -->

|Ship|no Boost|Outrider Boost|Odysseus Boost|Porpoise Boost|Porpoise ICT1 Boost|Porpoise ICT2 Boost|Orca Boost|Orca ICT1 Boost|Orca ICT2 Boost|Rorqual Boost|Rorqual ICT1 Boost|Rorqual ICT2 Boost|
|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|
|     Venture|   14.14|   23.05|   23.11|   24.57|   25.45|   25.91|   25.37|   27.39|   28.52|   27.11|   36.19|   40.60|
|  Venture CI|   14.50|   23.64|   24.32|   25.92|   26.89|   27.39|   26.80|   29.01|   30.24|   28.70|   38.64|   43.47|
|   Endurance|   16.80|   27.39|   27.46|   29.19|   30.24|   30.79|   30.14|   32.54|   33.88|   32.21|   43.00|   48.24|
|    Prospect|   22.88|   37.31|   37.41|   39.78|   41.20|   41.95|   41.07|   44.34|   46.16|   43.89|   58.59|   65.72|
|     Pioneer|   20.80|   33.92|   34.01|   36.16|   37.45|   38.13|   37.33|   40.31|   41.96|   39.89|   53.26|   59.74|
|  Pioneer CI|   21.33|   34.79|   35.79|   38.15|   39.56|   40.31|   39.43|   42.69|   44.50|   42.24|   56.87|   63.97|
|    Outrider|   17.64|   28.76|   28.83|   30.65|   31.75|   32.33|   31.65|   34.17|   35.58|   33.82|   45.15|   50.65|
|    Procurer|   29.56|   48.20|   48.32|   51.38|   53.22|   54.18|   53.05|   57.28|   59.63|   56.69|   75.68|   84.90|
|   Retriever|   33.99|   55.43|   55.57|   59.09|   61.20|   62.31|   61.01|   65.87|   68.58|   65.20|   87.03|   97.63|
|     Covetor|   41.20|   67.19|   67.36|   71.62|   74.19|   75.53|   73.95|   79.84|   83.12|   79.02|  105.49|  118.34|
|       Skiff|   32.52|   53.02|   53.16|   56.52|   58.54|   59.60|   58.35|   63.01|   65.60|   62.36|   83.25|   93.39|
|    Mackinaw|   41.20|   67.19|   67.36|   71.62|   74.19|   75.53|   73.95|   79.84|   83.12|   79.02|  105.49|  118.34|
|        Hulk|   55.61|   90.67|   90.90|   96.66|  100.11|  101.93|   99.79|  107.75|  112.17|  106.64|  142.36|  159.70|

<!-- END GENERATED ore-ship-m3_per_second_with_crits -->

The values are calculated as follows ([model.py](src/eve_mining_yield/model.py)):

```
amount per cycle = module amount x crystal yield (1.8) x Mining V (1.25) x Astrogeology V (1.25)
                   x ship bonuses x implant (1.05) x Mining Laser Upgrade II (1.09 each)
cycle time       = module cycle time x crystal duration (Type B II: 0.8) x ship bonuses
                   x (1 - 0.15 x burst strength)
crit chance      = 1 % x Mining Precision V (1.5) x Survey Chipset II (1.2) x ship bonuses
                   x (1 + 0.5 x burst strength)
crit bonus       = 200 % x Mining Exploitation V (1.25) x Survey Chipset II (1.2) x ship bonuses
yield per second = amount per cycle / cycle time
```

## Drone Yields

The info window of a drone lists its mining amount per 60 s cycle. The highest in-game value is 1440.20 m3 (Excavator Mining Drone on a Rorqual ICT2):

![in-game-drone-yield](ExcavatorDroneMaxBoost.jpg)

```
amount per cycle = drone amount x Drone Interfacing V (1.5) x Mining Drone Operation V (1.25)
                   x Mining Drone Specialization V (1.1, T2 and faction drones)
                   x ship bonuses x industrial core x drone rigs
```

Drone rigs and the number of drones each hull can launch (drone bandwidth, drone bay, at most 5). Excavator and Pluto drones need a Rorqual. ICT1 and ICT2 mean the ship's Industrial Core I or II is active.

<!-- BEGIN GENERATED ore-drone-fit -->

|Ship|Drone Rigs|Mining Drone I|Mining Drone II|Augmented Mining Drone|Harvester Mining Drone|Excavator Mining Drone|Pluto Mining Drone|
|:-|:-|:-|:-|:-|:-|:-|:-|
|                 Venture|2xT2 + 1xT1|   2|   2|   2|   1|        |        |
|Venture Consortium Issue|2xT2 + 1xT1|   2|   2|   2|   1|        |        |
|               Endurance|2xT2       |   3|   3|   3|   1|        |        |
|                 Pioneer|2xT2 + 1xT1|   4|   4|   4|   2|        |        |
|Pioneer Consortium Issue|2xT2 + 1xT1|   4|   4|   4|   2|        |        |
|                Outrider|2xT2       |   5|   5|   5|   2|        |        |
|            Perseverance|2xT2 + 1xT1|   4|   4|   4|   2|        |        |
|                Procurer|2xT2 + 1xT1|   5|   5|   5|   5|        |        |
|               Retriever|2xT2 + 1xT1|   5|   5|   5|   5|        |        |
|                 Covetor|1xT2 + 1xT1|   5|   5|   5|   5|        |        |
|                   Skiff|2xT2       |   5|   5|   5|   5|        |        |
|                Mackinaw|2xT2       |   5|   5|   5|   5|        |        |
|                    Hulk|2xT2       |   5|   5|   5|   5|        |        |
|                Porpoise|2xT2 + 1xT1|   5|   5|   5|   5|        |        |
|                    Orca|2xT2 + 1xT1|   5|   5|   5|   5|        |        |
|                 Rorqual|2xT2 + 1xT1|   5|   5|   5|   5|   5|   5|

<!-- END GENERATED ore-drone-fit -->

The following table shows the yield in m3 *per 60 s drone cycle*:

<!-- BEGIN GENERATED ore-drone-in_game_value -->

|Ship|Mining Drone I|Mining Drone II|Augmented Mining Drone|Harvester Mining Drone|Excavator Mining Drone|Pluto Mining Drone|
|:-|:-|:-|:-|:-|:-|:-|
|      Venture|   68.19|   99.01|  111.02|  114.56|        |        |
|   Venture CI|   68.19|   99.01|  111.02|  114.56|        |        |
|    Endurance|   61.99|   90.01|  100.92|  104.15|        |        |
|      Pioneer|   68.19|   99.01|  111.02|  114.56|        |        |
|   Pioneer CI|   68.19|   99.01|  111.02|  114.56|        |        |
|     Outrider|   61.99|   90.01|  100.92|  104.15|        |        |
| Perseverance|   68.19|   99.01|  111.02|  114.56|        |        |
|     Procurer|   68.19|   99.01|  111.02|  114.56|        |        |
|    Retriever|   68.19|   99.01|  111.02|  114.56|        |        |
|      Covetor|   59.30|   86.10|   96.54|   99.62|        |        |
|        Skiff|   61.99|   90.01|  100.92|  104.15|        |        |
|     Mackinaw|   61.99|   90.01|  100.92|  104.15|        |        |
|         Hulk|   61.99|   90.01|  100.92|  104.15|        |        |
|     Porpoise|  102.29|  148.52|  166.52|  171.84|        |        |
|Porpoise ICT1|  122.74|  178.23|  199.83|  206.21|        |        |
|Porpoise ICT2|  153.43|  222.78|  249.79|  257.76|        |        |
|         Orca|  119.33|  173.27|  194.28|  200.48|        |        |
|    Orca ICT1|  149.17|  216.59|  242.85|  250.60|        |        |
|    Orca ICT2|  208.84|  303.23|  339.99|  350.84|        |        |
|      Rorqual|  102.29|  148.52|  166.52|  171.84|  360.05|  288.04|
| Rorqual ICT1|  276.18|  401.01|  449.61|  463.97|  972.14|  777.71|
| Rorqual ICT2|  409.15|  594.08|  666.09|  687.37| 1440.20| 1152.16|

<!-- END GENERATED ore-drone-in_game_value -->

The following table shows the yield in m3/s per ship but *does not consider the yield loss caused by drone travel time*:

<!-- BEGIN GENERATED ore-drone-m3_per_second -->

|Ship|Mining Drone I|Mining Drone II|Augmented Mining Drone|Harvester Mining Drone|Excavator Mining Drone|Pluto Mining Drone|
|:-|:-|:-|:-|:-|:-|:-|
|      Venture|    2.27|    3.30|    3.70|    1.91|        |        |
|   Venture CI|    2.27|    3.30|    3.70|    1.91|        |        |
|    Endurance|    3.10|    4.50|    5.05|    1.74|        |        |
|      Pioneer|    4.55|    6.60|    7.40|    3.82|        |        |
|   Pioneer CI|    4.55|    6.60|    7.40|    3.82|        |        |
|     Outrider|    5.17|    7.50|    8.41|    3.47|        |        |
| Perseverance|    4.55|    6.60|    7.40|    3.82|        |        |
|     Procurer|    5.68|    8.25|    9.25|    9.55|        |        |
|    Retriever|    5.68|    8.25|    9.25|    9.55|        |        |
|      Covetor|    4.94|    7.17|    8.04|    8.30|        |        |
|        Skiff|    5.17|    7.50|    8.41|    8.68|        |        |
|     Mackinaw|    5.17|    7.50|    8.41|    8.68|        |        |
|         Hulk|    5.17|    7.50|    8.41|    8.68|        |        |
|     Porpoise|    8.52|   12.38|   13.88|   14.32|        |        |
|Porpoise ICT1|   10.23|   14.85|   16.65|   17.18|        |        |
|Porpoise ICT2|   12.79|   18.57|   20.82|   21.48|        |        |
|         Orca|    9.94|   14.44|   16.19|   16.71|        |        |
|    Orca ICT1|   12.43|   18.05|   20.24|   20.88|        |        |
|    Orca ICT2|   17.40|   25.27|   28.33|   29.24|        |        |
|      Rorqual|    8.52|   12.38|   13.88|   14.32|   30.00|   24.00|
| Rorqual ICT1|   23.01|   33.42|   37.47|   38.66|   81.01|   64.81|
| Rorqual ICT2|   34.10|   49.51|   55.51|   57.28|  120.02|   96.01|

<!-- END GENERATED ore-drone-m3_per_second -->

# Ice Mining Yield

Yield values for ice, which can be found [in ice belts](https://imperium.news/eve-mining/what-to-mine/#ice_mining).

## Ship Yields

An ice harvester mines 1000 m3 per cycle. The maximum is a Hulk with Rorqual ICT2 boost: one cycle every 17.3 s, which is 57.8 m3/s, as shown in the screenshot below:

![ice-in-game-mining-yield](HulkMaxBoostIce.jpg)

The following table shows the yield in m3/s per *ice harvester* (in-game values):

<!-- BEGIN GENERATED ice-ship-in_game_value -->

|Ship|no Boost|Outrider Boost|Odysseus Boost|Porpoise Boost|Porpoise ICT1 Boost|Porpoise ICT2 Boost|Orca Boost|Orca ICT1 Boost|Orca ICT2 Boost|Rorqual Boost|Rorqual ICT1 Boost|Rorqual ICT2 Boost|
|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|
|   Endurance|   22.07|   35.99|   34.04|   35.99|   37.16|   37.78|   37.06|   39.75|   41.25|   39.38|   51.49|   57.37|
|    Prospect|    6.82|   11.12|   10.52|   11.12|   11.49|   11.68|   11.45|   12.29|   12.75|   12.17|   15.91|   17.73|
|Perseverance|    5.65|    9.21|    8.71|    9.21|    9.51|    9.67|    9.48|   10.17|   10.56|   10.08|   13.18|   14.68|
|    Procurer|   11.76|   19.17|   18.13|   19.17|   19.80|   20.12|   19.74|   21.18|   21.98|   20.98|   27.43|   30.56|
|   Retriever|   13.44|   21.91|   20.72|   21.91|   22.62|   23.00|   22.56|   24.20|   25.11|   23.97|   31.34|   34.92|
|     Covetor|   17.79|   29.00|   27.43|   29.00|   29.94|   30.44|   29.86|   32.03|   33.24|   31.73|   41.49|   46.22|
|       Skiff|   13.23|   21.57|   20.40|   21.57|   22.27|   22.64|   22.21|   23.82|   24.72|   23.60|   30.85|   34.38|
|    Mackinaw|   15.12|   24.65|   23.31|   24.65|   25.45|   25.87|   25.38|   27.23|   28.25|   26.97|   35.26|   39.29|
|        Hulk|   22.23|   36.25|   34.28|   36.25|   37.43|   38.05|   37.32|   40.04|   41.55|   39.66|   51.86|   57.78|

<!-- END GENERATED ice-ship-in_game_value -->

The following table shows the yield in m3/s per *ship* (all ice harvesters):

<!-- BEGIN GENERATED ice-ship-m3_per_second -->

|Ship|no Boost|Outrider Boost|Odysseus Boost|Porpoise Boost|Porpoise ICT1 Boost|Porpoise ICT2 Boost|Orca Boost|Orca ICT1 Boost|Orca ICT2 Boost|Rorqual Boost|Rorqual ICT1 Boost|Rorqual ICT2 Boost|
|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|
|   Endurance|   22.07|   35.99|   34.04|   35.99|   37.16|   37.78|   37.06|   39.75|   41.25|   39.38|   51.49|   57.37|
|    Prospect|   13.64|   22.25|   21.04|   22.25|   22.97|   23.35|   22.90|   24.57|   25.50|   24.34|   31.83|   35.46|
|Perseverance|   16.95|   27.64|   26.14|   27.64|   28.54|   29.01|   28.45|   30.52|   31.68|   30.24|   39.53|   44.05|
|    Procurer|   23.52|   38.34|   36.27|   38.34|   39.59|   40.25|   39.48|   42.35|   43.95|   41.95|   54.85|   61.12|
|   Retriever|   26.88|   43.82|   41.45|   43.82|   45.25|   46.00|   45.12|   48.40|   50.23|   47.95|   62.69|   69.85|
|     Covetor|   35.57|   58.00|   54.86|   58.00|   59.89|   60.88|   59.71|   64.06|   66.48|   63.46|   82.97|   92.45|
|       Skiff|   26.46|   43.14|   40.80|   43.14|   44.54|   45.28|   44.41|   47.64|   49.44|   47.20|   61.71|   68.76|
|    Mackinaw|   30.24|   49.30|   46.63|   49.30|   50.91|   51.75|   50.76|   54.45|   56.51|   53.94|   70.53|   78.58|
|        Hulk|   44.46|   72.50|   68.57|   72.50|   74.86|   76.10|   74.64|   80.07|   83.10|   79.32|  103.71|  115.56|

<!-- END GENERATED ice-ship-m3_per_second -->

The following table shows the same yield per ship including the expected value of critical successes: yield x (1 + crit chance x crit bonus).

<!-- BEGIN GENERATED ice-ship-m3_per_second_with_crits -->

|Ship|no Boost|Outrider Boost|Odysseus Boost|Porpoise Boost|Porpoise ICT1 Boost|Porpoise ICT2 Boost|Orca Boost|Orca ICT1 Boost|Orca ICT2 Boost|Rorqual Boost|Rorqual ICT1 Boost|Rorqual ICT2 Boost|
|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|:-|
|   Endurance|   23.27|   37.94|   38.03|   40.44|   41.89|   42.65|   41.75|   45.08|   46.94|   44.62|   59.56|   66.82|
|    Prospect|   14.38|   23.45|   23.51|   25.00|   25.89|   26.36|   25.81|   27.87|   29.01|   27.58|   36.82|   41.30|
|Perseverance|   20.38|   33.23|   37.63|   40.45|   42.14|   43.02|   41.98|   45.87|   48.03|   45.33|   62.78|   71.26|
|    Procurer|   24.79|   40.42|   40.52|   43.08|   44.62|   45.43|   44.48|   48.03|   50.00|   47.54|   63.46|   71.19|
|   Retriever|   28.33|   46.19|   46.31|   49.24|   51.00|   51.92|   50.84|   54.89|   57.15|   54.33|   72.52|   81.36|
|     Covetor|   37.49|   61.13|   61.29|   65.17|   67.50|   68.72|   67.28|   72.65|   75.63|   71.90|   95.98|  107.68|
|       Skiff|   27.88|   45.47|   45.58|   48.47|   50.20|   51.11|   50.04|   54.03|   56.25|   53.48|   71.39|   80.09|
|    Mackinaw|   31.87|   51.96|   52.10|   55.39|   57.37|   58.41|   57.19|   61.75|   64.29|   61.12|   81.59|   91.53|
|        Hulk|   46.86|   76.42|   76.61|   81.46|   84.37|   85.90|   84.10|   90.81|   94.54|   89.88|  119.98|  134.60|

<!-- END GENERATED ice-ship-m3_per_second_with_crits -->

The values are calculated as follows:

```
cycle time       = module cycle time x ship bonuses x Ice Harvesting V (0.75)
                   x Medium Ice Harvester Accelerator I (0.88, barges and exhumers)
                   x Ice Harvester Upgrade II (0.91 each) x implant (0.95)
                   x (1 - 0.15 x burst strength)
yield per second = 1000 m3 / cycle time
```

Crits work as for ore.

## Drone Yields

The minimum cycle time of an ice harvesting drone is *14.29 s* (Excavator Ice Harvesting Drone on a Rorqual ICT2), as shown in the screenshot below:

![ice-in-game-mining-yield](HarvesterDroneMaxBoost.jpg)

```
cycle time = drone cycle time x Ice Harvesting Drone Operation V (0.75)
             x Ice Harvesting Drone Specialization V (0.9, T2 and faction drones)
             x ship bonuses x industrial core x drone rigs
```

Drone rigs and the number of drones each hull can launch:

<!-- BEGIN GENERATED ice-drone-fit -->

|Ship|Drone Rigs|Ice Harvesting Drone I|Ice Harvesting Drone II|Augmented Ice Harvesting Drone|Excavator Ice Harvesting Drone|Pluto Ice Harvesting Drone|
|:-|:-|:-|:-|:-|:-|:-|
|    Procurer|1xT2       |   1|   1|   1|        |        |
|   Retriever|1xT2       |   1|   1|   1|        |        |
|     Covetor|           |   1|   1|   1|        |        |
|       Skiff|1xT2       |   1|   1|   1|        |        |
|    Mackinaw|1xT2       |   1|   1|   1|        |        |
|        Hulk|1xT2       |   1|   1|   1|        |        |
|    Porpoise|2xT2 + 1xT1|   1|   1|   1|        |        |
|        Orca|2xT2 + 1xT1|   1|   1|   1|        |        |
|     Rorqual|2xT2 + 1xT1|   2|   2|   2|   5|   5|

<!-- END GENERATED ice-drone-fit -->

The following table shows the cycle time of a drone depending on the ship, with the rigs listed above:

<!-- BEGIN GENERATED ice-drone-in_game_value -->

|Ship|Ice Harvesting Drone I|Ice Harvesting Drone II|Augmented Ice Harvesting Drone|Excavator Ice Harvesting Drone|Pluto Ice Harvesting Drone|
|:-|:-|:-|:-|:-|:-|
|     Procurer|  229.50|  172.12|  160.65|        |        |
|    Retriever|  229.50|  172.12|  160.65|        |        |
|      Covetor|  270.00|  202.50|  189.00|        |        |
|        Skiff|  229.50|  172.12|  160.65|        |        |
|     Mackinaw|  229.50|  172.12|  160.65|        |        |
|         Hulk|  229.50|  172.12|  160.65|        |        |
|     Porpoise|  131.68|   98.76|   92.17|        |        |
|Porpoise ICT1|  107.97|   80.98|   75.58|        |        |
|Porpoise ICT2|   85.59|   64.19|   59.91|        |        |
|         Orca|  131.68|   98.76|   92.17|        |        |
|    Orca ICT1|   98.76|   74.07|   69.13|        |        |
|    Orca ICT2|   65.84|   49.38|   46.09|        |        |
|      Rorqual|  122.90|   92.17|   86.03|   95.25|  119.06|
| Rorqual ICT1|   30.72|   23.04|   21.51|   23.81|   29.76|
| Rorqual ICT2|   18.43|   13.83|   12.90|   14.29|   17.86|

<!-- END GENERATED ice-drone-in_game_value -->

The following table shows the yield in m3/s per ship but *does not consider the yield loss caused by drone travel time*:

<!-- BEGIN GENERATED ice-drone-m3_per_second -->

|Ship|Ice Harvesting Drone I|Ice Harvesting Drone II|Augmented Ice Harvesting Drone|Excavator Ice Harvesting Drone|Pluto Ice Harvesting Drone|
|:-|:-|:-|:-|:-|:-|
|     Procurer|    4.36|    5.81|    6.22|        |        |
|    Retriever|    4.36|    5.81|    6.22|        |        |
|      Covetor|    3.70|    4.94|    5.29|        |        |
|        Skiff|    4.36|    5.81|    6.22|        |        |
|     Mackinaw|    4.36|    5.81|    6.22|        |        |
|         Hulk|    4.36|    5.81|    6.22|        |        |
|     Porpoise|    7.59|   10.13|   10.85|        |        |
|Porpoise ICT1|    9.26|   12.35|   13.23|        |        |
|Porpoise ICT2|   11.68|   15.58|   16.69|        |        |
|         Orca|    7.59|   10.13|   10.85|        |        |
|    Orca ICT1|   10.13|   13.50|   14.47|        |        |
|    Orca ICT2|   15.19|   20.25|   21.70|        |        |
|      Rorqual|   16.27|   21.70|   23.25|   52.50|   42.00|
| Rorqual ICT1|   65.10|   86.79|   92.99|  209.98|  167.99|
| Rorqual ICT2|  108.49|  144.66|  154.99|  349.97|  279.98|

<!-- END GENERATED ice-drone-m3_per_second -->

# Code

The code is written in Python (3.11 or newer). The game constants in [gamedata.py](src/eve_mining_yield/gamedata.py) and [ships.py](src/eve_mining_yield/ships.py) are checked against a snapshot of the game data ([data/pyfa_snapshot.json](data/pyfa_snapshot.json)), which [tools/pyfa_extract.py](tools/pyfa_extract.py) extracts from a [Pyfa](https://github.com/pyfa-org/Pyfa) checkout.

```sh
pip install -e .[dev]                          # matplotlib (graph) and pytest
python -m eve_mining_yield tables              # print all tables
python -m eve_mining_yield tables --skills profile.json   # other skill levels, e.g. {"Exhumers": 4}
python -m eve_mining_yield residue             # residue report + residue_graph.png (seed 1)
python -m eve_mining_yield readme              # regenerate the tables in this README
python -m pytest                               # check game data, model and README
```

After a game patch: re-run `python tools/pyfa_extract.py <path to Pyfa>`, run the tests, update the constants that fail and regenerate the README.

The original Perl scripts are kept in the git tag `perl-19.11-final`.

# COPYRIGHT NOTICE
EVE Online and the EVE logo are the registered trademarks of CCP hf. All rights are reserved worldwide. All other trademarks are the property of their respective owners. EVE Online, the EVE logo, EVE and all associated logos and designs are the intellectual property of CCP hf. All artwork, screenshots, characters, vehicles, storylines, world facts or other recognizable features of the intellectual property relating to these trademarks are likewise the intellectual property of CCP hf. CCP hf. has granted permission to EveOnlineMiningYield to use EVE Online and all associated logos and designs for promotional and information purposes on its website but does not endorse, and is not in any way affiliated with, EveOnlineMiningYield. CCP is in no way responsible for the content on or functioning of this website, nor can it be liable for any damage arising from the use of this website.
