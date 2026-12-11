# Los 20 mods de prueba

Diez ediciones de 1.6.4 y diez de 1.7.10. Todos los JAR de salida son para **Minecraft Java 26.3 / Fabric**. Son adaptaciones parciales. Esta lista describe la implementación actual, no una promesa de equivalencia completa.

## BiblioCraft · 1.6.4

- **Edición de prueba:** `BiblioCraft[v1.5.5].zip`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/bibliocraft/files/2229127).
- **Créditos:** Joseph 'Nuchaz' Sinclair.
- **Se implementó:** Estantería de libros, estante común y estante de pociones con almacenamiento persistente.
- **Se modificó:** Tres estanterías usan almacenamiento persistente y menús modernos; no reproducen el renderizado de los objetos colocados ni los filtros originales.
- **Pendiente o fuera de alcance:** Etiquetas, renderizado del contenido, filtros por objeto y muebles restantes.
- **Por qué se prueba:** Contenedores y ZIP antiguo.
- **SHA-256 del original:** `1357a02ed71fd6787542b1c8880cecfb1f6af0d49a8641204853cc0ac117976b`.

## Natura · 1.6.4

- **Edición de prueba:** `Natura_mc1.6.X_2.1.14.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/natura/files/772550).
- **Créditos:** mDiyo, Slime Knights. Créditos adicionales del original: Samtrion.
- **Se implementó:** Cuatro nubes y cuatro criaturas del Nether registradas: Imp, Nitro Creeper y Heatscar Spiders adultos y jóvenes.
- **Se modificó:** Las cuatro criaturas usan tipos propios con IA y modelos base modernos. La adulta Heatscar Spider genera dos crías; las reglas de aparición y el aspecto geométrico no son réplicas exactas.
- **Pendiente o fuera de alcance:** Árboles, cultivos, flechas, animaciones de Imp y reglas exactas de generación originales.
- **Por qué se prueba:** JAR multimod, comportamiento de caída y materiales.
- **SHA-256 del original:** `b4c7f6ce89e36bbef9d0f0505e51204f01ecb9192556bad1ebe9e563524ac922`.

## Carpenter's Blocks · 1.6.4

- **Edición de prueba:** `Carpenter's Blocks v3.2.8.6 - MC 1.6.4.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/carpenters-blocks/files/2231586).
- **Créditos:** Mineshopper.
- **Se implementó:** Bloque de carpintero que acepta cuatro revestimientos persistentes.
- **Se modificó:** El revestimiento se limita a cuatro materiales implementados. No admite la selección arbitraria de cubiertas y formas del original.
- **Pendiente o fuera de alcance:** Pendientes, puertas, herramientas originales y revestimientos arbitrarios.
- **Por qué se prueba:** Normalización de registros y estados de bloque.
- **SHA-256 del original:** `40b1118719907a241b0661b152d05a5af52ae36ec5b6bebe142db506ad499b78`.

## Random Things · 1.6.4

- **Edición de prueba:** `Random_Things_v._1.9__MC_1.6.4_.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/random-things/files/787782).
- **Créditos:** lumien. Créditos adicionales del original: Created by Lumien.
- **Se implementó:** Cuatro lámparas de colores conmutables por redstone.
- **Se modificó:** El catálogo se reduce a cuatro lámparas conmutables; usa los estados y tintes del runtime moderno.
- **Pendiente o fuera de alcance:** Detectores, teleportación y resto de los colores y utilidades.
- **Por qué se prueba:** Bloques con estado lit y variantes antiguas.
- **SHA-256 del original:** `cc3b350aed5a41b48da68ebcea27cb156c4eed6347bf060bbdbb00b5109faa49`.

## Tinkers' Mechworks · 1.6.4

- **Edición de prueba:** `TMechworks_mc1.6.4_0.1.6.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/tinkers-mechworks/files/784610).
- **Créditos:** mDiyo, Pillbox. Créditos adicionales del original: Slime Knights.
- **Se implementó:** Puente levadizo accionado por redstone, que extiende hasta cuatro paneles hacia el este.
- **Se modificó:** Puente fijo hacia el este, de hasta cuatro paneles, activado por redstone. No consume un inventario configurable de bloques como el sistema histórico.
- **Pendiente o fuera de alcance:** Inventario de bloques, direcciones configurables, cables y otros mecanismos.
- **Por qué se prueba:** Tick programado y señal de redstone.
- **SHA-256 del original:** `e8e599a8c657f192ff50f579393ce071bfd798f8921cb3cee87ab41391f20013`.

## Treecapitator · 1.6.4

- **Edición de prueba:** `[1.6.4]TreeCapitator.Forge.1.6.4.r06.Universal.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/treecapitator/files/2218762).
- **Créditos:** DaftPVF, bspkrs, Lunatrius. Créditos adicionales del original: Original by DaftPVF, currently maintained by bspkrs; additional credit to Lunatrius, AtomicStryker, ScottKillen, MisterFiber.
- **Se implementó:** Tala encadenada de hasta 48 troncos conectados del mismo tipo al cortar con hacha.
- **Se modificó:** Límite fijo de 48 troncos conectados del mismo tipo y uso de hacha. No importa la configuración ni el algoritmo completo de árboles antiguos.
- **Pendiente o fuera de alcance:** Compatibilidad con árboles de otros mods, búsqueda diagonal y configuración histórica.
- **Por qué se prueba:** Mod basado en eventos sin registros de objetos.
- **SHA-256 del original:** `67629c8d401c872267f1b6b2da10719089ffa599412bc104aa7d8cbd531892fb`.

## VeinMiner · 1.6.4

- **Edición de prueba:** `VeinMiner.0.12.3_MC1.6.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/veinminer/files/2203202).
- **Créditos:** Portablejim.
- **Se implementó:** Minería encadenada de hasta 32 menas del mismo tipo al picar agachado.
- **Se modificó:** Se activa al minar agachado, con límite de 32 menas del mismo tipo. Sustituye las teclas, listas y perfiles de herramientas originales.
- **Pendiente o fuera de alcance:** Teclas configurables, listas históricas y perfiles por herramienta.
- **Por qué se prueba:** Mod basado en eventos y etiquetas compartidas.
- **SHA-256 del original:** `a8098f681ae584ad09398d9fc2aff5d7348697ef5fffc039fb02353f6dad37ac`.

## Backpacks! · 1.6.4

- **Edición de prueba:** `backpacks 1.6.4 - 3.0.1.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/backpacks/files/2217290).
- **Créditos:** Brad16840. Créditos adicionales del original: Created by Brad16840.
- **Se implementó:** Mochila de cuero con inventario portátil persistente mediante el componente bundle.
- **Se modificó:** La mochila es un BundleItem con BUNDLE_CONTENTS. Se maneja con las interacciones del bundle moderno, no con una ventana de cuadrícula. Capacidad ponderada estándar del bundle: no equivale a una mochila de múltiples stacks. No hay recogida automática, filtros, tintes ni mejoras originales.
- **Pendiente o fuera de alcance:** Tamaños y pantalla de cuadrícula originales, tintes y mejoras.
- **Por qué se prueba:** Componentes de ítem y guardado de inventario.
- **SHA-256 del original:** `ac9621f4f5beb152e035b37128b08777096b03252cf90992d7cc263b20b845b4`.

## SimpleOres · 1.6.4

- **Edición de prueba:** `[1.6.4] SimpleOres 2 Core v1.3.2.zip`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/simpleores/files/2221773).
- **Créditos:** AleXndrTheGr8st. Créditos adicionales del original: Created by AleXndrTheGr8st.
- **Se implementó:** Cinco menas originales con generación y fundición, incluido ónice en el Nether.
- **Se modificó:** Se usan generación moderna y recetas de fundición para las cinco menas; las alturas, frecuencia y balance no reproducen el original.
- **Pendiente o fuera de alcance:** Herramientas, armaduras y balance de generación del original.
- **Por qué se prueba:** Lang XML antiguo, gen. de minerales y fundición.
- **SHA-256 del original:** `40d6dec5aaef51427da579d023fcb8c95a2bfc1f361c63cd435fbf45217eaca2`.

## NetherOres · 1.6.4

- **Edición de prueba:** `NetherOres-2.2.2-55.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/netherores/files/778725).
- **Créditos:** PowerCrystals, TehKrush, AtomicStryker, skyboy026.
- **Se implementó:** Ocho menas del Nether, el bloque infestado y Hellfish como criatura registrada y resistente al fuego.
- **Se modificó:** Generación moderna de ocho menas y un bloque infestado que libera Hellfish. La criatura usa un modelo base moderno; no hay explosiones de menas ni enfado de piglins.
- **Pendiente o fuera de alcance:** Reacción de piglins, explosiones de las menas, compatibilidad con otros mods y resto de minerales históricos.
- **Por qué se prueba:** Recursos en rutas no estándar y generación por dimensión.
- **SHA-256 del original:** `2b13cb7d82e35d90b21f5103913a1a9ced6e01dcf6c2056126d8ceaf4c01e29f`.

## Falling Meteors Mod · 1.7.10

- **Edición de prueba:** `meteors-1.7.10-2.14.3.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/falling-meteors-mod/files/2242266).
- **Créditos:** AlexDGr8r. Créditos adicionales del original: Code/textures: AlexDGr8r. Other Textures: Firecat1311, SLuRsniper24.
- **Se implementó:** Caídas e impactos, Alien Creeper y Comet Kitty con tipos propios, escudo, congelador y equipo.
- **Se modificó:** Impactos, invocación, escudo a 24 bloques, detectores, temporizador, congelador y equipo son implementaciones modernas del comportamiento seleccionado. Alien Creeper y Comet Kitty tienen IDs propios pero usan rigs modernos de creeper y gato. Las pantallas, efectos y balance históricos no son idénticos.
- **Pendiente o fuera de alcance:** Geometría y animaciones exactas, efectos especiales, interfaces y ajustes históricos.
- **Por qué se prueba:** Subclases, metadatos, recetas, recursos y comportamiento.
- **SHA-256 del original:** `0120ad0559722f0090b8a1554a226e20bfffc6801a9c7874052f5d40dd4e5654`.

## Iron Chests · 1.7.10

- **Edición de prueba:** `ironchest-1.7.10-6.0.62.742-universal.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/iron-chests/files/2230908).
- **Créditos:** cpw. Créditos adicionales del original: By cpw, based on an original idea by Lishid.
- **Se implementó:** Siete cofres de 45 a 108 ranuras. En los cofres grandes, agáchate y abre con la mano vacía para acceder a la segunda página.
- **Se modificó:** Menús modernos con páginas para capacidades grandes. Abrir agachado y con la mano vacía accede a la segunda página. El cofre de cristal no muestra el contenido a través de sus caras; no hay actualización portátil original ni animación de tapa.
- **Pendiente o fuera de alcance:** DirtChest, transparencia del cofre de cristal, animación de tapa y artículos portátiles de actualización.
- **Por qué se prueba:** Metadatos JSON no estrictos y contenedores de varias capacidades.
- **SHA-256 del original:** `a300fcf2c43ab26eb1eb380a13efdcc6c1c46f0a502da219a4b58337df52ef7b`.

## ObsidiPlates · 1.7.10

- **Edición de prueba:** `ObsidiPlates-1.7.10-universal-3.0.0.18.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/obsidiplates/files/2210527).
- **Créditos:** Myrathi. Créditos adicionales del original: JadedCat: because she asked for it :).
- **Se implementó:** Placa de obsidiana que activa redstone únicamente al pisarla un jugador.
- **Se modificó:** Placa filtrada a jugadores con lógica de redstone moderna; no ofrece las variantes ni configuraciones históricas.
- **Pendiente o fuera de alcance:** Placas con otros filtros, modo silencioso e inversiones configurables.
- **Por qué se prueba:** Constructor de placa y consulta diferenciada de entidades.
- **SHA-256 del original:** `c248122e9af4ec1e5ef30b0dead05288dced3d3d0f9e3d7ae199bd2058f73def`.

## Extra Utilities · 1.7.10

- **Edición de prueba:** `extrautilities-1.2.12.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/extra-utilities/files/2264383).
- **Créditos:** RWTema.
- **Se implementó:** Ocho niveles de adoquín comprimido con descompresión y textura de Extra Utilities.
- **Se modificó:** Solo ocho niveles de adoquín comprimido y sus recetas reversibles. No porta el sistema de máquinas o energía del mod.
- **Pendiente o fuera de alcance:** Compresión de otros materiales, máquinas, generadores, teletransporte y resto de utilidades.
- **Por qué se prueba:** Compresión reversible con ingredientes propios.
- **SHA-256 del original:** `a1941ee4d4b965c4d2ddc6ec0e0b1eb3f3ff8c8b492a18a25b5fcf27c67ba58b`.

## Pam's HarvestCraft · 1.7.10

- **Edición de prueba:** `Pam's HarvestCraft 1.7.10Lb.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/pams-harvestcraft/files/2270206).
- **Créditos:** Pamela Collins.
- **Se implementó:** Harina, masa, tostadas, sándwich, zumos, compota y tarta con iconos originales.
- **Se modificó:** Los alimentos seleccionados usan componentes comestibles y recetas modernas; no incluyen la cadena agrícola ni los utensilios del original.
- **Pendiente o fuera de alcance:** Cultivos, utensilios y catálogo de alimentos completo.
- **Por qué se prueba:** Claves de traducción duplicadas y cadenas de fabricación.
- **SHA-256 del original:** `b0dc253702948d19d9c2d5191ae78ae022b65fac73210ca7313d7ef3b1cd7a57`.

## UsefulFood · 1.7.10

- **Edición de prueba:** `UsefulFood-1.7.10-1.4.5.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/usefulfood/files/2259526).
- **Créditos:** Silentspy, Bockwurst.
- **Se implementó:** Once alimentos y bebidas comestibles con sus iconos originales, incluidos sándwiches y zumos.
- **Se modificó:** Los once alimentos y bebidas usan consumo moderno. No reproduce pasteles colocables ni todos los estados de recipientes.
- **Pendiente o fuera de alcance:** Resto del catálogo histórico, pasteles colocables y estados de los recipientes.
- **Por qué se prueba:** Registros dentro de constructores de alimentos.
- **SHA-256 del original:** `170130436d9c65149f9b8d5d0d6b45c38b417ae3239db2794f410a5f1f568918`.

## Iron Backpacks · 1.7.10

- **Edición de prueba:** `IronBackpacks-1.7.10-1.2.20.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/iron-backpacks/files/2339301).
- **Créditos:** gr8pefish. Créditos adicionales del original: cpw, sapient, #minecraftforge (especially diesieben07), TehNut.
- **Se implementó:** Cuatro niveles de mochilas con sus iconos e inventarios portátiles persistentes.
- **Se modificó:** Los cuatro niveles son BundleItem con el mismo almacenamiento ponderado estándar de bundle. Los nombres y recetas de progresión no implican más ranuras o capacidad por nivel. No hay cuadrícula, filtros, automatización ni mejoras del original.
- **Pendiente o fuera de alcance:** Pantalla, capacidades históricas por nivel y filtros y mejoras originales.
- **Por qué se prueba:** Dos variantes de transporte de inventario.
- **SHA-256 del original:** `26e84f517c7ed856df3aa711d2d749ee8757d60ee6f5da1dc0741456b0b9b457`.

## Stackie · 1.7.10

- **Edición de prueba:** `Stackie-1.7.10-1.6.0.36-universal.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/stackie/files/2248339).
- **Créditos:** Lunatrius.
- **Se implementó:** Agrupa objetos caídos compatibles en un radio de tres bloques, conservando el máximo de pila del juego.
- **Se modificó:** Agrupación a tres bloques que respeta el máximo de stack moderno. No crea superpilas sobre el límite y no agrupa orbes de experiencia.
- **Pendiente o fuera de alcance:** Agrupación de orbes y pilas en suelo por encima del límite estándar.
- **Por qué se prueba:** Eventos de nivel sin inventario ni recetas propias.
- **SHA-256 del original:** `b4e1792ebfb98d25e16681b68cb9ccfcc7a3c99c6b8eef83b2f97de73a8c4384`.

## Rope Bridge · 1.7.10

- **Edición de prueba:** `RopeBridge-v1.3-mc1.7.10.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/rope-bridge/files/2282214).
- **Créditos:** czechmate777. Créditos adicionales del original: Created by czechmate777.
- **Se implementó:** Herramienta original y tablones visualmente diferenciados, con pasarela recta entre dos bordes.
- **Se modificó:** La herramienta crea una pasarela recta con paneles propios; no implementa el disparo y gancho animado, cuerdas o diagonales históricas.
- **Pendiente o fuera de alcance:** Gancho animado, diagonales, cuerdas, escaleras y otros tipos de madera.
- **Por qué se prueba:** Interacción con ítems, inventario y edición limitada del mundo.
- **SHA-256 del original:** `740040f00da476478b3b61365d6b3d0bb078cc3ef426fa198e228d6db6bfc98d`.

## Hopper Ducts · 1.7.10

- **Edición de prueba:** `hopperductmod-1.7.10-1.3.2.jar`. [Descarga/proyecto original](https://www.curseforge.com/minecraft/mc-mods/hopper-ducts/files/2211247).
- **Créditos:** FyberOptic. Créditos adicionales del original: By FyberOptic.
- **Se implementó:** Conducto y tolva con rejilla, ambos con inventario y transferencia descendente.
- **Se modificó:** Conducto y tolva de rejilla conservan inventario, pero solo transfieren hacia abajo. No existe el transporte hacia cualquier dirección ni el filtro de rejilla original.
- **Pendiente o fuera de alcance:** Orientaciones laterales y ascendentes y filtrado de la rejilla original.
- **Por qué se prueba:** Tick de bloque, redstone y transferencia a contenedores vanilla.
- **SHA-256 del original:** `d4eb6a9ea8a90ea86f2f6c43b8b8dd7542da920792d38ea6f209df26e2e7692f`.
