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

## Instalación

Requiere Python 3.11 o superior.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
