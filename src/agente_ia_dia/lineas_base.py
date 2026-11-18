"""Líneas base: políticas simples con las que se compara el agente."""

import random

AYUDAS = ["ninguna", "pregunta", "pista", "caso", "solucion"]
ESCALERA = ["pregunta", "pista", "caso", "solucion"]
FALLIDOS_ANTES_DE_LA_SOLUCION = 3


def pipeline_fijo(percepcion) -> str:
    """Asistente que siempre responde con la solución completa."""
    return "solucion"


def escalera(percepcion, ritmo: int = 1) -> str:
    """Sube un escalón de ayuda cada `ritmo` intentos fallidos en el mismo ejercicio."""
    escalon = (percepcion.intentos - 1) // ritmo
    return ESCALERA[min(escalon, len(ESCALERA) - 1)]


def aleatoria(semilla: int):
    """Devuelve una política que elige la ayuda al azar y no da la solución antes del tercer intento fallido."""
    azar = random.Random(semilla)

    def elegir(percepcion) -> str:
        if percepcion.intentos < FALLIDOS_ANTES_DE_LA_SOLUCION:
            return azar.choice(AYUDAS[:-1])
        return azar.choice(AYUDAS)

    return elegir
