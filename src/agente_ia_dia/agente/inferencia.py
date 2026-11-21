"""Encadenamiento hacia adelante sobre hechos escritos como tuplas."""


def valores(hechos: set, nombre: str) -> set:
    """Lo que acompaña a `nombre` en los hechos de dos elementos, como ("error", "ciclos")."""
    return {hecho[1] for hecho in hechos if hecho[0] == nombre and len(hecho) == 2}


def encadenar(hechos: set, reglas: list) -> tuple[set, list[str]]:
    """Aplica las reglas hasta que ninguna agrega hechos nuevos; devuelve los hechos y las reglas usadas."""
    hechos = set(hechos)
    usadas = []
    cambio = True
    while cambio:
        cambio = False
        for regla in reglas:
            nuevos = regla(hechos) - hechos
            if nuevos:
                hechos |= nuevos
                usadas.append(regla.__name__)
                cambio = True
    return hechos, usadas
