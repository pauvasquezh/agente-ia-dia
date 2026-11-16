# Estudiante simulado

Este documento describe el modelo del estudiante simulado y la fuente de cada parámetro. Se completa a medida que se construye.

## 1. Dominio oculto y código con errores (16 de noviembre de 2026)

### Dominio

El estudiante tiene un dominio por componente de conocimiento (variables, condicionales, ciclos y funciones): un número entre 0 y 1. El agente nunca lo ve.

### Cómo escribe un programa

Cada ejercicio está dividido en pasos y cada paso ejercita un componente. El estudiante recorre los pasos en orden. En cada uno, la probabilidad de hacerlo bien es su dominio del componente de ese paso. Si se equivoca, comete un error en ese paso.

El programa que entrega es la solución correcta con el texto de cada error puesto en lugar del texto correcto. Así el agente recibe código real, y el resultado de cada caso de prueba sale de ejecutarlo.

Con este modelo, un estudiante con dominio 0,9 en todo resuelve cerca de la mitad de los ejercicios sin ayuda, porque cada ejercicio tiene siete u ocho pasos. Con dominio 0,6 casi no resuelve ninguno al primer intento.

### De dónde salen los errores

Hay dos fuentes:

- **Errores anotados.** Cada ejercicio trae, por paso, errores típicos de estudiantes de programación inicial. Cada uno tiene una descripción, el texto correcto y el texto errado. En cinco ejercicios vienen de la lista de errores esperables de las pautas de los controles en que se basan. En `estacionamiento`, que no tiene pauta, se escribieron con el mismo criterio.
- **Alteraciones automáticas.** Si un paso no tiene errores anotados, se usa una alteración automática de la solución para el componente de ese paso. Las alteraciones posibles son:

  | Componente | Dónde | Cambios |
  |---|---|---|
  | Variables | cualquier línea | `+=` o `-=` por `=`; un valor inicial 0 por 1 |
  | Condicionales | líneas `if` y `elif` | `<=` por `<` y al revés; `>=` por `>` y al revés; `==` por `!=` y al revés; `and` por `or` y al revés |
  | Ciclos | líneas `while` y `for` | los mismos de condicionales; `range(1, n)` por `range(n)`; quitar el `+ 1` del final de un `range` |
  | Funciones | líneas `return` | guardar el valor en una variable en vez de retornarlo |

  Solo se usan las alteraciones que hacen fallar algún caso de prueba.

Una prueba automática revisa que cada error anotado y cada alteración haga fallar al menos un caso.

### Limitaciones

- Una alteración automática se elige por componente y no por paso, así que puede caer en una línea de otro paso del mismo componente.
- Si dos errores tocan el mismo texto, solo queda el primero.
- El estudiante todavía no reacciona a la ayuda, no aprende y no abandona. Eso corresponde a la parte 2.
