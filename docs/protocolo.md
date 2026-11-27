# Protocolo experimental

Fijado el 27 de noviembre de 2026 (día 12), antes del experimento final.

## Banco de ejercicios

36 ejercicios en `src/agente_ia_dia/entorno/banco/`:

- 12 originales: siete adaptados de los controles 2 del Taller de Programación y cinco propios con funciones.
- 24 nuevos: adaptados de Control 1, certámenes 1 y 2, exámenes y guías del Taller, más seis escritos en el mismo estilo con funciones. Ninguno usa listas, diccionarios, archivos ni `import`.

## Episodio

Cada episodio sortea, con su semilla, 8 ejercicios de práctica y 4 de postprueba entre los ejercicios disponibles.

## Partición

| | Semillas | Ejercicios |
|---|---|---|
| Desarrollo | 1 a 200 | 25: los 12 originales y 13 nuevos |
| Reservado | 201 a 300 | los 36, incluidos 11 nuevos que solo aparecen aquí |

Las semillas reservadas son un tercio del total. Los 11 ejercicios reservados se sortearon entre los 24 nuevos con `random.Random(2026)` y llevan `reservado = true` en su archivo: `cajas_reparto`, `cupon`, `empanadas`, `estacion`, `feria`, `impresora`, `multa_velocidad`, `panamericanos`, `parejas`, `sala_ensayo` y `temperaturas`. `cargar_banco()` los omite salvo que se pida `reservados=True`, y `episodio` los incluye solo con semillas reservadas. Durante el desarrollo no se corre nada con semillas reservadas.

Todas las condiciones se corren con las mismas semillas (diseño pareado). Los perfiles siguen siendo bajo, medio y alto.

El conjunto de pistas de H3 usa solo los 12 ejercicios originales, para que se pueda reproducir igual que cuando se generó.
