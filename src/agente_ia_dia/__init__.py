"""Agente racional que regula la ayuda de la IA generativa.

El paquete tiene dos partes que no se mezclan:

- ``entorno``: el banco de ejercicios y el estudiante simulado.
- ``agente``: el estado interno, las reglas y el planificador.

El agente solo conoce del entorno lo que percibe por sus sensores, así que
el código de ``agente`` no importa nada de ``entorno``.
"""
