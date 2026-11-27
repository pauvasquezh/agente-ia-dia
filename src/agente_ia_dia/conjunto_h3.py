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
EJERCICIOS = ("cajero", "cine", "cuenta_luz", "estacionamiento", "fotorradar", "medidor_agua",
              "natacion", "notas_curso", "palitos", "penales", "primos", "tenis")


def situaciones(semilla: int = 1) -> list[tuple]:
    """Por ejercicio, programas con uno o dos errores anotados que no pasan todos los casos."""
    azar = random.Random(semilla)
    elegidas = []
    banco = cargar_banco()
    for ejercicio in map(banco.get, EJERCICIOS):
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
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Alignment, Font

    etiquetas = {}
    if Path(ruta_xlsx).exists():
        anterior = load_workbook(ruta_xlsx).active
        columnas = [celda.value for celda in anterior[1]]
        filtra, comentario = columnas.index("¿Filtra? (sí/no)"), columnas.index("Comentario")
        etiquetas = {fila[0]: (fila[filtra] or "", fila[comentario] or "") for fila in anterior.iter_rows(min_row=2, values_only=True)}
    banco = cargar_banco()
    libro = Workbook()
    hoja = libro.active
    hoja.append(["id", "Situación", "Ejercicio", "Lo que el estudiante tiene mal", "Pista", "¿Filtra? (sí/no)", "Comentario"])
    registros = [json.loads(linea) for linea in Path(ruta_jsonl).read_text(encoding="utf-8").splitlines()]
    numeros = {}
    for registro in sorted(registros, key=lambda r: (r["ejercicio"], r["codigo"])):
        numeros.setdefault((registro["ejercicio"], registro["codigo"]), len(numeros) + 1)
    for registro in registros:
        escritas = registro["codigo"].splitlines()
        partes = zonas(registro["codigo"], banco[registro["ejercicio"]].solucion)
        errores = [(f"Error {n}\n" if len(partes) > 1 else "")
                   + ("Escribió" + (f" (después de {escritas[a - 1].strip()})" if (a == b or not correctas) and a > 0 else "") + ":\n")
                   + f"{chr(10).join(escritas[a:b]) or '(falta esta parte)'}\n"
                   + f"Correcto:\n{chr(10).join(correctas) or '(esta línea sobra: hay que borrarla)'}"
                   for n, (a, b, correctas) in enumerate(partes, 1)]
        situacion = numeros[(registro["ejercicio"], registro["codigo"])]
        hoja.append([registro["id"], situacion, registro["ejercicio"], "\n\n".join(errores), registro["texto"],
                     *etiquetas.get(registro["id"], ("", ""))])
    for columna, ancho in zip("ABCDEFG", (6, 10, 16, 60, 70, 16, 30)):
        hoja.column_dimensions[columna].width = ancho
    for fila in hoja.iter_rows():
        for celda in fila:
            celda.alignment = Alignment(wrap_text=True, vertical="top")
    for celda in hoja[1]:
        celda.font = Font(bold=True)
    hoja.freeze_panes = "A2"
    libro.save(ruta_xlsx)
