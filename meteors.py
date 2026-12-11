"""Modern adapter for the registry and gameplay of Falling Meteors 2.14.3."""
from hashlib import sha256
import json
from pathlib import Path

SIGNATURE = "8d959af52abf1179089bdb9f5855ba3efececb14191af555397210d3be84cc33"
CLASSES = ("MeteorBlocks", "MeteorItems", "HandlerRecipe")

# (legacy field, modern ID, legacy translation/icon, optional modern behavior)
MATERIALS = (
    ("itemMeteorChips", "meteor_chip", "MeteorChips", {}),
    ("itemRedMeteorGem", "red_meteor_gem", "RedMeteorGem", {}),
    ("itemFrezaCrystal", "frezarite_crystal", "FrezariteCrystal", {}),
    ("itemKreknoChip", "kreknorite_chip", "KreknoriteChip", {"fuel": True}),
    ("MeteoriteIngot", "meteorite_ingot", "MeteoriteIngot", {}),
    ("FrozenIron", "frozen_iron", "FrozenIron", {}),
    ("KreknoriteIngot", "kreknorite_ingot", "KreknoriteIngot", {}),
    ("itemVanillaIceCream", "vanilla_ice_cream", "VanillaIceCream", {"nutrition": 4}),
    ("itemChocolateIceCream", "chocolate_ice_cream", "ChocolateIceCream", {"nutrition": 6}),
    ("itemMeteorCrashDetector", "crash_detector", "MeteorDetectorCrash", {"device": "crash"}),
    ("itemMeteorProximityDetector", "proximity_detector", "MeteorDetectorProximity", {"device": "proximity"}),
    ("itemMeteorTimeDetector", "time_detector", "MeteorDetectorTime", {"device": "time"}),
)
# (legacy field, modern ID, legacy translation, texture, hardness, resistance, light, behavior, loot)
BLOCKS = (
    ("blockMeteorOre", "meteorite_ore", "MeteorOre", "MeteorOre", 10, 200, 0, "", "meteor_chip"),
    ("blockMeteor", "fallen_meteor", "Meteor", "Meteor_Hot", 10, 200, 7, "meteor", "meteor_chip"),
    ("blockRareMeteor", "rare_fallen_meteor", "MeteorRare", "Meteor_Hot_Rare", 10, 200, 7, "meteor", "red_meteor_gem"),
    ("blockMeteorShield", "meteor_shield", "MeteorShield", "Meteor", 2.5, 6, 7, "shield", ""),
    ("torchMeteorShieldActive", "shield_tester", "ProtectedLandTesterActive", "ProtectedLandTesterActive", 0, 0, 7, "tester", ""),
    ("torchMeteorShieldIdle", "shield_tester_idle", "ProtectedLandTester", "ProtectedLandTester", 0, 0, 0, "tester", ""),
    ("blockFrezarite", "fallen_frezarite", "Frezarite", "Frezarite", 8.5, 150, 3, "meteor", "frezarite_crystal"),
    ("blockKreknorite", "fallen_kreknorite", "Kreknorite", "Kreknorite", 11, 350, 10, "meteor", "kreknorite_chip"),
    ("blockMeteorTimer", "meteor_timer", "MeteorTimer", "MeteorTimer", 0, 0, 0, "timer", ""),
    ("blockRedMeteorGem", "red_meteor_gem_block", "blockRedGem", "blockRedGem", 5, 10, 0, "", ""),
    ("blockFreezer", "freezer", "freezingMachine", "Freezer_Side", 3.5, 6, 0, "freezer", ""),
    ("blockFrezariteOre", "frezarite_ore", "FrezariteOre", "frezarite_ore", 10, 200, 0, "", "frezarite_crystal"),
)
SUMMONERS = (
    ("", "summoner", "random", "summoner"), ("@1", "summoner_meteorite", "meteorite", "sum_met"),
    ("@2", "summoner_frezarite", "frezarite", "sum_frez"), ("@3", "summoner_kreknorite", "kreknorite", "sum_krek"),
    ("@4", "summoner_unknown", "unknown", "sum_unk"), ("@5", "summoner_kitty", "kitty", "sum_kitty"),
)
STAIR_WORDS = ("", "Two", "Three", "Four")


def recognized(files):
    pieces = [files.get(f"net/meteor/common/{name}.class") for name in CLASSES]
    return all(pieces) and sha256(b"".join(pieces)).hexdigest() == SIGNATURE


def definitions(namespace):
    items, blocks, aliases, extras = [], [], {}, {}

    def alias(owner, field, target):
        aliases[f"{owner}.{field}"] = f"{namespace}:{target}"
        aliases[f"net.meteor.common.{owner}.{field}"] = f"{namespace}:{target}"

    def item(field, entry, name, texture, behavior, stack=64):
        alias("MeteorItems", field, entry)
        items.append({"id": entry, "legacy_lang": f"item.{name}.name",
                      "texture": f"meteors:item/{texture.lower()}", "stack": stack})
        extras[entry] = behavior

    def block(field, entry, name, texture, hardness, resistance, light, behavior, drop):
        alias("MeteorBlocks", field, entry)
        blocks.append({"id": entry, "legacy_lang": f"tile.{name}.name", "texture": texture, "hardness": hardness,
                       "resistance": resistance, "light": light, "mineable": "pickaxe",
                       "requires_tool": bool(drop)})
        extras[entry] = {"device": behavior, "drop": drop}

    for field, entry, icon, behavior in MATERIALS:
        item(field, entry, icon, icon, behavior, stack=1 if "device" in behavior else 64)

    for family in ("Meteorite", "Frezarite", "Kreknorite"):
        types = ("Helmet", "Body", "Legs", "Boots")
        for slot, part, suffix in zip(("helmet", "chestplate", "leggings", "boots"), types,
                                      ("Helmet", "Chest", "Legs", "Boots")):
            item(family + part, f"{family.lower()}_{slot}", family + suffix, family + suffix,
                 {"armor": slot, "material": family.lower()}, stack=1)
        parts = ("Sword",) if family == "Kreknorite" else ("Sword", "Pickaxe", "Axe", "Spade", "Hoe")
        for part in parts:
            kind = "shovel" if part == "Spade" else part.lower()
            item(family + part, f"{family.lower()}_{kind}", family + part, family + part,
                 {"tool": kind, "material": family.lower()}, stack=1)

    for suffix, entry, variant, icon in SUMMONERS:
        item("itemMeteorSummoner" + suffix, entry, "MeteorSummoner." + variant, icon,
             {"device": "summoner_" + variant}, stack=1)
    alias("MeteorItems", "itemMeteorSummoner@0", "summoner")

    for field, entry, name, icon, hardness, resistance, light, behavior, drop in BLOCKS:
        block(field, entry, name, f"meteors:block/{icon.lower()}", hardness, resistance, light, behavior, drop)
    for index, (entry, icon) in enumerate((("meteorite_block", "meteorite_block"), ("frozen_iron_block", "frezarite_block"),
                                          ("kreknorite_block", "kreknorite_block"))):
        block(f"blockDecorator@{index}", entry, f"meteorDecor.{index}", f"meteors:block/{icon}", 5, 10, 0, "", "")
    alias("MeteorBlocks", "blockDecorator", "meteorite_block")
    for stairs in (False, True):
        for tier, word in enumerate(STAIR_WORDS, 1):
            entry = f"slippery_{'stairs' if stairs else 'ice'}_{tier}"
            block(("blockSlipperyStairs" if stairs else "blockSlippery") + word,
                  entry, entry, "minecraft:block/packed_ice", 1, 3, 0, "", "")
            extras[entry].update(friction=(0.98, 1.03, 1.07, 1.10)[tier - 1], stairs=stairs)
    return items, blocks, aliases, extras


def profile_plan(config):
    namespace = config["id"]
    items, blocks, _, extras = definitions(namespace)
    if config.get("copy_assets") is False:
        for entry in items:
            entry["texture"] = "minecraft:item/iron_ingot"
        for entry in blocks:
            if not entry["texture"].startswith("minecraft:"):
                entry["texture"] = "minecraft:block/stone"
    plan = dict(config)
    for category, defaults in (("items", items), ("blocks", blocks)):
        entries = {item["id"]: item for item in defaults}
        for item in config.get(category, []):
            entries[item["id"]] = entries.get(item["id"], {}) | item
        plan[category] = list(entries.values())
    recipes = json.loads(Path(__file__).with_name("meteors-recipes.json").read_bytes().replace(
        b"portcraft_meteors:", namespace.encode() + b":"
    ))
    stairs = [{"id": f"slippery_stairs_{tier}", "type": "stonecutting",
               "ingredient": f"{namespace}:slippery_ice_{tier}",
               "result": f"{namespace}:slippery_stairs_{tier}"} for tier in range(1, 5)]
    plan["recipes"] = recipes + stairs + config.get("recipes", [])
    plan["import_java"] = False
    return plan, extras


def resources(namespace, files, entries, add_json, runtime, extras, report, stairs_template, copy_assets=True):
    runtime["adapter"] = "falling_meteors_2143"
    report["adaptador"] = "Falling Meteors 2.14.3"
    report["cobertura"] = "adaptación parcial"
    add_json(f"data/{namespace}/context_int_provider/cooking/kreknorite_time.json", 3300)
    for entry in runtime["items"] + runtime["blocks"]:
        entry.update(extras.get(entry["id"], {}))
    for family in ("meteorite", "frezarite", "kreknorite"):
        layers = {}
        for layer, number in (("humanoid", 1), ("humanoid_leggings", 2)):
            legacy = f"assets/meteors/textures/armor/{family.capitalize()}Armor_{number}.png"
            value = files.get(legacy) if copy_assets else None
            if value:
                name = f"assets/{namespace}/textures/entity/equipment/{layer}/{family}.png"
                entries[name] = value
                report["texturas_originales"].append({"origen": legacy, "destino": name, "sha256": sha256(value).hexdigest()})
                layers[layer] = [{"texture": f"{namespace}:{family}"}]
                if legacy in report["omitidos"]:
                    report["omitidos"].remove(legacy)
            else:
                layers[layer] = [{"texture": "minecraft:iron"}]
        add_json(f"assets/{namespace}/equipment/{family}.json", {"layers": layers})
    for block in runtime["blocks"]:
        entry = block["id"]
        drop = block.get("drop")
        if drop:
            path = f"data/{namespace}/loot_table/blocks/{entry}.json"
            del entries[path]
            add_json(path, {"type": "minecraft:block", "pools": [{
                "rolls": 1, "condition": {"type": "minecraft:survives_explosion"},
                "entries": [{"type": "minecraft:item", "name": f"{namespace}:{drop}"}],
            }], "random_sequence": f"{namespace}:blocks/{entry}"})
        if block.get("stairs"):
            path = f"assets/{namespace}/blockstates/{entry}.json"
            del entries[path]
            model_id = f"{namespace}:block/{entry}"
            variants = {
                key: value | {"model": value["model"].replace("minecraft:block/stone_stairs", model_id)}
                for key, value in stairs_template.items()
            }
            add_json(path, {"variants": variants})
            base = f"assets/{namespace}/models/block/{entry}"
            del entries[base + ".json"]
            for suffix, parent in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
                add_json(base + suffix + ".json", {
                    "parent": f"minecraft:block/{parent}",
                    "textures": dict.fromkeys(("bottom", "top", "side"), "minecraft:block/packed_ice"),
                })
    for material, repair in (("meteorite", "meteorite_ingot"), ("frezarite", "frozen_iron"),
                             ("kreknorite", "kreknorite_ingot")):
        add_json(f"data/{namespace}/tags/item/{material}_repair.json", {"values": [f"{namespace}:{repair}"]})
    report["avisos"].extend([
        "Adaptación funcional: caídas e impactos, escudo, detectores, temporizador, congelador, alimentos, equipo y superficies resbaladizas.",
        "El congelador funciona al usar materiales sobre el bloque y el escudo actúa dentro de 24 bloques. El fragmento de kreknorita se usa como combustible. Las interfaces y las mejoras del escudo antiguas requieren adaptación adicional.",
        "El cometa Kitty y el Alien Creeper tienen tipos propios y se generan al impactar sus meteoritos. Usan animación base de Minecraft, con las pieles originales cuando se copian los recursos. Quedan pendientes algunos efectos y encantamientos del equipo y las opciones y logros de Forge.",
    ])
