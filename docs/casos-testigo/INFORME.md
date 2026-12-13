# Casos testigo · avance

Los resultados de análisis indican referencias posibles, no garantizan que el mod registre realmente cada sistema. Algunos JAR incluyen bibliotecas compartidas. La conversión genérica actual no implementa biomas, dimensiones ni pantallas.

| Mod | Origen | Resultado observado |
| --- | --- | --- |
| natura | 1.6.4 | Convertido parcialmente: 1 objetos, 4 bloques, 4 recetas |
| natura | 1.7.10 | Error: Se necesita al menos una receta, un objeto o un bloque convertible. Posible uso de biomas: requiere revisión y adaptación; no se convierte automáticamente. Posible uso de dimensiones: requiere revisión y adaptación; no se convierte automáticamente. P |
| minefactory-reloaded | 1.6.4 | Error: El archivo declara varios mods. Selecciona el ID en portcraft.json o en un plan explícito. |
| extra-utilities | 1.7.10 | Convertido parcialmente: 0 objetos, 8 bloques, 16 recetas |
| ender-io | 1.6.4 | Error: Se necesita al menos una receta, un objeto o un bloque convertible. Posible uso de dimensiones: requiere revisión y adaptación; no se convierte automáticamente. Posible uso de interfaces y crafteo: requiere revisión y adaptación; no se convierte auto |
| ender-io | 1.7.10 | Error: Se necesita al menos una receta, un objeto o un bloque convertible. Posible uso de dimensiones: requiere revisión y adaptación; no se convierte automáticamente. Posible uso de interfaces y crafteo: requiere revisión y adaptación; no se convierte auto |
| thermal-expansion | 1.6.4 | Error: Se necesita al menos una receta, un objeto o un bloque convertible. Posible uso de biomas: requiere revisión y adaptación; no se convierte automáticamente. Posible uso de interfaces y crafteo: requiere revisión y adaptación; no se convierte automátic |
| openblocks | 1.7.10 | Error: Se necesita al menos una receta, un objeto o un bloque convertible. Posible uso de biomas: requiere revisión y adaptación; no se convierte automáticamente. Posible uso de dimensiones: requiere revisión y adaptación; no se convierte automáticamente. P |
| craftguide | 1.6.4 | Error: HTTP Error 403: Forbidden |
| craftguide | 1.7.10 | Error: Se necesita al menos una receta, un objeto o un bloque convertible. Posible uso de interfaces y crafteo: requiere revisión y adaptación; no se convierte automáticamente. Posible uso de interfaz de cliente: requiere revisión y adaptación; no se convie |
| notenoughitems | 1.6.4 | Error: Versión de origen sin resolver (1.6.2). Indica 1.6.4 o 1.7.10 en el plan. |
| notenoughitems | 1.7.10 | Error: Se necesita al menos una receta, un objeto o un bloque convertible. Posible uso de biomas: requiere revisión y adaptación; no se convierte automáticamente. Posible uso de dimensiones: requiere revisión y adaptación; no se convierte automáticamente. P |
| mapwriter | 1.6.4 | Error: Se necesita al menos una receta, un objeto o un bloque convertible. Posible uso de interfaz de cliente: requiere revisión y adaptación; no se convierte automáticamente. Se recuperaron fuentes del bytecode. Revisa las equivalencias y la lógica omitida |
| tinkers-construct | 1.6.4 | Error: HTTP Error 403: Forbidden |
| tinkers-construct | 1.7.10 | Error: HTTP Error 403: Forbidden |

Los datos originales están en casos-locales.json y resultados.json. Las descargas rechazadas con 403 no se consideran probadas. Los resultados de perfiles conocidos no demuestran que biomas, dimensiones o pantallas hayan sido portados.

Quedan pendientes los 16 casos solicitados distribuidos exactamente por categoría y versión, implementar conversiones funcionales de esos sistemas y ejecutarlas dentro del juego.
