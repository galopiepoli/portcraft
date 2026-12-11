# PortCraft · Corrección de texturas y mobs

La colección conserva los mismos veinte archivos de origen. Los veinte ports usan Minecraft Java 26.3, Java 25, Fabric Loader 0.20.1 y Fabric API 0.169.0+26.3.

## Generar los JAR con sus texturas originales

1. En Windows abre `Generar ports con texturas.cmd`. En macOS o Linux ejecuta `sh "./Generar ports con texturas.sh"` en la carpeta extraída.
2. El generador descarga los veinte archivos históricos de sus fuentes oficiales, verifica sus huellas SHA-256 y crea `PortCraft-20-texturas-originales.zip`.
3. Extrae los JAR de ese archivo y cópialos a `mods/` junto a Fabric API. Si tienes una compilación anterior del mismo mod, reemplázala para evitar IDs duplicados.

También puedes usar `python3 PortCraft/instalar_clasicos.py --origen carpeta/` cuando ya tienes los veinte originales con sus nombres de descarga. Los JAR incluidos directamente bajo `1.6.4/` y `1.7.10/` usan referencias visuales de Minecraft. Varios autores reservan la redistribución de sus imágenes. Por eso el generador toma los PNG directamente de los JAR oficiales y los incorpora en la copia que creas en tu equipo.

[Instalador de Fabric](https://fabricmc.net/use/installer/) · [Fabric API 0.169.0+26.3](https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/0.169.0%2B26.3/)

## Resultado de la revisión

La generación local produce **72 objetos, 70 bloques, 135 recetas, siete mobs y 176 texturas de origen**. Los huevos de aparición de las criaturas son adicionales. Treecapitator, VeinMiner y Stackie aportan comportamiento. ObsidiPlates no incluía PNG propios en la edición probada.

- **Falling Meteors:** Alien Creeper y Comet Kitty son tipos propios. Aparecen tras sus impactos y tienen huevos de aparición.
- **Natura:** Imp, Nitro Creeper y las dos edades de Heatscar Spider. La araña adulta genera dos crías al morir. Las cuatro criaturas se registran en la generación del Nether.
- **NetherOres:** Hellfish tiene ID y huevo propios. Romper el bloque infestado libera la criatura.
- **Más contenido:** siete cofres de Iron Chests de hasta 108 ranuras, ocho niveles de adoquín comprimido, más menas y alimentos, cuatro niveles de mochilas y tablones y tolvas con sus modelos enlazados a los PNG originales.

En Minecraft 26.3, **ocho pruebas GameTest** pasaron con los veinte JAR cargados al mismo tiempo. Un arranque gráfico automatizado levantó el cliente, cargó sus atlas y verificó que los renderizadores de los siete mobs apuntan a las pieles originales disponibles. Las criaturas usan esqueletos y animaciones base de Minecraft. La comparación visual de cada modelo contra 1.6.4 o 1.7.10 y las mecánicas indicadas en la última columna de la tabla quedan pendientes.

| Origen y mod | Alcance actual | Pendiente |
| --- | --- | --- |
| [BiblioCraft 1.6.4](https://www.curseforge.com/minecraft/mc-mods/bibliocraft/files/2229127) | Estantería de libros, estante común y estante de pociones con almacenamiento persistente. | Etiquetas, renderizado del contenido, filtros por objeto y muebles restantes. |
| [Natura 1.6.4](https://www.curseforge.com/minecraft/mc-mods/natura/files/772550) | Cuatro nubes y cuatro criaturas del Nether registradas: Imp, Nitro Creeper y Heatscar Spiders adultos y jóvenes. | Árboles, cultivos, flechas, animaciones de Imp y reglas exactas de generación originales. |
| [Carpenter's Blocks 1.6.4](https://www.curseforge.com/minecraft/mc-mods/carpenters-blocks/files/2231586) | Bloque de carpintero que acepta cuatro revestimientos persistentes. | Pendientes, puertas, herramientas originales y revestimientos arbitrarios. |
| [Random Things 1.6.4](https://www.curseforge.com/minecraft/mc-mods/random-things/files/787782) | Cuatro lámparas de colores conmutables por redstone. | Detectores, teleportación y resto de los colores y utilidades. |
| [Tinkers' Mechworks 1.6.4](https://www.curseforge.com/minecraft/mc-mods/tinkers-mechworks/files/784610) | Puente levadizo accionado por redstone, que extiende hasta cuatro paneles hacia el este. | Inventario de bloques, direcciones configurables, cables y otros mecanismos. |
| [Treecapitator 1.6.4](https://www.curseforge.com/minecraft/mc-mods/treecapitator/files/2218762) | Tala encadenada de hasta 48 troncos conectados del mismo tipo al cortar con hacha. | Compatibilidad con árboles de otros mods, búsqueda diagonal y configuración histórica. |
| [VeinMiner 1.6.4](https://www.curseforge.com/minecraft/mc-mods/veinminer/files/2203202) | Minería encadenada de hasta 32 menas del mismo tipo al picar agachado. | Teclas configurables, listas históricas y perfiles por herramienta. |
| [Backpacks! 1.6.4](https://www.curseforge.com/minecraft/mc-mods/backpacks/files/2217290) | Mochila de cuero con inventario portátil persistente mediante el componente bundle. | Tamaños y pantalla de cuadrícula originales, tintes y mejoras. |
| [SimpleOres 1.6.4](https://www.curseforge.com/minecraft/mc-mods/simpleores/files/2221773) | Cinco menas originales con generación y fundición, incluido ónice en el Nether. | Herramientas, armaduras y balance de generación del original. |
| [NetherOres 1.6.4](https://www.curseforge.com/minecraft/mc-mods/netherores/files/778725) | Ocho menas del Nether, el bloque infestado y Hellfish como criatura registrada y resistente al fuego. | Reacción de piglins, explosiones de las menas, compatibilidad con otros mods y resto de minerales históricos. |
| [Falling Meteors Mod 1.7.10](https://www.curseforge.com/minecraft/mc-mods/falling-meteors-mod/files/2242266) | Caídas e impactos, Alien Creeper y Comet Kitty con tipos propios, escudo, congelador y equipo. | Geometría y animaciones exactas, efectos especiales, interfaces y ajustes históricos. |
| [Iron Chests 1.7.10](https://www.curseforge.com/minecraft/mc-mods/iron-chests/files/2230908) | Siete cofres de 45 a 108 ranuras. En los cofres grandes, agáchate y abre con la mano vacía para acceder a la segunda página. | DirtChest, transparencia del cofre de cristal, animación de tapa y artículos portátiles de actualización. |
| [ObsidiPlates 1.7.10](https://www.curseforge.com/minecraft/mc-mods/obsidiplates/files/2210527) | Placa de obsidiana que activa redstone únicamente al pisarla un jugador. | Placas con otros filtros, modo silencioso e inversiones configurables. |
| [Extra Utilities 1.7.10](https://www.curseforge.com/minecraft/mc-mods/extra-utilities/files/2264383) | Ocho niveles de adoquín comprimido con descompresión y textura de Extra Utilities. | Compresión de otros materiales, máquinas, generadores, teletransporte y resto de utilidades. |
| [Pam's HarvestCraft 1.7.10](https://www.curseforge.com/minecraft/mc-mods/pams-harvestcraft/files/2270206) | Harina, masa, tostadas, sándwich, zumos, compota y tarta con iconos originales. | Cultivos, utensilios y catálogo de alimentos completo. |
| [UsefulFood 1.7.10](https://www.curseforge.com/minecraft/mc-mods/usefulfood/files/2259526) | Once alimentos y bebidas comestibles con sus iconos originales, incluidos sándwiches y zumos. | Resto del catálogo histórico, pasteles colocables y estados de los recipientes. |
| [Iron Backpacks 1.7.10](https://www.curseforge.com/minecraft/mc-mods/iron-backpacks/files/2339301) | Cuatro niveles de mochilas con sus iconos e inventarios portátiles persistentes. | Pantalla, capacidades históricas por nivel y filtros y mejoras originales. |
| [Stackie 1.7.10](https://www.curseforge.com/minecraft/mc-mods/stackie/files/2248339) | Agrupa objetos caídos compatibles en un radio de tres bloques, conservando el máximo de pila del juego. | Agrupación de orbes y pilas en suelo por encima del límite estándar. |
| [Rope Bridge 1.7.10](https://www.curseforge.com/minecraft/mc-mods/rope-bridge/files/2282214) | Herramienta original y tablones visualmente diferenciados, con pasarela recta entre dos bordes. | Gancho animado, diagonales, cuerdas, escaleras y otros tipos de madera. |
| [Hopper Ducts 1.7.10](https://www.curseforge.com/minecraft/mc-mods/hopper-ducts/files/2211247) | Conducto y tolva con rejilla, ambos con inventario y transferencia descendente. | Orientaciones laterales y ascendentes y filtrado de la rejilla original. |
