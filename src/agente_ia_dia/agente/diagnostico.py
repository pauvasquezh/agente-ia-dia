"""Diagnóstico: compara el código con la solución y actualiza la creencia con reglas."""

import difflib
import re
from dataclasses import dataclass, field

from .creencia import Creencia
from .inferencia import encadenar, valores

AYUDAS_SUAVES = {"ninguna", "pregunta"}
INTENTOS_SIN_AVANCE_RIESGOSOS = 2
INTENTOS_SIN_AVANCE_ESTANCADO = 3


def componente(linea: str, funciones: set[str]) -> str:
    """Componente de conocimiento de una línea, según cómo empieza y qué funciones propias llama."""
    texto = linea.strip()
    if texto.startswith(("def ", "return")) or any(f"{nombre}(" in texto for nombre in funciones):
        return "funciones"
    if texto.startswith(("while ", "for ")):
        return "ciclos"
    if texto.startswith(("if ", "elif ", "else")):
        return "condicionales"
    return "variables"


def componentes_de(lineas: list[str], solucion: str) -> set[str]:
    funciones = set(re.findall(r"^\s*def (\w+)", solucion, re.MULTILINE))
    return {componente(linea, funciones) for linea in lineas if linea.strip()}


def componentes_con_error(codigo: str, solucion: str) -> set[str]:
    """Componentes de las líneas en que el código se aparta de la solución."""
    esperadas, escritas = solucion.splitlines(), codigo.splitlines()
    distintas = []
    for tipo, i1, i2, j1, j2 in difflib.SequenceMatcher(None, esperadas, escritas).get_opcodes():
        if tipo != "equal":
            distintas += esperadas[i1:i2] or escritas[j1:j2]
    return componentes_de(distintas, solucion)


def error_al_primer_intento(hechos):
    """Si en el primer intento hay un error en un componente, su dominio baja."""
    if ("intento", 1) not in hechos:
        return set()
    return {("baja", c) for c in valores(hechos, "error")}


def bien_al_primer_intento(hechos):
    """Si en el primer intento un componente del ejercicio no tiene errores, su dominio sube."""
    if ("intento", 1) not in hechos:
        return set()
    return {("sube", c) for c in valores(hechos, "presente") - valores(hechos, "error")}


def corrigio(hechos):
    """Si un componente tenía un error en el intento anterior y ya no lo tiene, el estudiante lo corrigió."""
    return {("corrigio", c) for c in valores(hechos, "error_antes") - valores(hechos, "error")}


def persiste(hechos):
    """Si un componente tenía un error en el intento anterior y lo sigue teniendo, el error persiste."""
    return {("persiste", c) for c in valores(hechos, "error_antes") & valores(hechos, "error")}


def corrigio_con_poca_ayuda(hechos):
    """Si corrigió un componente sin ayuda o con una pregunta, su dominio sube."""
    if not valores(hechos, "ayuda") & AYUDAS_SUAVES:
        return set()
    return {("sube", c) for c in valores(hechos, "corrigio")}


def riesgo_de_abandono(hechos):
    """Si lleva dos o más intentos sin avance, hay riesgo de que abandone."""
    if any(n >= INTENTOS_SIN_AVANCE_RIESGOSOS for n in valores(hechos, "sin_avance")):
        return {("riesgo_de_abandono",)}
    return set()


def estancado(hechos):
    """Si lleva tres o más intentos sin avance, está estancado."""
    if any(n >= INTENTOS_SIN_AVANCE_ESTANCADO for n in valores(hechos, "sin_avance")):
        return {("estancado",)}
    return set()


REGLAS = [
    error_al_primer_intento,
    bien_al_primer_intento,
    corrigio,
    persiste,
    corrigio_con_poca_ayuda,
    riesgo_de_abandono,
    estancado,
]


@dataclass
class Diagnostico:
    """Recuerda lo visto en el ejercicio actual y mantiene la creencia al día."""

    creencia: Creencia = field(default_factory=Creencia)
    ejercicio: str = ""
    errores: set[str] = field(default_factory=set)
    ayuda: str | None = None

    def actualizar(self, percepcion) -> tuple[set, list[str]]:
        """Aplica las reglas a una percepción, mueve la creencia y devuelve los hechos y las reglas usadas."""
        ejercicio = percepcion.ejercicio
        if ejercicio.id != self.ejercicio:
            self.ejercicio, self.errores, self.ayuda = ejercicio.id, set(), None
        errores = componentes_con_error(percepcion.codigo, ejercicio.solucion)
        hechos = {("intento", percepcion.intentos), ("sin_avance", percepcion.sin_avance)}
        hechos |= {("presente", c) for c in componentes_de(ejercicio.solucion.splitlines(), ejercicio.solucion)}
        hechos |= {("error", c) for c in errores} | {("error_antes", c) for c in self.errores}
        if self.ayuda:
            hechos.add(("ayuda", self.ayuda))
        hechos, usadas = encadenar(hechos, REGLAS)
        for c in valores(hechos, "baja"):
            self.creencia.bajar(c)
        for c in valores(hechos, "sube"):
            self.creencia.subir(c)
        self.errores = errores
        return hechos, usadas
