# Compilar lanzadores locales con Zig

Ejecutar desde la raíz del código fuente; Zig 0.16.0 y un directorio de caché escribible.

```sh
zig cc -target x86_64-windows-gnu -O2 -municode -Wl,--subsystem,windows build/native/launcher.c -o PortCraft.exe -luser32
zig cc -target x86_64-macos.12.0 -O2 build/native/launcher.c -o PortCraft-intel
zig cc -target aarch64-macos.12.0 -O2 build/native/launcher.c -o PortCraft-arm
```

Windows coloca el lanzador junto a `app/` con los fuentes y `python/` con CPython
3.12.10 embeddable x64. `python312._pth` contiene `python312.zip`, `.`, `../app`
y `import site`, una entrada por línea.

Mac usa `PortCraft.app/Contents/MacOS/PortCraft` como ejecutable. Los fuentes van en
`Contents/Resources/app/` y la distribución completa python-build-standalone en
`Contents/Resources/python/`. Info.plist declara CFBundleExecutable PortCraft,
CFBundlePackageType APPL y LSMinimumSystemVersion 12.0. Conserva los enlaces
simbólicos y los permisos ejecutables al empaquetar el ZIP.

Runtimes usados: CPython 3.12.10 Windows desde python.org; CPython 3.12.9 macOS,
release 20250317 de astral-sh/python-build-standalone. Sus licencias acompañan
los binarios. No hace falta GitHub Actions ni publicar un repositorio.
