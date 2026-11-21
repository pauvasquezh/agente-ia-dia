from types import SimpleNamespace

from agente_ia_dia.agente.agente_reglas import REGLAS_DE_ELECCION, AgenteReglas, elegir
from agente_ia_dia.agente.diagnostico import REGLAS
from agente_ia_dia.agente.inferencia import encadenar
from agente_ia_dia.agente.pedagogia import AYUDAS, REGLAS_PEDAGOGICAS, permitidas
from agente_ia_dia.entorno.episodio import episodio

SOLUCION = """total = 0
for i in range(1, 4):
    if i > 1:
        total += i
print(total)
"""
EJERCICIO = SimpleNamespace(id="suma", solucion=SOLUCION)
CON_ERROR_EN_CICLOS = SOLUCION.replace("range(1, 4)", "range(1, 3)")


def percibir(codigo=CON_ERROR_EN_CICLOS, intentos=1, sin_avance=0):
    return SimpleNamespace(ejercicio=EJERCICIO, codigo=codigo, intentos=intentos, sin_avance=sin_avance)


def decidir(hechos):
    hechos, _ = encadenar(hechos, REGLAS_PEDAGOGICAS + REGLAS_DE_ELECCION)
    return hechos


def test_la_solucion_esta_prohibida_antes_del_tercer_intento_fallido():
    assert "solucion" not in permitidas(decidir({("intento", 2), ("sin_avance", 0)}))
    assert "solucion" in permitidas(decidir({("intento", 3), ("sin_avance", 0)}))


def test_no_se_repite_una_ayuda_que_no_produjo_avance():
    assert "pista" in permitidas(decidir({("intento", 2), ("sin_avance", 0), ("ayuda", "pista")}))
    assert "pista" not in permitidas(decidir({("intento", 2), ("sin_avance", 1), ("ayuda", "pista")}))


def test_con_riesgo_de_abandono_no_intervenir_esta_prohibido():
    assert "ninguna" not in permitidas(decidir({("intento", 3), ("sin_avance", 2), ("riesgo_de_abandono",)}))


def test_nunca_quedan_sin_ayudas_permitidas_y_con_riesgo_la_solucion_ya_esta_permitida():
    for intento in range(1, 11):
        for sin_avance in range(intento):
            for anterior in (None,) + AYUDAS:
                hechos = {("intento", intento), ("sin_avance", sin_avance)}
                if anterior:
                    hechos.add(("ayuda", anterior))
                hechos, _ = encadenar(hechos, REGLAS + REGLAS_PEDAGOGICAS)
                opciones = permitidas(hechos)
                assert len(opciones) >= 2
                if ("riesgo_de_abandono",) in hechos and anterior != "solucion":
                    assert "solucion" in opciones


def test_la_eleccion_sigue_el_dominio_del_componente_con_error():
    base = {("intento", 1), ("sin_avance", 0), ("error", "ciclos")}
    assert elegir(decidir(base | {("dominio_alto", "ciclos")})) == "ninguna"
    assert elegir(decidir(base | {("dominio_medio", "ciclos")})) == "pregunta"
    assert elegir(decidir(base | {("dominio_bajo", "ciclos")})) == "pista"


def test_gana_la_propuesta_que_mas_revela_y_si_esta_prohibida_se_sube():
    hechos = {("intento", 2), ("sin_avance", 1), ("ayuda", "pista"), ("error", "ciclos"), ("dominio_bajo", "ciclos")}
    assert elegir(decidir(hechos)) == "caso"
    hechos = {("intento", 4), ("sin_avance", 3), ("ayuda", "caso"), ("riesgo_de_abandono",), ("estancado",)}
    assert elegir(decidir(hechos)) == "solucion"


def test_el_agente_da_una_pista_cuando_el_error_esta_en_un_componente_que_cree_bajo():
    agente = AgenteReglas()
    agente.diagnostico.creencia.dominio["ciclos"] = "bajo"
    assert agente(percibir()) == "pista"
    assert agente.decisiones[0]["creencia"]["ciclos"] == "bajo"
    assert "solucion" in agente.decisiones[0]["prohibidas"]


def test_en_un_episodio_el_agente_respeta_las_reglas_y_ve_los_ejercicios_resueltos():
    agente = AgenteReglas()
    vistos = []
    agente.observar = lambda percepcion: vistos.append(percepcion.ejercicio.id)
    registro = episodio("bajo", 3, agente)
    for r in registro["practica"]:
        dadas = [ciclo["ayuda"] for ciclo in r["ciclos"] if ciclo["ayuda"]]
        assert set(dadas) <= set(AYUDAS)
        assert "solucion" not in dadas[:2]
    assert vistos == [r["ejercicio"] for r in registro["practica"] if r["resuelto"]]
