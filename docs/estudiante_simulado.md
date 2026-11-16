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

## 2. Respuesta a la ayuda, aprendizaje y abandono (16 de noviembre de 2026)

Los valores se fijaron el 16 de noviembre de 2026, antes de correr experimentos. Están como constantes al inicio de `entorno/estudiante.py` y `entorno/episodio.py`.

### Dominio inicial

| Perfil | Probabilidad de hacer bien un paso | Fuente |
|---|---|---|
| Bajo | 0,55 | Percentil 25 del acierto inicial en 27 conjuntos de datos de tutores (Koedinger et al., 2023) |
| Medio | 0,65 | Mediana del mismo estudio. En un curso inicial de Python el acierto inicial por componente va de 0,48 a 0,59 (Demirtaş et al., 2024) |
| Alto | 0,75 | Percentil 75 del mismo estudio |

El dominio de cada componente se sortea en el valor del perfil ± 0,10, porque el ajuste mejora cuando los parámetros varían por habilidad (Corbett y Anderson, 1995).

El modelo no separa descuido y adivinanza del dominio: el dominio es directamente la probabilidad observada de hacer bien un paso.

### Probabilidad de corregir cada error en un ciclo

| Ayuda | Nombre en el código | Valor | Respaldo |
|---|---|---|---|
| No intervenir | `ninguna` | 0,20 | Con solo el veredicto del corrector, 69% de quienes fallan el primer envío termina corrigiendo (Kyrilov y Noelle, 2016; porcentaje calculado a partir de sus datos) |
| Pregunta socrática | `pregunta` | 0,30 | Supuesto. Las pistas abstractas destraban poco a quienes recién empiezan (Xiao et al., 2024, con 12 participantes) |
| Pista conceptual | `pista` | 0,45 | La ayuda sin código para corregir un programa fue útil en 42% de los casos (Kazemitabaar et al., 2024) |
| Caso de prueba que falla | `caso` | 0,50 | Supuesto por analogía: entre 41% y 58% de las pistas de siguiente paso se siguen (Price et al., 2017) |
| Solución completa | `solucion` | 0,90 | Con el código entregado, entre 80% y 91% completa bien la tarea (Kazemitabaar et al., 2023) |

Ningún estudio mide estos cinco tipos de ayuda por separado. El orden tiene respaldo; las magnitudes son supuestos.

### Ganancia de aprendizaje

Cada paso que queda bien acerca el dominio de su componente a 1 en una fracción de lo que falta.

| Cómo quedó bien el paso | Fracción | Respaldo |
|---|---|---|
| A la primera | 0,08 | Unas 7 oportunidades para pasar de 65% a 80% de acierto (Koedinger et al., 2023) |
| Corregido sin ayuda o con pregunta socrática | 0,12 | Una pista con pregunta de autoexplicación dio 68% en la tarea siguiente, frente a 49% con la pista sola (Marwan et al., 2019) |
| Corregido con pista conceptual | 0,09 | Supuesto: entre las dos anteriores |
| Corregido con caso de prueba | 0,08 | Supuesto: igual que la base |
| Corregido con la solución | 0,03 | Recibir la respuesta bajó 17% el resultado del examen sin ayuda (Bastani et al., 2025). No es cero, porque la solución leída con atención también enseña (Shih et al., 2008) |

La ganancia es la misma para los tres perfiles, porque la tasa de aprendizaje varía poco entre estudiantes (Koedinger et al., 2023).

### Dependencia de la solución

Cada solución completa que el estudiante recibe reduce en 5% lo que aprende de ahí en adelante, en cualquier paso (`DEPENDENCIA = 0.05`). Con tres soluciones recibidas, por ejemplo, aprende 0,95 × 0,95 × 0,95 = 86% de lo normal.

**Por qué se agregó.** La primera corrida, sin dependencia, dio que entregar siempre la solución rendía igual en la postprueba que las ayudas menos reveladoras (tabla al final). Eso contradice la evidencia: en Bastani et al. (2025), quienes recibían las respuestas rindieron 17% peor en el examen sin ayuda, y quienes usaban un tutor con salvaguardas rindieron igual que el grupo de control.

**Cómo se eligió el valor.** Es una calibración. Se probaron ocho valores con 300 episodios cada uno en el perfil medio, y se eligió el que deja al pipeline fijo 17% por debajo de «siempre pista»:

| Dependencia | Postprueba con pipeline fijo | Postprueba con «siempre pista» |
|---|---|---|
| 0 | 0,64 | 0,66 |
| **0,05** | **0,55** | 0,66 |
| 0,10 | 0,45 | 0,66 |
| 0,15 | 0,37 | 0,66 |
| 0,20 | 0,31 | 0,66 |

**Lo que esto implica.** Que el pipeline fijo rinda peor que las pistas es un supuesto del simulador y no un resultado del experimento. La hipótesis H1 queda determinada por este parámetro. Por eso los experimentos se corren con tres valores de dependencia (0; 0,05 y 0,10) y las conclusiones se formulan como «bajo qué supuestos conviene regular la ayuda».

**Debilidades.** Bastani et al. midieron matemáticas en secundaria durante cuatro sesiones, no programación. Se asumió que «siempre pista» equivale a su tutor con salvaguardas. La forma del efecto (una reducción multiplicativa por cada solución) es la más simple entre varias posibles. Se calibró solo con el perfil medio.

### Abandono

- **Del ejercicio.** Después de un intento fallido, el estudiante abandona el ejercicio con probabilidad 0,05 por cada ciclo seguido sin corregir ningún error (0,05; 0,10; 0,15). El ancla es un abandono de 5% a 10% por ejercicio (Kyrilov y Noelle, 2016; Botelho, Varatharaj, Patikorn et al., 2019). Que el riesgo crezca es un supuesto.
- **De la unidad.** Cuando abandona un ejercicio, deja toda la unidad con probabilidad 0,25. Es un supuesto sin fuente y entra al análisis de sensibilidad.

### Episodio

- El banco se desordena con la semilla: ocho ejercicios para la práctica y cuatro para la postprueba.
- En la práctica hay hasta 10 intentos por ejercicio. Después de cada intento fallido, la política elige una ayuda.
- En la postprueba no hay ayuda y hay hasta 3 intentos por ejercicio.
- Quien deja la unidad rinde igual la postprueba.
- El desempeño del episodio es la proporción de ejercicios de la postprueba resueltos.

### Corridas de referencia

Proporción de la postprueba resuelta y, entre paréntesis, proporción de ejercicios de práctica abandonados. Las políticas dan siempre la misma ayuda.

**Con dependencia 0,05 (200 semillas por celda)**

| Política | Bajo | Medio | Alto |
|---|---|---|---|
| Sin ayuda | 0,56 (0,38) | 0,61 (0,35) | 0,71 (0,33) |
| Siempre pregunta | 0,63 (0,24) | 0,65 (0,24) | 0,72 (0,21) |
| Siempre pista | 0,61 (0,10) | 0,67 (0,10) | 0,75 (0,12) |
| Siempre caso de prueba | 0,60 (0,08) | 0,67 (0,08) | 0,76 (0,09) |
| Pipeline fijo (siempre solución) | 0,45 (0,00) | 0,55 (0,00) | 0,66 (0,01) |

Con 200 semillas, el error estándar de cada celda es cercano a 0,02. Las diferencias entre pregunta, pista y caso de prueba están dentro de ese margen.

**Sin dependencia (30 semillas por celda, primera corrida)**

| Política | Bajo | Medio | Alto |
|---|---|---|---|
| Sin ayuda | 0,49 | 0,57 | 0,65 |
| Siempre pregunta | 0,56 | 0,64 | 0,72 |
| Siempre pista | 0,52 | 0,63 | 0,73 |
| Siempre caso de prueba | 0,52 | 0,61 | 0,77 |
| Pipeline fijo (siempre solución) | 0,55 | 0,63 | 0,70 |

## Referencias

- Bastani, H., Bastani, O., Sungu, A., Ge, H., Kabakcı, Ö., y Mariman, R. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. *Proceedings of the National Academy of Sciences, 122*(26), e2422633122. https://doi.org/10.1073/pnas.2422633122
- Botelho, A. F., Varatharaj, A., Patikorn, T., Doherty, D., Adjei, S. A., y Beck, J. E. (2019). Developing early detectors of student attrition and wheel spinning using deep learning. *IEEE Transactions on Learning Technologies*. https://doi.org/10.1109/TLT.2019.2912162
- Corbett, A. T., y Anderson, J. R. (1995). Knowledge tracing: Modeling the acquisition of procedural knowledge. *User Modeling and User-Adapted Interaction, 4*(4), 253-278. https://doi.org/10.1007/BF01099821 (El artículo impreso dice 1995; la editorial lo registra como 1994.)
- Demirtaş, M. A., Fowler, M., y Cunningham, K. (2024). Reexamining learning curve analysis in programming education: The value of many small problems. *Proceedings of the 17th International Conference on Educational Data Mining*.
- Kazemitabaar, M., Chow, J., Ma, C. K. T., Ericson, B. J., Weintrop, D., y Grossman, T. (2023). Studying the effect of AI code generators on supporting novice learners in introductory programming. *CHI '23*. https://doi.org/10.1145/3544548.3580919
- Kazemitabaar, M., Ye, R., Wang, X., Henley, A. Z., Denny, P., Craig, M., y Grossman, T. (2024). CodeAid: Evaluating a classroom deployment of an LLM-based programming assistant that balances student and educator needs. *CHI '24*. https://doi.org/10.1145/3613904.3642773
- Koedinger, K. R., Carvalho, P. F., Liu, R., y McLaughlin, E. A. (2023). An astonishing regularity in student learning rate. *Proceedings of the National Academy of Sciences, 120*(13), e2221311120. https://doi.org/10.1073/pnas.2221311120
- Kyrilov, A., y Noelle, D. C. (2016). Do students need detailed feedback on programming exercises and can automated assessment systems provide it? *Journal of Computing Sciences in Colleges, 31*(4). (Páginas por confirmar.)
- Marwan, S., Williams, J. J., y Price, T. (2019). An evaluation of the impact of automated programming hints on performance and learning. *ICER '19*, 61-70. https://doi.org/10.1145/3291279.3339420
- Price, T. W., Zhi, R., y Barnes, T. (2017). Hint generation under uncertainty: The effect of hint quality on help-seeking behavior. *AIED 2017*, 311-322. https://doi.org/10.1007/978-3-319-61425-0_26
- Shih, B., Koedinger, K. R., y Scheines, R. (2008). A response time model for bottom-out hints as worked examples. *Proceedings of the 1st International Conference on Educational Data Mining*, 117-126.
- Xiao, R., Hou, X., y Stamper, J. (2024). Exploring how multiple levels of GPT-generated programming hints support or disappoint novices. *CHI EA '24*. https://doi.org/10.1145/3613905.3650937

Las referencias se buscaron con ayuda de IA y falta que la autora revise los textos originales antes de citarlas en el informe.
