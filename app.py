"""Serve the local PortCraft workspace with the Python standard library."""
import argparse
import io
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED
import zlib

from automation import SOURCE_VERSIONS, auto_convert
from portcraft import MAX_ARCHIVE, analyze, convert, dump, parse_json, unpack

ROOT = Path(__file__).resolve().parent
MAX_PLAN = 256 * 1024
EXAMPLES = {
    "/ejemplos/1.7.10.jar": ("ejemplo-legado.zip", "ejemplo.json"),
    "/ejemplos/1.6.4.jar": ("ejemplo-164.zip", "ejemplo-164.json"),
}
ASSETS = {
    "/logo.png": ("logo.png", "image/png"),
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/batch.js": ("batch.js", "text/javascript; charset=utf-8"),
    "/ejemplo.json": ("ejemplo.json", "application/json"),
    "/ejemplo-legado.zip": ("ejemplo-legado.zip", "application/zip"),
}

PACKAGE_FILES = (
    "logo.png", "runtime/BackpackItem.java", "asset_audit.py",
    "README.md", "app.py", "portcraft.py", "legacy.py", "content.py", "minecraft-26.3.json",
    "automation.py", "equivalents.py", "decompile.py", "srg-1.7.10.json", "batch.js",
    "meteors.py", "meteors-recipes.json", "classics.py", "classic-catalog.json",
    "runtime/ClassicBlocks.java", "runtime/ClassicGameplay.java", "runtime/PortCraftMobs.java",
    "runtime/PortCraftClient.java", "visuals.py", "classic-visuals.json", "instalar_clasicos.py", "runtime/MeteorGameplay.java", "runtime/MeteorEquipment.java",
    "index.html", "style.css", "app.js", "ejemplo.json", "ejemplo-legado.zip",
    "ejemplo-164.json", "ejemplo-164.zip", "runtime/portcraft-runtime.jar",
    "runtime/PortCraftRuntime.java", "runtime/fabric.mod.json", "runtime/build.py",
)


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, content, mime, filename=None, report=None):
        if isinstance(content, str):
            content = content.encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; object-src 'none'; base-uri 'none'")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        if report is not None:
            for field in ("items", "blocks", "recetas", "mobs", "texturas_originales", "avisos"):
                self.send_header(f"X-PortCraft-{field}", str(len(report[field])))
        self.end_headers()
        self.wfile.write(content)

    def respond_json(self, status, data):
        self.respond(status, dump(data), "application/json; charset=utf-8")

    def do_GET(self):
        download_name = self.path.removeprefix("/descargas/")
        allowed_downloads = {"PortCraft-Windows-x64.zip", "PortCraft-macOS-intel-Monterey.zip", "PortCraft-macOS-arm-Monterey.zip", "PortCraft-source.zip", "SHA256SUMS.txt"}
        if self.path in {"/descargas", "/descargas/", "/downloads.css"}:
            css = self.path == "/downloads.css"
            self.respond(200, (ROOT / ("downloads.css" if css else "downloads.html")).read_bytes(), "text/css" if css else "text/html; charset=utf-8")
            return
        if self.path.startswith("/descargas/") and download_name in allowed_downloads:
            path = Path("/workspace/work/portcraft-local/release") / download_name
            self.respond(200, path.read_bytes(), "application/zip" if download_name.endswith(".zip") else "text/plain", download_name)
            return
        if self.path in {"/clasicos/ports.zip", "/clasicos/investigacion.md", "/clasicos/manifiesto.json"}:
            root = os.environ.get("PORTCRAFT_CLASSICS")
            name = self.path.rsplit("/", 1)[1]
            path = Path(root) / name if root else None
            if path is None or not path.is_file():
                self.respond_json(404, {"error": "Colección no disponible en esta instalación."})
                return
            mime = {"ports.zip": "application/zip", "investigacion.md": "text/plain; charset=utf-8",
                    "manifiesto.json": "application/json"}[name]
            self.respond(200, path.read_bytes(), mime, "PortCraft-20-ports.zip" if name.endswith(".zip") else None)
            return
        if self.path in EXAMPLES:
            archive, plan = (ROOT / file for file in EXAMPLES[self.path])
            mod_id, jar, report = convert(unpack(archive.read_bytes()), parse_json(plan.read_bytes(), "Ejemplo"))
            self.respond(200, jar, "application/java-archive", f"{mod_id}-26.3.jar", report)
            return
        if self.path == "/PortCraft.zip":
            contents = io.BytesIO()
            with ZipFile(contents, "w", ZIP_DEFLATED) as package:
                for name in PACKAGE_FILES:
                    package.write(ROOT / name, f"PortCraft/{name}")
            self.respond(200, contents.getvalue(), "application/zip", "PortCraft.zip")
            return
        resource = ASSETS.get(self.path)
        if not resource:
            self.respond_json(404, {"error": "Ruta desconocida."})
            return
        name, mime = resource
        path = ROOT / name
        if not path.is_file():
            self.respond_json(404, {"error": "Archivo no disponible."})
            return
        self.respond(200, path.read_bytes(), mime)

    def do_POST(self):
        route = urlsplit(self.path)
        if route.path not in {"/api/analyze", "/api/convert", "/api/auto"}:
            self.respond_json(404, {"error": "Ruta desconocida."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            maximum = MAX_ARCHIVE + MAX_PLAN + 4 if route.path == "/api/convert" else MAX_ARCHIVE
            if not 0 < size <= maximum:
                raise ValueError("Tamaño no válido. El ZIP/JAR admite hasta 64 MiB.")
            payload = self.rfile.read(size)
            if len(payload) != size:
                raise ValueError("La solicitud está incompleta.")
            if route.path == "/api/auto":
                query = parse_qs(route.query, max_num_fields=2)
                filename = query.get("nombre", [""])[0]
                fallback = query.get("origen", [None])[0]
                if not filename or len(filename) > 250 or "/" in filename or "\\" in filename:
                    raise ValueError("Nombre de archivo no válido.")
                if fallback is not None and fallback not in SOURCE_VERSIONS:
                    raise ValueError("Selecciona una versión de origen válida.")
                jar, report, plan, summary = auto_convert(payload, filename, fallback)
                header = dump({"report": report, "plan": plan, "summary": summary}).encode("utf-8")
                self.respond(200, len(header).to_bytes(4, "big") + header + jar, "application/octet-stream")
                return
            if route.path == "/api/analyze":
                self.respond_json(200, analyze(unpack(payload)))
                return
            plan_length = int.from_bytes(payload[:4], "big")
            if not 0 < plan_length <= MAX_PLAN or 4 + plan_length >= len(payload):
                raise ValueError("El plan no es válido o supera 256 KiB.")
            mod_id, jar, report = convert(unpack(payload[4 + plan_length:]),
                                          parse_json(payload[4:4 + plan_length], "Plan"))
            self.respond(200, jar, "application/java-archive", f"{mod_id}-26.3.jar", report)
        except (ValueError, BadZipFile, zlib.error, TimeoutError) as error:
            self.respond_json(400, {"error": str(error)})

    def setup(self):
        super().setup()
        self.connection.settimeout(30)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=3000, type=int)
    options = parser.parse_args()
    with ThreadingHTTPServer((options.host, options.port), Handler) as server:
        print(f"PortCraft en http://{options.host}:{options.port}", flush=True)
        server.serve_forever()
