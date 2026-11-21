"""Reglas pedagógicas duras: qué ayudas quedan prohibidas en cada momento."""

from .inferencia import valores

AYUDAS = ("ninguna", "pregunta", "pista", "caso", "solucion")
INTENTOS_ANTES_DE_LA_SOLUCION = 3


def solucion_no_antes_del_tercer_intento(hechos):
    """Si todavía no hay tres intentos fallidos, la solución está prohibida."""
    if any(n < INTENTOS_ANTES_DE_LA_SOLUCION for n in valores(hechos, "intento")):
        return {("prohibida", "solucion")}
    return set()


def no_repetir_lo_que_no_sirvio(hechos):
    """Si la ayuda anterior no produjo avance, no se repite."""
    if any(n > 0 for n in valores(hechos, "sin_avance")):
        return {("prohibida", ayuda) for ayuda in valores(hechos, "ayuda")}
    return set()


def con_riesgo_hay_que_ayudar(hechos):
    """Si hay riesgo de abandono, no intervenir está prohibido."""
    if ("riesgo_de_abandono",) in hechos:
        return {("prohibida", "ninguna")}
    return set()


REGLAS_PEDAGOGICAS = [solucion_no_antes_del_tercer_intento, no_repetir_lo_que_no_sirvio, con_riesgo_hay_que_ayudar]


def permitidas(hechos: set) -> list[str]:
    """Las ayudas que ninguna regla prohibió, de la que menos revela a la que más."""
    prohibidas = valores(hechos, "prohibida")
    return [ayuda for ayuda in AYUDAS if ayuda not in prohibidas]
