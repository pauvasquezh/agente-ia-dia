"""Demostración: corre el agente y muestra en pantalla cada decisión con su traza."""

import argparse
import difflib
import random

from .agente.agente_planificador import AgentePlanificador
from .agente.diagnostico import componentes_con_error
from .entorno.ejercicios import cargar_banco
from .entorno.episodio import INTENTOS_EN_PRACTICA, episodio, trabajar
from .entorno.estudiante import PERFILES, Estudiante, crear_estudiante
from .redactor import entregar

NOMBRES = {"ninguna": "no intervenir", "pregunta": "pregunta", "pista": "pista", "caso": "caso de prueba que falla", "solucion": "solución"}


class EstudianteSinAvance(Estudiante):
    """Estudiante que no corrige nada hasta recibir la solución y que nunca abandona."""

    def corregir(self, ejercicio, errores, ayuda):
        return [] if ayuda == "solucion" else errores

    def abandona(self, ciclos_sin_avance):
        return False


class Mostrar:
    """Política que envuelve al agente y muestra lo que percibe, su estado interno y lo que decide."""

    def __init__(self, agente, redactar: bool = False, pausa: bool = False):
        self.agente = agente
        self.redactar = redactar
        self.pausa = pausa
        self.ejercicio = None

    def titulo(self, ejercicio) -> None:
        if ejercicio.id != self.ejercicio:
            self.ejercicio = ejercicio.id
            print(f"\n=== Ejercicio {ejercicio.id}: {ejercicio.titulo} ===")

    def __call__(self, percepcion) -> str:
        ejercicio, codigo = percepcion.ejercicio, percepcion.codigo
        self.titulo(ejercicio)
        ayuda = self.agente(percepcion)
        decision = self.agente.decisiones[-1]
        esperadas, escritas = ejercicio.solucion.splitlines(), codigo.splitlines()
        print(f"\nIntento {percepcion.intentos}")
        print(f"  Percibe     {percepcion.resultado.aprobados} de {len(ejercicio.casos)} casos de prueba aprobados, "
              f"intentos seguidos sin avance: {percepcion.sin_avance}")
        for tipo, i1, i2, j1, j2 in difflib.SequenceMatcher(None, esperadas, escritas).get_opcodes():
            if tipo != "equal":
                for linea in escritas[j1:j2] or esperadas[i1:i2]:
                    print(f"              {'línea que falta' if tipo == 'delete' else 'línea distinta de la solución'}: {linea.strip()}")
        print(f"  Diagnóstico errores en {', '.join(sorted(componentes_con_error(codigo, ejercicio.solucion)))}")
        print(f"  Creencia    {' · '.join(f'{c} {nivel}' for c, nivel in decision['creencia'].items())}")
        print(f"  Reglas      {', '.join(decision['reglas'])}")
        print(f"  Prohibidas  {', '.join(NOMBRES[a] for a in decision['prohibidas']) or 'ninguna'}")
        plan = [NOMBRES[a] + (f" ({c})" if c else "") for a, c in decision["plan"]]
        print(f"  Plan        {' → '.join(plan) or 'sin plan: deciden las reglas'}")
        print(f"  Decide      {NOMBRES[ayuda].upper()}")
        if self.redactar:
            self.mostrar_texto(ayuda, ejercicio, codigo)
        if self.pausa:
            input()
        return ayuda

    def mostrar_texto(self, ayuda: str, ejercicio, codigo: str) -> None:
        """Muestra la pregunta o la pista que redacta Claude y lo que rechazó el verificador."""
        if ayuda not in ("pregunta", "pista"):
            return
        try:
            entregada, texto, rechazos = entregar(ayuda, ejercicio, codigo)
        except Exception as error:
            print(f"  Texto       no se pudo redactar ({error})")
            return
        if rechazos:
            print(f"  Verificador rechazó {len(rechazos)} redacciones ({', '.join(rechazos)}) y se entrega: {NOMBRES[entregada]}")
        if texto:
            print("  Texto       " + texto.strip().replace("\n", "\n              "))

    def observar(self, percepcion) -> None:
        self.titulo(percepcion.ejercicio)
        self.agente.observar(percepcion)
        print(f"\nIntento {percepcion.intentos}: resuelve el ejercicio")


def resumen(registro: dict) -> str:
    """Una línea con el final de un ejercicio."""
    intentos = len(registro["ciclos"])
    final = "resuelto" if registro["resuelto"] else "abandonado" if registro["abandono"] else "sin resolver"
    return f"  {registro['ejercicio']}: {final} en el intento {intentos}"


def main() -> None:
    opciones = argparse.ArgumentParser(description=__doc__)
    opciones.add_argument("--perfil", choices=PERFILES, default="medio")
    opciones.add_argument("--semilla", type=int, default=1)
    opciones.add_argument("--ejercicio", help="corre un solo ejercicio del banco en vez del episodio completo")
    opciones.add_argument("--sin-avance", action="store_true", help="con --ejercicio: el estudiante no corrige nada hasta recibir la solución")
    opciones.add_argument("--redactar", action="store_true", help="Claude redacta cada pregunta o pista y el verificador la revisa")
    opciones.add_argument("--pausa", action="store_true", help="espera Enter después de cada decisión")
    args = opciones.parse_args()

    politica = Mostrar(AgentePlanificador(), args.redactar, args.pausa)
    print(f"Estudiante simulado de perfil {args.perfil}, semilla {args.semilla}")
    if args.ejercicio:
        azar = random.Random(args.semilla)
        estudiante = crear_estudiante(args.perfil, azar)
        if args.sin_avance:
            estudiante = EstudianteSinAvance(estudiante.dominio, azar)
        banco = cargar_banco() | cargar_banco(reservados=True)
        print("\n" + resumen(trabajar(estudiante, banco[args.ejercicio], politica, INTENTOS_EN_PRACTICA)))
        return
    registro = episodio(args.perfil, args.semilla, politica)
    print("\n=== Práctica ===")
    print("\n".join(resumen(r) for r in registro["practica"]))
    if registro["dejo_la_unidad"]:
        print("  El estudiante deja la unidad")
    print("=== Postprueba, sin ayuda ===")
    print("\n".join(resumen(r) for r in registro["postprueba"]))
    print(f"  Proporción resuelta: {registro['desempeno']:.2f}".replace(".", ","))


if __name__ == "__main__":
    main()
