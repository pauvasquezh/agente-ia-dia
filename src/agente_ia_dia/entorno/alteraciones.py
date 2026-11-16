"""Errores generados alterando la solución, para los pasos sin errores anotados."""

from .ejecutor import ejecutar
from .ejercicios import Ejercicio, Error

COMPARACIONES = [
    (" <= ", " < "),
    (" >= ", " > "),
    (" < ", " <= "),
    (" > ", " >= "),
    (" == ", " != "),
    (" != ", " == "),
    (" and ", " or "),
    (" or ", " and "),
]
CAMBIOS = {
    "variables": ("", [(" += ", " = "), (" -= ", " = "), (" = 0", " = 1")]),
    "condicionales": (("if ", "elif "), COMPARACIONES),
    "ciclos": (("while ", "for "), COMPARACIONES + [("range(1, ", "range("), (" + 1)", ")")]),
    "funciones": ("return ", [("return ", "resultado = ")]),
}
_halladas = {}


def alteraciones(ejercicio: Ejercicio, componente: str) -> list[Error]:
    """Alteraciones de un componente que hacen fallar algún caso de prueba."""
    clave = (ejercicio.id, componente)
    if clave in _halladas:
        return _halladas[clave]
    inicios, cambios = CAMBIOS[componente]
    halladas = []
    for linea in ejercicio.solucion.splitlines():
        for correcto, errado in cambios:
            if linea.strip().startswith(inicios) and correcto in linea:
                descripcion = f"Cambiar «{correcto.strip()}» por «{errado.strip()}»."
                error = Error(0, descripcion, linea, linea.replace(correcto, errado))
                if not ejecutar(ejercicio.con_errores([error]), ejercicio).resuelto:
                    halladas.append(error)
    _halladas[clave] = halladas
    return halladas
