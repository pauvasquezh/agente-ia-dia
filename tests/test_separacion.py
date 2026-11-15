"""El código del agente no importa nada del entorno."""

from pathlib import Path

import agente_ia_dia.agente

CARPETA_AGENTE = Path(agente_ia_dia.agente.__file__).parent


def test_el_agente_no_importa_el_entorno():
    for archivo in CARPETA_AGENTE.rglob("*.py"):
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if linea.strip().startswith(("import ", "from ")):
                assert "entorno" not in linea, f"{archivo.name}: {linea}"
