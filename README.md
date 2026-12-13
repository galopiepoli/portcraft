# PortCraft

[Descargas con runtime 1.4, logo y mochilas en cuadrícula](downloads/runtime-1.4/)

Esta edición incluye el runtime 1.4.0. Abre las mochilas con clic derecho. Iron Backpacks tiene 18, 36, 54 o 77 ranuras según el nivel. Abre la mochila de diamante agachado para acceder a la segunda página. Backpacks! tiene 27 ranuras en esta adaptación. Los filtros y las mejoras configurables siguen pendientes.

El Imp de Natura usa los cubos, UV y marcha de su modelo histórico. El Alien Creeper tiene antena y Comet Kitty lleva casco. Las dos Heatscar Spiders conservan su escala relativa original. Los movimientos del gato y el comportamiento restante se apoyan en entidades modernas. El Nitro Creeper explota al caer más de cinco bloques.

## Documentación y créditos

- [Cómo funciona el sistema](docs/FUNCIONAMIENTO.md): análisis, perfiles, recursos, runtime, CLI, escritorio y límites.
- [Los 20 mods, uno por uno](docs/MODS.md): edición exacta, autores, funciones implementadas, cambios y pendientes.
- [Créditos de los creadores originales](CREDITS.md).
- [Resultados de la nueva ejecución](downloads/RESULTADOS-20-ports.md).


## Descargas

En [downloads/](downloads/) encontrarás Windows x64, Mac Intel, Mac ARM, código fuente y la [colección de veinte ports regenerados](downloads/PortCraft-20-ports-retest.zip), con informes y logs. Abre cada ZIP y pulsa **Download raw file**. El ZIP de fuentes corresponde a la entrega local 1.0.1; esta documentación se mantiene en la rama principal.

## Requisitos

- Windows 10/11 x64 o macOS 12 Monterey o posterior (Intel o Apple Silicon).
- Java 25 y Fabric Loader 0.20.1 para ejecutar Minecraft 26.3. Fabric API 0.169.0+26.3.
- Python 3.10+ para ejecutar desde fuente o generar la colección con recursos originales.

## Descargas locales

Los paquetes locales incluyen un lanzador compilado nativo y el runtime CPython de cada sistema. Extrae todo el ZIP y abre `PortCraft.exe` (Windows x64) o `PortCraft.app` (Mac Intel/ARM). La interfaz abre en el navegador con un puerto local libre. No se requiere instalar Python. Consulta `LEEME-local.txt` para los requisitos y límites de validación.

## Código fuente

```sh
python3 app.py --host 127.0.0.1 --port 3000
```

Abre la URL indicada. El motor CLI está en `portcraft.py`; para ver comandos ejecuta `python3 portcraft.py --help`. El paquete contiene `ports/` con 20 JAR convertidos sin redistribuir las texturas reservadas de terceros, y sus informes.

Para descargar las ediciones oficiales, validar sus SHA-256 y construir localmente la colección con texturas originales:

```sh
python3 instalar_clasicos.py
```

En Windows se puede usar `py -3 instalar_clasicos.py`. Se genera `PortCraft-20-texturas-originales.zip`. También admite `--origen CARPETA` para un conjunto local.

## Compilación local

Los lanzadores se compilan con Zig siguiendo `build/native/README.md`. Los paquetes incluyen CPython nativo; el código de la aplicación sigue disponible como Python. `build/package.py` permite empaquetar con PyInstaller desde cada sistema operativo como alternativa.

## Límites

Los ports son adaptaciones parciales, no una conversión universal de bytecode. El informe enumera los contenidos migrados y pendientes. Las siete criaturas adaptadas usan modelos base de Minecraft con skins originales cuando se generan los JAR personales. Los ports de distribución conservan el fallback visual por licencia. Minecraft, Fabric y los mods clásicos mantienen sus respectivas licencias y marcas.

## Verificación de la colección

Los 20 ports se cargaron juntos en Minecraft 26.3 y pasaron las 8 pruebas GameTest publicadas con el entorno de integración del proyecto. El manifiesto ofrece hashes SHA-256 de los JAR para verificar la descarga.


## Comprobación de recursos visuales

Al convertir con `copy_assets` activado se comprueban las referencias propias de modelos y texturas. El campo `validacion_visual` de `portcraft-report.json` enumera las referencias a texturas de Minecraft y las comprobaciones realizadas. Una referencia de Minecraft puede ser deliberada, por ejemplo una placa basada en obsidiana; el informe permite revisarla. Las texturas originales obligatorias de los perfiles reconocidos producen un error si faltan en el JAR original.

El paquete de la colección distribuible incluye JAR con sustitutos visuales. Para crear los veinte con sus texturas originales, ejecuta `python3 instalar_clasicos.py` o sube los originales en la interfaz. La comprobación no reproduce automáticamente modelos 3D, animaciones o mecánicas arbitrarias.
