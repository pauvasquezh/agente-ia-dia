"""Creencia del agente: dominio bajo, medio o alto en cada componente de conocimiento."""

from dataclasses import dataclass, field

COMPONENTES = ("variables", "condicionales", "ciclos", "funciones")
NIVELES = ("bajo", "medio", "alto")
SENALES_PARA_MOVER = 2


@dataclass
class Creencia:
    dominio: dict[str, str] = field(default_factory=lambda: dict.fromkeys(COMPONENTES, "medio"))
    racha: dict[str, int] = field(default_factory=dict)

    def subir(self, componente: str) -> None:
        self._senal(componente, 1)

    def bajar(self, componente: str) -> None:
        self._senal(componente, -1)

    def _senal(self, componente: str, sentido: int) -> None:
        """Cambia un nivel solo tras varias señales seguidas en el mismo sentido; una contraria reinicia la racha."""
        racha = self.racha.get(componente, 0)
        racha = racha + sentido if racha * sentido > 0 else sentido
        if abs(racha) >= SENALES_PARA_MOVER:
            nivel = NIVELES.index(self.dominio[componente]) + sentido
            self.dominio[componente] = NIVELES[max(0, min(nivel, len(NIVELES) - 1))]
            racha = 0
        self.racha[componente] = racha
