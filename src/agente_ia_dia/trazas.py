"""Trazas: cada episodio se guarda como una línea JSON."""

import json
from pathlib import Path


def guardar(registros, ruta) -> None:
    """Agrega cada registro de episodio como una línea al final del archivo."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as archivo:
        for registro in registros:
            archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")


def leer(ruta) -> list[dict]:
    """Devuelve los registros guardados en el archivo."""
    with Path(ruta).open(encoding="utf-8") as archivo:
        return [json.loads(linea) for linea in archivo]
