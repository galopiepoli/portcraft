"""Build a self-contained native desktop bundle with PyInstaller."""
from pathlib import Path
import PyInstaller.__main__

ROOT = Path(__file__).resolve().parents[1]
DATA = [
    "README.md", "app.py", "portcraft.py", "legacy.py", "content.py", "minecraft-26.3.json",
    "automation.py", "equivalents.py", "decompile.py", "srg-1.7.10.json", "batch.js", "meteors.py",
    "meteors-recipes.json", "classics.py", "classic-catalog.json", "visuals.py", "classic-visuals.json",
    "instalar_clasicos.py", "asset_audit.py", "logo.png", "index.html", "style.css", "app.js", "ejemplo.json", "ejemplo-legado.zip",
    "ejemplo-164.json", "ejemplo-164.zip", "runtime",
]
args = [str(ROOT / "desktop_launcher.py"), "--name", "PortCraft", "--noconfirm", "--clean",
        "--onedir", "--windowed", "--collect-all", "http.server", "--distpath", str(ROOT / "dist"),
        "--workpath", str(ROOT / "build" / "pyinstaller"), "--specpath", str(ROOT / "build")]
for item in DATA:
    path = ROOT / item
    dest = str(path.relative_to(ROOT).parent).replace("\\", "/") or "."
    args += ["--add-data", f"{path}{';' if __import__('os').name == 'nt' else ':'}{dest}"]
PyInstaller.__main__.run(args)
