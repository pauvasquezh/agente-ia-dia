"""Creencia del agente: dominio bajo, medio o alto en cada componente de conocimiento."""

from dataclasses import dataclass, field

COMPONENTES = ("variables", "condicionales", "ciclos", "funciones")
NIVELES = ("bajo", "medio", "alto")


@dataclass
class Creencia:
    dominio: dict[str, str] = field(default_factory=lambda: dict.fromkeys(COMPONENTES, "medio"))

    def subir(self, componente: str) -> None:
        self._mover(componente, 1)

    def bajar(self, componente: str) -> None:
        self._mover(componente, -1)

    def _mover(self, componente: str, cuanto: int) -> None:
        nivel = NIVELES.index(self.dominio[componente]) + cuanto
        self.dominio[componente] = NIVELES[max(0, min(nivel, len(NIVELES) - 1))]
