"""Convert supported Forge content and recipes into an installable Fabric mod."""
import argparse
import io
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import shutil
from tempfile import TemporaryFile
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_DEFLATED
import zlib

from content import CONTENT_KEY, RUNTIME_ID, RUNTIME_VERSION, content_specs, make_content_resources, select_texture
from legacy import read_content, read_recipes
from decompile import recover_sources
from equivalents import vanilla_alias
import meteors
import classics
import visuals
from asset_audit import audit_assets

TARGET = "26.3"
LOADER = "0.20.1"
FABRIC_API = "0.169.0+26.3"
REGISTRY = json.loads(Path(__file__).with_name("minecraft-26.3.json").read_bytes())
VANILLA_TAGS = frozenset(REGISTRY["tags"])
MODERN_TAGS = frozenset({f"minecraft:{tag}" for tag in VANILLA_TAGS} |
                        {f"c:{tag}" for tag in REGISTRY["fabric_tags"]})
SRG_1710 = json.loads(Path(__file__).with_name("srg-1.7.10.json").read_bytes())
SRG_164 = {
    "func_71864_b": "setBlockName", "func_71848_c": "setHardness", "func_71900_a": "setLightLevel",
    "func_71849_a": "setCreativeTab", "func_77655_b": "setUnlocalizedName",
    "func_77625_d": "setMaxStackSize", "func_77637_a": "setCreativeTab",
}
RESERVED = {"minecraft", "java", "fabricloader", "fabric", "fabric-api", RUNTIME_ID}
COOK_TIMES = {"smelting": 200, "blasting": 100, "smoking": 100, "campfire_cooking": 600}
VANILLA_TEXTURES = frozenset(REGISTRY["textures"])
RUNTIME_JAR = Path(__file__).with_name("runtime") / "portcraft-runtime.jar"
MAX_ARCHIVE = 64 * 1024 * 1024
MAX_EXPANDED = 256 * 1024 * 1024
MOD_ID = re.compile(r"[a-z][a-z0-9_-]{1,63}")
RESOURCE = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
TEXTURE = re.compile(r"assets/([A-Za-z0-9_.-]+)/textures/(items|blocks|item|block)/([A-Za-z0-9_./-]+\.png)")
LANG = re.compile(r"(?:assets/)?([a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)*)/langs?/([A-Za-z]{2}_[A-Za-z]{2})\.lang")
LANG_XML = re.compile(r"assets/([a-z0-9_.-]+)/langs?/([A-Za-z]{2}_[A-Za-z]{2})\.xml")


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def valid_path(path):
    return all(part not in {"", ".", ".."} for part in path.split("/"))


def parse_json(contents, description, *, strict=True):
    try:
        def unique_keys(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError(f"Clave repetida: {key}")
                result[key] = value
            return result

        return json.loads(contents, object_pairs_hook=unique_keys, strict=strict)
    except (ValueError, UnicodeError, RecursionError) as error:
        raise ValueError(f"{description}: {error}") from error


def unpack(data, *, wrapped=False):
    if len(data) > MAX_ARCHIVE:
        raise ValueError("El archivo supera el límite de 64 MiB.")
    try:
        with ZipFile(io.BytesIO(data)) as source:
            members = [member for member in source.infolist() if not member.is_dir()]
            if len(members) > 12000 or sum(member.file_size for member in members) > MAX_EXPANDED:
                raise ValueError("El contenido descomprimido supera los límites.")
            files = {}
            for member in members:
                name = member.orig_filename
                if not valid_path(name) or any(char in name for char in ("\\", "\0", ":")):
                    raise ValueError(f"Ruta no válida: {name!r}")
                if name in files:
                    raise ValueError(f"Entrada duplicada: {name}")
                files[name] = source.read(member)
            classes = any(path.endswith((".class", ".java")) for path in files)
            if not classes and not wrapped:
                jars = [path for path in files if path.lower().endswith(".jar")]
                if len(jars) > 1:
                    names = ", ".join(jars[:8])
                    raise ValueError(f"El ZIP contiene varios JAR ({names}). Extrae el mod principal y convierte cada dependencia por separado.")
                if len(jars) == 1:
                    path = jars[0]
                    internal = unpack(files.pop(path), wrapped=True)
                    files = files | internal
            return normalize_resources(files)
    except (BadZipFile, NotImplementedError, RuntimeError, EOFError, zlib.error) as error:
        raise ValueError("El ZIP/JAR está dañado, cifrado o usa una compresión incompatible.") from error


def normalize_resources(files):
    normalized = {}
    for path, content in files.items():
        match = re.fullmatch(r"(?:[^/]+/)*src/main/resources/(assets/.*|mcmod\.info|portcraft\.json)", path)
        name = match[1] if match else path
        if name in normalized and normalized[name] != content:
            raise ValueError(f"Hay varios recursos distintos para {name}.")
        normalized[name] = content
    return normalized


def zip_entry(archive, name, value, compression=ZIP_DEFLATED):
    entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
    archive.writestr(entry, value, compress_type=compression)


def analyze(files):
    metadata = files.get("mcmod.info")
    warnings = []
    mods = []
    if metadata:
        try:
            value = parse_json(metadata.decode("utf-8-sig"), "mcmod.info", strict=False)
            if isinstance(value, dict):
                value = value.get("modList", value.get("modlist", [value]))
            if isinstance(value, list):
                mods = [{key: item[key] for key in ("modid", "name", "version", "mcversion", "parent")
                         if isinstance(item.get(key), str)} for item in value if isinstance(item, dict)]
        except (ValueError, UnicodeError) as error:
            warnings.append(str(error))
    # JVM constant pools and Java sources expose useful API names without executing the mod.
    signals = {
        "biomas": (b"BiomeGenBase", b"BiomeDictionary", b"BiomeManager"),
        "dimensiones": (b"DimensionManager", b"WorldProvider", b"WorldChunkManager"),
        "interfaces y crafteo": (b"GuiContainer", b"ContainerWorkbench", b"IGuiHandler", b"IRecipe"),
        "interfaz de cliente": (b"GuiScreen", b"RenderGameOverlayEvent", b"KeyBinding", b"IOverlayHandler"),
    }
    evidence = {name: [] for name in signals}
    for path, data in files.items():
        if not path.endswith((".class", ".java")):
            continue
        for category, patterns in signals.items():
            if any(token in data for token in patterns) and len(evidence[category]) < 8:
                evidence[category].append(path)
    evidence = {category: paths for category, paths in evidence.items() if paths}
    for category in evidence:
        warnings.append(f"Posible uso de {category}: requiere revisión y adaptación; no se convierte automáticamente.")
    classes = sorted(name for name in files if name.endswith(".class"))
    java = sorted(name for name in files if name.endswith(".java"))
    return {
        "mods": mods, "sistemas_detectados": evidence, "clases": len(classes), "fuentes_java": len(java),
        "texturas": sum(bool(TEXTURE.fullmatch(name)) for name in files),
        "idiomas": sum(bool(LANG.fullmatch(name) or LANG_XML.fullmatch(name)) for name in files),
        "ejemplos_de_codigo": (classes + java)[:12], "avisos": warnings,
        "adaptador": "Falling Meteors 2.14.3" if meteors.recognized(files) else None,
    }


def read_language(value, xml_format):
    if xml_format:
        if len(value) > 1024 * 1024 or re.search(rb"<!ENTITY", value, re.IGNORECASE):
            raise ValueError("XML de idioma incompatible.")
        root = ET.fromstring(value)
        if root.tag != "properties":
            raise ValueError("Se esperaba un archivo XML Java Properties.")
        return [(entry.attrib.get("key", ""), entry.text or "") for entry in root.findall("entry")]
    lines = value.decode("utf-8-sig").splitlines()
    return [tuple(line.split("=", 1)) for line in lines if "=" in line and not line.lstrip().startswith("#")]


def resource_id(value, field, allow_tag=False):
    if isinstance(value, str):
        identifier = value.removeprefix("#") if allow_tag else value
        if RESOURCE.fullmatch(identifier) and valid_path(identifier.split(":", 1)[1]):
            return value
    raise ValueError(f"{field}: se esperaba un ID moderno como minecraft:stick.")


def require_object(value, field):
    if not isinstance(value, dict):
        raise ValueError(f"{field}: se esperaba un objeto JSON.")
    return value


def make_recipe(recipe, aliases, index, mod_id, registered):
    require_object(recipe, f"Receta {index}")
    name = resource_id(f"portcraft:{recipe.get('id', '')}", f"ID de receta {index}").split(":", 1)[1]

    def resolve(value, field, allow_tag=False):
        if isinstance(value, str):
            value = aliases.get(value, value)
        value = resource_id(value, f"{name} · {field}", allow_tag)
        if value.startswith("#minecraft:") and value.split(":", 1)[1] not in VANILLA_TAGS:
            raise ValueError(f"{name}: etiqueta vanilla desconocida en {TARGET}: {value}.")
        if value.startswith("minecraft:") and value.split(":", 1)[1] not in REGISTRY["items"]:
            raise ValueError(f"{name}: objeto vanilla desconocido en {TARGET}: {value}.")
        if value.startswith(mod_id + ":") and value not in registered:
            raise ValueError(f"{name}: declara {value} en items o blocks.")
        return value

    count = recipe.get("count", 1)
    if type(count) is not int or not 1 <= count <= 64:
        raise ValueError(f"{name}: count debe ser un entero entre 1 y 64.")
    result = {"id": resolve(recipe.get("result"), "resultado"), "count": count}
    stack_limit = registered.get(result["id"], 64)
    if result["id"].startswith("minecraft:"):
        stack_limit = REGISTRY["items"][result["id"].split(":", 1)[1]]
    if count > stack_limit:
        raise ValueError(f"{name}: count supera el tamaño de pila de {result['id']}.")
    kind = recipe.get("type")
    if not isinstance(kind, str):
        raise ValueError(f"{name}: type debe indicar un tipo de receta.")
    output = {"result": result, "category": "misc"}
    if kind == "shapeless":
        values = recipe.get("ingredients")
        if not isinstance(values, list) or not 1 <= len(values) <= 9:
            raise ValueError(f"{name}: se necesitan de 1 a 9 ingredientes.")
        output["ingredients"] = [resolve(value, "ingrediente", True) for value in values]
    elif kind == "shaped":
        pattern = recipe.get("pattern")
        key = require_object(recipe.get("key"), f"{name} · key")
        if not isinstance(pattern, list) or not 1 <= len(pattern) <= 3 or not all(
            isinstance(row, str) and 1 <= len(row) <= 3 and len(row) == len(pattern[0]) for row in pattern
        ):
            raise ValueError(f"{name}: pattern debe ser una cuadrícula rectangular de hasta 3 × 3.")
        symbols = set("".join(pattern)) - {" "}
        if not symbols or symbols != set(key):
            raise ValueError(f"{name}: key debe declarar exactamente los símbolos de pattern.")
        output["pattern"] = pattern
        output["key"] = {symbol: resolve(value, "ingrediente", True) for symbol, value in key.items()}
    elif kind in COOK_TIMES or kind == "stonecutting":
        output["ingredient"] = resolve(recipe.get("ingredient"), "ingrediente", True)
        if kind in COOK_TIMES:
            time = recipe.get("cookingtime", COOK_TIMES[kind])
            experience = recipe.get("experience", 0)
            if type(time) is not int or not 1 <= time <= 72000:
                raise ValueError(f"{name}: cookingtime debe ser un entero entre 1 y 72000.")
            if type(experience) not in (int, float) or not 0 <= experience <= 1000:
                raise ValueError(f"{name}: experience debe estar entre 0 y 1000.")
            output.update(cookingtime=time, experience=experience)
        else:
            output.pop("category")
        output["type"] = f"minecraft:{kind}"
        return name, output
    else:
        raise ValueError(f"{name}: tipo de receta desconocido: {kind}.")
    output["type"] = f"minecraft:crafting_{kind}"
    return name, output


def convert(files, config):
    config = require_object(config, "Plan de conversión")
    source_version = config.get("source")
    if source_version not in ("1.6.4", "1.7.10"):
        raise ValueError("source debe ser 1.6.4 o 1.7.10.")
    custom_dependencies = require_object(config.get("depends", {}), "depends")
    for dependency, version in custom_dependencies.items():
        if not MOD_ID.fullmatch(dependency) or dependency in RESERVED:
            raise ValueError(f"Dependencia inválida o reservada: {dependency}.")
        if not isinstance(version, str) or not version.strip():
            raise ValueError(f"Indica una versión para {dependency}.")
    mod_id = config.get("id")
    if not isinstance(mod_id, str) or not MOD_ID.fullmatch(mod_id) or mod_id in RESERVED:
        raise ValueError("El ID debe tener 2–64 caracteres válidos y empezar con una letra minúscula.")
    name = config.get("name", mod_id)
    if not isinstance(name, str) or not name.strip() or len(name) > 100:
        raise ValueError("name debe contener entre 1 y 100 caracteres.")
    if mod_id in custom_dependencies:
        raise ValueError("El mod no puede depender de sí mismo.")
    profile = None
    classic = classics.recognized(files)
    classic_options = None
    if classic is not None and not classic.get("existing") and classic["version"] == source_version:
        content_specs(config)
        if not isinstance(config.get("recipes", []), list):
            raise ValueError("recipes debe ser una lista.")
        config, classic_options = classics.profile_plan(config, classic)
    if source_version == "1.7.10" and meteors.recognized(files):
        content_specs(config)
        if not isinstance(config.get("recipes", []), list):
            raise ValueError("recipes debe ser una lista.")
        config, profile = meteors.profile_plan(config)
    aliases = require_object(config.get("aliases", {}), "aliases")
    for key, value in aliases.items():
        resource_id(value, f"Alias {key}", allow_tag=True)
    configured_content = content_specs(config)
    declared_ids = {entry["id"] for section in configured_content.values() for entry in section}
    import_java = config.get("import_java", False)
    if type(import_java) is not bool:
        raise ValueError("import_java debe ser true o false.")
    report = analyze(files)
    recovered = {"items": [], "blocks": []}
    imported = []
    warnings = []
    inferred_aliases = {}
    if import_java:
        source_code, source_warnings = recover_sources(files)
        warnings.extend(source_warnings)
        report["fuentes_recuperadas"] = len(source_code)
        source_files = files | source_code
        mappings = SRG_1710 if source_version == "1.7.10" else SRG_164
        recovered, inferred_aliases, registry_warnings = read_content(
            source_files, mod_id, declared_ids, aliases, mappings
        )
        warnings.extend(registry_warnings)

    for section in configured_content:
        remaining = 250 - len(configured_content[section])
        extras = recovered[section][remaining:]
        if extras:
            warnings.append(f"{len(extras)} registros de {section} omitidos por el límite de 250.")
            for entry in extras:
                target = f"{mod_id}:{entry['id']}"
                inferred_aliases = {key: value for key, value in inferred_aliases.items() if value != target}
            recovered[section] = recovered[section][:remaining]
    combined_aliases = inferred_aliases | aliases
    content = content_specs({
        section: configured_content[section] + recovered[section] for section in configured_content
    })
    registered = {f"{mod_id}:{entry['id']}": entry["stack"] for section in content.values() for entry in section}

    recipes = config.get("recipes", [])
    if not isinstance(recipes, list) or len(recipes) > 500:
        raise ValueError("recipes debe ser una lista de hasta 500 recetas.")
    if import_java:
        auto_aliases = {}

        def automatic_alias(reference):
            target = combined_aliases.get(reference)
            if target is None and reference.startswith("ore:"):
                target = combined_aliases.get(reference[4:])
            if target is None:
                target = vanilla_alias(reference, REGISTRY["items"], MODERN_TAGS, source_version)
                if target is not None:
                    auto_aliases[reference] = target
            return target

        imported, import_warnings = read_recipes(source_files, automatic_alias, mappings)
        report["aliases_automaticos"] = auto_aliases
        warnings.extend(import_warnings)

    entries = {}
    report.update({"origen": source_version, "destino": TARGET, "fabric_loader": LOADER, "fabric_api": FABRIC_API,
                   "recetas": [], "items": [], "blocks": [], "mobs": [], "texturas_originales": [], "recursos": [], "omitidos": [],
                   "recetas_importadas": 0, "items_importados": len(recovered["items"]),
                   "blocks_importados": len(recovered["blocks"])})
    report["avisos"].extend(dict.fromkeys(warnings))

    for mod in report["mods"]:
        declared = mod.get("mcversion")
        if declared in ("1.6.4", "1.7.10") and declared != source_version:
            report["avisos"].append(f"mcmod.info indica {declared}, pero el plan indica {source_version}.")

    def add(path, data):
        if path in entries:
            raise ValueError(f"Dos entradas producen la misma ruta: {path}")
        entries[path] = data

    lang_keys = require_object(config.get("lang_keys", {}), "lang_keys")
    for old, new in lang_keys.items():
        if not old or not isinstance(new, str) or not new.strip():
            raise ValueError("lang_keys requiere claves de traducción no vacías.")
    copy_assets = config.get("copy_assets", True)
    if type(copy_assets) is not bool:
        raise ValueError("copy_assets debe ser true o false.")

    animations = []
    for path, value in sorted(files.items()):
        texture = TEXTURE.fullmatch(path)
        xml_language = LANG_XML.fullmatch(path)
        language = LANG.fullmatch(path) or xml_language
        if copy_assets and classic_options is None and path.endswith(".png.mcmeta"):
            image = TEXTURE.fullmatch(path.removesuffix(".mcmeta"))
            if image:
                animations.append((path, image.groups(), value))
                continue
        if copy_assets and classic_options is None and texture:
            namespace, folder, relative_path = texture.groups()
            if valid_path(relative_path) and value.startswith(b"\x89PNG\r\n\x1a\n"):
                output = f"assets/{namespace.lower()}/textures/{folder.rstrip('s')}/{relative_path.lower()}"
                add(output, value)
                report["recursos"].append(output)
                report["texturas_originales"].append({"origen": path, "destino": output, "sha256": sha256(value).hexdigest()})
                continue
        if copy_assets and language:
            location, locale = language.groups()
            namespace = location.rsplit("/", 1)[-1].lower()
            try:
                pairs = read_language(value, bool(xml_language))
            except (UnicodeError, ValueError, ET.ParseError) as error:
                report["avisos"].append(f"Idioma omitido {path}: {error}")
            else:
                output = f"assets/{namespace}/lang/{locale.lower()}.json"
                translations = parse_json(entries[output], output) if output in entries else {}
                for key, translation in pairs:
                    target = lang_keys.get(key.strip(), key.strip())
                    if target:
                        if target in translations:
                            report["avisos"].append(f"{path}: clave repetida {target}; se conserva la última traducción.")
                        translations[target] = translation
                if output not in entries:
                    report["recursos"].append(output)
                entries[output] = dump(translations)
                continue
        report["omitidos"].append(path)

    for path, (namespace, folder, relative), raw in animations:
        texture = f"assets/{namespace.lower()}/textures/{folder.rstrip('s')}/{relative.lower()}"
        if texture in entries:
            try:
                animation = require_object(parse_json(raw, path), path)
            except ValueError as error:
                report["avisos"].append(str(error))
            else:
                add(texture + ".mcmeta", dump(animation))
                report["recursos"].append(texture + ".mcmeta")
                continue
        report["omitidos"].append(path)

    for folder in ("item", "block"):
        imported_ids = {entry["id"] for entry in recovered[folder + "s"]}
        for entry in content[folder + "s"]:
            if entry["id"] not in imported_ids or "texture" not in entry:
                continue
            reference = entry["texture"].lower()
            if ":" not in reference:
                # Forge treats an unqualified texture name as vanilla. Older mods also
                # omit their namespace; resolve only when the archive is unambiguous.
                suffix = f"/textures/{folder}/{reference}.png"
                candidates = [path for path in entries if path.startswith("assets/") and path.endswith(suffix)]
                if len(candidates) == 1:
                    reference = candidates[0].split("/")[1] + ":" + reference
                else:
                    reference = "minecraft:" + reference
            entry["texture"] = reference
            try:
                select_texture(entry, folder, entries, VANILLA_TEXTURES, report["avisos"])
            except ValueError as error:
                report["avisos"].append(str(error))
                entry["texture"] = "minecraft:block/stone" if folder == "block" else "minecraft:item/iron_ingot"
                report["avisos"].append(f"{entry['id']}: se aplicó la textura {entry['texture']}.")

    def add_json(path, value):
        add(path, dump(value))

    metadata = {
        "schemaVersion": 1, "id": mod_id, "version": "1.0.0", "name": name,
        "environment": "*", "depends": {
            **custom_dependencies, "minecraft": TARGET, "java": ">=25",
            "fabricloader": f">={LOADER}", "fabric-api": f">={FABRIC_API}",
        },
    }
    if registered or classic_options is not None:
        visual_models = {}
        if classic_options is not None and copy_assets:
            visual_models = visuals.bind_models(
                classic["id"], mod_id, content, files, entries, report, parse_json
            )
        resources = make_content_resources(mod_id, content, entries, add_json, parse_json, report, VANILLA_TEXTURES)
        if profile is not None:
            meteors.resources(mod_id, files, entries, add_json, resources, profile, report, REGISTRY["stairs_variants"], copy_assets)
        if classic_options is not None:
            classics.resources(mod_id, entries, add_json, resources, classic, classic_options, report)
            visuals.apply_models(mod_id, entries, content, visual_models, dump, resources)
        if profile is not None or classic_options is not None:
            profile_id = "meteors" if profile is not None else classic["id"]
            visuals.add_mobs(profile_id, mod_id, files, entries, add_json, resources, report, copy_assets, parse_json, dump)
        restored = {item["origen"] for item in report["texturas_originales"]}
        report["omitidos"] = [path for path in report["omitidos"] if path not in restored and path.removesuffix(".mcmeta") not in restored]
        library_path = "META-INF/jars/portcraft-runtime.jar"
        add(library_path, RUNTIME_JAR.read_bytes())
        metadata["jars"] = [{"file": library_path}]
        content_path = "portcraft-content.json"
        add_json(content_path, resources)
        metadata["custom"] = {CONTENT_KEY: content_path}
        metadata["depends"][RUNTIME_ID] = f">={RUNTIME_VERSION}"

    cooking_inputs = {}

    def emit_recipe(recipe, index, lookup):
        recipe_id, value = make_recipe(recipe, lookup, index, mod_id, registered)
        if classic_options is not None and classic["id"] == "ironbackpacks" and recipe_id in {
            "iron_backpack", "gold_backpack", "diamond_backpack"
        } and value.get("type") == "minecraft:crafting_shaped" and set(value["key"]) == {"B", "I"}:
            # Copy the input backpack's contents and custom name to the upgraded item.
            value = {"type": "minecraft:crafting_transmute", "input": value["key"]["B"],
                     "material": value["key"]["I"], "material_count": 8, "result": value["result"]}
        add_json(f"data/{mod_id}/recipe/{recipe_id}.json", value)
        report["recetas"].append(f"{mod_id}:{recipe_id}")
        kind = value["type"].removeprefix("minecraft:")
        if kind in COOK_TIMES:
            ingredient = value["ingredient"]
            collisions = REGISTRY["cooking_inputs"].get(kind, {}).get(ingredient, [])
            previous = cooking_inputs.get((kind, ingredient))
            if collisions or previous:
                conflicting = ", ".join([*collisions, *([previous] if previous else [])])
                report["avisos"].append(
                    f"{recipe_id}: {ingredient} también se usa en {conflicting}. "
                    "Una de las recetas puede tener prioridad durante la cocción."
                )
            cooking_inputs[kind, ingredient] = f"{mod_id}:{recipe_id}"

    for index, recipe in enumerate(recipes, 1):
        emit_recipe(recipe, index, combined_aliases)
    for index, recipe in enumerate(imported, 1):
        if len(report["recetas"]) >= 500:
            report["avisos"].append("Se alcanzó el límite de 500 recetas en el JAR.")
            break
        try:
            emit_recipe(recipe, index, {})
        except ValueError as error:
            report["avisos"].append(f"Receta importada {recipe['id']} omitida: {error}")
        else:
            report["recetas_importadas"] += 1
    if not registered and not report["recetas"] and classic_options is None:
        details = " ".join(report["avisos"][:5])
        raise ValueError(f"Se necesita al menos una receta, un objeto o un bloque convertible. {details}".rstrip())
    if report["recetas"]:
        add_json(f"data/{mod_id}/advancement/portcraft_unlock.json", {
            "criteria": {"inventory": {"trigger": "minecraft:inventory_changed"}},
            "rewards": {"recipes": report["recetas"]},
        })

    asset_check = audit_assets(entries, mod_id)
    report["validacion_visual"] = asset_check
    if asset_check["faltantes"]:
        missing = asset_check["faltantes"][0]
        raise ValueError(f"El modelo {missing['modelo']} referencia la textura ausente {missing['textura']}.")
    if asset_check["referencias_minecraft"]:
        report["avisos"].append(
            f"Hay {len(asset_check['referencias_minecraft'])} referencias a texturas de Minecraft en modelos; "
            "revisa validacion_visual para distinguir sustituciones y materiales originales vanilla."
        )
    if not copy_assets:
        report["avisos"].append("Se generó sin recursos originales: las texturas y pieles usan sustituciones.")
    add_json("fabric.mod.json", metadata)
    if profile is None and classic_options is None and (report["clases"] or report["fuentes_java"]):
        report["avisos"].append("Solo se trasladan los registros y recetas reconocidos; el resto del código requiere adaptación.")
    add("portcraft-report.json", dump(report))
    result = io.BytesIO()
    with ZipFile(result, "w", ZIP_DEFLATED) as archive:
        for path, content in sorted(entries.items()):
            zip_entry(archive, path, content)
    return mod_id, result.getvalue(), report


def main():
    parser = argparse.ArgumentParser(description="PortCraft · Forge antiguo → Fabric 26.3")
    commands = parser.add_subparsers(dest="action", required=True)
    scan = commands.add_parser("analizar")
    scan.add_argument("archivo", type=Path)
    build = commands.add_parser("convertir")
    build.add_argument("archivo", type=Path)
    build.add_argument("plan", type=Path)
    build.add_argument("salida", type=Path)
    auto = commands.add_parser("auto", help="Inferir el plan y generar un JAR")
    auto.add_argument("archivo", type=Path)
    auto.add_argument("salida", type=Path)
    auto.add_argument("--origen", choices=("1.6.4", "1.7.10"))
    auto.add_argument("--plan", type=Path)
    lot = commands.add_parser("lote", help="Convertir todos los ZIP/JAR de una carpeta")
    lot.add_argument("carpeta", type=Path)
    lot.add_argument("salida", type=Path)
    lot.add_argument("--origen", choices=("1.6.4", "1.7.10"))
    lot.add_argument("--planes", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "lote":
            from automation import convert_directory

            if args.salida.exists():
                raise FileExistsError(f"Ya existe {args.salida}.")
            with TemporaryFile() as temporary:
                report = convert_directory(args.carpeta, temporary, args.origen, args.planes)
                temporary.seek(0)
                with args.salida.open("xb") as output:
                    shutil.copyfileobj(temporary, output)
            print(dump(report), end="")
            parser.exit(0 if report["convertidos"] == report["procesados"] else 2)
        if args.action == "auto":
            from automation import auto_convert

            override = parse_json(args.plan.read_bytes(), "Plan") if args.plan else None
            with args.archivo.open("rb") as source:
                jar, report, _, _ = auto_convert(source.read(MAX_ARCHIVE + 1), args.archivo.name, args.origen, override)
            with args.salida.open("xb") as output:
                output.write(jar)
            print(dump(report), end="")
            return
        with args.archivo.open("rb") as source:
            files = unpack(source.read(MAX_ARCHIVE + 1))
        if args.action == "analizar":
            report = analyze(files)
        else:
            _, jar, report = convert(files, parse_json(args.plan.read_bytes(), "Plan"))
            with args.salida.open("xb") as output:
                output.write(jar)
        print(dump(report), end="")
    except (OSError, ValueError) as error:
        parser.exit(1, f"PortCraft: {error}\n")


if __name__ == "__main__":
    main()
