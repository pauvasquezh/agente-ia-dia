from types import SimpleNamespace

from agente_ia_dia.agente.agente_planificador import AgentePlanificador
from agente_ia_dia.agente.pedagogia import AYUDAS
from agente_ia_dia.entorno.episodio import episodio

SOLUCION = """total = 0
for i in range(1, 4):
    if i > 1:
        total += i
print(total)
"""
EJERCICIO = SimpleNamespace(id="suma", solucion=SOLUCION)
CON_DOS_ERRORES = SOLUCION.replace("range(1, 4)", "range(1, 3)").replace("i > 1", "i > 2")


def percibir(intentos=1, sin_avance=0):
    return SimpleNamespace(ejercicio=EJERCICIO, codigo=CON_DOS_ERRORES, intentos=intentos, sin_avance=sin_avance)


def test_da_la_primera_ayuda_del_plan_y_la_guarda_en_la_decision():
    agente = AgentePlanificador()
    agente.diagnostico.creencia.dominio["ciclos"] = "bajo"
    assert agente(percibir()) == agente.decisiones[0]["plan"][0][0]
    assert sorted(agente.decisiones[0]["plan"]) == [("pista", "ciclos"), ("pregunta", "condicionales")]


def test_sin_replanificar_sigue_el_plan_del_primer_intento():
    agente = AgentePlanificador(replanificar=False)
    agente(percibir())
    plan = agente.decisiones[0]["plan"]
    agente(percibir(intentos=2))
    assert agente.decisiones[1]["plan"] == plan[1:]


def test_si_el_paso_del_plan_esta_prohibido_decide_con_reglas():
    agente = AgentePlanificador(replanificar=False)
    agente.plan = [("pregunta", "ciclos")]
    agente.ejercicio = "suma"
    agente.diagnostico.ejercicio, agente.diagnostico.ayuda = "suma", "pregunta"
    assert agente(percibir(intentos=2, sin_avance=1)) != "pregunta"


def test_en_un_episodio_respeta_las_reglas():
    for replanificar in (True, False):
        registro = episodio("bajo", 3, AgentePlanificador(replanificar))
        for r in registro["practica"]:
            dadas = [ciclo["ayuda"] for ciclo in r["ciclos"] if ciclo["ayuda"]]
            assert set(dadas) <= set(AYUDAS)
            assert "solucion" not in dadas[:2]
