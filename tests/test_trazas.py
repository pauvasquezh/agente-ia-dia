from agente_ia_dia import trazas
from agente_ia_dia.entorno.episodio import episodio
from agente_ia_dia.lineas_base import escalera


def test_un_episodio_guardado_se_lee_igual(tmp_path):
    ruta = tmp_path / "trazas" / "escalera.jsonl"
    registro = episodio("alto", 1, escalera)
    trazas.guardar([registro], ruta)
    assert trazas.leer(ruta) == [registro]


def test_guardar_agrega_al_final_del_archivo(tmp_path):
    ruta = tmp_path / "trazas.jsonl"
    trazas.guardar([{"semilla": 1}], ruta)
    trazas.guardar([{"semilla": 2}, {"semilla": 3}], ruta)
    assert [r["semilla"] for r in trazas.leer(ruta)] == [1, 2, 3]
