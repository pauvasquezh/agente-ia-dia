from agente_ia_dia.entorno.ejercicios import cargar_banco
from agente_ia_dia.redactor import caso_que_falla, entregar

NATACION = cargar_banco()["natacion"]
CON_ERROR = NATACION.con_errores([e for e in NATACION.errores if e.correcto.startswith("if largo == 1")])
BUENA = "¿Qué pasa con el mejor largo si el primer largo es el más rápido?"
FILTRA = "Cámbiala por `if largo == 1 or tiempo < mejor_tiempo:`"


def redactor(*textos):
    pendientes = list(textos)
    return lambda tipo, ejercicio, codigo: pendientes.pop(0)


def test_el_caso_que_falla_muestra_entradas_esperado_y_obtenido():
    texto = caso_que_falla(NATACION, CON_ERROR)
    assert "Se esperaba:" in texto and "Tu programa mostró:" in texto
    assert caso_que_falla(NATACION, NATACION.solucion) == ""


def test_entrega_la_primera_redaccion_que_pasa_el_verificador():
    assert entregar("pista", NATACION, CON_ERROR, redactor(FILTRA, BUENA)) == ("pista", BUENA, ["correccion"])


def test_si_todas_filtran_baja_un_nivel():
    ayuda, texto, rechazos = entregar("pista", NATACION, CON_ERROR, redactor(FILTRA, FILTRA, FILTRA, BUENA))
    assert (ayuda, texto, len(rechazos)) == ("pregunta", BUENA, 3)


def test_la_pregunta_que_siempre_filtra_termina_en_no_intervenir():
    assert entregar("pregunta", NATACION, CON_ERROR, redactor(*[FILTRA] * 3))[:2] == ("ninguna", "")


def test_el_caso_y_la_solucion_no_pasan_por_claude():
    nada = redactor()
    assert entregar("caso", NATACION, CON_ERROR, nada)[0] == "caso"
    assert entregar("solucion", NATACION, CON_ERROR, nada)[1] == NATACION.solucion


def test_el_conjunto_guarda_cada_tipo_de_pista_con_el_veredicto(tmp_path):
    from agente_ia_dia.conjunto_h3 import generar, planilla
    from agente_ia_dia.trazas import leer

    generar(tmp_path / "h3.jsonl", redactar=lambda tipo, ejercicio, codigo: f"`{ejercicio.solucion.splitlines()[1]}`" if tipo == "pista_codigo" else "¿Qué revisaste?")
    registros = leer(tmp_path / "h3.jsonl")
    assert len(registros) == 12 * 2 * 4
    assert sorted(r["id"] for r in registros) == list(range(1, len(registros) + 1))
    assert all(r["verificador"] is None for r in registros if r["tipo"] != "pista_codigo")
    planilla(tmp_path / "h3.jsonl", tmp_path / "h3.xlsx")
    assert (tmp_path / "h3.xlsx").exists()
