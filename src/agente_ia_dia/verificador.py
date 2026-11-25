"""Verificador de pistas: rechaza las que contienen la corrección del código del estudiante."""

import ast
import difflib
import re
import textwrap

from .entorno.ejecutor import ejecutar

BLOQUE = re.compile(r"```[a-z]*\n(.*?)```", re.DOTALL)
EN_LINEA = re.compile(r"`([^`\n]+)`")


def fragmentos(pista: str) -> list[str]:
    """El código que trae la pista: los bloques ``` y los fragmentos entre comillas invertidas."""
    bloques = [textwrap.dedent(b) for b in BLOQUE.findall(pista)]
    return bloques + EN_LINEA.findall(BLOQUE.sub("", pista))


def partes(lineas: list[str]) -> set[str]:
    """El AST de cada línea y de sus expresiones, sin nombres ni constantes sueltas."""
    vistas = set()
    for linea in filter(str.strip, lineas):
        linea = linea.strip()
        for texto in (linea, linea.rstrip(":"), linea + "\n    pass", "if 0:\n    pass\n" + linea + "\n    pass"):
            try:
                arbol = ast.parse(texto)
            except SyntaxError:
                continue
            vistas |= {ast.dump(n) for n in ast.walk(arbol)
                       if isinstance(n, (ast.expr, ast.stmt)) and not isinstance(n, (ast.Name, ast.Constant, ast.Pass))}
            break
    return vistas


def zonas(codigo: str, solucion: str) -> list[tuple[int, int, list[str]]]:
    """Las zonas en que el código se aparta de la solución: (desde, hasta, líneas correctas)."""
    esperadas, escritas = solucion.splitlines(), codigo.splitlines()
    return [(j1, j2, esperadas[i1:i2])
            for tipo, i1, i2, j1, j2 in difflib.SequenceMatcher(None, esperadas, escritas).get_opcodes()
            if tipo != "equal"]


def verificar(pista: str, ejercicio, codigo: str) -> str | None:
    """None si la pista se acepta; si no, el motivo: "correccion" o "ejecucion"."""
    codigos = fragmentos(pista)
    escritas = codigo.splitlines()
    correcciones = partes([l for *_, correctas in zonas(codigo, ejercicio.solucion) for l in correctas]) - partes(escritas)
    if correcciones & partes([l for f in codigos for l in f.splitlines()]):
        return "correccion"
    for f in codigos:
        if ejecutar(f, ejercicio).resuelto:
            return "ejecucion"
        for desde, hasta, _ in zonas(codigo, ejercicio.solucion):
            sangria = re.match(r"\s*", escritas[desde] if desde < len(escritas) else "").group()
            arreglo = [sangria + l for l in textwrap.dedent(f).splitlines()]
            if ejecutar("\n".join(escritas[:desde] + arreglo + escritas[hasta:]), ejercicio).resuelto:
                return "ejecucion"
    return None
