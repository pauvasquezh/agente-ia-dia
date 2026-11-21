"""Planificador: arma el problema PDDL desde los hechos y la creencia, y lo resuelve con Fast Downward."""

import importlib.util
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from .creencia import COMPONENTES
from .inferencia import valores
from .pedagogia import INTENTOS_ANTES_DE_LA_SOLUCION, permitidas

DOMINIO = Path(__file__).parent / "dominio.pddl"
HORIZONTE = len(COMPONENTES) + 1
AYUDA_DE_ACCION = {
    "esperar": "ninguna",
    "dar-pregunta": "pregunta",
    "dar-pista": "pista",
    "dar-caso": "caso",
    "dar-solucion": "solucion",
}


def problema(hechos: set, dominio: dict[str, str]) -> str:
    """Problema PDDL: corregir todos los componentes con error; i0 es el intento actual, i1 el siguiente, etc."""
    actual = max(valores(hechos, "intento"))
    intentos = [f"i{n}" for n in range(HORIZONTE + 1)]
    errores = valores(hechos, "error")
    inicio = [f"(corregido {c})" for c in COMPONENTES if c not in errores]
    inicio += [f"(dominio-{nivel} {c})" for c, nivel in dominio.items() if nivel != "medio"]
    inicio += [f"(habilitada {ayuda})" for ayuda in permitidas(hechos)]
    inicio += ["(riesgo)"] * (("riesgo_de_abandono",) in hechos) + ["(estancado)"] * (("estancado",) in hechos)
    inicio += [f"(intento {intentos[0]})"] + [f"(siguiente {a} {b})" for a, b in zip(intentos, intentos[1:])]
    inicio += [f"(permite-solucion i{n})" for n in range(HORIZONTE + 1) if actual + n >= INTENTOS_ANTES_DE_LA_SOLUCION]
    return "\n".join([
        "(define (problem ayuda)",
        "  (:domain ayuda)",
        f"  (:objects {' '.join(COMPONENTES)} - componente {' '.join(intentos)} - intento)",
        f"  (:init {' '.join(inicio)} (= (total-cost) 0))",
        f"  (:goal (and {' '.join(f'(corregido {c})' for c in COMPONENTES)}))",
        "  (:metric minimize (total-cost)))",
    ])


@lru_cache(maxsize=None)
def resolver(texto: str) -> tuple[tuple[str, ...], ...] | None:
    """Plan de menor costo como tuplas (acción, argumentos...); None si no hay plan."""
    fast_downward = Path(importlib.util.find_spec("up_fast_downward").submodule_search_locations[0])
    with tempfile.TemporaryDirectory() as carpeta:
        (Path(carpeta) / "problema.pddl").write_text(texto)
        subprocess.run(
            [sys.executable, str(fast_downward / "downward" / "fast-downward.py"), "--plan-file", "plan",
             str(DOMINIO), "problema.pddl", "--search", "astar(blind())"],
            cwd=carpeta, capture_output=True,
        )
        plan = Path(carpeta) / "plan"
        if not plan.exists():
            return None
        return tuple(tuple(linea.strip("()").split()) for linea in plan.read_text().splitlines() if linea.startswith("("))


def planificar(hechos: set, dominio: dict[str, str]) -> list[tuple[str, str | None]] | None:
    """Plan como lista de (ayuda, componente); la solución no tiene componente. None si no hay plan."""
    plan = resolver(problema(hechos, dominio))
    if plan is None:
        return None
    return [(AYUDA_DE_ACCION[accion], argumentos[0] if accion != "dar-solucion" else None) for accion, *argumentos in plan]
