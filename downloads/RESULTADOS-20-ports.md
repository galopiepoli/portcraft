# Nueva prueba de los 20 ports · 11 diciembre 2026

Los 20 originales se descargaron nuevamente desde las URLs oficiales del catálogo y se verificaron por SHA-256. Se convirtieron con el código publicado, commit 286b9aa6be50982f8eada0cf1b3670fd051679c2. No se reutilizaron los JAR de salida anteriores.

Resultado: 20/20 conversiones. Los 20 ports cargados juntos pasaron las 8 pruebas GameTest: catálogo, almacenamiento, redstone, minería, objetos, mobs, meteoritos y cometa Kitty. La prueba de catálogo comprobó 284 registros y recetas. El cliente cargó 176 texturas originales y los 7 renderizadores con su piel. Las 176 texturas se compararon también byte por byte con los archivos originales verificados.

No hubo fallos de las pruebas. El cliente registró errores al consultar servicios externos de Realms/autenticación en este entorno; no impidieron la carga ni la comprobación de recursos.

Instalación: Minecraft Java 26.3, Java 25, Fabric Loader 0.20.1 y Fabric API 0.169.0+26.3. Copia los 20 JAR de las carpetas 1.6.4 y 1.7.10 a mods/. Estas carpetas indican la versión de origen: todos los JAR generados son para 26.3. No instales los originales Forge junto a estos ports.

Son adaptaciones parciales. Las pruebas verifican el contenido implementado y no garantizan que todas las funciones históricas estén reproducidas. Los mobs conservan modelos base modernos. Los informes por mod enumeran los avisos y las funciones pendientes.
