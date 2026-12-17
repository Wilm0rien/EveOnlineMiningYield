"""Mining yield tables (ported from EveOnlineMiningYield.pl, data state: patch 19.11).

The expected output is tests/golden/tables.txt; the original Perl output is kept
in tests/golden/tables_19.11.txt. Output changes are made deliberately, one
commit at a time (regenerate the golden file with UPDATE_GOLDEN=1 pytest).
"""

SHIP_LIST = ["Venture", "Endurance", "Prospect", "Procurer", "Retriever", "Covetor", "Skiff",
             "Mackinaw", "Hulk", "Porpoise", "Orca", "Orca ICT1", "Orca ICT2", "Rorqual",
             "Rorqual ICT1", "Rorqual ICT2"]

ORE_DRONE_LIST = ["Mining Drone I", "Mining Drone II", "Augmented Mining Drone",
                  "Harvester Mining Drone", "Excavator Mining Drone"]
ICE_DRONE_LIST = ["Ice Harvesting Drone I", "Ice Harvesting Drone II",
                  "Augmented Ice Harvesting Drone", "Excavator Ice Harvesting Drone"]

BOOST_LIST = ["no Boost", "Porpoise Boost", "Orca Boost", "Orca ICT1 Boost", "Orca ICT2 Boost",
              "Rorqual Boost", "Rorqual ICT1 Boost", "Rorqual ICT2 Boost"]

RORQUALS = ("Rorqual", "Rorqual ICT1", "Rorqual ICT2")


def _blank():
    return "%8.8s" % ""


def render_ship_table(mining_type, yield_type):
    headline_string = "|Ship"
    column_separator = "|:-"
    for boost_type in BOOST_LIST:
        headline_string += "|%s" % boost_type
        column_separator += "|:-"
    out = ["%s|\n" % headline_string, "%s|\n" % column_separator]

    for ship in SHIP_LIST:
        cells = []
        for boost_type in BOOST_LIST:
            if mining_type == "ORE":
                cells.append(get_ore_mining_amount(boost_type, yield_type, ship))
            elif mining_type == "ICE":
                cells.append(get_ice_mining_amount(boost_type, yield_type, ship))
        out.extend(_row(ship, cells))
    return "".join(out)


def _row(ship, cells):
    """One table row; ships without any value in the table are left out."""
    if all(c == _blank() for c in cells):
        return []
    return ["|%12.12s" % ship + "".join("|%s" % c for c in cells) + "|\n"]


def render_drone_table(mining_type, yield_type):
    headline_string = "|Ship"
    column_separator = "|:-"

    if mining_type == "ORE":
        drone_list = ORE_DRONE_LIST
    elif mining_type == "ICE":
        drone_list = ICE_DRONE_LIST
    else:
        drone_list = []

    for drone_type in drone_list:
        headline_string += "|%s" % drone_type
        column_separator += "|:-"

    out = ["%s|\n" % headline_string, "%s|\n" % column_separator]
    for ship in SHIP_LIST:
        cells = []
        for drone_type in drone_list:
            if mining_type == "ORE":
                cells.append(get_ore_drone_amount(drone_type, yield_type, ship))
            elif mining_type == "ICE":
                cells.append(get_ice_drone_amount(drone_type, yield_type, ship))
        out.extend(_row(ship, cells))
    return "".join(out)


def render_all():
    """Return the complete output of the original Perl script as one string."""
    parts = [
        "\nORE in_game_value\n", render_ship_table("ORE", "in_game_value"),
        "\nORE m3_per_second\n", render_ship_table("ORE", "m3_per_second"),
        "\nORE DRONE in_game_value\n", render_drone_table("ORE", "in_game_value"),
        "\nORE DRONE m3_per_second\n", render_drone_table("ORE", "m3_per_second"),
        "\nICE in_game_value\n", render_ship_table("ICE", "in_game_value"),
        "\nICE m3_per_second\n", render_ship_table("ICE", "m3_per_second"),
        "\nICE DRONE in_game_value\n", render_drone_table("ICE", "in_game_value"),
        "\nICE DRONE m3_per_second\n", render_drone_table("ICE", "m3_per_second"),
    ]
    return "".join(parts)


def get_boost_factor(boost_type):
    boost_factor = 0

    # boost skills
    Industrial_Command_Ship_Skill = 5
    Mining_Director_Skill = 5
    Capital_Industrial_Ships_Skill = 5

    # boost factors
    Mining_Foreman_Mindlink_bonus_1 = (1 + 0.25)
    Tech_2_Command_Burst_Modules_1 = (1 + 0.25)
    T1_Industrial_Core = (1 + 0.30)
    T2_Industrial_Core = (1 + 0.40)
    Mining_Laser_optimization_base_1 = 0.15

    if boost_type == "no Boost":
        boost_factor = 1
    elif boost_type == "Porpoise Boost":
        porpoise_boost = (Mining_Laser_optimization_base_1
                          * Tech_2_Command_Burst_Modules_1
                          * (1 + 0.1 * Mining_Director_Skill)
                          * Mining_Foreman_Mindlink_bonus_1
                          * (1 + 0.02 * Industrial_Command_Ship_Skill))
        boost_factor = (1 - porpoise_boost)
    elif boost_type == "Orca Boost":
        orca_boost = (Mining_Laser_optimization_base_1
                      * Tech_2_Command_Burst_Modules_1
                      * (1 + 0.1 * Mining_Director_Skill)
                      * Mining_Foreman_Mindlink_bonus_1
                      * (1 + 0.03 * Industrial_Command_Ship_Skill))
        boost_factor = (1 - orca_boost)
    elif boost_type == "Orca ICT1 Boost":
        orca_boost = (Mining_Laser_optimization_base_1
                      * Tech_2_Command_Burst_Modules_1
                      * (1 + 0.1 * Mining_Director_Skill)
                      * Mining_Foreman_Mindlink_bonus_1
                      * (1 + 0.03 * Industrial_Command_Ship_Skill)
                      * (1 + 0.10))  # T1 Industrial Core
        boost_factor = (1 - orca_boost)
    elif boost_type == "Orca ICT2 Boost":
        orca_boost = (Mining_Laser_optimization_base_1
                      * Tech_2_Command_Burst_Modules_1
                      * (1 + 0.1 * Mining_Director_Skill)
                      * Mining_Foreman_Mindlink_bonus_1
                      * (1 + 0.03 * Industrial_Command_Ship_Skill)
                      * (1 + 0.15))  # T2 Industrial Core
        boost_factor = (1 - orca_boost)
    elif boost_type == "Rorqual Boost":
        rorqual_boost_nocore = (Mining_Laser_optimization_base_1
                                * Tech_2_Command_Burst_Modules_1
                                * 1  # no industrial core active
                                * (1 + 0.1 * Mining_Director_Skill)
                                * Mining_Foreman_Mindlink_bonus_1
                                * (1 + 0.05 * Capital_Industrial_Ships_Skill))
        boost_factor = (1 - rorqual_boost_nocore)
    elif boost_type == "Rorqual ICT1 Boost":
        rorqual_boost_t1 = (Mining_Laser_optimization_base_1
                            * Tech_2_Command_Burst_Modules_1
                            * T1_Industrial_Core
                            * (1 + 0.1 * Mining_Director_Skill)
                            * Mining_Foreman_Mindlink_bonus_1
                            * (1 + 0.05 * Capital_Industrial_Ships_Skill))
        boost_factor = (1 - rorqual_boost_t1)
    elif boost_type == "Rorqual ICT2 Boost":
        rorqual_boost_t2 = (Mining_Laser_optimization_base_1
                            * Tech_2_Command_Burst_Modules_1
                            * T2_Industrial_Core
                            * (1 + 0.1 * Mining_Director_Skill)
                            * Mining_Foreman_Mindlink_bonus_1
                            * (1 + 0.05 * Capital_Industrial_Ships_Skill))
        boost_factor = (1 - rorqual_boost_t2)

    return boost_factor


def get_ore_mining_amount(boost_type, yield_type, ship_type):
    mining_yield_per_second = 0

    # skills
    Mining_Skill = 5
    Astrogeology_Skill = 5
    Mining_Barge_Skill = 5
    Exhumer_Skill = 5
    Mining_Frigate_Skill = 5
    Expedition_Frigates_Skill = 5

    # factors
    Highwall_Mining_MX1005_Implant = (1 + 0.05)
    mining_upgrades_x3 = (1 + 0.295)

    # Modulated Strip Miner II attributes
    Strip_Miner_II_Mining_Amount = 480
    Strip_Miner_II_Cycle_Time = 180

    # Mining Crystal II attributes
    Asteroid_Specialization_Yield_Modifier = 1.8
    Asteroid_Specialization_Duration_Modifier = 0.8

    # Modulated Deep Core Miner II attributes
    ModulatedDeepCoreMinerII_cycle = 180
    ModulatedDeepCoreMinerII_amount = 120

    mining_upgrades_x1 = (1 + 0.09)

    boost_factor = get_boost_factor(boost_type)

    turret_factor = 2  # number of turrets on the ship

    if ship_type == "Venture":
        Venture_Role_Bonus = 1.00
        venture_base_yield = (ModulatedDeepCoreMinerII_amount
                              * Asteroid_Specialization_Yield_Modifier
                              * (1 + 0.05 * Mining_Frigate_Skill)
                              * (1 + 0.05 * Mining_Skill)
                              * (1 + 0.05 * Astrogeology_Skill)
                              * (1 + Venture_Role_Bonus)
                              * Highwall_Mining_MX1005_Implant
                              * mining_upgrades_x1)
        venture_base_time = (ModulatedDeepCoreMinerII_cycle
                             * Asteroid_Specialization_Duration_Modifier
                             * boost_factor)
        if venture_base_time > 0:
            mining_yield_per_second = venture_base_yield / venture_base_time
    elif ship_type == "Endurance":
        Endurance_Role_Bonus = 3.00
        endurance_base_yield = (ModulatedDeepCoreMinerII_amount
                                * Asteroid_Specialization_Yield_Modifier
                                * (1 + 0.05 * Mining_Frigate_Skill)
                                * (1 + 0.05 * Mining_Skill)
                                * (1 + 0.05 * Astrogeology_Skill)
                                * (1 + Endurance_Role_Bonus)
                                * mining_upgrades_x1
                                * mining_upgrades_x1
                                * mining_upgrades_x1
                                * Highwall_Mining_MX1005_Implant)
        endurance_base_time = (ModulatedDeepCoreMinerII_cycle
                               * Asteroid_Specialization_Duration_Modifier
                               * boost_factor)
        if endurance_base_time > 0:
            mining_yield_per_second = endurance_base_yield / endurance_base_time
        turret_factor = 1  # only one turret allowed on the Endurance
    elif ship_type == "Prospect":
        Prospect_Role_Bonus = 1.00
        prospect_base_yield = (ModulatedDeepCoreMinerII_amount
                               * Asteroid_Specialization_Yield_Modifier
                               * (1 + 0.05 * Mining_Frigate_Skill)
                               * (1 + 0.05 * Expedition_Frigates_Skill)
                               * (1 + 0.05 * Mining_Skill)
                               * (1 + 0.05 * Astrogeology_Skill)
                               * (1 + Prospect_Role_Bonus)
                               * Highwall_Mining_MX1005_Implant
                               * mining_upgrades_x1
                               * mining_upgrades_x1
                               * mining_upgrades_x1
                               * mining_upgrades_x1)
        prospect_base_time = (ModulatedDeepCoreMinerII_cycle
                              * Asteroid_Specialization_Duration_Modifier
                              * boost_factor)
        if prospect_base_time > 0:
            mining_yield_per_second = prospect_base_yield / prospect_base_time
    elif ship_type == "Procurer":
        proc_base_yield = (Strip_Miner_II_Mining_Amount
                           * Asteroid_Specialization_Yield_Modifier
                           * (1 + 0.05 * Mining_Skill)
                           * (1 + 0.05 * Astrogeology_Skill)
                           * (1 + 0.02 * Mining_Barge_Skill)
                           * Highwall_Mining_MX1005_Implant
                           * mining_upgrades_x3)
        proc_base_time = (Strip_Miner_II_Cycle_Time
                          * Asteroid_Specialization_Duration_Modifier
                          * boost_factor)
        mining_yield_per_second = proc_base_yield / proc_base_time
    elif ship_type == "Retriever":
        retriever_base_time = (Strip_Miner_II_Cycle_Time
                               * Asteroid_Specialization_Duration_Modifier
                               * boost_factor)
        retriever_base_yield = (Strip_Miner_II_Mining_Amount
                                * Asteroid_Specialization_Yield_Modifier
                                * (1 + 0.05 * Mining_Skill)
                                * (1 + 0.05 * Astrogeology_Skill)
                                * (1 + 0.03 * Mining_Barge_Skill)
                                * Highwall_Mining_MX1005_Implant
                                * (1 + 0.10)  # role bonus
                                * mining_upgrades_x3)
        mining_yield_per_second = retriever_base_yield / retriever_base_time
    elif ship_type == "Covetor":
        covetor_base_time = (Strip_Miner_II_Cycle_Time
                             * Asteroid_Specialization_Duration_Modifier
                             * (1 - 0.25)  # role bonus
                             * boost_factor)
        covetor_base_yield = (Strip_Miner_II_Mining_Amount
                              * Asteroid_Specialization_Yield_Modifier
                              * (1 + 0.05 * Mining_Skill)
                              * (1 + 0.05 * Astrogeology_Skill)
                              * (1 + 0.03 * Mining_Barge_Skill)
                              * Highwall_Mining_MX1005_Implant
                              * mining_upgrades_x3)
        mining_yield_per_second = covetor_base_yield / covetor_base_time
    elif ship_type == "Skiff":
        skiff_base_yield = (Strip_Miner_II_Mining_Amount
                            * Asteroid_Specialization_Yield_Modifier
                            * (1 + 0.05 * Mining_Skill)
                            * (1 + 0.05 * Astrogeology_Skill)
                            * (1 + 0.02 * Mining_Barge_Skill)
                            * (1 + 0.02 * Exhumer_Skill)
                            * Highwall_Mining_MX1005_Implant
                            * mining_upgrades_x3)
        skiff_base_time = (Strip_Miner_II_Cycle_Time
                           * Asteroid_Specialization_Duration_Modifier
                           * boost_factor)
        mining_yield_per_second = skiff_base_yield / skiff_base_time
    elif ship_type == "Mackinaw":
        mackinaw_base_yield = (Strip_Miner_II_Mining_Amount
                               * Asteroid_Specialization_Yield_Modifier
                               * (1 + 0.05 * Mining_Skill)
                               * (1 + 0.05 * Astrogeology_Skill)
                               * (1 + 0.03 * Mining_Barge_Skill)
                               * (1 + 0.04 * Exhumer_Skill)
                               * Highwall_Mining_MX1005_Implant
                               * mining_upgrades_x3)
        mackinaw_base_time = (Strip_Miner_II_Cycle_Time
                              * Asteroid_Specialization_Duration_Modifier
                              * (1 - 0.10)  # role bonus
                              * boost_factor)
        mining_yield_per_second = mackinaw_base_yield / mackinaw_base_time
    elif ship_type == "Hulk":
        hulk_base_yield = (Strip_Miner_II_Mining_Amount
                           * Asteroid_Specialization_Yield_Modifier
                           * (1 + 0.05 * Mining_Skill)
                           * (1 + 0.05 * Astrogeology_Skill)
                           * (1 + 0.03 * Mining_Barge_Skill)
                           * (1 + 0.06 * Exhumer_Skill)
                           * Highwall_Mining_MX1005_Implant
                           * mining_upgrades_x3)
        hulk_base_time = (Strip_Miner_II_Cycle_Time
                          * Asteroid_Specialization_Duration_Modifier
                          * (1 - 0.03 * Exhumer_Skill)
                          * (1 - 0.15)  # role bonus
                          * boost_factor)
        mining_yield_per_second = hulk_base_yield / hulk_base_time

    if mining_yield_per_second == 0:
        return _blank()
    if yield_type == "in_game_value":
        return "% 8.2f" % mining_yield_per_second
    if yield_type == "m3_per_second":
        return "% 8.2f" % (mining_yield_per_second * turret_factor)
    return "ERROR"


def get_ice_mining_amount(boost_type, yield_type, ship_type):
    Ice_Harvester_Cycle_Time = 0

    Mining_Barge_Skill = 5
    Exhumer_Skill = 5
    Ice_Harvesting_Skill = 5
    Mining_Frigate_Skill = 5
    Expedition_Frigates_Skill = 5

    # factors
    Ice_Harvester_II_Base_Duration = 200
    Ice_Mining_Laser_II_Base_Duration = 300
    Ice_Harvester_Upgrade_II = 0.09
    Yeti_Harvesting_IH_1005_Implant = 0.05

    boost_factor = get_boost_factor(boost_type)

    turret_factor = 2  # number of turrets on the ship

    if ship_type == "Venture":
        pass  # cannot fit ice mining lasers
    elif ship_type == "Endurance":
        Ice_Harvester_Cycle_Time = (Ice_Mining_Laser_II_Base_Duration
                                    * (1 - 0.5)  # role bonus
                                    * (1 - 0.05 * Mining_Frigate_Skill)
                                    * (1 - 0.05 * Expedition_Frigates_Skill)
                                    * (1 - 0.05 * Ice_Harvesting_Skill)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Yeti_Harvesting_IH_1005_Implant)
                                    * boost_factor)
        turret_factor = 1  # only one turret allowed on the Endurance
    elif ship_type == "Prospect":
        Ice_Harvester_Cycle_Time = (Ice_Mining_Laser_II_Base_Duration
                                    * (1 - 0.05 * Ice_Harvesting_Skill)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Yeti_Harvesting_IH_1005_Implant)
                                    * boost_factor)
    elif ship_type == "Procurer":
        Ice_Harvester_Cycle_Time = (Ice_Harvester_II_Base_Duration
                                    * (1 - 0.02 * Mining_Barge_Skill)
                                    * (1 - 0.05 * Ice_Harvesting_Skill)
                                    * (1 - 0.12)  # Medium Ice Harvesting Accelerator I
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Yeti_Harvesting_IH_1005_Implant)
                                    * boost_factor)
    elif ship_type == "Retriever":
        Ice_Harvester_Cycle_Time = (Ice_Harvester_II_Base_Duration
                                    * (1 - 0.125)  # role bonus
                                    * (1 - 0.02 * Mining_Barge_Skill)
                                    * (1 - 0.05 * Ice_Harvesting_Skill)
                                    * (1 - 0.12)  # Medium Ice Harvesting Accelerator I
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Yeti_Harvesting_IH_1005_Implant)
                                    * boost_factor)
    elif ship_type == "Covetor":
        Ice_Harvester_Cycle_Time = (Ice_Harvester_II_Base_Duration
                                    * (1 - 0.30)  # role bonus
                                    * (1 - 0.03 * Mining_Barge_Skill)
                                    * (1 - 0.05 * Ice_Harvesting_Skill)
                                    * (1 - 0.12)  # Medium Ice Harvesting Accelerator I
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Yeti_Harvesting_IH_1005_Implant)
                                    * boost_factor)
    elif ship_type == "Skiff":
        Ice_Harvester_Cycle_Time = (Ice_Harvester_II_Base_Duration
                                    * (1 - 0.04 * Mining_Barge_Skill)
                                    * (1 - 0.05 * Ice_Harvesting_Skill)
                                    * (1 - 0.12)  # Medium Ice Harvesting Accelerator I
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Yeti_Harvesting_IH_1005_Implant)
                                    * boost_factor)
    elif ship_type == "Mackinaw":
        Ice_Harvester_Cycle_Time = (Ice_Harvester_II_Base_Duration
                                    * (1 - 0.125)  # role bonus
                                    * (1 - 0.04 * Mining_Barge_Skill)
                                    * (1 - 0.05 * Ice_Harvesting_Skill)
                                    * (1 - 0.12)  # Medium Ice Harvesting Accelerator I
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Yeti_Harvesting_IH_1005_Implant)
                                    * boost_factor)
    elif ship_type == "Hulk":
        Ice_Harvester_Cycle_Time = (Ice_Harvester_II_Base_Duration
                                    * (1 - 0.30)  # role bonus
                                    * (1 - 0.03 * Mining_Barge_Skill)
                                    * (1 - 0.04 * Exhumer_Skill)
                                    * (1 - 0.05 * Ice_Harvesting_Skill)
                                    * (1 - 0.12)  # Medium Ice Harvesting Accelerator I
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Ice_Harvester_Upgrade_II)
                                    * (1 - Yeti_Harvesting_IH_1005_Implant)
                                    * boost_factor)

    if Ice_Harvester_Cycle_Time == 0:
        return _blank()
    if yield_type == "in_game_value":
        return "% 8.2f" % (1000 / Ice_Harvester_Cycle_Time)
    if yield_type == "m3_per_second":
        return "% 8.2f" % (1000 / Ice_Harvester_Cycle_Time * turret_factor)
    return "ERROR"


def get_ore_drone_amount(drone_type, yield_type, ship_type):
    drone_yield_per_second = 0
    drone_base = 0
    number_of_drones = 5

    # skills
    Drone_Interfacing_Skill = 5
    Mining_Drone_Operation_Skill = 5
    Mining_Drone_Specialization_Skill = 5

    # exclude drones which do not benefit from Mining_Drone_Specialization_Skill
    if drone_type in ("Mining Drone I", "Harvester Mining Drone"):
        Mining_Drone_Specialization_Skill = 0

    Industrial_Command_Ships_Skill = 5

    if drone_type == "Mining Drone I":
        drone_base = 25
    elif drone_type == "Mining Drone II":
        drone_base = 33
    elif drone_type == "Augmented Mining Drone":
        drone_base = 37
    elif drone_type == "Harvester Mining Drone":
        drone_base = 42
    elif drone_type == "Excavator Mining Drone" and ship_type in RORQUALS:
        drone_base = 80

    if ship_type == "Venture":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # small mining drone augmentor II
                                  * (1 + 0.15)  # small mining drone augmentor II
                                  * (1 + 0.10))  # small mining drone augmentor I
        number_of_drones = 1 if drone_type == "Harvester Mining Drone" else 2
    elif ship_type == "Endurance":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # small mining drone augmentor II
                                  * (1 + 0.15))  # small mining drone augmentor II
        number_of_drones = 1 if drone_type == "Harvester Mining Drone" else 3
    elif ship_type == "Covetor":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.10))  # medium mining drone augmentor I
    elif ship_type in ("Procurer", "Retriever"):
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.10))  # medium mining drone augmentor I
    elif ship_type in ("Mackinaw", "Skiff", "Hulk"):
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.15))  # medium mining drone augmentor II
    elif ship_type == "Porpoise":
        # Porpoise: +10 %/level Industrial Command Ships, no role bonus
        # (industrialCommandBonusDroneOreMiningYield = 10, game data 2026-12-08)
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Industrial_Command_Ships_Skill)
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # drone rig
                                  * (1 + 0.15)  # drone rig
                                  * (1 + 0.10))  # drone rig
    elif ship_type == "Orca":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.15 * Industrial_Command_Ships_Skill)
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.10))  # medium mining drone augmentor I
    elif ship_type == "Orca ICT1":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.15 * Industrial_Command_Ships_Skill)
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.25)  # ICT1 bonus
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.10))  # medium mining drone augmentor I
    elif ship_type == "Orca ICT2":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.15 * Industrial_Command_Ships_Skill)
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.75)  # ICT2 bonus
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.10))  # medium mining drone augmentor I
    elif ship_type == "Rorqual":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Industrial_Command_Ships_Skill)
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.10))  # medium mining drone augmentor I
    elif ship_type == "Rorqual ICT1":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Industrial_Command_Ships_Skill)
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.10)  # medium mining drone augmentor I
                                  * (1 + 1.70))  # 170% core I bonus
    elif ship_type == "Rorqual ICT2":
        drone_yield_per_second = (drone_base
                                  * (1 + 0.1 * Industrial_Command_Ships_Skill)
                                  * (1 + 0.1 * Drone_Interfacing_Skill)
                                  * (1 + 0.05 * Mining_Drone_Operation_Skill)
                                  * (1 + 0.02 * Mining_Drone_Specialization_Skill)
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.15)  # medium mining drone augmentor II
                                  * (1 + 0.10)  # medium mining drone augmentor I
                                  * (1 + 3.00))  # 300% core II bonus

    if drone_yield_per_second == 0:
        return _blank()
    if yield_type == "m3_per_second":
        return "% 8.2f" % (drone_yield_per_second * number_of_drones / 60)
    return "% 8.2f" % drone_yield_per_second


def get_ice_drone_amount(drone_type, yield_type, ship_type):
    drone_cycle_duration = 0
    number_of_drones = 5
    drone_cycle_duration_base = 0

    # skills
    Ice_Harvesting_Drone_Operation_Skill = 5
    Ice_Harvesting_Drone_Specialication_Skill = 5
    Industrial_Command_Ships_Skill = 5
    Capital_Industrial_Ships_Skill = 5

    if drone_type == "Ice Harvesting Drone I":
        drone_cycle_duration_base = 360
        Ice_Harvesting_Drone_Specialication_Skill = 0
    elif drone_type == "Ice Harvesting Drone II":
        drone_cycle_duration_base = 300
    elif drone_type == "Augmented Ice Harvesting Drone":
        drone_cycle_duration_base = 280
    elif drone_type == "Excavator Ice Harvesting Drone":
        if ship_type in RORQUALS:
            drone_cycle_duration_base = 310

    # QUIRK: the Perl original uses three independent `if` statements here, the
    # last one continuing into the `elsif` chain. Kept as-is for output parity.
    if ship_type in ("Retriever", "Procurer"):
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 1
    if ship_type == "Covetor":
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill))
        number_of_drones = 1
    if ship_type in ("Hulk", "Mackinaw", "Skiff"):
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 1
    elif ship_type == "Porpoise":
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                # industrialCommandBonusDroneIceHarvestingCycleTime = -5
                                * (1 - 0.05 * Industrial_Command_Ships_Skill)
                                * (1 - 0.10)  # Medium Drone Mining Augmentor I
                                * (1 - 0.15)  # Medium Drone Mining Augmentor II
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 1
    elif ship_type == "Orca":
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                * (1 - 0.05 * Industrial_Command_Ships_Skill)
                                * (1 - 0.10)  # Medium Drone Mining Augmentor I
                                * (1 - 0.15)  # Medium Drone Mining Augmentor II
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 1
    elif ship_type == "Orca ICT1":
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                * (1 - 0.05 * Industrial_Command_Ships_Skill)
                                * (1 - 0.25)  # ICT1 boost
                                * (1 - 0.10)  # Medium Drone Mining Augmentor I
                                * (1 - 0.15)  # Medium Drone Mining Augmentor II
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 1
    elif ship_type == "Orca ICT2":
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                * (1 - 0.05 * Industrial_Command_Ships_Skill)
                                * (1 - 0.50)  # ICT2 boost
                                * (1 - 0.10)  # Medium Drone Mining Augmentor I
                                * (1 - 0.15)  # Medium Drone Mining Augmentor II
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 1
    elif ship_type == "Rorqual":
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                * (1 - 0.06 * Capital_Industrial_Ships_Skill)
                                * (1 - 0.10)  # Medium Drone Mining Augmentor I
                                * (1 - 0.15)  # Medium Drone Mining Augmentor II
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 5 if drone_type == "Excavator Ice Harvesting Drone" else 2
    elif ship_type == "Rorqual ICT1":
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                * (1 - 0.06 * Capital_Industrial_Ships_Skill)
                                * (1 - 0.75)
                                * (1 - 0.10)  # Medium Drone Mining Augmentor I
                                * (1 - 0.15)  # Medium Drone Mining Augmentor II
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 5 if drone_type == "Excavator Ice Harvesting Drone" else 2
    elif ship_type == "Rorqual ICT2":
        drone_cycle_duration = (drone_cycle_duration_base
                                * (1 - 0.05 * Ice_Harvesting_Drone_Operation_Skill)
                                * (1 - 0.02 * Ice_Harvesting_Drone_Specialication_Skill)
                                * (1 - 0.06 * Capital_Industrial_Ships_Skill)
                                * (1 - 0.85)
                                * (1 - 0.10)  # Medium Drone Mining Augmentor I
                                * (1 - 0.15)  # Medium Drone Mining Augmentor II
                                * (1 - 0.15))  # Medium Drone Mining Augmentor II
        number_of_drones = 5 if drone_type == "Excavator Ice Harvesting Drone" else 2

    if drone_cycle_duration == 0:
        return _blank()
    if yield_type == "m3_per_second":
        return "% 8.2f" % (1000 / drone_cycle_duration * number_of_drones)
    return "% 8.2f" % drone_cycle_duration
