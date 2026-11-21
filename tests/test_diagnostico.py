from types import SimpleNamespace

from agente_ia_dia.agente.creencia import Creencia
from agente_ia_dia.agente.diagnostico import REGLAS, Diagnostico, componente, componentes_con_error
from agente_ia_dia.agente.inferencia import encadenar
from agente_ia_dia.entorno.ejercicios import cargar_banco

SOLUCION = """def doble(n):
    return 2 * n


total = 0
for i in range(1, 4):
    if i > 1:
        total += doble(i)
print(total)
"""
EJERCICIO = SimpleNamespace(id="doble", solucion=SOLUCION)
CON_ERROR_EN_CICLOS = SOLUCION.replace("range(1, 4)", "range(1, 3)")
CON_ERROR_EN_CONDICIONALES = SOLUCION.replace("i > 1", "i >= 1")


def percibir(codigo, intentos=1, sin_avance=0, ejercicio=EJERCICIO):
    return SimpleNamespace(ejercicio=ejercicio, codigo=codigo, intentos=intentos, sin_avance=sin_avance)


def test_cada_linea_se_clasifica_en_un_componente():
    assert componente("def doble(n):", {"doble"}) == "funciones"
    assert componente("    return 2 * n", {"doble"}) == "funciones"
    assert componente("        total += doble(i)", {"doble"}) == "funciones"
    assert componente("for i in range(1, 4):", {"doble"}) == "ciclos"
    assert componente("    if i > 1:", {"doble"}) == "condicionales"
    assert componente("total = 0", {"doble"}) == "variables"


def test_el_diagnostico_encuentra_el_componente_de_la_linea_cambiada():
    assert componentes_con_error(SOLUCION, SOLUCION) == set()
    assert componentes_con_error(CON_ERROR_EN_CICLOS, SOLUCION) == {"ciclos"}
    primos = cargar_banco()["primos"]
    codigo = primos.solucion.replace("if es_primo(numero):", "if es_primo:")
    assert componentes_con_error(codigo, primos.solucion) == {"funciones"}


def test_la_creencia_cambia_con_dos_senales_seguidas_y_no_sale_de_los_limites():
    creencia = Creencia()
    creencia.subir("ciclos")
    assert creencia.dominio["ciclos"] == "medio"
    creencia.subir("ciclos")
    assert creencia.dominio["ciclos"] == "alto"
    creencia.subir("ciclos")
    creencia.subir("ciclos")
    assert creencia.dominio["ciclos"] == "alto"


def test_una_senal_contraria_reinicia_la_racha():
    creencia = Creencia()
    creencia.bajar("variables")
    creencia.subir("variables")
    creencia.bajar("variables")
    assert creencia.dominio["variables"] == "medio"
    creencia.bajar("variables")
    assert creencia.dominio["variables"] == "bajo"


def test_el_encadenamiento_llega_a_conclusiones_de_dos_pasos():
    hechos = {("error_antes", "ciclos"), ("ayuda", "pregunta")}
    hechos, usadas = encadenar(hechos, REGLAS)
    assert ("corrigio", "ciclos") in hechos and ("sube", "ciclos") in hechos
    assert usadas == ["corrigio", "corrigio_con_poca_ayuda"]


def test_en_el_primer_intento_baja_lo_que_tiene_error_y_sube_lo_demas():
    diagnostico = Diagnostico()
    hechos, _ = diagnostico.actualizar(percibir(CON_ERROR_EN_CICLOS))
    assert ("baja", "ciclos") in hechos
    assert {("sube", c) for c in ("variables", "condicionales", "funciones")} <= hechos
    otro = SimpleNamespace(id="otro", solucion=SOLUCION)
    diagnostico.actualizar(percibir(CON_ERROR_EN_CICLOS, ejercicio=otro))
    assert diagnostico.creencia.dominio == {"variables": "alto", "condicionales": "alto", "ciclos": "bajo", "funciones": "alto"}


def test_corregir_con_una_pregunta_es_senal_de_que_sube():
    diagnostico = Diagnostico()
    diagnostico.actualizar(percibir(CON_ERROR_EN_CICLOS))
    diagnostico.ayuda = "pregunta"
    hechos, _ = diagnostico.actualizar(percibir(SOLUCION, intentos=2))
    assert ("sube", "ciclos") in hechos


def test_corregir_con_una_pista_no_es_senal():
    diagnostico = Diagnostico()
    diagnostico.actualizar(percibir(CON_ERROR_EN_CICLOS))
    diagnostico.ayuda = "pista"
    hechos, _ = diagnostico.actualizar(percibir(SOLUCION, intentos=2))
    assert not {h for h in hechos if h[0] in ("sube", "baja")}


def test_un_error_que_sigue_despues_de_una_pista_no_es_senal():
    diagnostico = Diagnostico()
    diagnostico.actualizar(percibir(CON_ERROR_EN_CONDICIONALES))
    diagnostico.ayuda = "pista"
    hechos, _ = diagnostico.actualizar(percibir(CON_ERROR_EN_CONDICIONALES, intentos=2))
    assert ("persiste", "condicionales") in hechos
    assert not {h for h in hechos if h[0] in ("sube", "baja")}


def test_en_un_ejercicio_nuevo_se_olvidan_los_errores_y_la_ayuda_anteriores():
    diagnostico = Diagnostico()
    diagnostico.actualizar(percibir(CON_ERROR_EN_CICLOS))
    diagnostico.ayuda = "pregunta"
    otro = SimpleNamespace(id="otro", solucion=SOLUCION)
    hechos, _ = diagnostico.actualizar(percibir(SOLUCION, intentos=1, ejercicio=otro))
    assert ("corrigio", "ciclos") not in hechos
    assert diagnostico.ayuda is None


def test_dos_intentos_sin_avance_son_riesgo_de_abandono():
    sin_riesgo, _ = Diagnostico().actualizar(percibir(CON_ERROR_EN_CICLOS, intentos=2, sin_avance=1))
    con_riesgo, _ = Diagnostico().actualizar(percibir(CON_ERROR_EN_CICLOS, intentos=3, sin_avance=2))
    assert ("riesgo_de_abandono",) not in sin_riesgo
    assert ("riesgo_de_abandono",) in con_riesgo
