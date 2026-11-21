"""Agente intermedio: diagnostica, filtra con las reglas pedagógicas y elige con reglas, sin planificar."""

from .diagnostico import Diagnostico
from .inferencia import encadenar, valores
from .pedagogia import AYUDAS, REGLAS_PEDAGOGICAS, permitidas

INTENTOS_SIN_AVANCE_PARA_LA_SOLUCION = 3


def todo_alto_sin_ayuda(hechos):
    """Si todos los componentes con error tienen dominio alto, se propone no intervenir."""
    errores = valores(hechos, "error")
    if errores and errores <= valores(hechos, "dominio_alto"):
        return {("propuesta", "ninguna")}
    return set()


def dominio_medio_pregunta(hechos):
    """Si algún componente con error tiene dominio medio, se propone una pregunta."""
    if valores(hechos, "error") & valores(hechos, "dominio_medio"):
        return {("propuesta", "pregunta")}
    return set()


def dominio_bajo_pista(hechos):
    """Si algún componente con error tiene dominio bajo, se propone una pista."""
    if valores(hechos, "error") & valores(hechos, "dominio_bajo"):
        return {("propuesta", "pista")}
    return set()


def riesgo_caso(hechos):
    """Si hay riesgo de abandono, se propone un caso de prueba que falla."""
    if ("riesgo_de_abandono",) in hechos:
        return {("propuesta", "caso")}
    return set()


def estancado_solucion(hechos):
    """Si lleva tres o más intentos sin avance, se propone la solución."""
    if any(n >= INTENTOS_SIN_AVANCE_PARA_LA_SOLUCION for n in valores(hechos, "sin_avance")):
        return {("propuesta", "solucion")}
    return set()


REGLAS_DE_ELECCION = [todo_alto_sin_ayuda, dominio_medio_pregunta, dominio_bajo_pista, riesgo_caso, estancado_solucion]


def elegir(hechos: set) -> str:
    """La propuesta que más revela; si está prohibida, la siguiente permitida que revele más."""
    propuestas = valores(hechos, "propuesta") or {"pregunta"}
    nivel = max(AYUDAS.index(ayuda) for ayuda in propuestas)
    opciones = permitidas(hechos)
    mayores = [ayuda for ayuda in opciones if AYUDAS.index(ayuda) >= nivel]
    return mayores[0] if mayores else opciones[-1]


class AgenteReglas:
    """Agente que decide solo con reglas; es el paso previo al planificador y una variante para comparar."""

    def __init__(self):
        self.diagnostico = Diagnostico()
        self.decisiones = []

    def __call__(self, percepcion) -> str:
        hechos, diagnostico = self.diagnostico.actualizar(percepcion)
        creencia = dict(self.diagnostico.creencia.dominio)
        hechos |= {(f"dominio_{nivel}", componente) for componente, nivel in creencia.items()}
        hechos, eleccion = encadenar(hechos, REGLAS_PEDAGOGICAS + REGLAS_DE_ELECCION)
        ayuda = elegir(hechos)
        self.diagnostico.ayuda = ayuda
        self.decisiones.append({
            "ejercicio": percepcion.ejercicio.id,
            "intento": percepcion.intentos,
            "creencia": creencia,
            "reglas": diagnostico + eleccion,
            "prohibidas": sorted(valores(hechos, "prohibida")),
            "ayuda": ayuda,
        })
        return ayuda

    def observar(self, percepcion) -> None:
        """Ve el intento que resolvió el ejercicio y actualiza la creencia."""
        self.diagnostico.actualizar(percepcion)
