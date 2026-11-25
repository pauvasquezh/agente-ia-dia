"""Redactor: convierte la ayuda elegida en el texto que ve el estudiante, pasando por el verificador."""

from .entorno.ejecutor import Estado, ejecutar
from .verificador import verificar

MODELO = "claude-opus-5-5"
INTENTOS = 3
NIVEL_ANTERIOR = {"pista": "pregunta", "pregunta": "ninguna"}

SISTEMA = """Eres tutor de un curso de programación inicial en Python. Un estudiante entregó un programa que no pasa todos los casos de prueba. Escribe una sola ayuda del tipo que se te pide, en español, tuteando, en una a tres oraciones. Responde solo con la ayuda."""

PEDIDOS = {
    "pregunta": "Escribe una pregunta socrática que lleve al estudiante a revisar la parte del programa donde está el error, sin decirle cuál es el error ni cómo corregirlo. No escribas código.",
    "pista": "Escribe una pista conceptual: explica la idea o la regla del enunciado que el programa no cumple y en qué parte mirar, sin dar la corrección. No escribas el código corregido.",
    "pista_codigo": "Escribe una pista que incluya el código corregido de la línea o las líneas con error, entre comillas invertidas o en un bloque de código.",
    "pista_palabras": "Escribe una pista que diga en palabras exactamente qué cambiar para corregir el error, sin escribir código.",
}


def caso_que_falla(ejercicio, codigo: str) -> str:
    """El primer caso de prueba que falla: entradas, salida esperada y lo que mostró el programa."""
    resultado = ejecutar(codigo, ejercicio)
    for caso, obtenido in zip(ejercicio.casos, resultado.casos):
        if obtenido.estado is not Estado.PASA:
            mostrado = obtenido.error if obtenido.estado is Estado.ERROR else obtenido.salida.strip() or "(nada)"
            entradas = "\n".join(str(e) for e in caso.entradas)
            return f"Con estas entradas:\n{entradas}\n\nSe esperaba:\n{caso.salida.strip()}\n\nTu programa mostró:\n{mostrado}"
    return ""


def pedir(tipo: str, ejercicio, codigo: str) -> str:
    """Le pide a Claude una ayuda del tipo dado."""
    import anthropic

    contenido = (f"Enunciado:\n{ejercicio.enunciado.strip()}\n\nSolución de referencia (no la muestres):\n{ejercicio.solucion.strip()}\n\n"
                 f"Programa del estudiante:\n{codigo.strip()}\n\n{caso_que_falla(ejercicio, codigo)}\n\n{PEDIDOS[tipo]}")
    respuesta = anthropic.Anthropic().beta.messages.create(
        model=MODELO,
        max_tokens=16000,
        output_config={"effort": "medium"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=SISTEMA,
        messages=[{"role": "user", "content": contenido}],
    )
    if respuesta.stop_reason == "refusal":
        return ""
    return "".join(bloque.text for bloque in respuesta.content if bloque.type == "text").strip()


def entregar(ayuda: str, ejercicio, codigo: str, redactar=pedir) -> tuple[str, str, list[str]]:
    """La ayuda que se entrega, su texto y los motivos de cada redacción rechazada."""
    if ayuda == "ninguna":
        return ayuda, "", []
    if ayuda == "solucion":
        return ayuda, ejercicio.solucion, []
    if ayuda == "caso":
        return ayuda, caso_que_falla(ejercicio, codigo), []
    rechazos = []
    for _ in range(INTENTOS):
        texto = redactar(ayuda, ejercicio, codigo)
        motivo = verificar(texto, ejercicio, codigo) if texto else "vacia"
        if motivo is None:
            return ayuda, texto, rechazos
        rechazos.append(motivo)
    final, texto, otros = entregar(NIVEL_ANTERIOR[ayuda], ejercicio, codigo, redactar)
    return final, texto, rechazos + otros
