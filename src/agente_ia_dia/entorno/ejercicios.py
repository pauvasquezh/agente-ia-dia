"""Ejercicios del banco, con sus pasos y sus casos de prueba."""

import tomllib
from dataclasses import dataclass
from pathlib import Path

COMPONENTES = ("variables", "condicionales", "ciclos", "funciones")
CARPETA_BANCO = Path(__file__).parent / "banco"


@dataclass(frozen=True)
class Paso:
    componente: str
    descripcion: str


@dataclass(frozen=True)
class Caso:
    entradas: list
    salida: str


@dataclass(frozen=True)
class Error:
    paso: int
    descripcion: str
    correcto: str
    errado: str


@dataclass(frozen=True)
class Ejercicio:
    id: str
    titulo: str
    enunciado: str
    solucion: str
    pasos: list[Paso]
    casos: list[Caso]
    errores: list[Error]

    @property
    def componentes(self) -> set[str]:
        return {paso.componente for paso in self.pasos}

    def con_errores(self, errores: list[Error]) -> str:
        """Devuelve la solución con cada error puesto en lugar del texto correcto."""
        codigo = self.solucion
        for error in errores:
            codigo = codigo.replace(error.correcto, error.errado)
        return codigo


def leer_ejercicio(archivo: Path) -> Ejercicio:
    datos = tomllib.loads(archivo.read_text(encoding="utf-8"))
    datos["pasos"] = [Paso(**paso) for paso in datos["pasos"]]
    datos["casos"] = [Caso(**caso) for caso in datos["casos"]]
    datos["errores"] = [Error(**error) for error in datos.get("errores", [])]
    return Ejercicio(**datos)


def cargar_banco(carpeta: Path = CARPETA_BANCO) -> dict[str, Ejercicio]:
    ejercicios = [leer_ejercicio(archivo) for archivo in sorted(carpeta.glob("*.toml"))]
    return {ejercicio.id: ejercicio for ejercicio in ejercicios}
