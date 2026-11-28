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

## Análisis

La postprueba se compara semilla por semilla con la prueba de Wilcoxon de una cola, con los valores p ajustados por Holm en las nueve comparaciones (H1 contra el pipeline fijo y H2 contra la escalera y la escalera de ritmo 2, en cada perfil). Las diferencias llevan un intervalo de 95% por bootstrap de las semillas. H1 se cumple si el valor p ajustado es menor que 0,05 y el agente resuelve al menos 30% más. H2 se cumple si el valor p ajustado es menor que 0,05 y el límite superior del intervalo de la diferencia en estudiantes que dejan la unidad no pasa de 5 puntos.

## Corrida reservada

El agente no se cambió después del experimento de desarrollo (día 13). La corrida con las semillas reservadas se hizo una sola vez, el 27 de noviembre de 2026.

## Sensibilidad

Se cambia de a uno cada parámetro del estudiante simulado, con un valor más bajo y uno más alto que el usado, y se corren el agente, el pipeline fijo y las dos escaleras con las semillas 1 a 100. Los cambios están en `SENSIBILIDAD` de `experimento.py`:

| Parámetro | Usado | Valores probados |
|---|---|---|
| Dependencia de la IA | 0,05 | 0 y 0,10 |
| Aprendizaje al ver la solución | 0,03 | 0,01 y 0,06 |
| Abandono por ciclo | 0,05 | 0,025 y 0,10 |
| Corrección tras pregunta y tras pista | 0,30 y 0,45 | 0,20 y 0,35; 0,40 y 0,55 |
