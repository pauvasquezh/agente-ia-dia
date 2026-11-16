"""Estudiante simulado: dominio oculto por componente y código con errores."""

import random
from dataclasses import dataclass, replace

from .alteraciones import alteraciones
from .ejercicios import Ejercicio, Error


@dataclass
class Estudiante:
    dominio: dict[str, float]
    azar: random.Random

    def errores_en(self, ejercicio: Ejercicio) -> list[Error]:
        """Sortea, paso por paso, los errores que comete en un ejercicio."""
        errores = []
        for numero, paso in enumerate(ejercicio.pasos, start=1):
            if self.azar.random() < self.dominio[paso.componente]:
                continue
            anotados = [error for error in ejercicio.errores if error.paso == numero]
            posibles = anotados or alteraciones(ejercicio, paso.componente)
            if posibles:
                errores.append(replace(self.azar.choice(posibles), paso=numero))
        return errores
