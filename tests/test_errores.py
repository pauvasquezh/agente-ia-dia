import pytest

from agente_ia_dia.entorno.alteraciones import alteraciones
from agente_ia_dia.entorno.ejecutor import ejecutar
from agente_ia_dia.entorno.ejercicios import COMPONENTES, cargar_banco

BANCO = cargar_banco(reservados=True)


@pytest.mark.parametrize("ejercicio", BANCO.values(), ids=BANCO.keys())
def test_cada_ejercicio_tiene_errores_anotados(ejercicio):
    assert len(ejercicio.errores) >= 5


@pytest.mark.parametrize("ejercicio", BANCO.values(), ids=BANCO.keys())
def test_cada_error_anotado_hace_fallar_algun_caso(ejercicio):
    for error in ejercicio.errores:
        assert 1 <= error.paso <= len(ejercicio.pasos)
        assert error.correcto in ejercicio.solucion
        assert not ejecutar(ejercicio.con_errores([error]), ejercicio).resuelto


@pytest.mark.parametrize("ejercicio", BANCO.values(), ids=BANCO.keys())
def test_las_alteraciones_hacen_fallar_algun_caso(ejercicio):
    for componente in COMPONENTES:
        for error in alteraciones(ejercicio, componente):
            assert error.correcto in ejercicio.solucion
            assert not ejecutar(ejercicio.con_errores([error]), ejercicio).resuelto


def test_hay_alteraciones_para_los_componentes_de_cada_ejercicio():
    for ejercicio in BANCO.values():
        for componente in ejercicio.componentes:
            assert alteraciones(ejercicio, componente)
