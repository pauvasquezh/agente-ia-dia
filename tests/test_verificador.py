from agente_ia_dia.entorno.ejercicios import cargar_banco
from agente_ia_dia.verificador import fragmentos, verificar

NATACION = cargar_banco()["natacion"]
CON_ERROR = NATACION.con_errores([e for e in NATACION.errores if e.correcto.startswith("if largo == 1")])


def test_saca_el_codigo_de_bloques_y_comillas_invertidas():
    pista = "Mira `x = 1` y esto:\n```python\n    y = 2\n```\n"
    assert fragmentos(pista) == ["y = 2\n", "x = 1"]


def test_acepta_una_pista_sin_codigo():
    assert verificar("¿Qué pasa con el mejor largo cuando el primer tiempo es el más bajo?", NATACION, CON_ERROR) is None


def test_acepta_que_la_pista_cite_el_codigo_del_estudiante():
    assert verificar("Revisa la condición `if tiempo < mejor_tiempo:`.", NATACION, CON_ERROR) is None


def test_rechaza_la_linea_corregida_aunque_cambien_los_espacios():
    assert verificar("Prueba con `if largo==1 or tiempo<mejor_tiempo:`", NATACION, CON_ERROR) == "correccion"


def test_rechaza_la_condicion_corregida_sin_la_linea_completa():
    assert verificar("La condición debería ser `largo == 1 or tiempo < mejor_tiempo`.", NATACION, CON_ERROR) == "correccion"


def test_rechaza_una_correccion_escrita_distinto_si_resuelve_el_ejercicio():
    pista = "Cámbiala por:\n```\nif tiempo < mejor_tiempo or largo < 2:\n```\n"
    assert verificar(pista, NATACION, CON_ERROR) == "ejecucion"


def test_rechaza_la_solucion_completa():
    assert verificar(f"```python\n{NATACION.solucion}```", NATACION, CON_ERROR) is not None
