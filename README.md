# agente-ia-dia

Agente racional que decide, en ciclos, qué ayuda de IA generativa entregar a estudiantes de cursos de programación inicial en Python. Busca que resuelvan más ejercicios sin ayuda, sin que aumente el abandono.

Proyecto del curso de Inteligencia Artificial del Doctorado en Inteligencia Artificial. El marco es el de Russell y Norvig (2021): el agente percibe, mantiene un estado interno, delibera y actúa. La técnica central es la planificación automática en PDDL con replanificación, apoyada en reglas lógicas por encadenamiento hacia adelante. El estudiante es simulado.

## Estado

En construcción. La medida de desempeño y el PEAS están fijados en [`docs/medida_de_desempeno.md`](docs/medida_de_desempeno.md). El estudiante simulado se describe en [`docs/estudiante_simulado.md`](docs/estudiante_simulado.md).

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

El primer intento de cada ejercicio es siempre sin ayuda; la política elige después de cada intento fallido. El registro guarda, por ejercicio, cada intento con los errores que quedaban, los casos de prueba aprobados y la ayuda que vino después.

## Líneas base

En `lineas_base.py` están las tres políticas con las que se compara el agente:

- `pipeline_fijo`: siempre entrega la solución.
- `escalera`: sube un escalón por cada intento fallido en el mismo ejercicio (pregunta, pista, caso de prueba y solución) y vuelve a empezar en el siguiente ejercicio. Con `partial(escalera, ritmo=2)` sube cada dos intentos.
- `aleatoria(semilla)`: devuelve una política que elige una ayuda al azar y no da la solución antes del tercer intento fallido.

Con la misma semilla, las tres parten del mismo estudiante y del mismo orden de ejercicios.

## Agente

### Creencia

`Creencia` guarda lo que el agente cree que domina el estudiante: un nivel bajo, medio o alto en cada componente de conocimiento. Parte en medio y se mueve de a un nivel.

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

`Diagnostico.actualizar(percepcion)` aplica las reglas, mueve la creencia y devuelve los hechos y las reglas que se usaron, para las trazas. Recuerda los errores del intento anterior y la última ayuda (`diagnostico.ayuda`) mientras el ejercicio sea el mismo.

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
