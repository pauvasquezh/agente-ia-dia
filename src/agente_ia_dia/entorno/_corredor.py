"""Proceso aparte que corre un programa con las entradas de cada caso de prueba."""

import contextlib
import io
import json
import sys


def correr(codigo, entradas):
    pendientes = [str(entrada) for entrada in entradas]

    def leer(mensaje=""):
        if not pendientes:
            raise EOFError
        return pendientes.pop(0)

    salida = io.StringIO()
    resultado = {}
    try:
        with contextlib.redirect_stdout(salida):
            exec(codigo, {"input": leer})
    except Exception as error:
        resultado["error"] = type(error).__name__
    resultado["salida"] = salida.getvalue()
    return resultado


pedido = json.load(sys.stdin)
print(json.dumps([correr(pedido["codigo"], entradas) for entradas in pedido["casos"]]))
