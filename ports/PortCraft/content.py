"""Validate declarative registrations and emit the matching Minecraft resources."""
import re

ENTRY_ID = re.compile(r"[a-z0-9_][a-z0-9_.-]{0,79}")
TEXTURE_ID = re.compile(r"([a-z0-9_.-]+):([a-z0-9_./-]+)")
RUNTIME_ID = "portcraft_runtime"
RUNTIME_VERSION = "1.3.0"
CONTENT_KEY = "portcraft:content_v1"
SOUNDS = ("stone", "metal", "wood", "sand", "wool")
TOOLS = ("axe", "hoe", "pickaxe", "shovel")
NUMERIC = {
    "stack": (1, 64, 64, (int,)),
    "hardness": (0, 1000, 2, (int, float)),
    "resistance": (0, 3600000, 6, (int, float)),
    "light": (0, 15, 0, (int,)),
}


def content_specs(config):
    content = {}
    seen = set()
    for section in ("items", "blocks"):
        values = config.get(section, [])
        if not isinstance(values, list) or len(values) > 250:
            raise ValueError(f"{section}: se esperaba una lista de hasta 250 registros.")
        content[section] = []
        for raw in values:
            if not isinstance(raw, dict):
                raise ValueError(f"{section}: se esperaba un objeto por registro.")
            entry_id = raw.get("id")
            if not isinstance(entry_id, str) or not ENTRY_ID.fullmatch(entry_id):
                raise ValueError(f"{section}: cada id debe ser un nombre simple en minúsculas.")
            if entry_id in seen:
                raise ValueError(f"Registro de contenido duplicado: {entry_id}.")
            seen.add(entry_id)

            numbers = ("stack",) if section == "items" else tuple(NUMERIC)
            allowed = {"id", "name", "texture", "legacy_lang", *numbers}
            if section == "blocks":
                allowed.update(("sound", "requires_tool", "mineable"))
            unknown = sorted(set(raw) - allowed)
            if unknown:
                raise ValueError(f"{entry_id}: propiedad desconocida: {unknown[0]}.")

            entry = {"id": entry_id}
            for key in numbers:
                low, high, default, types = NUMERIC[key]
                value = raw.get(key, default)
                if type(value) not in types or not low <= value <= high:
                    raise ValueError(f"{entry_id}: {key} debe estar entre {low} y {high}.")
                entry[key] = value

            for field in ("name", "texture", "legacy_lang"):
                if field in raw:
                    value = raw[field]
                    if not isinstance(value, str) or not value.strip() or len(value) > 160:
                        raise ValueError(f"{entry_id}: {field} debe contener entre 1 y 160 caracteres.")
                    entry[field] = value

            if section == "blocks":
                sound = raw.get("sound", "stone")
                tool = raw.get("mineable")
                requires_tool = raw.get("requires_tool", False)
                if sound not in SOUNDS:
                    raise ValueError(f"{entry_id}: sound debe ser uno de {', '.join(SOUNDS)}.")
                if tool is not None and tool not in TOOLS:
                    raise ValueError(f"{entry_id}: mineable debe ser uno de {', '.join(TOOLS)}.")
                if type(requires_tool) is not bool or requires_tool and not tool:
                    raise ValueError(f"{entry_id}: requires_tool debe ser booleano y requiere mineable al activarlo.")
                entry.update(sound=sound, mineable=tool, requires_tool=requires_tool)
            content[section].append(entry)
    return content


def make_content_resources(mod_id, content, entries, add_json, read_json, report, vanilla_textures):
    runtime = {"items": [], "blocks": []}
    translations = {}
    mining_tags = {}
    original_languages = {
        path: read_json(data, path)
        for path, data in entries.items()
        if path.startswith("assets/") and "/lang/" in path and path.endswith(".json")
    }
    for folder in ("item", "block"):
        section = folder + "s"
        for entry in content[section]:
            entry_id = entry["id"]
            full_id = f"{mod_id}:{entry_id}"
            model = f"{mod_id}:{folder}/{entry_id}"
            namespace_path = f"assets/{mod_id}"
            texture = select_texture(entry, folder, entries, vanilla_textures, report["avisos"])
            if folder == "block":
                add_json(f"{namespace_path}/blockstates/{entry_id}.json", {"variants": {"": {"model": model}}})
                descriptor = {"parent": "minecraft:block/cube_all", "textures": {"all": texture}}
                add_json(f"data/{mod_id}/loot_table/blocks/{entry_id}.json", {
                    "type": "minecraft:block",
                    "pools": [{
                        "rolls": 1, "condition": {"type": "minecraft:survives_explosion"},
                        "entries": [{"type": "minecraft:item", "name": full_id}],
                    }],
                    "random_sequence": f"{mod_id}:blocks/{entry_id}",
                })
                tool = entry.get("mineable")
                if tool:
                    mining_tags.setdefault(tool, []).append(full_id)
            else:
                descriptor = {"parent": "minecraft:item/generated", "textures": {"layer0": texture}}
            add_json(f"{namespace_path}/models/{folder}/{entry_id}.json", descriptor)
            add_json(f"{namespace_path}/items/{entry_id}.json", {"model": {"type": "minecraft:model", "model": model}})

            modern_key = f"{folder}.{mod_id}.{entry_id}"
            old_key = entry.get("legacy_lang", f"{'tile' if folder == 'block' else 'item'}.{entry_id}.name")
            for path, language in original_languages.items():
                if old_key in language:
                    locale = path.rsplit("/", 1)[1]
                    modern_path = f"{namespace_path}/lang/{locale}"
                    translations.setdefault(modern_path, {}).setdefault(modern_key, language[old_key])
            locale = f"{namespace_path}/lang/en_us.json"
            translations.setdefault(locale, {}).setdefault(
                modern_key, entry.get("name", entry_id.replace("_", " ").title())
            )
            runtime[section].append({
                key: value for key, value in entry.items()
                if key in ("id", "stack", "hardness", "resistance", "sound", "light", "requires_tool")
            })
            report[section].append(full_id)

    for path, language in translations.items():
        if path in original_languages:
            language = language | original_languages[path]
            del entries[path]
        add_json(path, language)
    for tool, ids in mining_tags.items():
        add_json(f"data/minecraft/tags/block/mineable/{tool}.json", {"replace": False, "values": ids})
    return runtime


def select_texture(entry, folder, entries, vanilla_textures, warnings):
    entry_id = entry["id"]
    reference = entry.get("texture")
    if reference:
        match = TEXTURE_ID.fullmatch(reference)
        if not match or any(part in {"", ".", ".."} for part in match[2].split("/")):
            raise ValueError(f"{entry_id}: texture debe indicar un namespace y una ruta de textura.")
        namespace, path = match.groups()
        if not path.startswith(("item/", "block/")):
            path = f"{folder}/{path}"
        if f"assets/{namespace}/textures/{path}.png" in entries or (
            namespace == "minecraft" and path in vanilla_textures
        ):
            return f"{namespace}:{path}"
        raise ValueError(f"{entry_id}: no se encuentra la textura {namespace}:{path}.")
    suffix = f"/textures/{folder}/{entry_id}.png"
    candidates = [path for path in entries if path.startswith("assets/") and path.endswith(suffix)]
    if len(candidates) == 1:
        return f"{candidates[0].split('/')[1]}:{folder}/{entry_id}"
    if candidates:
        raise ValueError(f"{entry_id}: hay varias texturas posibles; indica texture en el plan.")
    fallback = "minecraft:block/stone" if folder == "block" else "minecraft:item/iron_ingot"
    warnings.append(f"{entry_id}: usa la textura {fallback} porque falta la original.")
    return fallback
