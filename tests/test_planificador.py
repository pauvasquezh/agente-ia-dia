from agente_ia_dia.agente.creencia import Creencia
from agente_ia_dia.agente.diagnostico import REGLAS
from agente_ia_dia.agente.inferencia import encadenar
from agente_ia_dia.agente.pedagogia import REGLAS_PEDAGOGICAS
from agente_ia_dia.agente.planificador import planificar, problema


def hechos(intento=1, sin_avance=0, errores=(), ayuda=None):
    base = {("intento", intento), ("sin_avance", sin_avance)} | {("error", c) for c in errores}
    if ayuda:
        base.add(("ayuda", ayuda))
    return encadenar(base, REGLAS + REGLAS_PEDAGOGICAS)[0]


def dominio(**niveles):
    creencia = Creencia()
    creencia.dominio.update(niveles)
    return creencia.dominio


def test_el_problema_declara_errores_dominio_y_ayudas_habilitadas():
    texto = problema(hechos(errores=["ciclos"]), dominio(ciclos="bajo"))
    inicio = next(linea for linea in texto.splitlines() if "(:init" in linea)
    assert "(corregido variables)" in inicio and "(corregido ciclos)" not in inicio
    assert "(dominio-bajo ciclos)" in inicio
    assert "(habilitada pista)" in inicio and "(habilitada solucion)" not in inicio


def test_cada_componente_recibe_la_ayuda_mas_barata_que_le_sirve():
    plan = planificar(hechos(errores=["variables", "condicionales", "ciclos"]), dominio(variables="alto", ciclos="bajo"))
    assert sorted(plan) == [("ninguna", "variables"), ("pista", "ciclos"), ("pregunta", "condicionales")]


def test_con_riesgo_de_abandono_el_plan_parte_con_un_caso_de_prueba():
    plan = planificar(hechos(intento=3, sin_avance=2, errores=["variables", "ciclos"]), dominio(variables="alto", ciclos="bajo"))
    assert plan == [("caso", "ciclos"), ("ninguna", "variables")]


def test_estancado_el_plan_es_la_solucion():
    plan = planificar(hechos(intento=4, sin_avance=3, errores=["ciclos"], ayuda="caso"), dominio(ciclos="bajo"))
    assert plan == [("solucion", None)]


def test_el_plan_no_repite_primero_la_ayuda_que_no_sirvio():
    plan = planificar(hechos(intento=2, sin_avance=1, errores=["ciclos"], ayuda="pista"), dominio(ciclos="bajo"))
    assert plan == [("caso", "ciclos")]


def test_la_solucion_no_conviene_aunque_todo_este_bajo():
    todos = ["variables", "condicionales", "ciclos", "funciones"]
    plan = planificar(hechos(intento=3, errores=todos), dominio(**dict.fromkeys(todos, "bajo")))
    assert [ayuda for ayuda, _ in plan] == ["pista"] * 4


def test_sin_ayudas_que_sirvan_no_hay_plan():
    assert planificar(hechos(intento=4, sin_avance=3, errores=["ciclos"], ayuda="solucion"), dominio()) is None
