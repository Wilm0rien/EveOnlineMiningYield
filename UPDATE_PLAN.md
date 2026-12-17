# Update & Research Plan: EveOnlineMiningYield (19.11 → Dec 2026)

Created 2026-12-15, updated 2026-12-17 with findings from Pyfa (section 2a). Status: **Phase 0 (Perl → Python) and Phase 1 (section 5, steps 1–8) done and committed on branch `2026update`.** The README now shows Catalyst-era numbers generated from the model; see "Status: Phase 1" in section 5.

## 1. Where the project stands today

| File | What it does | How tied it is to 19.11 |
|---|---|---|
| `EveOnlineMiningYield.pl` | Hard-coded formulas for each ship, all skills at V, fixed "max-yield" fits. Prints markdown tables that are pasted into the README by hand. | Every constant is a 19.11-era attribute: Modulated Strip Miner II 480 m3/180 s, Deep Core Miner II 120 m3/180 s, crystal ×1.8 yield/×0.8 duration, ice harvester 200 s, drone bases 25/33/37/42/80, core bonuses, and so on. |
| `gen_residue_graph.pl` | Monte-Carlo residue simulation (3 Hulks + Rorqual boost) that writes `residue_graph.png`. | Hard-codes the cycle times (50.04 s / 40.03 s) and the per-cycle amount (2744.32 m3). There are no crits, and `rand` has no seed, so runs can't be reproduced. |
| `README.md` | Tables, formula excerpts, screenshots (Hulk 68.6 m3/s, Excavator 1440 m3, ice drone 14.29 s). | The screenshots and in-game tooltip values are from 19.11 and are now out of date. |

What the current code is missing (structurally):
- No expected-value term for crits (the mechanic didn't exist in 19.11).
- No newer ships: Pioneer, Pioneer CI, Venture CI, Outrider, Odysseus.
- No newer boost sources: Outrider and Odysseus bursts, and the new Mining Laser Efficiency charge.
- Ship bonuses, fits and attributes are mixed together inside `if/elsif` branches. Changing one attribute means editing it in up to 16 places.
- There is no test or snapshot, so a refactor can't be checked against the old output.

Small existing issues to fix along the way:
- The boost column is misspelled "Porpise Boot".
- The README ore-drone fit table says Venture has 0 drones, but the code uses 2.
- In `get_ice_drone_amount` the `if` / `if` / `if…elsif` chain only works by accident.
- Porpoise, Orca and Rorqual rows in the ship tables are always empty.

## 2. Mining changes found since 19.11

Reliability: **V** = read verbatim in the official notes. **S** = taken from a summary of a truncated page, so verify it. **?** = third-party source or not yet read.

| Date | Release | Mining-relevant change | Effect on this repo | Rel. |
|---|---|---|---|---|
| 2021-12-08 → 2022-01-04 | [19.11 #2](https://www.eveonline.com/news/view/patch-notes-version-19-11-2) | Orca drone ore yield goes from 10 % to 15 % per level, and the Orca ice drone cycle bonus from 2 % to 5 % per level (the code already uses 15 % and 5 %). Endurance mass changed. Trait fixes for Rorqual, Procurer and Skiff drones. | Mostly done already. Confirm the Procurer/Skiff drone traits. | V |
| 2022-02 → 2023 | Compression rework, [20.11](https://www.eveonline.com/news/view/patch-notes-version-20-11) (Dec 2022), Uprising, [21.01](https://www.eveonline.com/news/view/patch-notes-version-21-01), [21.05](https://www.eveonline.com/news/view/patch-notes-version-21-05), Viridian, Havoc | Compression modules on industrial command ships. Mining drone behaviour fixes. One unconfirmed claim that mining holds and barge cargo changed. | **Gap: not read yet.** Compression modules can take mid slots, CPU or rigs, which would change the assumed fits. | ? |
| 2024-06-11 | [Equinox (22.01)](https://www.eveonline.com/news/view/equinox-expansion-notes) | New nullsec deposits, mining escalations, Metenox moon drill. No changes to ship, module or drone yield. | None for the math. Possibly new content to describe. | V |
| 2024-11-12 | [Revenant (22.02)](https://www.eveonline.com/news/view/revenant-expansion-notes) and a follow-up balance patch | No yield changes in the expansion notes. The follow-up patch ([source](https://nosygamer.blogspot.com/2024/11/eve-online-revenant-thanksgiving-patch_0508654904.html)) gave barges and exhumers more locked targets, gave the Procurer and Skiff a mid slot and more agility, and **raised Excavator drone speed**. | The extra mid slot can change fits. Drone speed matters if travel time is ever modelled. | ? |
| 2025-05-27 | [Legion (23.01)](https://www.eveonline.com/news/view/legion-expansion-notes) | Barge reprocessing materials only. | None. | V |
| **2025-11-18** | **[Catalyst (23.02)](https://www.eveonline.com/news/view/catalyst-expansion-notes)**: the major mining overhaul | (a) Mining lasers and strip miners cycle **4× faster**; gas 2× faster. Yield per cycle is scaled so yield over time stays the same. (b) **Critical successes** for lasers, strip miners and ice harvesters: base 1 % chance, +200 % yield, and a crit **does not deplete the asteroid**. (c) New skills: **Mining Precision** (+10 % crit chance per level) and **Mining Exploitation** (+5 % crit bonus yield per level). (d) New Foreman charge **Mining Laser Efficiency**: +50 % crit chance and −15 % residue (base values). (e) **Mining Survey Chipset** (Basic/T1/Compact/T2): crit and residue bonuses, numbers not published. (f) **Stochastic rounding** of yield. (g) New ships: **Pioneer** (10 %/level yield, 50 % role yield), **Pioneer CI**, **Venture CI** (100 % role yield, 50 % crit chance), **Outrider** (command destroyer that can fit one burst, 2 %/level burst strength), **Odysseus** (unbonused bursts). (h) Industrial Core changes: the source says they are shield-booster bonuses, but this needs checking for any mining or burst effect. (i) Mutaplasmids for mining and ice modules and drones. (j) Prismaticite and Phased Asteroids. | **High impact.** All per-cycle constants change, and the "in-game value" column no longer means the same thing. A crit expected-value term is needed. New ship rows and boost columns. The residue simulation is invalid because crits add ore without depleting the rock. | V (h: S) |
| 2025-11 → 2026-06 | [Patch list 23.02](https://www.eveonline.com/news/view/patch-notes-version-23-02) | Mutated drone specialization fix (+2 %/level). Mercoxit crystal volatility lowered. Mining Barge requires Mining Frigate III again. Officer module "Filmir's Modified Mining Laser Upgrade". | A possible "officer fit" column. | S |
| 2026-06-09 | [Cradle of War (24.01)](https://www.eveonline.com/news/view/cradle-of-war-expansion-notes), [patch list 24.01](https://www.eveonline.com/news/view/patch-notes-version-24-01) | Grade-0 ores (fewer minerals, so ISK changes but m3 doesn't). Bulwark anomalies. "Pluto" excavators (less yield, less waste). Upgraded Minmatar survey chipset. **Imperial Electronics Booster I gives +4 % mining crit chance** (corrected from 2 %). Strip Miner I and Ice Harvester I volume changed to 5 m3. | Boosters now affect crit expected value. Pluto items are a possible new row or column. | V/S |
| 2026-11-10 | [Fractured Skies (24.02)](https://www.eveonline.com/news/view/fractured-skies-expansion-notes), [patch list 24.02](https://www.eveonline.com/news/view/patch-notes-version-24-02) | "Pluto" mining and ice mining **drones** (Gallente LP). Highsec Phased Asteroid field. Winter Nexus Volatile Ice, which can now be crit (2026-12-10). Perseverance hold and speed changes. Simple and Erratic crystal fixes. | The new drones are rows to add to the drone tables. | V |

## 2a. Findings from the local Pyfa clone (checked 2026-12-17)

**Source:** `C:\upload\git\Pyfa`, Pyfa **v2.71.0** (commit `42df937`, 2026-12-08). Its `staticdata/` is an FSD/SDE dump from **client build 3798390, dumped 2026-12-08**, so it includes Fractured Skies (24.02) and the Winter Nexus patch.
- The data is plain JSON (`fsd_built/types*.json`, `typedogma*.json`, `dogmaattributes*.json`, `dogmaeffects*.json`, `phobos/traits*.json`, `fsd_lite/dbuffcollections*.json`), so it can be read directly without building Pyfa's database.
- A throwaway query script used for this check is in the session scratchpad. It should become `tools/pyfa_extract.py` in the repo (see R2).

### Unchanged since 19.11 (the script is still correct)
| Item | Value in data | Script |
|---|---|---|
| Crystal Type B II (Simple/Coherent/… Asteroid) | yield ×1.8, duration ×0.8, residue +30 → 64 % with the 34 % base | same ✓ |
| Crystal Type A II | yield ×1.8, duration ×1.0, residue +3.6 → 37.6 % | same ✓ (residue graph) |
| Ice Harvester II / Ice Mining Laser II | 200 s / 300 s, 1000 m3 per cycle, residue 34 % | same ✓ |
| Mining Laser Upgrade II, Ice Harvester Upgrade II | +9 % / −9 % | same ✓ |
| 'Highwall' MX-1005, 'Yeti' IH-1005 | +5 % / −5 % (the full names start with "Inherent Implants") | same ✓ |
| Medium Ice Harvester Accelerator I | −12 % | same ✓ |
| Drone Mining Augmentor I/II (S/M) | +10 % / +15 % yield, −10 % / −15 % ice drone cycle | same ✓ |
| Mining Foreman Burst II, Mindlink, Laser Optimization charge | ×1.25, +25 %, −15 % cycle | same ✓ |
| Large Industrial Core I/II (Orca) | burst +10/15 %, drone ore +25/75 %, ice drone −25/−50 % | same ✓ |
| Capital Industrial Core I/II (Rorqual) | burst +30/40 %, drone ore +170/300 %, ice drone −75/−85 % | same ✓ |
| Barge, exhumer, Venture, Prospect, Endurance, Orca, Rorqual traits | all per-level and role bonuses | same ✓ |
| Drone base values | Mining Drone I/II 25/33, Augmented 37, Harvester 42, Excavator 80; ice drones 360/300/280/310 s | same ✓ |

### Changed: Catalyst 4× cycle split (m3/s unchanged, per-cycle values ÷4)
| Module | 19.11 (script) | Now |
|---|---|---|
| Modulated Strip Miner II | 480 m3 / 180 s | **120 m3 / 45 s** |
| Modulated Deep Core Miner II | 120 m3 / 180 s | **30 m3 / 45 s** |
| Strip Miner I (residue graph) | 600 m3 / 180 s | **150 m3 / 45 s** |

All ore and ice modules now carry `miningCritChance = 0.01` and `miningCritBonusYield = 2.0`.

### Discrepancy found: Porpoise drone bonuses are overstated in the current tables
The game data gives the Porpoise **+10 % drone ore yield** and **−5 % ice drone cycle** per Industrial Command Ships level (`industrialCommandBonus*` effects), and **no role bonus** for drone yield.
- The script uses a **+50 % role bonus** plus +10 %/level for ore, and **−10 %/level** for ice.
- So the published Porpoise drone rows are too high: ore by 1.5×, ice drones by about 2×.
- To do: find out whether this changed after 19.11 (check the patch notes and git history) or was always wrong.
- The Porpoise's **Medium Industrial Core** isn't modelled at all.
  - Core I: drone ore +20 %, ice drone −18 %, burst strength +5 %.
  - Core II: drone ore +50 %, ice drone −35 %, burst strength +7.5 %.

### Crit mechanics, taken from Pyfa's engine (answers R1/R3 open points)
- **Expected yield:** `eos/saveddata/module.py` computes `yps = amount / cycle; yps += yps × critChance × critBonusYield`. Drones have **no** crit term.
- **How crit bonuses stack:** every source is a multiplicative percent boost (`filteredItemBoost`) **with no stacking penalty**. The sources:
  - Mining Precision: +10 %/level crit chance.
  - Mining Exploitation: +5 %/level crit yield.
  - Mining Survey Chipset II: +20 % chance, +20 % yield, −20 % residue. Republic Fleet chipset: +21 % / +21 % / −21 %.
  - Imperial Electronics Booster I/II/III: +4 / ? / +12 % chance.
  - Consortium Issue role bonus: +50 % chance.
  - Mining Laser Efficiency burst (buff 2516): base +50 % chance. It is applied to modules needing Mining or Ice Harvesting.
- **Exception:** the burst's **residue reduction** (buff 2517, base −15 %) **is** stacking-penalized.
- **Burst strength** (corrected 2026-12-17; an earlier version of this plan wrongly reported an asymmetry). In Pyfa, **every** source of strength scales **all four** buff values, so the crit buff (buff 1, +50 %) and the residue buff (buff 3, −15 %) scale together. The sources:
  - Mining Director skill (`miningForemanStrengthBonus`).
  - Industrial Command Ships bonus (`miningForemanBurstBonusICS2`).
  - Rorqual bonus (`…ORECapital2`).
  - Industrial cores (`industrialCoreEffect2`, `industrialCompactCoreEffect2`).
  - Outrider (`eliteBonusCommandDestroyerMining1`).
  - Mindlink (raises the charge multipliers).
  - Whether the live game behaves like this is checked in-game (R3a).

### New ships and items to add (attributes confirmed in the data)
| Item | Mining-relevant data |
|---|---|
| **Pioneer** (mining destroyer) | 3 turrets; +10 %/level yield (Mining Destroyer), +50 % role yield; drone bandwidth 20 |
| **Pioneer Consortium Issue** | as Pioneer, plus +50 % crit chance |
| **Venture Consortium Issue** | 2 turrets; +5 %/level, +100 % role yield; +50 % crit chance |
| **Outrider** (command destroyer) | 3 turrets, +15 %/level yield; can run **one** burst with +2 %/level Mining Foreman strength (Command Destroyers) → new ship row **and** new boost column |
| **Perseverance** (new in the data, not in the plan before) | fits **Ice Mining Lasers**; role +100 % ice crit chance; +10 %/level ice crit chance and +5 %/level ice crit yield (Mining Destroyer) → new row in the ice table |
| **Odysseus** | can run two bursts but has **no** Mining Foreman bonus → "unbonused" boost column only |
| **'Pluto' Mining Drone** | 64 m3 / 60 s, 30 % residue (Excavator: 80 m3, 60 %); 25 bandwidth, 1100 m3. Probably Rorqual-only like the Excavator, needs checking |
| **'Pluto' Ice Harvesting Drone** | 387.5 s cycle, 30 % residue (Excavator: 310 s, 60 %) |
| Mutated mining and ice drones | `Mutated …` types and Exigent mutaplasmids exist. Optional "rolled" column |

### What this changes in the plan
- **R2 is mostly done.** The Pyfa dump gives every number we need. R2 becomes "script the extraction" rather than research.
- **R3.1 (stacking) is answered** by Pyfa's implementation. Only an in-game spot check is left.
- **R4 gets better:** Pyfa already models crit expected value, so its mining yield (with crits) can be compared directly. Pyfa's `_development/helpers_fits.py` shows how to build fits without the GUI.
- **Phase 0 doesn't change.** The Porpoise correction joins the list of output-changing fixes for after Phase 0.

## 3. Phase 0: Move from Perl to Python (before any game-data change)

**Goal:** replace both Perl scripts with Python that gives **identical numbers**. No game value, formula or table layout changes in this phase. Every later phase then starts from a Python codebase with a test proving the port is faithful. If a number changes later, it was meant to.

**Checked on 2026-12-15:** the local Perl 5.36 (Git Bash) runs `EveOnlineMiningYield.pl`. All 116 numeric table rows it prints appear unchanged in `README.md`. The only rows missing are 28 empty Porpoise/Orca/Rorqual rows that were deleted from the ship tables by hand. The GD / GD::Graph libraries are **not installed**, so `gen_residue_graph.pl` can't run as it is. Python 3.12.2 and matplotlib 3.11.1 are installed. pytest is not.

### Target layout
```
pyproject.toml                  # python >= 3.11; runtime dep: matplotlib; dev dep: pytest
src/eve_mining_yield/
    __init__.py
    tables.py                   # 1:1 port of EveOnlineMiningYield.pl
    residue.py                  # 1:1 port of gen_residue_graph.pl
    __main__.py                 # `python -m eve_mining_yield tables|residue`
tests/
    golden/tables_19.11.txt     # Perl output, byte for byte (LF line endings)
    golden/residue_19.11.json   # reference numbers from the Perl simulation
    test_tables_parity.py
    test_residue.py
.gitattributes                  # tests/golden/* -text (no CRLF conversion)
```
The tables code uses only the Python standard library. matplotlib is needed only for the graph.

### Steps (one commit each)

**0.1 Freeze the Perl state**
- Tag the current `master` as `perl-19.11-final` so the Perl code is always available to check against.
- Save the Perl output as `tests/golden/tables_19.11.txt`, with `.gitattributes` keeping it LF-only.
- Make a headless copy of `gen_residue_graph.pl` with the GD lines removed and `srand(<seed>)` added. Run it with no residue (`residue_prob = 0`, i.e. `strip_miner_I`) and with seeds 1..N for Type A/B. Store `last_time`, `mining_hold` and the sampled timelines in `tests/golden/residue_19.11.json`. This copy is a one-off generator for test data and is not committed as product code.

**0.2 Set up the Python project**
- `pyproject.toml`, a venv, `pip install -e .[dev]` (pytest). Optionally ruff for linting.
- Add a `.gitignore` for `__pycache__/`, `.venv/` and `*.egg-info`.

**0.3 Port `EveOnlineMiningYield.pl` to `tables.py` without changing behaviour**
- Keep the same function names in snake_case (`get_boost_factor`, `get_ore_mining_amount`, `get_ice_mining_amount`, `get_ore_drone_amount`, `get_ice_drone_amount`, `print_ship_table`, `print_drone_table`) and the same lists and print order.
- **Keep the order of every multiplication exactly as in Perl.** Floating-point results can differ in the last bit when factors are reordered, and that can flip a rounding in `% 8.2f`.
- Use the same format strings: `"% 8.2f"`, `"%12.12s"` and `"%8.8s"` behave the same in Python `%`-formatting.
- Copy the Perl control-flow quirks exactly, even where they look wrong:
  - In `get_ice_drone_amount`, the separate `if` / `if` / `if…elsif` chain.
  - The Excavator drones that only count on a Rorqual.
  - Blank cells whenever a yield is 0.
  - Fixing these is listed below for after Phase 0.
- **Test:** `test_tables_parity.py` runs the CLI and compares stdout with the golden file byte for byte. A second test runs `perl EveOnlineMiningYield.pl` live and compares again when `perl` is on PATH. It is skipped otherwise, so it only matters while the Perl file still exists.

**0.4 Port `gen_residue_graph.pl` to `residue.py`, with matplotlib in place of GD::Graph**
- Pass the random number generator in as a parameter (`random.Random(seed)`) instead of using global `rand`. Keep the 0.1 s time step and the `+= 0.1` accumulation exactly, so the no-residue run matches step for step.
- Keep Perl's `int(rand(100) < p*100)` as `rng.random()*100 < p*100`.
- **Tests:**
  1. `strip_miner_I` (no randomness) must exactly match the Perl reference for `last_time`, `mining_hold` and the sampled timeline.
  2. For Type A/B, Perl's and Python's random numbers can never match, so compare statistically. The mean over N seeds of the depletion time and ore mined must fall within a set tolerance of the Perl means, and the README numbers (133 / 88 min, 2.626 / 2.174 M m3) must fall inside the Python spread.
  3. A smoke test that a PNG is written.
- Render 800×600 with the same title, axis labels and legend. The look isn't checked automatically, so compare the new `residue_graph.png` with the old one by eye before replacing it.

**0.5 Move over and remove Perl**
- Add a `README.md` "Code" section: how to run it (`python -m eve_mining_yield tables`, `… residue`) and links to the new modules.
- Delete the two `.pl` files. The tag from 0.1 keeps them, and the live Perl parity test stops running automatically.
- Optionally add a GitHub Actions workflow that runs pytest on push and PR.

### Status 2026-12-17: implemented, not yet committed
- **0.1 done (except the tag):**
  - `tests/golden/tables_19.11.txt`: Perl output, 10,428 bytes, LF.
  - `tests/golden/residue_19.11.json`: Strip Miner I run in full, plus Type A/B for seeds 1–30. Made with a headless copy of the Perl script; that copy lives only in the session scratchpad.
- **0.2 done:** `pyproject.toml`, `.gitignore`, `.gitattributes`. The `.venv` uses `--system-site-packages` so the installed matplotlib is reused; pytest 9.2 installed into it.
- **0.3 done:** `src/eve_mining_yield/tables.py` produced **byte-identical output on the first attempt**. Tested via the function, the CLI (byte compare) and live Perl.
- **0.4 done:** `src/eve_mining_yield/residue.py`.
  - Strip Miner I is bit-identical to Perl (timeline, totals, sampled series).
  - Type A/B pass the statistical test (10 Python seeds vs 30 Perl seeds, 4 standard errors).
  - The graph looks like the original (red/green/blue, legend below).
  - `residue_graph.png` is **deliberately left unchanged**: its README text table came from a Perl random run, and it gets redrawn with the Catalyst values anyway.
- **0.5 partly done:** README "Code" section rewritten.
- **Committed** on branch `2026update` (`19d822b`, "phase0"). The local tag `perl-19.11-final` (annotated, on `c60ef33`) keeps the Perl scripts; it isn't pushed yet. The `.pl` files were removed in a separate commit, and the live Perl parity test now skips itself.
- `pytest`: **11 passed**.

### Done when
- [ ] The Python tables output equals `tests/golden/tables_19.11.txt` byte for byte.
- [ ] The no-residue run equals the Perl reference exactly, and the Type A/B results pass the statistical check.
- [ ] `residue_graph.png` regenerates from Python and has been compared by eye.
- [ ] No number in `README.md` has changed. Only the Code section and links are different.
- [ ] Perl removed, `perl-19.11-final` tag pushed, tests green.

### Fixes deliberately left until after Phase 0
Each one changes the output, so each gets its own commit and a deliberate update to the golden file:
- The "Porpise Boot" typo.
- The ice-drone `if` chain.
- The empty Porpoise/Orca/Rorqual rows in the ship tables (the README already trims them by hand).
- The Venture drone count in the README.
- Replacing the 0.1 s time-step simulation with an event-based one.
- **Porpoise drone bonuses** (see 2a): remove the +50 % role bonus and change ice drones from −10 % to −5 % per level.

## 4. Research steps (in order)

### R1: Close the gaps in the patch notes (about 1–2 h)
Read these and update the table above:
- Patch notes 20.11, 21.01, 21.05, and the Uprising, Viridian and Havoc expansion notes, plus the patch lists 21.06, 22.01 and 22.02. The EVE news index pagination is broken, so search for `site:eveonline.com "patch notes - version 2x.xx"`.
- The Revenant follow-up balance patch (Nov 2024): Procurer/Skiff mid slot, Excavator speed.
- ~~The rest of the Catalyst notes (Industrial Core text)~~. Resolved by the Pyfa data (2a): the Large/Capital core mining values are unchanged.
- ~~How crit chance stacks, chipset numbers~~. Resolved by Pyfa (2a).
- **New:** when and why the Porpoise drone bonuses changed (2a). Also when the Perseverance was added (likely Fractured Skies or Winter Nexus 2026).
- **New:** is the 'Pluto' drone restricted to the Rorqual?

For each item, record the date, the change, whether it affects the math, fitting or content only, and the source URL.

### R2: Get current numbers from game data, not from patch notes
Patch notes rarely list final attributes. **Primary source: the Pyfa `staticdata/` JSON** (see 2a), pinned to a Pyfa commit and client build. Cross-check against CCP's SDE (developers.eveonline.com) or ESI `/universe/types/{id}` when Pyfa lags behind a patch.

Write `tools/pyfa_extract.py` (Python, standard library only). It reads a Pyfa `staticdata` directory and writes `data/attributes.json` with the client build and dump date included. Run it again after each patch and review the diff. Data to include, covering every constant the script uses today plus the new items:

| Group | Types | Attributes needed |
|---|---|---|
| Ore modules | Modulated Strip Miner II, Modulated Deep Core Miner II, Strip Miner I, Miner II, (Pluto excavator?) | miningAmount, duration, residue probability/multiplier, crit chance/bonus, crystal slot |
| Crystals | Asteroid Mining Crystal Type A/B/C I/II | yield and duration modifier, residue modifier, volatility |
| Ice modules | Ice Harvester II, Ice Mining Laser II | duration, amount (units of ice per cycle), residue, crit |
| Upgrades/rigs/implants/boosters | Mining Laser Upgrade II, Ice Harvester Upgrade II, Medium Ice Harvesting Accelerator I, drone augmentor rigs S/M I/II, Highwall MX1005, Yeti IH-1005, Imperial Electronics Booster, Mining Survey Chipset (all four) | bonus values and stacking flags |
| Skills | Mining, Astrogeology, Mining Barge, Exhumers, Mining Frigate, Expedition Frigates, Mining Destroyer, Ice Harvesting, drone skills, Mining Director, Industrial Command Ships, Capital Industrial Ships, Command Destroyers, **Mining Precision**, **Mining Exploitation** | per-level bonuses |
| Ships | Venture, Venture CI, Prospect, Endurance, Pioneer, Pioneer CI, Outrider, **Perseverance**, the 6 barges/exhumers, Porpoise, Orca, Rorqual, Odysseus | traits (per-level and role), slots, CPU/PG, drone bay and bandwidth |
| Boosts | Mining Foreman Burst I/II; charges Laser Optimization, Laser Field Enhancement, Mining Equipment Preservation, **Mining Laser Efficiency**; Mining Foreman Mindlink; Medium/Large/Capital Industrial Core I/II | warfare buff values and multipliers |
| Drones | Mining Drone I/II, Augmented, Harvester, Excavator, Ice Harvesting Drone I/II, Augmented Ice, Excavator Ice, **Pluto** mining and ice drones | miningAmount, duration, residue |

**Deliverable:** a side-by-side diff of the 19.11 value (taken from the current script) against the live value for every constant. That diff is the real update list. A first manual pass is in 2a: everything matches except the 4× cycle split, the Porpoise, and the new items.

### R3: Model the mechanics (needs in-game or Pyfa confirmation)
1. **Crit expected value.** `E[yield] = base × (1 + p_crit × crit_bonus)`, with `p_crit = 0.01 × Π(1 + bonus_i)` and `crit_bonus = 2.0 × Π(1 + bonus_j)`. All of these are unpenalized multiplicative boosts, as implemented in Pyfa (2a). The burst crit chance scales with burst strength (ship, core, Mining Director, mindlink). What's left is an **in-game check** (R3a) that the burst's residue reduction scales with burst strength the same way the crit chance does.
2. **Ice crits.** Ice is mined in whole units, so a crit gives +2 units at base. Confirm that crit bonus yield rounds the same way for ice.
3. **The new meaning of "in-game value".** After Catalyst the tooltip probably shows m3 per (4× shorter) cycle, or m3/s. Decide which columns the README publishes, with screenshot evidence.
4. **Residue model.** Crits don't deplete the asteroid, and the chipset and burst lower residue. Update `residue.py` so that `depletion = mined − crit_bonus + residue`.
5. **Stochastic rounding.** Make sure averages match expected yield. Note it in the README.
6. **Which fit is "max yield" now?** Survey chipset, compression module, the extra Procurer/Skiff mid slot, and whether rigs still fit given CPU. Check each fit in Pyfa.

### R3b: Checks in the in-game fitting simulation (doable now)
The fitting simulator uses the **character's real skill levels** and applies **no fleet boosts**. So it can check every *unboosted* number, but no burst numbers; those stay in the backlog (R3a).

**Before starting:** write down the character's levels for:
- Mining, Astrogeology, Mining Barge, Exhumers, Mining Frigate, Expedition Frigates, Mining Destroyer.
- Ice Harvesting, Drones, Drone Interfacing, Mining Drone Operation, Mining Drone Specialization, Ice Harvesting Drone Operation/Specialization.
- Industrial Command Ships, Mining Precision, Mining Exploitation.

From Phase 1 the Python tool accepts a skill profile, so it can compute the exact expected values for **your** character, not only for all skills at V.

| # | Simulated fit | Read (Show Info → Attributes, plus the module tooltip) | Checks |
|---|---|---|---|
| S1 | Hulk: 2× Modulated Strip Miner II with Simple Asteroid Mining Crystal **Type B II**, 3× Mining Laser Upgrade II, no implants | Mining amount, Activation time, Residue Probability, Critical Success Chance, Critical Success Bonus Yield. Also note **what number the tooltip shows** (m3 per cycle or m3/s?) | 4× split (base 120 m3 / 45 s), residue 64 %, and what "in-game value" now means (R3.3) |
| S2 | S1 plus **Mining Survey Chipset II** in a mid slot | The same attributes | Chipset: crit chance ×1.2, crit yield ×1.2, residue ×0.8 (→ 51.2 %) |
| S3 | **Porpoise**: 5× Mining Drone II (and Medium Drone Mining Augmentor rigs if possible) | Show Info on the **drone** in the drone bay: Mining amount | **Porpoise discrepancy:** game data predicts `33 × (1 + 0.10·ICS) × skills × rigs` with no +50 % role bonus |
| S4 | Porpoise: Ice Harvesting Drone II | Drone activation time | −5 %/ICS level (game data) vs −10 % (script) |
| S5 | Pioneer, Venture Consortium Issue, Perseverance (Ice Mining Laser II) | Module mining amount/duration, crit chance | Role bonuses (+50 %/+100 % yield, +50 %/+100 % crit chance); per-level bonuses only if Mining Destroyer is trained |
| S6 | Orca and Rorqual with industrial cores: if the simulator lets modules be set **active**, activate the core | Drone mining amount / ice drone time | Core bonuses (+25/75 %, +170/300 %, −25/−50 %, −75/−85 %) |

Save the screenshots under `docs/ingame-tests/<date>-simulation/`, with a `RESULT.md` that lists the skill levels.

### R3a (BACKLOG, needs Singularity or a second character with a real booster): does the burst's residue reduction scale with boost strength?

**Question:** the Mining Laser Efficiency charge has a base of +50 % crit chance (buff 2516) and −15 % residue probability (buff 2517).
- **H1 (Pyfa's model):** both buffs scale with every source of burst strength.
- **H0:** the residue part stays at −15 % (or near it) while the crit part grows.

**Invariant to check.** Under H1, the ratio `(1 − residue/34 %) ÷ (critChance/1 % − 1)` equals **0.300** for every setup, because 15/50 = 0.3. You don't need to know the exact boost strength. Under H0 the ratio falls as strength rises.

#### Setup
- **Where:** Singularity (the test server) is best. Skills, mindlinks, Rorquals and cores are free and can be swapped. On Tranquility it works with one character (setups B–D), but the mindlink can't be removed again, so do D last.
- **Booster and miner in one ship:** an **Outrider**. It has 3 turrets and can run one Mining Foreman Burst.
  - Form a one-man fleet. A burst also boosts the ship running it. If no buff icon appears on your HUD, use a second character in a Venture as the receiver.
- **Receiving modules:** **Miner II** or Modulated Deep Core Miner II **without a crystal** (base residue 34 %, crit 1 %).
  - **Fit no Mining Survey Chipset, no crystal, and no Electronics booster.** The chipset's residue reduction is stacking-penalized together with the burst, which would blur the result.
- **Skills:** write down the levels of Mining Director, Command Destroyers, Mining Foreman, Mining Precision and Mining Exploitation.
  - Mining Precision must be **0** (or note its level and divide it out). Otherwise the base crit chance isn't 1 %.
  - The predicted values below assume **Mining Director V** and **Command Destroyers V**.
- Load **Mining Laser Efficiency Charges** into the burst.

#### What to read for each setup
1. **Fitted mining module:** right-click → Show Info → Attributes. Note **Residue Probability** and **Critical Success Chance**. Fitted modules show modified values; screenshot this.
2. **Buff bar above the capacitor:** hover over the Mining Foreman buff icon. Note the two percentages shown (crit chance bonus, residue reduction); screenshot this.
3. Note the setup: ship, burst I/II, mindlink yes/no, core yes/no, skill levels.

#### Procedure
- Change **one factor at a time** and go **from weakest to strongest**.
- After each change, let the burst cycle once, then measure.
- If you ever go back to a weaker setup, wait until the old buff icon has **disappeared** first. Bursts keep their strongest value until the buff runs out (aggregate Maximum/Minimum).

| # | Setup | Predicted crit chance | Predicted residue, **H1** | Residue, **H0** | Buff shown, H1 |
|---|---|---|---|---|---|
| A | No burst (baseline) | 1.000 % | 34.00 % | 34.00 % | none |
| B | Outrider, Mining Foreman Burst **I**, no mindlink | 1.825 % | **25.58 %** | 28.90 % | +82.5 % / −24.75 % |
| C | Outrider, Burst **II**, no mindlink | 2.031 % | **23.48 %** | 28.90 % | +103.1 % / −30.94 % |
| D | Outrider, Burst II + **Mining Foreman Mindlink** | 2.289 % | **20.85 %** | 28.90 % | +128.9 % / −38.67 % |
| E (optional, Singularity) | Rorqual, Capital Industrial Core II active, Burst II + mindlink, Capital Industrial Ships V; a Venture receives | 3.051 % | **13.08 %** | 28.90 % | +205.1 % / −61.52 % |
| F (optional) | Like C, plus **Mining Survey Chipset II** on the receiver | 2.438 % | **19.40 %** (stacking-penalized) / 18.79 % (not penalized) | — | — |

The game's display rounds values. If the measured values are within about ±0.05 percentage points, read that as a match.

#### Reading the results
- **Residue follows the H1 column and the ratio is about 0.30 for B–E:** Pyfa's model is confirmed. Use it unchanged in `residue.py` and the yield tables.
- **Residue stays at about 28.9 % while crit rises:** H0. Model the residue buff as a fixed −15 %, and report it to the Pyfa project as a bug, since Pyfa's model would then be wrong.
- **Something in between** (for example only the Burst II ×1.25 applies): find which factor changes residue by comparing B→C (module), C→D (mindlink) and D→E (ship and core). Model exactly that.
- **F:** if 19.40 % appears, the chipset and burst are stacking-penalized together, as in Pyfa. If 18.79 % appears, they aren't.
- Save the screenshots in the repo (e.g. `docs/ingame-tests/2026-12-burst-residue/`), plus a short `RESULT.md` with the date, server and client build.

### R4: Validate against an independent engine
- Use **Pyfa v2.71.0+** (the local clone needs Python ≥ 3.12; 3.12.2 is installed). Build `eve.db` with `db_update.py`, then either load each assumed fit (EFT format) in the GUI, or script it headless using `_development/helpers_fits.py` as the template. Compare `getMiningYPS()` (which **includes** crit expected value) and the drone yield with our tables for each ship and boost pair.
- Put the fits in `tests/fits/*.eft` so the check can be re-run after each patch.
- Replace the README screenshots with **unboosted** fitting-simulation screenshots (R3b). The old screenshots show max-boost values, which the simulator can't produce; new boosted screenshots are in the backlog.

## 5. Implementation steps (after Phase 0)

1. **Apply the Phase 0 fixes listed above.** Make one commit per fix and update the golden file deliberately each time.
2. **Refactor without changing numbers.** Move constants into a data file (`data/attributes.*`). Describe each ship as a set of bonuses (per-level and role, applying to yield, duration, crit or drones) instead of per-ship `if` branches. The Phase 0 golden-file test must still pass byte for byte.
3. **Apply the attribute diff from R2.** Commit one group at a time (modules, crystals, ships, boosts, drones) so each change in numbers can be reviewed.
4. **Add crit expected yield.** Add a skill switch for crits (Mining Precision and Exploitation at 0 or V), a burst-charge switch (Laser Optimization vs Mining Laser Efficiency), and a chipset tier. Publish both "base" and "expected incl. crits" tables.
5. **Add new rows and columns.**
   - Ships: Pioneer, Pioneer CI, Venture CI, Outrider (ore); **Perseverance** (ice).
   - Boosts: Outrider, Odysseus (unbonused), Porpoise with Medium Industrial Core I/II.
   - Drones: Pluto drones, plus mutated drones as an optional "rolled max" note.
   - Possibly an officer-module column (Filmir's).
6. **Update `residue.py`.** New cycle and amount values, crit handling, residue reductions. Use a fixed RNG seed so the graph can be reproduced.
7. **Generate the README tables** automatically, for example into `README.md` between marker comments, so they never drift from the code again.
8. **Rewrite the README.** New Catalyst mechanics section (crits, 4× cycles, rounding), refreshed screenshots, a "data as of <patch>" line, and a changelog section. Fix the "Porpise Boot" typo and the Venture drone count.
9. **Optional scope.** Gas (2× cycles, harvesters on barges), Mercoxit, moon ore, Prismaticite (phased 10 % vs 100 %), Grade-0 ores (ISK only).

### Status: Phase 1 done (2026-12-17)
One commit per step on `2026update`, 186 tests green:

| Commit | Step |
|:-|:-|
| `7bb59ae` | Phase 0 fixes: "Porpoise Boost" typo, empty rows dropped |
| `feacc85` | Porpoise drone bonuses per current game data (+10 %/level ore, -5 %/level ice, no role bonus) |
| `b4c607a` | `tools/pyfa_extract.py` and `data/pyfa_snapshot.json` (Pyfa v2.71.0, client build 3798390) |
| `855f36a` | Step 2+3: data-driven model (`gamedata.py`, `ships.py`, `model.py`), every constant tested against the snapshot, skill profiles (`--skills`), Catalyst 4× cycle split |
| `4e45c5f` | Step 5: Venture CI, Pioneer, Pioneer CI, Outrider, Perseverance; Outrider/Odysseus/Porpoise (+cores) boosts; Pluto drones |
| `368d211` | Step 4: crit expected value tables (chipset, booster option, Mining Laser Efficiency, Consortium Issue and Perseverance bonuses) |
| `cd46e23` | Step 6: residue simulation from the model (residue reductions, crits, cycle-exact, seed 1), new graph |
| `e6e4f47` | Step 7: README tables generated between marker comments; `readme --check` and a test keep them in sync |
| (this commit) | Step 8: README rewritten (what changed, assumptions, boost table, formulas, data-source line) |

Deviations from the steps above:
- **Burst-charge switch:** not added. Boosters with two or more bursts are assumed to run Laser Optimization and Mining Laser Efficiency; the Outrider only Laser Optimization.
- **Chipset tier:** only Survey Chipset II on/off (`CritSetup`); the Imperial Electronics booster is an option in the model but not in the CLI or README.
- **Not done:** mutated drones, officer modules, changelog section in the README, refreshed screenshots (backlog), CI.

## 6. Backlog (not possible right now)
- **R3a:** in-game check of burst residue vs boost strength. Needs Singularity access or a second character with a real Mining Foreman booster. Until then the tables use **Pyfa's model** (residue reduction scales with burst strength) and the README says so.
- **Boosted in-game screenshots** (max-boost Hulk ore and ice, Excavator drone, ice drone cycle), to replace the old 19.11 screenshots. Same reason: the fitting simulator applies no fleet boosts.
- **Ice crit rounding** (R3.2). Needs real ice mining with crits.
- **Colossal Asteroid Cluster volume** in the residue example is still the 19.11 value; check it in game (any character can warp to the site and add up the asteroids).
- **CLI options** `--no-chipset` / `--booster I|II|III` for the tables (the model already supports both).
- **Optional scope** (step 9): gas, Mercoxit, moon ore; mutated drones and officer modules as notes.

## 7. Open questions for the maintainer
- ~~Stay in Perl or move to Python?~~ Decided 2026-12-15: move to Python first (Phase 0).
- Add the GitHub Actions CI in Phase 0 or later?
- Publish expected-value-with-crits as the headline number, or keep base yield as the headline and show crits separately? (Current README: base yield first, crit table right after it.)
- Which skill and boost profile counts as "max": with or without Mining Exploitation V (a rank 6 skill), boosters, and officer modules? (Current README: all skills V incl. Mining Exploitation, Survey Chipset II, no Imperial Electronics booster, no officer modules.)
