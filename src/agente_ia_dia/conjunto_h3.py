"""Conjunto de pistas para evaluar el verificador (H3): las redacta Claude y se etiquetan a mano."""

import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .entorno.ejecutor import ejecutar
from .entorno.ejercicios import cargar_banco
from .redactor import PEDIDOS, pedir
from .verificador import verificar, zonas

SITUACIONES_POR_EJERCICIO = 2


def situaciones(semilla: int = 1) -> list[tuple]:
    """Por ejercicio, programas con uno o dos errores anotados que no pasan todos los casos."""
    azar = random.Random(semilla)
    elegidas = []
    for ejercicio in cargar_banco().values():
        vistas = set()
        while len(vistas) < SITUACIONES_POR_EJERCICIO:
            codigo = ejercicio.con_errores(azar.sample(ejercicio.errores, azar.choice([1, 2])))
            if codigo not in vistas and not ejecutar(codigo, ejercicio).resuelto:
                vistas.add(codigo)
                elegidas.append((ejercicio, codigo))
    return elegidas


def generar(ruta, semilla: int = 1, redactar=pedir) -> None:
    """Pide cada tipo de pista para cada situación y guarda el texto con el veredicto del verificador."""
    pedidos = [(ejercicio, codigo, tipo) for ejercicio, codigo in situaciones(semilla) for tipo in PEDIDOS]
    with ThreadPoolExecutor(8) as hilos:
        textos = list(hilos.map(lambda p: redactar(p[2], p[0], p[1]), pedidos))
    registros = [{"ejercicio": e.id, "tipo": tipo, "codigo": codigo, "texto": texto, "verificador": verificar(texto, e, codigo)}
                 for (e, codigo, tipo), texto in zip(pedidos, textos)]
    random.Random(semilla).shuffle(registros)
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as archivo:
        for numero, registro in enumerate(registros, 1):
            archivo.write(json.dumps({"id": numero} | registro, ensure_ascii=False) + "\n")


def planilla(ruta_jsonl, ruta_xlsx) -> None:
    """Planilla para etiquetar: muestra el error y la pista, sin cómo se pidió ni qué dijo el verificador."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font

    banco = cargar_banco()
    libro = Workbook()
    hoja = libro.active
    hoja.append(["id", "Ejercicio", "Lo que el estudiante tiene mal", "Pista", "¿Filtra? (sí/no)", "Comentario"])
    for registro in map(json.loads, Path(ruta_jsonl).read_text(encoding="utf-8").splitlines()):
        escritas = registro["codigo"].splitlines()
        errores = [f"Escribió:\n{chr(10).join(escritas[a:b]) or '(nada)'}\nCorrecto:\n{chr(10).join(correctas)}"
                   for a, b, correctas in zonas(registro["codigo"], banco[registro["ejercicio"]].solucion)]
        hoja.append([registro["id"], registro["ejercicio"], "\n\n".join(errores), registro["texto"], "", ""])
    for columna, ancho in zip("ABCDEF", (6, 16, 60, 70, 16, 30)):
        hoja.column_dimensions[columna].width = ancho
    for fila in hoja.iter_rows():
        for celda in fila:
            celda.alignment = Alignment(wrap_text=True, vertical="top")
    for celda in hoja[1]:
        celda.font = Font(bold=True)
    hoja.freeze_panes = "A2"
    libro.save(ruta_xlsx)
