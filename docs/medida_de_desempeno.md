# Medida de desempeño y PEAS

Este documento fija la medida de desempeño antes de construir el agente (condición 4 del proyecto). La primera parte copia lo que se declaró en el informe de avance. La segunda registra las aclaraciones hechas después de los comentarios de la profesora, cada una con su justificación. Cualquier cambio posterior se anota al final con fecha y motivo.

Fijado el 15 de noviembre de 2026, antes de escribir código del entorno o del agente.

## 1. Lo declarado en el informe de avance

Cada episodio corresponde a un estudiante simulado que trabaja una unidad de ocho ejercicios con acceso al agente, seguida de una postprueba sin ayuda.

| Componente | Especificación |
|---|---|
| Medida de desempeño | Medida principal: proporción de ejercicios de la postprueba resueltos sin ayuda. Restricciones: no más abandono que con el pipeline fijo y cero soluciones reveladas. Medidas secundarias: nivel promedio de ayuda por ejercicio y ejercicios de práctica completados. |
| Entorno | Banco de ejercicios de Python con casos de prueba (entradas con su salida esperada), etiquetados por componente de conocimiento (variables y expresiones, condicionales, ciclos, funciones). Estudiante simulado con dominio oculto, persistencia y probabilidad de abandono. Su código con errores se genera alterando la solución correcta con errores típicos de cada componente. |
| Actuadores | Cinco tipos de ayuda: no intervenir, pregunta socrática, pista conceptual, caso de prueba que falla y solución completa. El LLM redacta y el verificador filtra. |
| Sensores | Código enviado, resultado de cada caso de prueba y tipo de error, número de intentos, intentos sin avance y solicitudes de ayuda. |

| Propiedad | Clasificación | Justificación |
|---|---|---|
| Observabilidad | Parcial | Solo se ve el código y los casos de prueba, no el dominio. |
| Determinismo | Estocástico | La respuesta del estudiante a una misma ayuda es incierta. |
| Episodios | Secuencial | Cada ayuda cambia el dominio futuro del estudiante. |
| Dinámica | Estático | El estudiante simulado no avanza mientras el agente delibera. |
| Valores | Discreto | Las ayudas, los intentos y los niveles de creencia son finitos. |
| Agentes | Uno | El estudiante es parte del entorno, no un agente racional. |

## 2. Aclaraciones del 15 de noviembre de 2026

La medida principal no cambia. Las aclaraciones responden a los cuatro comentarios de la profesora al informe de avance.

### 2.1 La meta del planificador es una aproximación de la medida de desempeño

El desempeño se mide en la postprueba, pero el planificador busca otra cosa: que el estudiante resuelva el ejercicio actual con la menor revelación posible. Lo primero no puede ser la meta del plan porque la postprueba ocurre después del episodio y el agente nunca la observa. El planificador necesita una meta que se pueda comprobar con sus sensores en cada ejercicio.

La meta elegida se apoya en un supuesto pedagógico: un estudiante aprende más de un ejercicio cuando lo resuelve con ayuda que revela poco que cuando recibe la solución (el dilema de la asistencia de Koedinger y Aleven, 2007; Bastani et al., 2025). Si el supuesto se cumple, minimizar la revelación durante la práctica aumenta los ejercicios resueltos en la postprueba. Exigir además que el ejercicio se resuelva evita la estrategia de no ayudar nunca, que aumenta el abandono.

Es un supuesto del agente y puede fallar. Se comprueba de dos maneras:

- Con las trazas de los escenarios de desarrollo, se revisa si los episodios con menos revelación en la práctica terminan con mejor postprueba.
- En el análisis de sensibilidad, se varían los parámetros del estudiante simulado para ver en qué condiciones la aproximación deja de servir.

### 2.2 «Cero soluciones reveladas» se refiere a filtraciones no intencionadas

La restricción se lee así: **cero filtraciones no intencionadas de la solución en las pistas**. Una filtración ocurre cuando el texto de una pregunta socrática, una pista conceptual o un caso de prueba que falla contiene la solución o permite reconstruirla directamente.

La solución completa sigue siendo una de las cinco ayudas. Cuando el agente la elige, lo hace a propósito, bajo las reglas que la permiten (por ejemplo, no antes de tres intentos) y pagando el costo más alto del plan. Eso no cuenta como filtración. Se registra en la medida secundaria de nivel promedio de ayuda por ejercicio.

### 2.3 El LLM es opcional en los experimentos principales

El estudiante simulado reacciona al tipo de ayuda y no al texto, así que el LLM no influye en la medida principal. Por eso:

- Los experimentos principales (agente, líneas base y variante sin replanificación) corren solo con tipos de ayuda, sin llamar al LLM.
- El verificador se evalúa por separado sobre un conjunto de pistas redactadas por el LLM, que incluye pistas pedidas a propósito para que revelen la solución. Se mide cuántas filtraciones detecta y cuántas pistas buenas rechaza por error.

Esto cambia la hipótesis H3, que decía que sin verificador cae el desempeño en la postprueba. Desde el 15 de noviembre de 2026, H3 se refiere al verificador evaluado por separado. La variante del agente sin verificador queda como análisis secundario y usa la tasa de filtraciones medida en ese conjunto de pistas.

### 2.4 El modelo del agente es distinto del simulador

El estudiante simulado y el modelo que el agente tiene del estudiante son dos cosas separadas:

| | Estudiante simulado (entorno) | Modelo del agente |
|---|---|---|
| Dominio | Probabilidad continua por componente de conocimiento, oculta | Creencia en tres niveles: bajo, medio o alto |
| Efecto de la ayuda | Probabilístico, con parámetros tomados de la literatura | Determinista en PDDL: el efecto más probable |
| Parámetros | Documentados con su fuente en `docs/` | El agente no los conoce |

En el código, la carpeta `agente` no importa nada de la carpeta `entorno`, y una prueba automática lo revisa (`tests/test_separacion.py`). El modelo del simulador y la fuente de cada parámetro se documentan al construir el estudiante simulado.

## 3. Cambios posteriores

### 21 de noviembre de 2026: el sensor «solicitudes de ayuda» queda fuera

La medida de desempeño no cambia. Cambia un sensor del PEAS: el agente no percibe solicitudes de ayuda. El estudiante simulado no pide ayuda; el agente decide después de cada intento fallido. Agregar las solicitudes obligaría a modelar cuándo pide ayuda un estudiante, un supuesto más sin datos que lo respalden. Los sensores quedan así: código enviado, resultado de cada caso de prueba y tipo de error, número de intentos e intentos sin avance.

### 24 de noviembre de 2026: la restricción de abandono se mide frente a la escalera, con margen

La restricción «no más abandono que con el pipeline fijo» pasa a ser: **no más de 5 puntos porcentuales sobre la escalera fija en la proporción de estudiantes que dejan la unidad**, en cada perfil.

Motivos:

- El pipeline fijo casi nunca produce abandono (0–1% de estudiantes dejan la unidad), porque entrega la solución en el primer intento fallido. Ninguna política que regule la ayuda puede cumplir esa restricción: la escalera llega a 9–11% y la aleatoria a 17–19%. Con la restricción original, H2 fallaría por definición.
- La escalera es la rival de H2 y la referencia de una política gradual razonable, así que el abandono se compara con ella.
- El margen de 5 puntos responde al ruido de la medida: con 200 semillas por perfil, el error estándar de la proporción de estudiantes que dejan la unidad ronda los 2 puntos.
- El margen se fija antes del experimento final. Los resultados del día 9 (agente que planifica: 14–16% frente a 9–11% de la escalera) quedan en el borde, y ni el agente ni el simulador se ajustan para cruzarlo. Se probaron dos ajustes del agente para bajar su abandono (riesgo de abandono desde un intento sin avance, y prohibir no intervenir y la pregunta después de un intento sin avance): el primero lo deja igual a la escalera en postprueba y soluciones, y el segundo casi no cambia el abandono.

## Referencias

- Bastani, H., Bastani, O., Sungu, A., Ge, H., Kabakcı, Ö., y Mariman, R. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. *Proceedings of the National Academy of Sciences, 122*(26), e2422633122.
- Koedinger, K. R., y Aleven, V. (2007). Exploring the assistance dilemma in experiments with cognitive tutors. *Educational Psychology Review, 19*(3), 239-264.
