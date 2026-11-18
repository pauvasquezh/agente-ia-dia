from types import SimpleNamespace

from agente_ia_dia.entorno.episodio import episodio
from agente_ia_dia.lineas_base import AYUDAS, aleatoria, escalera, pipeline_fijo


def percibir(intentos):
    return SimpleNamespace(intentos=intentos)


def test_la_escalera_sube_un_escalon_por_intento_fallido():
    elegidas = [escalera(percibir(i)) for i in range(1, 7)]
    assert elegidas == ["pregunta", "pista", "caso", "solucion", "solucion", "solucion"]


def test_la_escalera_con_ritmo_dos_sube_cada_dos_intentos():
    elegidas = [escalera(percibir(i), ritmo=2) for i in range(1, 9)]
    assert elegidas == ["pregunta", "pregunta", "pista", "pista", "caso", "caso", "solucion", "solucion"]


def test_la_aleatoria_no_da_la_solucion_antes_del_tercer_intento_fallido():
    politica = aleatoria(1)
    assert "solucion" not in {politica(percibir(i)) for i in (1, 2) for _ in range(200)}
    assert {politica(percibir(3)) for _ in range(200)} == set(AYUDAS)


def test_la_aleatoria_con_la_misma_semilla_elige_lo_mismo():
    una, otra = aleatoria(7), aleatoria(7)
    assert [una(percibir(i)) for i in range(1, 10)] == [otra(percibir(i)) for i in range(1, 10)]


def test_en_un_episodio_la_escalera_vuelve_a_la_pregunta_en_cada_ejercicio():
    registro = episodio("bajo", 2, escalera)
    for r in registro["practica"]:
        dadas = [ciclo["ayuda"] for ciclo in r["ciclos"] if ciclo["ayuda"]]
        assert dadas == [escalera(percibir(i)) for i in range(1, len(dadas) + 1)]


def test_con_la_misma_semilla_las_tres_lineas_base_parten_del_mismo_estudiante():
    registros = [episodio("medio", 4, politica) for politica in (pipeline_fijo, escalera, aleatoria(4))]
    inicios = {
        (r["practica"][0]["ejercicio"], r["practica"][0]["ciclos"][0]["errores"], r["practica"][0]["ciclos"][0]["aprobados"])
        for r in registros
    }
    assert len(inicios) == 1
