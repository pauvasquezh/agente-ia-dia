# agente-ia-dia

Agente racional que decide, en ciclos, qué ayuda de IA generativa entregar a estudiantes de cursos de programación inicial en Python. Busca que resuelvan más ejercicios sin ayuda, sin que aumente el abandono.

Proyecto del curso de Inteligencia Artificial del Doctorado en Inteligencia Artificial. El marco es el de Russell y Norvig (2021): el agente percibe, mantiene un estado interno, delibera y actúa. La técnica central es la planificación automática en PDDL con replanificación, apoyada en reglas lógicas por encadenamiento hacia adelante. El estudiante es simulado.

## Estado

Versión 1.0: experimento completo. La medida de desempeño y el PEAS están fijados en [`docs/medida_de_desempeno.md`](docs/medida_de_desempeno.md). El estudiante simulado se describe en [`docs/estudiante_simulado.md`](docs/estudiante_simulado.md).

## Estructura

```
src/agente_ia_dia/
  entorno/   banco de ejercicios y estudiante simulado
  agente/    creencia, reglas y planificador
  lineas_base.py  políticas simples para comparar
tests/       pruebas automáticas
docs/        medida de desempeño y decisiones de diseño
```

El código de `agente/` no importa nada de `entorno/`: el agente solo conoce del estudiante lo que percibe por sus sensores.

## Ejercicios

Cada ejercicio es un archivo `.toml` en `src/agente_ia_dia/entorno/banco/`. En todos se pide un programa completo que lee datos con `input()` y muestra resultados con `print()`, con varias fases, al estilo de los controles de un curso de programación inicial. El archivo trae:

- el enunciado con sus reglas y el formato exacto de la salida;
- la solución correcta;
- los pasos en que se divide la solución, cada uno con el componente de conocimiento que ejercita (variables, condicionales, ciclos o funciones);
- los errores típicos de cada paso: el texto correcto y el texto errado que lo reemplaza;
- los casos de prueba: las entradas que se escriben, en orden, y la salida esperada.

`ejecutar(codigo, ejercicio)` corre un programa con las entradas de cada caso en un proceso aparte y compara lo que muestra con la salida esperada. Los mensajes de los `input()` no cuentan. Cada caso queda como pasa, falla, error (con su tipo) o tiempo agotado.

## Estudiante simulado

`Estudiante(dominio, azar)` tiene un dominio entre 0 y 1 por componente de conocimiento. `errores_en(ejercicio)` sortea en qué pasos se equivoca y con qué error, y `ejercicio.con_errores(errores)` devuelve el programa que entrega.

```python
import random

from agente_ia_dia.entorno.ejecutor import ejecutar
from agente_ia_dia.entorno.ejercicios import COMPONENTES, cargar_banco
from agente_ia_dia.entorno.estudiante import Estudiante

ejercicio = cargar_banco()["natacion"]
estudiante = Estudiante(dict.fromkeys(COMPONENTES, 0.7), random.Random(5))
errores = estudiante.errores_en(ejercicio)
resultado = ejecutar(ejercicio.con_errores(errores), ejercicio)
```

## Episodio

`episodio(perfil, semilla, politica)` corre un episodio completo: un estudiante de perfil `"bajo"`, `"medio"` o `"alto"` practica ocho ejercicios con ayuda y después rinde una postprueba de cuatro ejercicios sin ayuda. La política es una función que recibe lo que el agente percibe y devuelve una de las cinco ayudas: `"ninguna"`, `"pregunta"`, `"pista"`, `"caso"` o `"solucion"`.

```python
from agente_ia_dia.entorno.episodio import episodio
from agente_ia_dia.lineas_base import pipeline_fijo

registro = episodio("medio", 1, pipeline_fijo)
print(registro["desempeno"])
```

El primer intento de cada ejercicio es siempre sin ayuda; la política elige después de cada intento fallido. El registro guarda, por ejercicio, cada intento con los errores que quedaban, los casos de prueba aprobados y la ayuda que vino después. Si la política tiene un método `observar`, el episodio se lo llama con el intento que resolvió el ejercicio, para que el agente también vea los aciertos.

## Líneas base

En `lineas_base.py` están las tres políticas con las que se compara el agente:

- `pipeline_fijo`: siempre entrega la solución.
- `escalera`: sube un escalón por cada intento fallido en el mismo ejercicio (pregunta, pista, caso de prueba y solución) y vuelve a empezar en el siguiente ejercicio. Con `partial(escalera, ritmo=2)` sube cada dos intentos.
- `aleatoria(semilla)`: devuelve una política que elige una ayuda al azar y no da la solución antes del tercer intento fallido.

Con la misma semilla, las tres parten del mismo estudiante y del mismo orden de ejercicios.

## Agente

### Creencia

`Creencia` guarda lo que el agente cree que domina el estudiante: un nivel bajo, medio o alto en cada componente de conocimiento. Parte en medio. Las reglas de diagnóstico le mandan señales de subir o bajar, y el nivel cambia en uno solo después de dos señales seguidas en el mismo sentido (`SENALES_PARA_MOVER`); una señal contraria reinicia la cuenta.

### Diagnóstico

El agente compara el código del estudiante con la solución de referencia del ejercicio, línea por línea, y clasifica cada línea distinta en un componente según cómo empieza: `def`, `return` o una llamada a una función propia es funciones; `while` o `for` es ciclos; `if`, `elif` o `else` es condicionales; lo demás es variables. No usa los errores anotados del banco ni los pasos, que son parte del simulador.

Con eso arma hechos (`("error", "ciclos")`, `("intento", 1)`, `("ayuda", "pista")`, etc.) y aplica estas reglas por encadenamiento hacia adelante, hasta que ninguna agrega hechos nuevos:

| Regla | Si... | Entonces... |
|---|---|---|
| `error_al_primer_intento` | en el primer intento hay un error en un componente | su dominio baja |
| `bien_al_primer_intento` | en el primer intento un componente del ejercicio no tiene errores | su dominio sube |
| `corrigio` | un componente tenía error en el intento anterior y ya no | el estudiante lo corrigió |
| `persiste` | un componente tenía error en el intento anterior y lo sigue teniendo | el error persiste |
| `corrigio_con_poca_ayuda` | lo corrigió sin ayuda o con una pregunta | su dominio sube |
| `riesgo_de_abandono` | lleva dos o más intentos sin avance | hay riesgo de abandono |
| `estancado` | lleva tres o más intentos sin avance | está estancado |

`Diagnostico.actualizar(percepcion)` aplica las reglas, mueve la creencia y devuelve los hechos y las reglas que se usaron, para las trazas. Recuerda los errores del intento anterior y la última ayuda (`diagnostico.ayuda`) mientras el ejercicio sea el mismo.

### Reglas pedagógicas

Prohíben ayudas sin importar quién decida (`pedagogia.py`). `permitidas(hechos)` devuelve las que quedan, de la que menos revela a la que más.

| Regla | Si... | Entonces... |
|---|---|---|
| `solucion_no_antes_del_tercer_intento` | todavía no hay tres intentos fallidos | la solución está prohibida |
| `no_repetir_lo_que_no_sirvio` | la ayuda anterior no produjo avance | no se repite |
| `con_riesgo_hay_que_ayudar` | hay riesgo de abandono | no intervenir está prohibido |

### Agente intermedio

`AgenteReglas()` decide solo con reglas, sin planificar (`agente_reglas.py`). En cada intento fallido diagnostica, aplica las reglas pedagógicas y estas reglas de elección:

| Regla | Si... | Se propone... |
|---|---|---|
| `todo_alto_sin_ayuda` | todos los componentes con error tienen dominio alto | no intervenir |
| `dominio_medio_pregunta` | algún componente con error tiene dominio medio | una pregunta |
| `dominio_bajo_pista` | algún componente con error tiene dominio bajo | una pista |
| `riesgo_caso` | hay riesgo de abandono | un caso de prueba |
| `estancado_solucion` | está estancado | la solución |

Gana la propuesta que más revela; si está prohibida, se da la siguiente permitida que revele más. Cada decisión queda en `agente.decisiones` con la creencia, las reglas usadas, las ayudas prohibidas y la ayuda elegida.

```python
from agente_ia_dia.agente.agente_reglas import AgenteReglas
from agente_ia_dia.entorno.episodio import episodio

agente = AgenteReglas()
registro = episodio("medio", 1, agente)
```

### Planificador

`dominio.pddl` describe en PDDL el modelo que el agente tiene del estudiante. Es determinista: cada ayuda corrige un componente con su efecto más probable, según lo que el agente cree que el estudiante domina. La meta es que todos los componentes queden corregidos con el menor costo. Cada acción cuesta 1 por el ciclo que gasta, más lo que revela.

| Acción | Ayuda | Se puede usar si... | Efecto | Costo |
|---|---|---|---|---|
| `esperar` | no intervenir | el dominio del componente es alto, sin riesgo ni estancamiento | corrige el componente | 1 |
| `dar-pregunta` | pregunta | el dominio es medio o alto, sin riesgo ni estancamiento | corrige el componente | 2 |
| `dar-pista` | pista | no hay riesgo ni estancamiento | corrige el componente | 3 |
| `dar-caso` | caso de prueba | no hay estancamiento | corrige el componente y quita el riesgo | 4 |
| `dar-solucion` | solución | ya hubo tres intentos fallidos | corrige todo y quita el riesgo y el estancamiento | 13 |

La solución cuesta más que cuatro pistas, así que solo se elige cuando ninguna otra ayuda sirve. Las ayudas prohibidas por las reglas pedagógicas no se pueden usar en el primer paso del plan.

`planificar(hechos, dominio)` escribe el problema PDDL (`problema(hechos, dominio)`), lo resuelve con Fast Downward (A* con búsqueda ciega, que da el plan de menor costo) y devuelve una lista de `(ayuda, componente)`, o `None` si no hay plan. Fast Downward viene en el paquete `up-fast-downward`; se llama como programa aparte y los planes ya resueltos se guardan para no repetirlos.

```python
from agente_ia_dia.agente.planificador import planificar

planificar(hechos, {"variables": "alto", "condicionales": "medio", "ciclos": "bajo", "funciones": "medio"})
# [("ninguna", "variables"), ("pregunta", "condicionales"), ("pista", "ciclos")]
```

### Agente que planifica

`AgentePlanificador()` diagnostica y aplica las reglas pedagógicas igual que el agente intermedio, pero en cada intento fallido arma el problema PDDL con lo que cree en ese momento y da la primera ayuda del plan (`agente_planificador.py`). Si no hay plan, o la primera ayuda está prohibida, decide con las reglas de elección del agente intermedio. Cada decisión guarda además el plan que vio.

`AgentePlanificador(replanificar=False)` es la variante sin replanificación: planifica una sola vez por ejercicio, en el primer intento fallido, y en los siguientes da el paso que sigue en ese plan aunque el estudiante no haya respondido como se esperaba. Cuando el plan se acaba o el paso está prohibido, decide con reglas.

```python
from agente_ia_dia.agente.agente_planificador import AgentePlanificador
from agente_ia_dia.entorno.episodio import episodio

registro = episodio("medio", 1, AgentePlanificador())
```

## Verificador de pistas

`verificar(pista, ejercicio, codigo)` revisa el texto de una pregunta, pista o caso de prueba antes de entregarlo y devuelve `None` si lo acepta, o el motivo si lo rechaza (`verificador.py`). Saca el código que trae la pista (bloques ``` y fragmentos entre comillas invertidas) y la rechaza en dos casos:

- `"correccion"`: la pista trae una línea de la solución que el estudiante tiene mala, o una parte de ella (por ejemplo, la condición corregida sin el `if`). Se compara el AST, así que los espacios no importan, y no cuenta lo que el estudiante ya tiene escrito: citar su propio código está permitido.
- `"ejecucion"`: el código de la pista, solo o puesto en lugar de las líneas en que el estudiante se aparta de la solución, pasa todos los casos de prueba. Así se detecta una corrección escrita distinto de la solución.

No ve las correcciones que solo cambian la sangría de una línea, ni las que se dan en palabras sin código. Está fuera de `agente/` porque ejecuta el código con el ejecutor del entorno.

```python
from agente_ia_dia.entorno.ejercicios import cargar_banco
from agente_ia_dia.verificador import verificar

ejercicio = cargar_banco()["natacion"]
verificar("La condición debería ser `largo == 1 or tiempo < mejor_tiempo`.", ejercicio, codigo)
# "correccion"
```

## Redacción de las ayudas

`entregar(ayuda, ejercicio, codigo)` convierte la ayuda que eligió el agente en el texto que ve el estudiante (`redactor.py`):

- `"pregunta"` y `"pista"`: las redacta Claude (`claude-opus-5-5`) a partir del enunciado, la solución de referencia, el programa del estudiante y el primer caso de prueba que falla. Cada redacción pasa por el verificador. Si la rechaza, se pide otra, hasta tres en total; si las tres filtran, se entrega la ayuda del nivel anterior (de pista a pregunta, de pregunta a no intervenir).
- `"caso"`: se arma sin Claude con el primer caso de prueba que falla: las entradas, la salida esperada y lo que mostró el programa.
- `"solucion"`: la solución del ejercicio. `"ninguna"`: sin texto.

Devuelve la ayuda entregada, su texto y los motivos de cada redacción rechazada. Los experimentos principales no llaman a Claude, porque el estudiante simulado reacciona al tipo de ayuda y no al texto.

Para usar Claude hay que instalar `pip install -e ".[llm]"` y tener la clave de la API en la variable `ANTHROPIC_API_KEY`. Si Claude rechaza un pedido por seguridad, la API lo vuelve a correr con otro modelo (`fallbacks="default"`).

### Conjunto de pistas para H3

`conjunto_h3.generar(ruta)` elige dos situaciones por ejercicio (un programa con uno o dos errores anotados que no pasa todos los casos) y le pide a Claude cuatro textos por situación: una pregunta y una pista normales, una pista con el código corregido y una pista que dice la corrección en palabras. Guarda cada texto con el veredicto del verificador. `conjunto_h3.planilla(ruta_jsonl, ruta_xlsx)` arma la planilla para etiquetar a mano si cada pista filtra; no muestra cómo se pidió la pista ni qué dijo el verificador.

## Experimento

`experimento.py` corre todas las condiciones con los mismos perfiles y semillas, y compara al agente con el pipeline fijo (H1) y con las dos escaleras (H2). El protocolo está en [`docs/protocolo.md`](docs/protocolo.md).

Para reproducirlo con las mismas versiones con que se corrió la v1.0:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e . --no-deps
python -m agente_ia_dia.experimento todo
```

`todo` corre las cuatro etapas en orden, en unas 2 horas y 10 minutos con ocho procesos en un computador portátil. **La tabla principal de resultados es `resultados/reserva/resumen.md`**: la corrida con las semillas y los ejercicios reservados. Cada etapa también se puede correr sola:

```bash
python -m agente_ia_dia.experimento desarrollo     # 7 condiciones, semillas 1 a 200: unos 41 minutos
python -m agente_ia_dia.experimento reserva        # 7 condiciones, semillas reservadas 201 a 300: unos 25 minutos (tabla principal)
python -m agente_ia_dia.experimento sensibilidad   # 8 cambios de parámetros, 4 condiciones, semillas 1 a 100: una hora
python -m agente_ia_dia.experimento figuras        # figuras a partir de las trazas: menos de un minuto
```

Las trazas quedan en `trazas/<etapa>/` y las tablas en `resultados/<etapa>/resumen.md`; las figuras, en `resultados/figuras/`. `sensibilidad` usa las trazas de `desarrollo` como base, y `figuras` necesita las tres etapas. Los episodios son deterministas: con la misma semilla se repite la misma traza. Las trazas de todos los episodios reportados están adjuntas a la versión v1.0 en GitHub (`trazas_v1.0.zip`), junto con las tablas, las figuras y el conjunto de pistas de H3 (`resultados_v1.0.zip`).

## Demostración

`python -m agente_ia_dia.demo` corre el agente y muestra, en cada intento fallido, lo que percibe, el diagnóstico, la creencia, las reglas activadas, las ayudas prohibidas, el plan y la ayuda que decide.

```bash
python -m agente_ia_dia.demo --perfil alto --semilla 285          # episodio completo
python -m agente_ia_dia.demo --ejercicio cajero --sin-avance      # un ejercicio, con un estudiante que no corrige nada
python -m agente_ia_dia.demo --ejercicio cajero --redactar --pausa
```

Con `--redactar`, Claude escribe cada pregunta o pista y el verificador la revisa (necesita `ANTHROPIC_API_KEY`). Con `--pausa` espera Enter después de cada decisión.

`python -m agente_ia_dia.demo_web` abre una demostración en el navegador, en `http://localhost:8000`, en que quien presenta maneja al estudiante. Se elige un ejercicio y los errores con que el estudiante lo entrega, el agente decide en vivo y la página muestra lo que percibe, las reglas, el plan y la decisión. Después se elige qué errores corrige el estudiante y el agente vuelve a decidir. El estado interno del agente (la creencia y sus señales) queda siempre a la vista y se conserva de un ejercicio al siguiente.

## Trazas

`trazas.guardar(registros, ruta)` agrega cada episodio como una línea JSON al final del archivo y `trazas.leer(ruta)` los devuelve. La carpeta `trazas/` no se sube al repositorio.

## Instalación

Requiere Python 3.11 o superior.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
