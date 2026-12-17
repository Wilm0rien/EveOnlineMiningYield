"""Extract the mining-relevant game data from a Pyfa checkout into data/pyfa_snapshot.json.

Usage:
    python tools/pyfa_extract.py C:/upload/git/Pyfa [--out data/pyfa_snapshot.json]

Pyfa (https://github.com/pyfa-org/Pyfa) ships CCP's static data as JSON in
``staticdata/`` (fsd_built, fsd_lite, phobos). This tool reads it directly (no
Pyfa install needed) and keeps, for every type listed in TYPES, its dogma
attributes (by name), its dogma effects and, for ships, the English traits.
The snapshot is committed; tests/test_gamedata.py checks the model constants
against it. After a game patch: update Pyfa, re-run this tool, run the tests
and review the diff.

Standard library only. The Pyfa data is treated as data only (JSON is parsed,
no Pyfa code is imported or executed).
"""

import argparse
import glob
import json
import os
import re
import subprocess
import sys

TYPES = {
    "ships": [
        "Venture", "Venture Consortium Issue", "Prospect", "Endurance",
        "Pioneer", "Pioneer Consortium Issue", "Outrider", "Perseverance",
        "Procurer", "Retriever", "Covetor", "Skiff", "Mackinaw", "Hulk",
        "Porpoise", "Orca", "Rorqual", "Odysseus",
    ],
    "mining_modules": [
        "Miner II", "Modulated Deep Core Miner II", "Strip Miner I", "ORE Strip Miner", "Modulated Strip Miner II",
        "Ice Harvester II", "Ice Mining Laser II",
    ],
    "crystals": [
        "Simple Asteroid Mining Crystal Type A II", "Simple Asteroid Mining Crystal Type B II",
        "Simple Asteroid Mining Crystal Type C II",
        "Ubiquitous Moon Mining Crystal Type A II", "Ubiquitous Moon Mining Crystal Type B II",
    ],
    "fitting": [
        "Mining Laser Upgrade II", "Ice Harvester Upgrade II",
        "Basic Mining Survey Chipset", "Mining Survey Chipset I", "ML-3 Compact Mining Survey Chipset",
        "Mining Survey Chipset II", "Republic Fleet Mining Survey Chipset",
        "Small Drone Mining Augmentor I", "Small Drone Mining Augmentor II",
        "Medium Drone Mining Augmentor I", "Medium Drone Mining Augmentor II",
        "Large Drone Mining Augmentor I", "Large Drone Mining Augmentor II",
        "Capital Drone Mining Augmentor I", "Capital Drone Mining Augmentor II",
        "Medium Ice Harvester Accelerator I",
        "Inherent Implants 'Highwall' Mining MX-1005", "Inherent Implants 'Yeti' Ice Harvesting IH-1005",
        "Imperial Electronics Booster I", "Imperial Electronics Booster II", "Imperial Electronics Booster III",
    ],
    "boosting": [
        "Mining Foreman Burst I", "Mining Foreman Burst II",
        "Mining Laser Optimization Charge", "Mining Laser Efficiency Charge",
        "Mining Foreman Mindlink",
        "Medium Industrial Core I", "Medium Industrial Core II",
        "Large Industrial Core I", "Large Industrial Core II",
        "Capital Industrial Core I", "Capital Industrial Core II",
    ],
    "drones": [
        "Mining Drone I", "Mining Drone II", "'Augmented' Mining Drone", "Harvester Mining Drone",
        "'Excavator' Mining Drone", "'Pluto' Mining Drone",
        "Ice Harvesting Drone I", "Ice Harvesting Drone II", "'Augmented' Ice Harvesting Drone",
        "'Excavator' Ice Harvesting Drone", "'Pluto' Ice Harvesting Drone",
    ],
    "skills": [
        "Mining", "Astrogeology", "Mining Upgrades", "Ice Harvesting", "Mining Precision", "Mining Exploitation",
        "Mining Frigate", "Expedition Frigates", "Mining Destroyer", "Mining Barge", "Exhumers",
        "Industrial Command Ships", "Capital Industrial Ships", "Command Destroyers",
        "Mining Foreman", "Mining Director",
        "Drones", "Drone Interfacing", "Mining Drone Operation", "Mining Drone Specialization",
        "Ice Harvesting Drone Operation", "Ice Harvesting Drone Specialization",
    ],
}

TAG_RE = re.compile(r"<[^>]+>")


def load_json_parts(staticdata, pattern):
    merged = None
    for path in sorted(glob.glob(os.path.join(staticdata, pattern))):
        with open(path, encoding="utf-8") as fh:
            part = json.load(fh)
        if merged is None:
            merged = part
        elif isinstance(part, dict):
            merged.update(part)
        else:
            merged.extend(part)
    if merged is None:
        raise SystemExit("no files match %s in %s" % (pattern, staticdata))
    return merged


def english(value):
    if isinstance(value, dict):
        return value.get("en-us") or value.get("en") or ""
    return value or ""


def clean_traits(traits):
    """English traits as plain text: {"role": [...], "<skill header>": [...]}."""
    out = {}
    def bonuses(section):
        return ["%s %s" % (b.get("number", ""), TAG_RE.sub("", b["text"])) for b in section.get("bonuses", [])]
    if "role" in traits:
        out["role"] = bonuses(traits["role"])
    for section in traits.get("skills", []) or []:
        out[TAG_RE.sub("", section.get("header", ""))] = bonuses(section)
    if "misc" in traits:
        out["misc"] = bonuses(traits["misc"])
    return out


def pyfa_commit(pyfa_root):
    try:
        return subprocess.run(["git", "-C", pyfa_root, "log", "-1", "--format=%H %cs"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def extract(pyfa_root):
    staticdata = os.path.join(pyfa_root, "staticdata")
    types = load_json_parts(staticdata, "fsd_built/types.*.json")
    typedogma = load_json_parts(staticdata, "fsd_built/typedogma.*.json")
    attrs = load_json_parts(staticdata, "fsd_built/dogmaattributes.*.json")
    effects = load_json_parts(staticdata, "fsd_built/dogmaeffects.*.json")
    traits = load_json_parts(staticdata, "phobos/traits.*.json")
    metadata = {m["field_name"]: m["field_value"] for m in load_json_parts(staticdata, "phobos/metadata.*.json")}

    attr_name = {int(k): v["name"] for k, v in attrs.items()}
    effect_name = {int(k): v["effectName"] for k, v in effects.items()}
    traits_by_id = {t["typeID"]: t["traits"] for t in traits}
    by_name = {}
    for tid, t in types.items():
        name = english(t.get("typeName"))
        # prefer the published type when names collide
        if name not in by_name or t.get("published"):
            by_name[name] = int(tid)

    version = None
    version_file = os.path.join(pyfa_root, "version.yml")
    if os.path.exists(version_file):
        with open(version_file, encoding="utf-8") as fh:
            version = fh.read().split(":", 1)[-1].strip()

    snapshot = {
        "meta": {
            "source": "Pyfa staticdata",
            "pyfa_version": version,
            "pyfa_commit": pyfa_commit(pyfa_root),
            "client_build": metadata.get("client_build"),
            "dump_time": metadata.get("dump_time"),
        },
        "types": {},
    }
    missing = []
    for category, names in TYPES.items():
        for name in names:
            tid = by_name.get(name)
            if tid is None:
                missing.append(name)
                continue
            t = types[str(tid)]
            dogma = typedogma.get(str(tid), {})
            entry = {
                "category": category,
                "typeID": tid,
                "groupID": t.get("groupID"),
                "published": t.get("published"),
                "volume": t.get("volume"),
                "attributes": {attr_name.get(a["attributeID"], str(a["attributeID"])): a["value"]
                               for a in sorted(dogma.get("dogmaAttributes", []), key=lambda a: a["attributeID"])},
                "effects": sorted(effect_name.get(e["effectID"], str(e["effectID"]))
                                  for e in dogma.get("dogmaEffects", [])),
            }
            if category == "ships" and tid in traits_by_id:
                tr = traits_by_id[tid]
                entry["traits"] = clean_traits(tr.get("en-us") or tr.get("en") or {})
            snapshot["types"][name] = entry
    if missing:
        raise SystemExit("types not found in Pyfa data: %s" % ", ".join(missing))
    return snapshot


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pyfa_root", help="path of a Pyfa checkout (contains staticdata/)")
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "data", "pyfa_snapshot.json"))
    args = parser.parse_args(argv)
    snapshot = extract(args.pyfa_root)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(snapshot, fh, indent=1, ensure_ascii=False, sort_keys=False)
        fh.write("\n")
    meta = snapshot["meta"]
    print("wrote %d types to %s (Pyfa %s, client build %s)"
          % (len(snapshot["types"]), os.path.normpath(args.out), meta["pyfa_version"], meta["client_build"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
