# Funcionamiento de PortCraft

## Entrada y análisis

La web local y la CLI llaman al mismo motor Python. Aceptan ZIP/JAR Forge de 1.6.4 y 1.7.10: hasta 24 MiB por archivo y 96 MiB expandidos. Se validan rutas, duplicados y límites antes de procesar recursos. Se leen metadatos, idiomas, texturas, clases y fuentes sin cargar ni ejecutar el bytecode antiguo. Se normalizan proyectos con src/main/resources y envoltorios de un único JAR.

## Dos formas de conversión

El importador genérico reconoce un subconjunto de registros y recetas estáticos de Java antiguo: objetos y bloques sencillos, shaped/shapeless, horno y ciertas recetas OreDictionary. Traduce nombres SRG conocidos, IDs y categorías hacia IDs modernos y tags. Las variables complejas, bucles, máquinas y lógica arbitraria no se traducen universalmente. Un plan JSON puede declarar alias, contenido, recetas y dependencias. Las recetas incompatibles quedan registradas y las compatibles siguen su curso.

Los perfiles de los veinte clásicos reconocen firmas del contenido de ediciones concretas. Aplican catálogos y comportamientos implementados expresamente en el runtime. Su automatización consiste en reconocer la edición y generar la adaptación ya implementada; no significa que cualquier versión de esos mods ni toda su lógica histórica se migre automáticamente. El instalador de la colección comprueba además el SHA-256 exacto de los originales descargados.

Vineflower es opcional para recuperar fuentes desde clases: requiere su JAR y Java configurados. Esa recuperación ayuda al análisis estático y no garantiza traducir toda la lógica. Los perfiles reconocidos funcionan sin el decompilador.

## Recursos y salida

Se generan fabric.mod.json, modelos, estados de bloque, loot tables, recetas, traducciones y contenido de registros. Las equivalencias visuales curadas copian los PNG originales reconocidos, sus animaciones disponibles y referencias de caras/UV. El informe conserva origen, destino y SHA-256. No convierte automáticamente cualquier modelo 3D o animación histórica.

Cada port incluye portcraft-content.json y portcraft-report.json, y lleva anidado portcraft-runtime.jar. Fabric carga una instancia compatible del runtime compartido. Este módulo Java 25 registra objetos, bloques y entidades, aplica comportamiento, menús, persistencia, eventos y generación implementados. No ejecuta Forge antiguo.

Los originales aportados permiten conservar las texturas compatibles. Los paquetes de distribución anteriores también incluyen una colección con sustitutos visuales; no debe confundirse con los JAR regenerados con texturas originales. Los siete mobs usan IDs y huevos propios, con pieles recuperadas y modelos/animaciones base modernos. No se han reproducido sus geometrías exactas.

## Web, CLI y escritorio

`python3 app.py` sirve la interfaz local en el puerto 3000. `desktop_launcher.py` abre el navegador en un puerto libre de 127.0.0.1 y guarda logs en la carpeta temporal. Los paquetes de escritorio incluyen lanzadores C nativos compilados con Zig y CPython de su arquitectura; el motor de la app sigue siendo Python. No son una compilación nativa integral del código Python.

```sh
python3 portcraft.py analizar original.jar
python3 portcraft.py auto original.jar port-26.3.jar --origen 1.7.10
python3 portcraft.py convertir original.jar plan.json port-26.3.jar
python3 portcraft.py lote originales/ ports.zip --origen 1.7.10
python3 instalar_clasicos.py coleccion-con-texturas.zip
```

El lote permite errores individuales y guarda informes; una conversión incompleta no debe interpretarse como port completo. Los resultados tienen IDs que pueden colisionar con otras adaptaciones: instala una sola edición de cada port. No se migran mundos, NBT histórico, configuraciones Forge ni dependencias antiguas automáticamente.

## Validación y límites

La repetición del 11 de diciembre de 2026 descargó y verificó veinte originales, generó veinte nuevos ports y ejecutó Minecraft 26.3 con Fabric Loader 0.20.1 y Fabric API 0.169.0+26.3. Pasaron ocho GameTests de catálogo, almacenamiento, redstone, minería, objetos, mobs, meteoritos y cometa Kitty. La prueba de catálogo comprobó 284 registros y recetas. El cliente cargó 176 texturas y siete renderizadores con sus pieles; las texturas también coincidieron byte por byte con los originales.

Esto verifica el subconjunto probado, no todas las interacciones, interfaces, partidas largas o equivalencia con Forge. Los logs registran también fallos de servicios externos de Realms/autenticación del entorno, que no impidieron estas pruebas. La ejecución de los paquetes de escritorio en Windows y macOS sigue pendiente: solo se validaron formato, arquitectura, integridad y requisitos mínimos de sus binarios. Las aplicaciones no están firmadas ni notarizadas.

Para recompilar el runtime usa runtime/build.py con javac 25 y el classpath del cliente Minecraft 26.3, sus bibliotecas y los módulos Fabric usados. Los lanzadores locales se documentan en build/native/README.md. No se requiere GitHub Actions.
