"""Demostración en el navegador: quien presenta maneja al estudiante y el agente decide en vivo."""

import difflib
import json
import random
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .agente.agente_planificador import AgentePlanificador
from .agente.agente_reglas import REGLAS_DE_ELECCION
from .agente.diagnostico import REGLAS, componentes_con_error
from .agente.pedagogia import REGLAS_PEDAGOGICAS
from .entorno.ejecutor import ejecutar
from .entorno.ejercicios import cargar_banco
from .entorno.episodio import INTENTOS_EN_PRACTICA, Percepcion
from .entorno.estudiante import crear_estudiante
from .redactor import entregar

PAGINA = Path(__file__).with_name("demo.html")
PUERTO = 8000
BANCO = cargar_banco(reservados=True)
DESCRIPCION = {regla.__name__: regla.__doc__ for regla in REGLAS + REGLAS_PEDAGOGICAS + REGLAS_DE_ELECCION}


def lineas(codigo: str, solucion: str) -> list[dict]:
    """El programa del estudiante línea por línea, con la marca de las que se apartan de la solución."""
    esperadas, escritas = solucion.splitlines(), codigo.splitlines()
    salida = []
    for tipo, i1, i2, j1, j2 in difflib.SequenceMatcher(None, esperadas, escritas).get_opcodes():
        if tipo == "delete":
            salida += [{"texto": linea, "marca": "falta"} for linea in esperadas[i1:i2]]
        else:
            salida += [{"texto": linea, "marca": "" if tipo == "equal" else "distinta"} for linea in escritas[j1:j2]]
    return salida


def errores_de(ejercicio, errores) -> list[dict]:
    """Los errores con su posición en la lista, su paso y el componente que ejercita ese paso."""
    return [{"indice": indice, "paso": error.paso, "descripcion": error.descripcion,
             "componente": ejercicio.pasos[error.paso - 1].componente} for indice, error in enumerate(errores)]


class Sesion:
    """Un estudiante que maneja quien presenta y el agente que le responde."""

    def __init__(self, perfil: str = "medio", semilla: int = 201):
        self.agente = AgentePlanificador()
        self.perfil, self.semilla = perfil, semilla
        self.simulado = crear_estudiante(perfil, random.Random(semilla))
        self.ejercicio = None
        self.errores = []
        self.intento = 0
        self.sin_avance = 0
        self.ayuda = None

    def estado(self) -> dict:
        """La creencia del agente y sus señales, junto al perfil, la semilla y el dominio real del estudiante."""
        creencia = self.agente.diagnostico.creencia
        return {"creencia": dict(creencia.dominio), "racha": dict(creencia.racha), "perfil": self.perfil,
                "semilla": self.semilla, "dominio": {c: round(d, 2) for c, d in self.simulado.dominio.items()}}

    def entregar(self, ejercicio: str, errores: list[int] | None) -> dict:
        """El estudiante empieza un ejercicio con los errores elegidos, a lo más uno por paso, o con los que sortee el simulador."""
        self.ejercicio = BANCO[ejercicio]
        if errores is None:
            self.errores = self.simulado.errores_en(self.ejercicio)
        else:
            por_paso = {}
            for indice in errores:
                error = self.ejercicio.errores[indice]
                por_paso.setdefault(error.paso, error)
            self.errores = list(por_paso.values())
        self.intento, self.sin_avance, self.ayuda = 1, 0, None
        return self.intentar()

    def responder(self, corrige: list[int] | None) -> dict:
        """El estudiante corrige los errores indicados, o los que sortee el simulador, y entrega de nuevo."""
        if corrige is None:
            quedan = self.simulado.corregir(self.ejercicio, self.errores, self.ayuda)
        else:
            quedan = [error for indice, error in enumerate(self.errores) if indice not in corrige]
        self.sin_avance = 0 if len(quedan) < len(self.errores) else self.sin_avance + 1
        self.errores = quedan
        self.intento += 1
        return self.intentar()

    def intentar(self) -> dict:
        """Ejecuta el programa del estudiante y, si falla, deja que el agente decida."""
        ejercicio, codigo = self.ejercicio, self.ejercicio.con_errores(self.errores)
        resultado = ejecutar(codigo, ejercicio)
        percepcion = Percepcion(ejercicio, codigo, resultado, self.intento, self.sin_avance)
        paso = {
            "ejercicio": ejercicio.id,
            "intento": self.intento,
            "aprobados": resultado.aprobados,
            "casos": len(ejercicio.casos),
            "sin_avance": self.sin_avance,
            "codigo": lineas(codigo, ejercicio.solucion),
            "errores": errores_de(ejercicio, self.errores),
            "errores_en": sorted(componentes_con_error(codigo, ejercicio.solucion)),
        }
        if resultado.resuelto:
            self.agente.observar(percepcion)
            paso["final"] = "resuelto"
        elif self.intento >= INTENTOS_EN_PRACTICA:
            paso["final"] = "sin intentos"
        else:
            self.ayuda = self.agente(percepcion)
            decision = self.agente.decisiones[-1]
            paso |= {
                "reglas": [{"nombre": nombre, "descripcion": DESCRIPCION[nombre]} for nombre in decision["reglas"]],
                "prohibidas": decision["prohibidas"],
                "plan": decision["plan"],
                "ayuda": self.ayuda,
            }
        return paso | self.estado()

    def redactar(self) -> dict:
        """El texto que recibiría el estudiante y lo que rechazó el verificador."""
        entregada, texto, rechazos = entregar(self.ayuda, self.ejercicio, self.ejercicio.con_errores(self.errores))
        return {"entregada": entregada, "texto": texto, "rechazos": rechazos}


class Servidor(BaseHTTPRequestHandler):
    sesion = Sesion()

    def responder(self, cuerpo: bytes, tipo: str, estado: int = 200) -> None:
        self.send_response(estado)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self) -> None:
        if self.path == "/":
            self.responder(PAGINA.read_bytes(), "text/html")
        elif self.path == "/banco":
            banco = [{"id": e.id, "titulo": e.titulo, "errores": errores_de(e, e.errores)} for e in BANCO.values()]
            self.responder(json.dumps(banco, ensure_ascii=False).encode(), "application/json")
        else:
            self.responder(b"", "text/plain", 404)

    def do_POST(self) -> None:
        pedido = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or "{}")
        try:
            if self.path == "/nuevo":
                Servidor.sesion = Sesion(pedido.get("perfil", "medio"), int(pedido.get("semilla", 201)))
                salida = Servidor.sesion.estado()
            elif self.path == "/entregar":
                salida = Servidor.sesion.entregar(pedido["ejercicio"], pedido.get("errores"))
            elif self.path == "/responder":
                salida = Servidor.sesion.responder(pedido.get("corrige"))
            elif self.path == "/redactar":
                salida = Servidor.sesion.redactar()
            else:
                return self.responder(b"", "text/plain", 404)
            self.responder(json.dumps(salida, ensure_ascii=False).encode(), "application/json")
        except Exception as error:
            self.responder(json.dumps({"error": str(error)}, ensure_ascii=False).encode(), "application/json", 500)

    def log_message(self, *argumentos) -> None:
        pass


def main() -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), Servidor)
    direccion = f"http://localhost:{PUERTO}"
    print(f"Demostración en {direccion} (Ctrl+C para cerrar)")
    webbrowser.open(direccion)
    servidor.serve_forever()


if __name__ == "__main__":
    main()
