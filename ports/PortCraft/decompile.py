"""Optional static recovery of Java sources from the class entries in a legacy archive."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED


DECOMPILERS = BoundedSemaphore(2)


def recover_sources(files):
    if any(path.endswith(".java") for path in files):
        return {}, []
    classes = [path for path in files if path.endswith(".class") and not path.startswith("META-INF/")]
    if not classes:
        return {}, []
    engine = os.environ.get("PORTCRAFT_VINEFLOWER")
    if not engine:
        return {}, ["El archivo solo contiene clases. Configura PORTCRAFT_VINEFLOWER o adjunta las fuentes Java."]
    jar = Path(engine).resolve()
    if not jar.is_file():
        return {}, ["PORTCRAFT_VINEFLOWER no apunta a un JAR disponible."]
    if len(classes) > 1200 or sum(len(files[path]) for path in classes) > 16 * 1024 * 1024:
        return {}, ["La recuperación automática admite hasta 1.200 clases o 16 MiB de bytecode por mod."]
    java = os.environ.get("PORTCRAFT_JAVA", "java")
    with TemporaryDirectory(prefix="portcraft-") as directory:
        folder = Path(directory)
        archive = folder / "source.jar"
        result = folder / "sources.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as source:
            for path in classes:
                source.writestr(path, files[path])
        if not DECOMPILERS.acquire(timeout=3):
            return {}, ["El recuperador está ocupado. Repite este archivo en un lote posterior."]
        try:
            try:
                subprocess.run(
                    [java, "-Xmx384m", "-XX:ActiveProcessorCount=2", "-jar", str(jar),
                     "--thread-count=2", "-s", "--file", str(archive), str(result)],
                    cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL, timeout=25, check=True,
                )
            finally:
                DECOMPILERS.release()
            with ZipFile(result) as recovered:
                sources = {}
                remaining = 12 * 1024 * 1024
                for entry in recovered.infolist():
                    if not entry.filename.endswith(".java") or entry.file_size > 512 * 1024:
                        continue
                    if entry.file_size > remaining:
                        break
                    sources["fuentes_recuperadas/" + entry.filename] = recovered.read(entry)
                    remaining -= entry.file_size
        except (OSError, subprocess.SubprocessError, BadZipFile, RuntimeError):
            return {}, ["Vineflower no pudo recuperar el código del JAR dentro de los límites."]
    if not sources:
        return {}, ["Vineflower no encontró fuentes compatibles en el JAR."]
    return sources, ["Se recuperaron fuentes del bytecode. Revisa las equivalencias y la lógica omitida."]
