"""Derive reviewable plans and run repeated, isolated conversions."""
from pathlib import Path
import classics
import re
from zipfile import ZipFile, ZIP_STORED

from portcraft import MAX_ARCHIVE, RESERVED, TARGET, analyze, convert, dump, parse_json, require_object, unpack, zip_entry

SOURCE_VERSIONS = ("1.6.4", "1.7.10")
ARCHIVE_SUFFIXES = {".zip", ".jar"}


def automatic_plan(files, filename, fallback=None, override=None):
    metadata = analyze(files)["mods"]
    embedded = files.get("portcraft.json")
    supplied = {} if embedded is None else require_object(parse_json(embedded, "portcraft.json"), "portcraft.json")
    if override is not None:
        override = require_object(override, "Plan externo")
        supplied = supplied | override
    profile = classics.recognized(files)
    if profile:
        supplied = {"id": profile["id"], "source": profile["version"], "name": profile["title"]} | supplied
    declared = metadata[0] if metadata else {}
    if len({mod.get("modid") for mod in metadata if mod.get("modid")}) > 1 and "id" not in supplied:
        # Forge archives frequently declare compatibility children alongside one main mod.
        # Never guess when there are multiple independent candidates.
        main = [mod for mod in metadata if mod.get("modid") and not mod.get("parent")
                and "|" not in mod["modid"]]
        if len(main) != 1:
            raise ValueError("El archivo declara varios mods. Selecciona el ID en portcraft.json o en un plan explícito.")
        declared = main[0]

    declared_version = str(declared.get("mcversion") or "").strip()
    version = supplied.get("source", declared_version or fallback)
    if version not in SOURCE_VERSIONS:
        raise ValueError(f"Versión de origen sin resolver ({version or 'ausente'}). Indica 1.6.4 o 1.7.10 en el plan.")

    raw_id = declared.get("modid") or Path(filename).stem
    auto_id = re.sub(r"[^a-z0-9_-]+", "_", raw_id.lower()).strip("_-")
    if not re.match(r"[a-z]", auto_id) or len(auto_id) < 2 or auto_id in RESERVED:
        auto_id = "port_" + auto_id
    plan = {
        "source": version, "id": auto_id[:64],
        "name": (declared.get("name") or raw_id)[:100], "import_java": True,
        "aliases": {}, "recipes": [],
    }
    return plan | supplied


def auto_convert(data, filename, fallback=None, override=None):
    files = unpack(data)
    plan = automatic_plan(files, filename, fallback, override)
    mod_id, jar, report = convert(files, plan)
    summary = {
        "mod": mod_id, "origen": plan["source"], "archivo_jar": f"{mod_id}-{TARGET}.jar",
        "items": len(report["items"]), "blocks": len(report["blocks"]), "recetas": len(report["recetas"]),
        "mobs": len(report["mobs"]), "texturas_originales": len(report["texturas_originales"]),
        "avisos": len(report["avisos"]), "fuentes_recuperadas": report.get("fuentes_recuperadas", 0),
    }
    if report.get("adaptador"):
        summary.update(adaptador=report["adaptador"], cobertura=report["cobertura"])
    return jar, report, plan, summary


def convert_directory(directory, output, fallback=None, plans=None):
    if not directory.is_dir():
        raise ValueError("La entrada debe ser una carpeta con ZIP o JAR.")
    paths = sorted(path for path in directory.iterdir() if path.is_file() and path.suffix.lower() in ARCHIVE_SUFFIXES)
    if not paths:
        raise ValueError("La carpeta no contiene ZIP ni JAR.")
    if plans is not None and not plans.is_dir():
        raise ValueError("La carpeta de planes no existe.")
    summaries = []
    seen = set()
    with ZipFile(output, "w") as archive:
        for index, path in enumerate(paths, 1):
            summary = {"entrada": path.name}
            try:
                archive_path = plans / f"{path.name}.json" if plans is not None else None
                override = None
                if archive_path is not None and archive_path.is_file():
                    override = parse_json(archive_path.read_bytes(), archive_path.name)
                with path.open("rb") as source:
                    data = source.read(MAX_ARCHIVE + 1)
                jar, report, plan, result = auto_convert(data, path.name, fallback, override)
                summary.update(result)
                if result["mod"] in seen:
                    raise ValueError(f"ID Fabric repetido: {result['mod']}. Revisa el plan de uno de los archivos.")
                seen.add(result["mod"])
                zip_entry(archive, f"mods/{result['archivo_jar']}", jar, ZIP_STORED)
                zip_entry(archive, f"planes/{index}.json", dump(plan))
                zip_entry(archive, f"informes/{index}.json", dump(report))
                summary.update(estado="convertido", plan=f"planes/{index}.json", informe=f"informes/{index}.json")
            except (OSError, ValueError) as error:
                summary.update(estado="error", error=str(error))
            summaries.append(summary)
        result = {"destino": TARGET, "procesados": len(summaries), "convertidos": len(seen), "mods": summaries}
        zip_entry(archive, "informe-lote.json", dump(result))
    return result
