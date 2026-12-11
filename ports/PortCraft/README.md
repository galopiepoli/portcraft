# PortCraft

Aplicación web local y CLI para migrar objetos, bloques básicos, recetas, traducciones y texturas de Forge 1.6.4 y 1.7.10 a Fabric para Minecraft Java 26.3.

## Empezar

1. Extrae el ZIP y abre una terminal en la carpeta `PortCraft`.
2. Ejecuta `python3 app.py` con Python 3.10 o posterior. En Windows puedes usar `py -3 app.py`.
3. Abre `http://127.0.0.1:3000/`. **Cargar ejemplo** muestra el inventario y el plan. **Generar JAR** descarga un mod instalable.
4. Crea un perfil de Minecraft 26.3 con Java 25 y Fabric Loader 0.20.1. Coloca Fabric API 0.169.0+26.3 y el JAR en `mods/` del perfil o del servidor.

El ejemplo permite fabricar una **lente de cobre** con cristal y redstone. Rodéala con ocho bloques de piedra en la mesa de trabajo para fabricar **piedra solar**, un bloque que emite luz de nivel 12 y se recupera al picarlo con la herramienta adecuada. La primera modificación de inventario desbloquea las recetas en el recetario. Los objetos y bloques también aparecen en las pestañas de ingredientes y construcción.

[Fabric Loader](https://fabricmc.net/use/installer/) · [Fabric API 0.169.0+26.3](https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/0.169.0%2B26.3/) · [Manifiesto oficial de Minecraft](https://piston-meta.mojang.com/mc/game/version_manifest_v2.json)

## Convertir un mod

Carga el JAR o exporta un ZIP con `mcmod.info` y `assets/` en la raíz. Incluye los archivos `.java` si quieres que PortCraft busque llamadas literales de registro. Si trabajas desde un repositorio Gradle, coloca los recursos de `src/main/resources` en la raíz del ZIP. PortCraft lee el contenido de los archivos y conserva su inventario en `portcraft-report.json`, dentro del JAR generado.

| Campo | Uso |
| --- | --- |
| `source` | `1.6.4` o `1.7.10`. |
| `id`, `name` | ID de Fabric y nombre que muestra el cargador. |
| `aliases` | Clave antigua → ID moderno. Por ejemplo, `"280": "minecraft:stick"`, `"Items.dye@1": "minecraft:red_dye"` o `"plankWood": "#minecraft:planks"`. |
| `import_java` | Importa llamadas literales a `GameRegistry.registerItem`, `registerBlock`, `addRecipe`, `addShapedRecipe` y `addShapelessRecipe`. Los registros deben usar una asignación localizable en el mismo archivo y un constructor básico `new Item(...)` o `new Block(...)`. Los registros compatibles aportan automáticamente alias para las recetas. |
| `items` | Objetos propios. Cada entrada admite `id`, `name`, `texture`, `legacy_lang` y `stack`. |
| `blocks` | Bloques cúbicos que se pueden colocar y que sueltan su propio objeto. Además de los campos de `items`, admiten `hardness`, `resistance`, `light` (0–15), `sound`, `mineable` y `requires_tool`. `mineable` admite `pickaxe`, `axe`, `shovel` o `hoe`. |
| `recipes` | Recetas explícitas. Cada una tiene `id`, `type`, `result` y opcionalmente `count`. Usa `ingredients` para `shapeless`, o `pattern` y `key` para `shaped`. |
| `lang_keys` | Correspondencias opcionales de claves de traducción antiguas a modernas. |
| `copy_assets` | Por defecto, conserva los PNG de texturas reconocidos y convierte los idiomas UTF-8. |
| `depends` | Dependencias adicionales de Fabric, como `{"otro_mod": ">=1.0.0"}`. El módulo que aporta objetos externos debe instalarse junto al port. |

Una definición manual con el mismo ID tiene prioridad sobre el registro importado. Puedes enlazar una textura copiada con `"texture":"mod_antiguo:item/mi_objeto"` o una del juego con `"texture":"minecraft:block/stone"`. Si falta una textura implícita, el informe registra qué textura vanilla usa en su lugar. El campo `legacy_lang` indica la clave de traducción antigua, por ejemplo `tile.solar_stone.name`.

El inventario incluye clases y fuentes, ayuda a detectar una versión de origen incoherente y enumera las entradas omitidas. El importador trabaja con casos estáticos. Las recetas construidas con variables, bucles, clases propias de recetas, persistencia o lógica condicional requieren una adaptación explícita. Los IDs y las etiquetas vanilla se validan con el registro de 26.3. Las referencias aportadas por otros mods se comprueban al cargar el conjunto real de dependencias.

```sh
python3 portcraft.py analizar ejemplo-legado.zip
python3 portcraft.py convertir ejemplo-legado.zip ejemplo.json portcraft-demo.jar
python3 portcraft.py convertir ejemplo-164.zip ejemplo-164.json portcraft-demo-164.jar
```

Los ejemplos tienen IDs distintos y se pueden instalar juntos. Ambos usan el mismo módulo Java incrustado. Fabric carga una sola instancia de ese módulo y registra el contenido de cada port en su propio namespace.

## Diseño y metodología

**Conversión y registro.** Minecraft 26.3 carga recetas, avances, botín, idiomas y modelos JSON desde el JAR con Fabric API. Cuando hay objetos o bloques nuevos, PortCraft incrusta un módulo Java 25 que los registra y los añade a las pestañas creativas. Python analiza ZIP/JAR y el subconjunto de Java antiguo, valida el plan y escribe el paquete. La web y la CLI usan el mismo motor. Los datos vanilla de referencia proceden del servidor y del cliente oficiales de Minecraft 26.3.

Los archivos de `runtime/` incluyen el código Java y el script para recompilar el módulo. `runtime/build.py --classpath CLASSPATH` recibe el JAR de Minecraft 26.3, sus bibliotecas, Fabric Loader, Fabric API Base y Fabric Creative Tab API en un classpath local de Java 25. La conversión normal utiliza el módulo ya compilado que incluye la aplicación.

**Port del comportamiento.** Los mods que registran contenido propio o tienen lógica compleja requieren una implementación para el nuevo cargador. El flujo comienza con el código autorizado y los entornos Forge originales. Si solo existe un JAR y se permite recuperarlo, un decompilador como Vineflower o CFR ayuda a inspeccionar el código con los mappings MCP correspondientes a la versión. El código recuperado necesita revisión antes de usarlo como base. El destino utiliza Java 25, Gradle y Fabric Loom, con Fabric API para registros, eventos y redes. En Minecraft 26.3 conviene usar el flujo de Loom para versiones sin ofuscación. Un port a NeoForge es otra decisión de plataforma y requiere adaptar los puntos de entrada y las APIs de destino.

| Subsistema de Forge antiguo | Trabajo para 26.3 |
| --- | --- |
| ID numérico + metadato | Crear una tabla de correspondencias hacia IDs con namespace, estados de bloque, variantes y componentes de datos. |
| Ore Dictionary | Mapear a tags de ítems o bloques con las mismas reglas de pertenencia. |
| Bloques, ítems y Tile Entities | Registrar tipos modernos, reimplementar propiedades, componentes y persistencia, y crear modelos y estados de bloque. |
| FML, proxies y eventos | Trasladar inicialización común y de cliente a entrypoints y eventos de Fabric. |
| GUI y red | Rehacer menús, pantallas, sincronización y codecs de los paquetes. |
| Dimensiones y generación | Usar registros dinámicos y JSON cuando encajen, y Java para el comportamiento restante. |
| Coremods y ASM | Identificar el comportamiento observado y trasladarlo a una API o a un Mixin acotado, con pruebas de cliente y servidor. |

**Orden de migración.** Inventariar código, dependencias y datos. Elegir equivalencias observables para recetas y registros. Migrar los recursos y reimplementar las partes del juego. Probar recetas, menús, guardado y red según la superficie de cada mod. La migración de mundos antiguos es un trabajo independiente, pues requiere asignar IDs persistentes y convertir datos guardados. PortCraft no modifica mundos.

Los constructores y registros sencillos permiten conservar las propiedades declarativas reconocidas. Los efectos de clases propias, la lógica condicional, las teselas complejas, las máquinas, las entidades y la generación personalizada requieren una adaptación Java. Para un JAR que contiene solo clases compiladas, el plan puede declarar sus objetos, bloques y recetas a partir del inventario y los recursos disponibles. El contenido original omitido aparece en `portcraft-report.json`. Para mods de terceros, identifica qué licencia permite reutilizar y redistribuir su código y sus recursos.

[Documentación de Fabric](https://docs.fabricmc.net/) · [Fabric Loom](https://docs.fabricmc.net/develop/loom/) · [Vineflower](https://vineflower.org/)

## Verificación de los ejemplos

Los JAR de ejemplo se cargaron juntos en Minecraft 26.3 con Fabric Loader 0.20.1 y Fabric API 0.169.0+26.3. Las dos pruebas de Minecraft GameTest se ejecutaron en mundos de prueba con un jugador simulado en supervivencia. Cada prueba fabricó la lente y el bloque, colocó el bloque, verificó la luz de nivel 12, lo rompió con un pico de hierro y comprobó que soltaba su propio objeto. Una comprobación adicional verificó las cinco recetas, las pestañas creativas y la carga del avance que desbloquea el recetario.

Los ejemplos son fuentes pequeñas creadas para PortCraft. Los resultados se refieren a los JAR convertidos, ejecutados con el motor de Minecraft 26.3.

## Conversión automática y procesamiento por lotes

En la web, selecciona **Conversión automática por lotes** y añade entre 1 y 64 archivos JAR o ZIP, hasta 128 MiB en conjunto. Se procesan dos a la vez. Si seleccionas un único archivo, la web descarga directamente el JAR instalable. Si seleccionas varios, descarga el ZIP del lote. Tras convertir puedes elegir cualquier JAR individual o volver a descargar el ZIP. Instala los JAR en la carpeta `mods/` de la instalación de Fabric 26.3 que seleccionas en el launcher. Si falta `mcmod.info`, puedes indicar una versión de origen para esos archivos. Si un archivo declara una versión ajena a 1.6.4 o 1.7.10, revisa su plan antes de convertirlo.

```sh
python3 portcraft.py auto mi-mod.jar mi-mod-26.3.jar --origen 1.7.10
python3 portcraft.py lote mods-antiguos/ ports.zip --origen 1.7.10 --planes planes-revisados/
```

El comando `lote` recorre la carpeta sin cargar todos los JAR en memoria. Busca un plan externo opcional llamado, por ejemplo, `planes-revisados/mi-mod.jar.json`. También acepta un `portcraft.json` dentro del ZIP/JAR. Los planes indican versiones, alias, registros, recetas o dependencias cuando la detección automática requiere ajustes. Sirven tanto los ZIP de recursos planos como los proyectos con `src/main/resources`.

- `mods/` contiene los JAR generados.
- `planes/` conserva el plan aplicado a cada mod convertido.
- `informes/` detalla las recetas, los registros, los alias inferidos y los avisos por mod.
- `informe-lote.json` registra todos los archivos, incluso si están dañados o tienen un ID Fabric duplicado. La CLI devuelve código 2 si hay fallos individuales y guarda los demás resultados.

### Compatibilidad automática ampliada

Se reconocen llamadas literales a `GameRegistry.addSmelting`, `ShapedOreRecipe` y `ShapelessOreRecipe`. PortCraft relaciona referencias vanilla comunes y variantes conocidas de Minecraft 1.6.4 con registros modernos, y mapea categorías de Ore Dictionary como `ingotIron` a etiquetas compatibles de Fabric. El plan manual admite también `blasting`, `smoking`, `campfire_cooking` y `stonecutting`, con un campo `ingredient` y, para recetas de cocción, `experience` y `cookingtime` opcionales.

Las recetas incompatibles detectadas durante la importación se registran en el informe y las compatibles siguen su curso. El informe avisa de las colisiones detectables entre ingredientes de cocción declarados literalmente. Los alias y las dependencias de otros mods requieren declarar una equivalencia cuando la información del archivo de origen es insuficiente.

### JAR sin fuentes

PortCraft puede recuperar código para analizar registros y recetas de un JAR compilado cuando se habilita [Vineflower 1.12.0](https://github.com/Vineflower/vineflower/releases/tag/1.12.0). Define `PORTCRAFT_VINEFLOWER` con la ruta absoluta a su JAR y `PORTCRAFT_JAVA` con la ruta a Java 25 si necesitas elegir la instalación. La vista previa tiene esta opción habilitada. El ZIP de PortCraft incluye el integrador, y puedes descargar Vineflower por separado para el uso local.

La herramienta procesa las clases de forma estática y busca los mismos patrones reconocibles que en las fuentes. Para 1.7.10 incluye una selección de nombres SRG de Minecraft; los símbolos restantes y la lógica compleja pueden requerir fuentes originales o un plan manual. La recuperación admite hasta 1.200 clases o 16 MiB de bytecode por mod y dispone de 25 segundos por ejecución.

La prueba de volumen procesó **120 archivos sintéticos** por la CLI y generó 120 JAR, 360 recetas, 120 objetos y 120 bloques. La prueba mixta incluyó dos ZIP de fuentes, un JAR compilado, un archivo dañado y un ID repetido. Los tres resultados válidos se empaquetaron juntos y se registraron los dos errores.

## Falling Meteors 2.14.3

Selecciona el archivo oficial `meteors-1.7.10-2.14.3.jar` en **Conversión automática por lotes**, incluso si es el único archivo. También puedes ejecutar `python3 portcraft.py auto meteors-1.7.10-2.14.3.jar meteors-26.3.jar`. PortCraft reconoce los registros de esa edición por la firma de sus clases. Esta adaptación funciona de manera autónoma sin Vineflower.

La salida incluye 41 objetos, 23 bloques, las 54 recetas de mesa y horno de Forge y cuatro recetas de cortapiedras para las escaleras resbaladizas. Conserva las variantes y las texturas disponibles en el JAR. El motor adaptado programa caídas naturales en el Overworld y permite invocar meteoritos. También añade protección del escudo a 24 bloques, detectores, temporizador, combustible de kreknorita, alimentos, herramientas y armaduras. Usa materiales sobre el congelador para obtener hielo, obsidiana o hierro congelado. Puedes volver a enfriar el hielo resbaladizo para subir de nivel.

El cometa Kitty y la criatura de los meteoritos desconocidos usan el comportamiento y el modelo de gato y creeper de Minecraft. El informe identifica diferencias de jugabilidad y funciones pendientes, entre ellas las interfaces y mejoras originales del escudo, las IA y modelos propios, los efectos y encantamientos del equipo, y la configuración y los logros de Forge.

[Descarga oficial del JAR de origen](https://www.curseforge.com/minecraft/mc-mods/falling-meteors-mod/files/2242266)

## Perfiles para mods clásicos

El catálogo reconoce por la firma del bytecode veinte ediciones históricas concretas. El archivo `classic-catalog.json` registra la procedencia y el subconjunto implementado de cada una. Si seleccionas una edición reconocida en modo automático, PortCraft aplica el perfil correspondiente. Los JAR generados usan el módulo Java integrado y recursos visuales de Minecraft cuando el perfil se prepara para distribución. Cada informe identifica las funciones pendientes. El modo genérico sigue disponible para otros archivos y los analiza sin ejecutar bytecode antiguo.

La colección detectó diferencias en el formato de idiomas XML, claves duplicadas, saltos de línea dentro de `mcmod.info`, archivos ZIP que envuelven un único JAR y envoltorios de recetas antiguas. La salida distingue los JAR instalables del ZIP de informes.

## Colección revisada con texturas y mobs

Las conversiones de las ediciones reconocidas incorporan, por defecto, las texturas originales del JAR que selecciones. Los informes registran la ruta antigua, la ruta moderna y la huella de cada PNG. La colección distribuible permite generar en tu equipo la edición con recursos originales: ejecuta `python3 instalar_clasicos.py` (Windows también admite `py -3 instalar_clasicos.py`). La herramienta descarga las veinte ediciones públicas desde el CDN indicado por CurseForge, verifica sus huellas y genera un ZIP nuevo. Usa `--origen carpeta/` si ya tienes los archivos originales.

Falling Meteors, Natura y NetherOres registran siete criaturas con sus propios IDs y huevos. Los renderizadores usan las pieles antiguas cuando los originales están disponibles. Son adaptaciones con modelos base modernos. La forma del Imp y algunos detalles de armaduras y modelos tridimensionales antiguos siguen pendientes.

Para reconstruir el módulo Java después de modificar su código, usa el JAR **de cliente** de Minecraft 26.3, sus bibliotecas, Fabric Loader y los módulos de Fabric API usados por `runtime/`, incluidos Rendering, Object Builder, Biome, Lifecycle Events, Interaction Events, Creative Tab y API Base.
