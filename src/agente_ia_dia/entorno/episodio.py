"""Episodio: un estudiante practica con ayuda y después rinde la postprueba sin ayuda."""

import random
from dataclasses import dataclass

from .ejecutor import Resultado, ejecutar
from .ejercicios import Ejercicio, cargar_banco
from .estudiante import Estudiante, crear_estudiante

EJERCICIOS_DE_PRACTICA = 8
EJERCICIOS_DE_POSTPRUEBA = 4
INTENTOS_EN_PRACTICA = 10
INTENTOS_EN_POSTPRUEBA = 3
SEMILLAS_DE_DESARROLLO = range(1, 201)
SEMILLAS_RESERVADAS = range(201, 301)


@dataclass(frozen=True)
class Percepcion:
    ejercicio: Ejercicio
    codigo: str
    resultado: Resultado
    intentos: int
    sin_avance: int


def sin_ayuda(percepcion: Percepcion) -> str:
    return "ninguna"


def trabajar(estudiante: Estudiante, ejercicio: Ejercicio, politica, intentos: int) -> dict:
    """El estudiante intenta un ejercicio; tras cada intento fallido la política elige una ayuda."""
    registro = {"ejercicio": ejercicio.id, "casos": len(ejercicio.casos), "resuelto": False, "abandono": False, "ciclos": []}
    errores = estudiante.errores_en(ejercicio)
    sin_avance = 0
    for intento in range(1, intentos + 1):
        codigo = ejercicio.con_errores(errores)
        resultado = ejecutar(codigo, ejercicio)
        ciclo = {"intento": intento, "errores": len(errores), "aprobados": resultado.aprobados, "ayuda": None}
        registro["ciclos"].append(ciclo)
        if resultado.resuelto:
            registro["resuelto"] = True
            if hasattr(politica, "observar"):
                politica.observar(Percepcion(ejercicio, codigo, resultado, intento, sin_avance))
            break
        if estudiante.abandona(sin_avance):
            registro["abandono"] = True
            break
        if intento < intentos:
            ayuda = politica(Percepcion(ejercicio, codigo, resultado, intento, sin_avance))
            ciclo["ayuda"] = ayuda
            quedan = estudiante.corregir(ejercicio, errores, ayuda)
            sin_avance = 0 if len(quedan) < len(errores) else sin_avance + 1
            errores = quedan
    return registro


def episodio(perfil: str, semilla: int, politica) -> dict:
    """Corre un episodio completo y devuelve lo que pasó en la práctica y en la postprueba."""
    azar = random.Random(semilla)
    estudiante = crear_estudiante(perfil, azar)
    ejercicios = list(cargar_banco(reservados=semilla in SEMILLAS_RESERVADAS).values())
    azar.shuffle(ejercicios)
    practica = []
    dejo_la_unidad = False
    for ejercicio in ejercicios[:EJERCICIOS_DE_PRACTICA]:
        practica.append(trabajar(estudiante, ejercicio, politica, INTENTOS_EN_PRACTICA))
        if practica[-1]["abandono"] and estudiante.deja_la_unidad():
            dejo_la_unidad = True
            break
    postprueba = [
        trabajar(estudiante, ejercicio, sin_ayuda, INTENTOS_EN_POSTPRUEBA)
        for ejercicio in ejercicios[EJERCICIOS_DE_PRACTICA:EJERCICIOS_DE_PRACTICA + EJERCICIOS_DE_POSTPRUEBA]
    ]
    return {
        "perfil": perfil,
        "semilla": semilla,
        "practica": practica,
        "postprueba": postprueba,
        "dejo_la_unidad": dejo_la_unidad,
        "desempeno": sum(r["resuelto"] for r in postprueba) / len(postprueba),
    }
