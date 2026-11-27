import random

from agente_ia_dia.entorno.ejecutor import ejecutar
from agente_ia_dia.entorno.ejercicios import COMPONENTES, cargar_banco
from agente_ia_dia.entorno.estudiante import Estudiante

BANCO = cargar_banco(reservados=True)


def estudiante(dominio, semilla=1):
    return Estudiante(dict.fromkeys(COMPONENTES, dominio), random.Random(semilla))


def test_con_dominio_completo_entrega_la_solucion():
    for ejercicio in BANCO.values():
        assert estudiante(1.0).errores_en(ejercicio) == []


def test_sin_dominio_se_equivoca_en_todos_los_pasos_y_no_resuelve():
    for ejercicio in BANCO.values():
        errores = estudiante(0.0).errores_en(ejercicio)
        assert [error.paso for error in errores] == list(range(1, len(ejercicio.pasos) + 1))
        assert not ejecutar(ejercicio.con_errores(errores), ejercicio).resuelto


def test_la_misma_semilla_da_los_mismos_errores():
    for ejercicio in BANCO.values():
        assert estudiante(0.5, 7).errores_en(ejercicio) == estudiante(0.5, 7).errores_en(ejercicio)


def test_solo_se_equivoca_en_los_componentes_que_no_domina():
    dominio = dict.fromkeys(COMPONENTES, 1.0) | {"ciclos": 0.0}
    for ejercicio in (e for e in BANCO.values() if "ciclos" in e.componentes):
        errores = Estudiante(dominio, random.Random(1)).errores_en(ejercicio)
        assert errores
        assert {ejercicio.pasos[error.paso - 1].componente for error in errores} == {"ciclos"}


def test_con_mas_dominio_comete_menos_errores():
    def total(dominio):
        alumno = estudiante(dominio)
        return sum(len(alumno.errores_en(ejercicio)) for ejercicio in BANCO.values())

    assert total(0.2) > total(0.5) > total(0.8)
