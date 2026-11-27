import pytest

from agente_ia_dia.entorno.ejecutor import ejecutar
from agente_ia_dia.entorno.ejercicios import COMPONENTES, cargar_banco

BANCO = cargar_banco(reservados=True)


def test_el_banco_cubre_los_cuatro_componentes():
    cubiertos = set().union(*(ejercicio.componentes for ejercicio in BANCO.values()))
    assert cubiertos == set(COMPONENTES)


@pytest.mark.parametrize("ejercicio", BANCO.values(), ids=BANCO.keys())
def test_cada_ejercicio_tiene_pasos_y_casos(ejercicio):
    assert len(ejercicio.pasos) >= 4
    assert len(ejercicio.casos) >= 5
    assert ejercicio.componentes <= set(COMPONENTES)


@pytest.mark.parametrize("ejercicio", BANCO.values(), ids=BANCO.keys())
def test_la_solucion_pasa_todos_sus_casos(ejercicio):
    assert ejecutar(ejercicio.solucion, ejercicio).resuelto
