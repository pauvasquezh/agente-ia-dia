"""Agente que planifica: en cada intento fallido arma un plan y da su primera ayuda."""

from .agente_reglas import AgenteReglas, elegir
from .pedagogia import permitidas
from .planificador import planificar


class AgentePlanificador(AgenteReglas):
    """Con `replanificar=False` planifica una vez por ejercicio y sigue ese plan."""

    def __init__(self, replanificar: bool = True):
        super().__init__()
        self.replanificar = replanificar
        self.ejercicio = None
        self.plan = []

    def __call__(self, percepcion) -> str:
        ayuda = super().__call__(percepcion)
        self.decisiones[-1]["plan"] = self.visto
        return ayuda

    def decidir(self, hechos: set, creencia: dict[str, str]) -> str:
        """Primera ayuda del plan si está permitida; si no hay plan o está prohibida, decide con reglas."""
        if self.replanificar or self.diagnostico.ejercicio != self.ejercicio:
            self.ejercicio = self.diagnostico.ejercicio
            self.plan = planificar(hechos, creencia) or []
        self.visto = list(self.plan)
        if self.plan and self.plan[0][0] in permitidas(hechos):
            return self.plan.pop(0)[0]
        self.plan = self.plan[1:]
        return elegir(hechos)
