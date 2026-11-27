import random

from agente_ia_dia.entorno.ejercicios import cargar_banco
from agente_ia_dia.entorno.episodio import episodio, sin_ayuda
from agente_ia_dia.entorno.estudiante import APRENDE, CORRIGE, Estudiante, crear_estudiante
from agente_ia_dia.lineas_base import pipeline_fijo

BANCO = cargar_banco()


def ayudas(registros):
    return [ciclo["ayuda"] for r in registros for ciclo in r["ciclos"] if ciclo["ayuda"]]


def test_la_ayuda_que_mas_revela_corrige_mas_y_ensena_menos():
    assert CORRIGE["ninguna"] < CORRIGE["pregunta"] < CORRIGE["pista"] < CORRIGE["caso"] < CORRIGE["solucion"]
    assert APRENDE["pregunta"] > APRENDE["pista"] > APRENDE["caso"] > APRENDE["solucion"]


def test_aprender_acerca_el_dominio_a_uno():
    estudiante = crear_estudiante("medio", random.Random(1))
    antes = estudiante.dominio["ciclos"]
    estudiante.aprender("ciclos", 0.5)
    assert estudiante.dominio["ciclos"] == antes + 0.5 * (1 - antes)


def test_cada_solucion_recibida_reduce_lo_que_se_aprende():
    estudiante = Estudiante({"ciclos": 0.5}, random.Random(1), soluciones=2)
    estudiante.aprender("ciclos", 0.5)
    assert estudiante.dominio["ciclos"] == 0.5 + 0.5 * 0.95**2 * 0.5


def test_el_dominio_del_perfil_varia_por_componente():
    estudiante = crear_estudiante("bajo", random.Random(1))
    assert all(0.45 <= dominio <= 0.65 for dominio in estudiante.dominio.values())
    assert len(set(estudiante.dominio.values())) == 4


def test_con_la_solucion_quedan_menos_errores_que_sin_ayuda():
    def quedan(ayuda):
        estudiante = Estudiante(dict.fromkeys(["variables", "condicionales", "ciclos", "funciones"], 0.0), random.Random(1))
        return sum(
            len(estudiante.corregir(ejercicio, estudiante.errores_en(ejercicio), ayuda))
            for ejercicio in BANCO.values()
        )

    assert quedan("solucion") < quedan("pista") < quedan("ninguna")


def test_solo_abandona_despues_de_un_ciclo_sin_avance():
    estudiante = crear_estudiante("medio", random.Random(1))
    assert not any(estudiante.abandona(0) for _ in range(100))
    assert any(estudiante.abandona(3) for _ in range(100))


def test_un_episodio_con_el_pipeline_fijo():
    registro = episodio("medio", 1, pipeline_fijo)
    assert 1 <= len(registro["practica"]) <= 8
    assert len(registro["postprueba"]) == 4
    assert set(ayudas(registro["practica"])) == {"solucion"}
    assert set(ayudas(registro["postprueba"])) <= {"ninguna"}
    assert all(len(r["ciclos"]) <= 3 for r in registro["postprueba"])
    assert 0 <= registro["desempeno"] <= 1


def test_la_misma_semilla_da_el_mismo_episodio():
    assert episodio("bajo", 3, sin_ayuda) == episodio("bajo", 3, sin_ayuda)


def test_los_ejercicios_reservados_solo_aparecen_con_semillas_reservadas():
    reservados = set(cargar_banco(reservados=True)) - set(BANCO)

    def vistos(semilla):
        registro = episodio("alto", semilla, sin_ayuda)
        return {r["ejercicio"] for r in registro["practica"] + registro["postprueba"]}

    assert not any(vistos(semilla) & reservados for semilla in range(1, 6))
    assert any(vistos(semilla) & reservados for semilla in range(201, 206))
