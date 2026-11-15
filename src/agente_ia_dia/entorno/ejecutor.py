"""Corre el programa de un estudiante contra los casos de prueba de un ejercicio."""

import json
import subprocess
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from .ejercicios import Caso, Ejercicio

CORREDOR = Path(__file__).parent / "_corredor.py"


class Estado(str, Enum):
    PASA = "pasa"
    FALLA = "falla"
    ERROR = "error"
    TIEMPO = "tiempo"


@dataclass(frozen=True)
class ResultadoCaso:
    estado: Estado
    salida: str = ""
    error: str | None = None


@dataclass(frozen=True)
class Resultado:
    casos: tuple[ResultadoCaso, ...]

    @property
    def aprobados(self) -> int:
        return sum(caso.estado is Estado.PASA for caso in self.casos)

    @property
    def resuelto(self) -> bool:
        return self.aprobados == len(self.casos)


def ejecutar(codigo: str, ejercicio: Ejercicio, limite: float = 2.0) -> Resultado:
    """Devuelve el resultado de cada caso; `limite` es el tiempo total en segundos."""
    pedido = {"codigo": codigo, "casos": [caso.entradas for caso in ejercicio.casos]}
    try:
        proceso = subprocess.run(
            [sys.executable, str(CORREDOR)],
            input=json.dumps(pedido),
            capture_output=True,
            text=True,
            timeout=limite,
        )
    except subprocess.TimeoutExpired:
        return Resultado(tuple(ResultadoCaso(Estado.TIEMPO) for _ in ejercicio.casos))
    crudos = json.loads(proceso.stdout)
    return Resultado(tuple(map(_evaluar, crudos, ejercicio.casos)))


def _evaluar(crudo: dict, caso: Caso) -> ResultadoCaso:
    if "error" in crudo:
        return ResultadoCaso(Estado.ERROR, crudo["salida"], crudo["error"])
    iguales = crudo["salida"].strip() == caso.salida.strip()
    return ResultadoCaso(Estado.PASA if iguales else Estado.FALLA, crudo["salida"])
