"""Compatibility profiles verified against selected historical releases."""
from hashlib import sha256
import json
from pathlib import Path

CATALOG = json.loads(Path(__file__).with_name("classic-catalog.json").read_bytes())
PROFILE_BY_SIGNATURE = {entry["signature"]: entry for entry in CATALOG}
_LIMIT = 3000


def recognized(files):
    classes = [path for path in files if path.endswith(".class")]
    if not classes or len(classes) > _LIMIT:
        return None
    digest = sha256()
    for path in sorted(classes):
        digest.update(path.encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256(files[path]).digest())
    return PROFILE_BY_SIGNATURE.get(digest.hexdigest())


def profile_plan(config, profile):
    namespace = config["id"]

    def rebase(value):
        if isinstance(value, str):
            return value.replace("classic_port:", f"{namespace}:")
        if isinstance(value, list):
            return [rebase(item) for item in value]
        if isinstance(value, dict):
            return {key: rebase(item) for key, item in value.items()}
        return value

    plan = dict(config, import_java=False, copy_assets=config.get("copy_assets", True))
    extras = {}
    for section in ("items", "blocks"):
        definitions = {}
        for original in profile[section]:
            base = {}
            options = {}
            for key, value in original.items():
                (options if key.startswith("classic_") or key == "nutrition" else base)[key] = value
            definitions[base["id"]] = base
            extras[base["id"]] = options
        for item in config.get(section, []):
            definitions[item["id"]] = definitions.get(item["id"], {}) | item
        plan[section] = list(definitions.values())
    plan["recipes"] = rebase(profile["recipes"]) + config.get("recipes", [])
    return plan, extras


def resources(namespace, entries, add_json, runtime, profile, extras, report):
    runtime["classic"] = {"features": profile["features"], "ores": profile["ores"]}
    report.update(adaptador=profile["title"], cobertura="adaptación parcial", origen_oficial=profile["url"],
                  funciones=profile["function"], pendientes=profile["limits"])
    for entry in runtime["items"] + runtime["blocks"]:
        entry.update(extras.get(entry["id"], {}))
    for entry in runtime["blocks"]:
        identifier = entry["id"]
        behavior = entry.get("classic_behavior")
        base = f"assets/{namespace}"
        state_path = f"{base}/blockstates/{identifier}.json"
        model_path = f"{base}/models/block/{identifier}"
        model = f"{namespace}:block/{identifier}"
        if behavior == "camouflage":
            del entries[state_path]
            variants = {"cover=0": {"model": model}}
            for index, texture in enumerate(("oak_planks", "cobblestone", "stone_bricks", "iron_block"), 1):
                name = f"{model}_cover_{index}"
                add_json(f"{model_path}_cover_{index}.json", {
                    "parent": "minecraft:block/cube_all", "textures": {"all": f"minecraft:block/{texture}"}
                })
                variants[f"cover={index}"] = {"model": name}
            add_json(state_path, {"variants": variants})
        elif behavior == "player_plate":
            del entries[state_path]
            del entries[model_path + ".json"]
            for suffix, parent in (("", "pressure_plate_up"), ("_down", "pressure_plate_down")):
                add_json(model_path + suffix + ".json", {
                    "parent": f"minecraft:block/{parent}", "textures": {"texture": "minecraft:block/obsidian"}
                })
            add_json(state_path, {"variants": {"powered=false": {"model": model},
                                               "powered=true": {"model": model + "_down"}}})
        elif behavior == "colored_lamp":
            del entries[state_path]
            color = identifier.split("_", 1)[0]
            add_json(model_path + "_on.json", {
                "parent": "minecraft:block/cube_all",
                "textures": {"all": f"minecraft:block/{color}_stained_glass"}
            })
            add_json(state_path, {"variants": {"lit=false": {"model": model}, "lit=true": {"model": model + "_on"}}})
        elif identifier == "bridge_segment":
            path = f"data/{namespace}/loot_table/blocks/{identifier}.json"
            del entries[path]
            add_json(path, {"type": "minecraft:block", "pools": []})

    for ore in profile["ores"]:
        identifier = ore["id"]
        full_id = f"{namespace}:{identifier}"
        replace = {"predicate_type": "minecraft:block_match", "block": "minecraft:netherrack"} if ore["nether"] else {
            "predicate_type": "minecraft:tag_match", "tag": "minecraft:stone_ore_replaceables"
        }
        add_json(f"data/{namespace}/worldgen/feature/{identifier}.json", {
            "type": "minecraft:ore", "size": ore["vein"], "discard_chance_on_air_exposure": 0,
            "targets": [{"state": full_id, "target": replace}],
        })
        add_json(f"data/{namespace}/worldgen/placed_feature/{identifier}.json", {
            "feature": full_id, "placement": [
                {"type": "minecraft:count", "count": ore["count"]},
                {"type": "minecraft:in_square"},
                {"type": "minecraft:height_range", "height": {
                    "type": "minecraft:uniform", "min_inclusive": {"absolute": ore["min_y"]},
                    "max_inclusive": {"absolute": ore["max_y"]},
                }},
                {"type": "minecraft:biome"},
            ],
        })
    if profile["ores"]:
        tag_path = "data/c/tags/block/ores.json"
        add_json(tag_path, {"replace": False, "values": [f"{namespace}:{item['id']}" for item in profile["ores"]]})

    report["avisos"].extend([f"Implementado: {profile['function']}", f"Pendiente: {profile['limits']}",
                              "Consulta texturas_originales para ver los recursos copiados desde el archivo de origen."])
