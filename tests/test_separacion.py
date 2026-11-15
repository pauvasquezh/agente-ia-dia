"""El código del agente no importa nada del entorno."""

import ast
from pathlib import Path

import agente_ia_dia.agente as paquete_agente

PROHIBIDO = "agente_ia_dia.entorno"


def modulos_importados(archivo: Path) -> list[str]:
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    nombres = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            nombres += [alias.name for alias in nodo.names]
        elif isinstance(nodo, ast.ImportFrom):
            if nodo.level:
                base = "agente_ia_dia." if nodo.level > 1 else "agente_ia_dia.agente."
                nombres.append(base + (nodo.module or ""))
                nombres += [base + alias.name for alias in nodo.names]
            else:
                nombres.append(nodo.module or "")
    return nombres


def test_el_agente_no_importa_el_entorno():
    carpeta = Path(paquete_agente.__file__).parent
    for archivo in carpeta.rglob("*.py"):
        for nombre in modulos_importados(archivo):
            assert not nombre.startswith(PROHIBIDO), (
                f"{archivo.name} importa {nombre}"
            )
