"""Relocate original artwork from the supplied archive and bind it to modern models."""
from hashlib import sha256
import json
from pathlib import Path

CATALOG = json.loads(Path(__file__).with_name("classic-visuals.json").read_bytes())
PNG = b"\x89PNG\r\n\x1a\n"
FALLBACK = {
    "kitten": "cat/cat_tabby", "alien": "creeper/creeper", "nitro": "creeper/creeper",
    "spider": "spider/spider", "spider_baby": "spider/cave_spider", "imp": "zombie/zombie",
    "hellfish": "silverfish/silverfish",
}
SIDES = ("north", "south", "east", "west", "up", "down")


def import_png(files, entries, namespace, kind, ident, path, report, read_json):
    data = files.get(path)
    if not data or not data.startswith(PNG):
        raise ValueError(f"Textura original ausente o dañada: {path}. Usa el archivo original completo de la edición reconocida.")
    relative = f"{kind}/legacy/{ident}"
    target = f"assets/{namespace}/textures/{relative}.png"
    entries[target] = data
    report["texturas_originales"].append({"origen": path, "destino": target, "sha256": sha256(data).hexdigest()})
    if kind != "entity" and path + ".mcmeta" in files:
        try:
            animation = read_json(files[path + ".mcmeta"], path + ".mcmeta")
            if not isinstance(animation, dict):
                raise ValueError("metadatos de animación incompatibles")
            entries[target + ".mcmeta"] = json.dumps(animation, ensure_ascii=False)
        except ValueError as error:
            report["avisos"].append(f"Animación omitida {path}: {error}")
    return f"{namespace}:{relative}"


def bind_models(profile_id, namespace, content, files, entries, report, read_json):
    found = {}
    original = CATALOG["models"].get(profile_id, {})
    for kind in ("item", "block"):
        for entry in content[kind + "s"]:
            ident = entry["id"]
            visual = original.get(ident)
            if not visual:
                continue
            def locate(role):
                name = ident if role == "path" else f"{ident}_{role}"
                return import_png(files, entries, namespace, kind, name, visual[role], report, read_json)
            if texture := locate("path"):
                entry["texture"] = texture
                properties = {"all": texture}
                for face in ("front", "top", "bottom", "lit"):
                    if face in visual:
                        properties[face] = locate(face) or texture
                found[ident] = (properties, visual)
    return found


def _model(textures, details, lit=False):
    texture = textures.get("lit", textures["all"]) if lit else textures["all"]
    material = {"particle": texture, "all": texture, "front": textures.get("front", texture),
                "top": textures.get("top", texture), "bottom": textures.get("bottom", texture)}
    special = any(k in details for k in ("front", "top", "bottom", "uv", "shape", "tint"))
    if not special:
        return {"parent": "minecraft:block/cube_all", "textures": {"all": texture}}
    if details.get("shape") == "duct":
        start, end = [4, 0, 4], [12, 16, 12]
    elif details.get("shape") == "board":
        start, end = [0, 0, 0], [16, 4, 16]
    else:
        start, end = [0, 0, 0], [16, 16, 16]
    faces = {}
    for side in SIDES:
        key = {"north": "front", "up": "top", "down": "bottom"}.get(side, "all")
        face = {"texture": f"#{key}"}
        if "uv" in details:
            face["uv"] = details.get("front_uv", details["uv"]) if side == "north" else details["uv"]
        if "tint" in details:
            face["tintindex"] = 0
        faces[side] = face
    return {"parent": "minecraft:block/block", "textures": material,
            "elements": [{"from": start, "to": end, "faces": faces}]}


def apply_models(namespace, entries, content, found, dump, runtime):
    for entry in content["blocks"]:
        ident = entry["id"]
        if ident not in found:
            continue
        textures, details = found[ident]
        root = f"assets/{namespace}"
        path = f"{root}/models/block/{ident}"
        entries[path + ".json"] = dump(_model(textures, details))
        if "lit" in textures:
            entries[path + "_on.json"] = dump(_model(textures, details, lit=True))
        if details.get("shape") == "duct":
            model = f"{namespace}:item/{ident}"
            entries[f"{root}/models/item/{ident}.json"] = dump({
                "parent": "minecraft:item/generated", "textures": {"layer0": textures["all"]}
            })
            entries[f"{root}/items/{ident}.json"] = dump({"model": {"type": "minecraft:model", "model": model}})
        elif "tint" in details:
            tint = int(details["tint"].removeprefix("#"), 16)
            runtime.setdefault("block_tints", {})[ident] = tint
            entries[f"{root}/items/{ident}.json"] = dump({"model": {"type": "minecraft:model",
                "model": f"{namespace}:block/{ident}", "tints": [{"type": "minecraft:constant",
                    "value": tint}]}})


def add_mobs(profile_id, namespace, files, entries, add_json, runtime, report, copy_assets, read_json, dump):
    specs = CATALOG["mobs"].get(profile_id, [])
    if not specs:
        return
    runtime["mobs"] = []
    translations = {}
    for spec in specs:
        ident = spec["id"]
        kind = spec["kind"]
        skin = None
        if copy_assets:
            skin = import_png(files, entries, namespace, "entity", ident, spec["skin"], report, read_json)
        if skin:
            skin = skin.replace(":", ":textures/") + ".png"
        else:
            skin = f"minecraft:textures/entity/{FALLBACK[kind]}.png"
        declared = {key: value for key, value in spec.items() if key not in ("skin", "name", "drop")}
        runtime["mobs"].append(declared | {"skin": skin, "nether": spec.get("nether", False)})
        report["mobs"].append(f"{namespace}:{ident}")
        egg = ident + "_spawn_egg"
        translated = spec["name"]
        translations[f"entity.{namespace}.{ident}"] = translated
        translations[f"item.{namespace}.{egg}"] = f"{translated} Spawn Egg"
        icon = {"kitten": "cat", "alien": "creeper", "nitro": "creeper", "spider": "spider",
                "spider_baby": "cave_spider", "hellfish": "silverfish", "imp": "pig"}[kind]
        add_json(f"assets/{namespace}/items/{egg}.json", {
            "model": {"type": "minecraft:model", "model": f"minecraft:item/{icon}_spawn_egg"}
        })
        if drop := spec.get("drop"):
            add_json(f"data/{namespace}/loot_table/entities/{ident}.json", {
                "type": "minecraft:entity",
                "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{namespace}:{drop}"}]}],
            })
    language = f"assets/{namespace}/lang/en_us.json"
    if language in entries:
        previous = read_json(entries[language], language)
        entries[language] = dump(translations | previous)
    else:
        add_json(language, translations)
