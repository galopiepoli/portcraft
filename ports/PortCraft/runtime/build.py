"""Rebuild the embedded runtime using a local installation of Java and its API jars."""
import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent


def main():
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--javac", default="javac")
    command.add_argument("--classpath", required=True, help=f"API JARs separated by {os.pathsep!r}")
    args = command.parse_args()
    with TemporaryDirectory() as directory:
        compiled = Path(directory)
        subprocess.run([args.javac, "--release", "25", "-proc:none", "-classpath", args.classpath,
                        "-d", directory, *(str(path) for path in sorted(ROOT.glob("*.java")))], check=True)
        with ZipFile(ROOT / "portcraft-runtime.jar", "w", ZIP_DEFLATED) as jar:
            jar.write(ROOT / "fabric.mod.json", "fabric.mod.json")
            for path in sorted(compiled.rglob("*.class")):
                jar.write(path, path.relative_to(compiled).as_posix())


if __name__ == "__main__":
    main()
