"""Generate the 20 ports with textures from their official source archives."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import shutil
from tempfile import TemporaryFile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile, ZIP_STORED

from automation import auto_convert
from classics import CATALOG
from portcraft import MAX_ARCHIVE, dump, zip_entry

HOST = "mediafilez.forgecdn.net"


def read_original(case, source_dir):
    if source_dir:
        filename = source_dir / case["file"]
        if not filename.is_file():
            filename = source_dir / case["version"] / case["file"]
        with filename.open("rb") as source:
            contents = source.read(MAX_ARCHIVE + 1)
    else:
        url = case["download"]
        if urlsplit(url).scheme != "https" or urlsplit(url).hostname != HOST:
            raise ValueError("La descarga no pertenece al CDN de las ediciones verificadas.")
        request = Request(url, headers={"User-Agent": "PortCraft/1.3 (legacy Minecraft mod converter)"})
        with urlopen(request, timeout=25) as source:
            if urlsplit(source.geturl()).hostname != HOST:
                raise ValueError("La descarga redirigió a un servidor diferente.")
            contents = source.read(MAX_ARCHIVE + 1)
    if len(contents) > MAX_ARCHIVE or sha256(contents).hexdigest() != case["sha256"]:
        raise ValueError("El archivo original no coincide con la huella verificada.")
    return contents


def make_port(case, source_dir):
    try:
        original = read_original(case, source_dir)
        jar, report, _, summary = auto_convert(original, case["file"], case["version"])
        summary.update(estado="convertido", fuente=case["url"], original=case["file"],
                       sha256=sha256(jar).hexdigest(), función=case["function"], pendiente=case["limits"])
        return case, jar, report, summary
    except (OSError, ValueError) as error:
        return case, None, None, {"estado": "error", "mod": case["id"],
                                  "original": case["file"], "fuente": case["url"], "error": str(error)}


def write_collection(target, source_dir):
    manifest = []
    install = (
        "Minecraft Java 26.3 · Fabric Loader 0.20.1 · Java 25\n"
        "Coloca los JAR de 1.6.4 y 1.7.10 directamente en mods/, "
        "junto a Fabric API 0.169.0+26.3.\n"
        "Usa los informes para ver los recursos originales y el alcance de cada port.\n"
    )
    with ZipFile(target, "w") as archive, ThreadPoolExecutor(max_workers=4) as workers:
        for case, jar, report, summary in workers.map(lambda case: make_port(case, source_dir), CATALOG):
            manifest.append(summary)
            if jar is not None:
                zip_entry(archive, f"{case['version']}/{summary['archivo_jar']}", jar, ZIP_STORED)
                zip_entry(archive, f"informes/{case['id']}.json", dump(report))
            print(f"{case['version']} · {case['title']} · {summary['estado']}")
        zip_entry(archive, "INSTALACION.txt", install)
        zip_entry(archive, "manifiesto.json", dump({"destino": "26.3", "ports": manifest}))
    return sum(item["estado"] == "convertido" for item in manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", nargs="?", type=Path, default=Path("PortCraft-20-texturas-originales.zip"))
    parser.add_argument("--origen", type=Path, help="Carpeta con las ediciones oficiales descargadas, para operar sin red.")
    args = parser.parse_args()
    if args.origen and not args.origen.is_dir():
        parser.error("La carpeta de origen no existe.")
    if args.salida.exists():
        parser.error(f"Ya existe {args.salida}. Elige otro archivo de salida.")
    with TemporaryFile() as temporary:
        count = write_collection(temporary, args.origen)
        if count:
            temporary.seek(0)
            with args.salida.open("xb") as output:
                shutil.copyfileobj(temporary, output)
        else:
            temporary.seek(0)
            with ZipFile(temporary) as archive:
                print(archive.read("manifiesto.json").decode("utf-8"), end="")
    print(f"{count}/{len(CATALOG)} mods convertidos.")
    return 0 if count == len(CATALOG) else 2


if __name__ == "__main__":
    raise SystemExit(main())
