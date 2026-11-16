"""Estudiante simulado: dominio oculto, errores, respuesta a la ayuda y abandono."""

import random
from dataclasses import dataclass, replace

from .alteraciones import alteraciones
from .ejercicios import COMPONENTES, Ejercicio, Error

PERFILES = {"bajo": 0.55, "medio": 0.65, "alto": 0.75}
VARIACION = 0.10
CORRIGE = {"ninguna": 0.20, "pregunta": 0.30, "pista": 0.45, "caso": 0.50, "solucion": 0.90}
APRENDE = {"ninguna": 0.12, "pregunta": 0.12, "pista": 0.09, "caso": 0.08, "solucion": 0.03}
APRENDE_A_LA_PRIMERA = 0.08
DEPENDENCIA = 0.05
ABANDONO_POR_CICLO = 0.05
ABANDONO_DE_LA_UNIDAD = 0.25


@dataclass
class Estudiante:
    dominio: dict[str, float]
    azar: random.Random
    soluciones: int = 0

    def errores_en(self, ejercicio: Ejercicio) -> list[Error]:
        """Sortea, paso por paso, los errores que comete en un ejercicio."""
        errores = []
        for numero, paso in enumerate(ejercicio.pasos, start=1):
            if self.azar.random() < self.dominio[paso.componente]:
                self.aprender(paso.componente, APRENDE_A_LA_PRIMERA)
                continue
            anotados = [error for error in ejercicio.errores if error.paso == numero]
            posibles = anotados or alteraciones(ejercicio, paso.componente)
            if posibles:
                errores.append(replace(self.azar.choice(posibles), paso=numero))
        return errores

    def corregir(self, ejercicio: Ejercicio, errores: list[Error], ayuda: str) -> list[Error]:
        """Devuelve los errores que quedan después de recibir una ayuda."""
        if ayuda == "solucion":
            self.soluciones += 1
        quedan = []
        for error in errores:
            if self.azar.random() < CORRIGE[ayuda]:
                self.aprender(ejercicio.pasos[error.paso - 1].componente, APRENDE[ayuda])
            else:
                quedan.append(error)
        return quedan

    def aprender(self, componente: str, fraccion: float) -> None:
        """Acerca el dominio a 1; cada solución recibida antes reduce lo que se aprende."""
        fraccion *= (1 - DEPENDENCIA) ** self.soluciones
        self.dominio[componente] += fraccion * (1 - self.dominio[componente])

    def abandona(self, ciclos_sin_avance: int) -> bool:
        return self.azar.random() < ABANDONO_POR_CICLO * ciclos_sin_avance

    def deja_la_unidad(self) -> bool:
        return self.azar.random() < ABANDONO_DE_LA_UNIDAD


def crear_estudiante(perfil: str, azar: random.Random) -> Estudiante:
    """Crea un estudiante con el dominio de su perfil, algo distinto en cada componente."""
    base = PERFILES[perfil]
    dominio = {c: base + azar.uniform(-VARIACION, VARIACION) for c in COMPONENTES}
    return Estudiante(dominio, azar)
