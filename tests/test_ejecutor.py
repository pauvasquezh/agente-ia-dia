from agente_ia_dia.entorno.ejecutor import Estado, ejecutar
from agente_ia_dia.entorno.ejercicios import cargar_banco

BANCO = cargar_banco()
FOTORRADAR = BANCO["fotorradar"]
PENALES = BANCO["penales"]


def con_error(ejercicio, correcto, errado):
    assert correcto in ejercicio.solucion
    return ejercicio.solucion.replace(correcto, errado)


def test_un_error_de_logica_falla_solo_algunos_casos():
    codigo = con_error(FOTORRADAR, "elif exceso <= 20:", "elif exceso < 20:")
    resultado = ejecutar(codigo, FOTORRADAR)
    assert resultado.casos[0].estado is Estado.PASA
    assert resultado.casos[3].estado is Estado.FALLA
    assert "Infracciones leves: 0" in resultado.casos[3].salida


def test_una_excepcion_queda_con_su_tipo():
    codigo = con_error(FOTORRADAR, "if vehiculos == 0:", "if vehiculos == -1:")
    resultado = ejecutar(codigo, FOTORRADAR)
    assert resultado.casos[2].estado is Estado.ERROR
    assert resultado.casos[2].error == "ZeroDivisionError"
    assert resultado.casos[0].estado is Estado.PASA


def test_pedir_entradas_de_mas_es_un_error():
    codigo = con_error(PENALES, "range(1, 6)", "range(1, 7)")
    resultado = ejecutar(codigo, PENALES)
    assert resultado.casos[1].error == "EOFError"


def test_un_error_de_sintaxis_afecta_a_todos_los_casos():
    codigo = con_error(PENALES, "for ronda in range(1, 6):", "for ronda in range(1, 6)")
    resultado = ejecutar(codigo, PENALES)
    assert {caso.error for caso in resultado.casos} == {"SyntaxError"}


def test_un_ciclo_infinito_agota_el_tiempo():
    lectura = '    velocidad = int(input("Velocidad (-1 para terminar): "))'
    codigo = con_error(FOTORRADAR, lectura, "    pass")
    resultado = ejecutar(codigo, FOTORRADAR, limite=1.0)
    assert {caso.estado for caso in resultado.casos} == {Estado.TIEMPO}
