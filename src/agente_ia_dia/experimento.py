"""Experimento pareado: todas las condiciones con los mismos perfiles y semillas."""

import random
import statistics
from functools import partial
from multiprocessing import Pool
from pathlib import Path

from .agente.agente_planificador import AgentePlanificador
from .agente.agente_reglas import AgenteReglas
from .entorno import estudiante
from .entorno.episodio import EJERCICIOS_DE_PRACTICA, SEMILLAS_DE_DESARROLLO, SEMILLAS_RESERVADAS, episodio
from .lineas_base import AYUDAS, aleatoria, escalera, pipeline_fijo
from .trazas import guardar, leer

TRAZAS = Path("trazas")
RESULTADOS = Path("resultados")
PERFILES = ("bajo", "medio", "alto")
CONDICIONES = {
    "agente": lambda semilla: AgentePlanificador(),
    "sin_replanificar": lambda semilla: AgentePlanificador(replanificar=False),
    "sin_planificar": lambda semilla: AgenteReglas(),
    "pipeline_fijo": lambda semilla: pipeline_fijo,
    "escalera": lambda semilla: escalera,
    "escalera_ritmo2": lambda semilla: partial(escalera, ritmo=2),
    "aleatoria": aleatoria,
}
HIPOTESIS = [("H1", "pipeline_fijo"), ("H2", "escalera"), ("H2", "escalera_ritmo2")]
MEJORA_H1 = 1.3
MARGEN_DE_ABANDONO = 0.05
NIVEL = 0.05
CONDICIONES_DE_SENSIBILIDAD = ("agente", "pipeline_fijo", "escalera", "escalera_ritmo2")
SEMILLAS_DE_SENSIBILIDAD = range(1, 101)
SENSIBILIDAD = {
    "dependencia_0": {"DEPENDENCIA": 0.0},
    "dependencia_0.10": {"DEPENDENCIA": 0.10},
    "aprende_solucion_0.01": {"APRENDE": estudiante.APRENDE | {"solucion": 0.01}},
    "aprende_solucion_0.06": {"APRENDE": estudiante.APRENDE | {"solucion": 0.06}},
    "abandono_0.025": {"ABANDONO_POR_CICLO": 0.025},
    "abandono_0.10": {"ABANDONO_POR_CICLO": 0.10},
    "corrige_menos": {"CORRIGE": estudiante.CORRIGE | {"pregunta": 0.20, "pista": 0.35}},
    "corrige_mas": {"CORRIGE": estudiante.CORRIGE | {"pregunta": 0.40, "pista": 0.55}},
}


def correr_uno(tarea, cambios=None) -> dict:
    """Un episodio; `cambios` reemplaza parámetros del estudiante simulado."""
    for nombre, valor in (cambios or {}).items():
        setattr(estudiante, nombre, valor)
    condicion, perfil, semilla = tarea
    politica = CONDICIONES[condicion](semilla)
    registro = episodio(perfil, semilla, politica) | {"condicion": condicion}
    if hasattr(politica, "decisiones"):
        registro["decisiones"] = politica.decisiones
    return registro


def correr(carpeta, condiciones=tuple(CONDICIONES), semillas=SEMILLAS_DE_DESARROLLO, procesos=8, cambios=None) -> None:
    """Corre cada condición con todos los perfiles y semillas; guarda un archivo de trazas por condición."""
    for condicion in condiciones:
        ruta = Path(carpeta) / f"{condicion}.jsonl"
        ruta.unlink(missing_ok=True)
        tareas = [(condicion, perfil, semilla) for perfil in PERFILES for semilla in semillas]
        with Pool(procesos) as pool:
            guardar(pool.map(partial(correr_uno, cambios=cambios), tareas, chunksize=5), ruta)


def medidas(registro: dict) -> dict:
    """Medida principal, abandono y medidas secundarias de un episodio."""
    practica = registro["practica"]
    ayudas = [ciclo["ayuda"] for ejercicio in practica for ciclo in ejercicio["ciclos"] if ciclo["ayuda"]]
    return {
        "postprueba": registro["desempeno"],
        "deja_la_unidad": float(registro["dejo_la_unidad"]),
        "abandonados": sum(e["abandono"] for e in practica) / len(practica),
        "completados": sum(e["resuelto"] for e in practica) / EJERCICIOS_DE_PRACTICA,
        "soluciones": ayudas.count("solucion") / len(practica),
        "nivel_de_ayuda": statistics.mean(AYUDAS.index(a) for a in ayudas) if ayudas else 0.0,
    }


def intervalo(diferencias: list[float], repeticiones: int = 10_000) -> tuple[float, float]:
    """Intervalo de 95% de la media por bootstrap, remuestreando semillas."""
    azar = random.Random(0)
    medias = sorted(statistics.mean(azar.choices(diferencias, k=len(diferencias))) for _ in range(repeticiones))
    return medias[int(0.025 * repeticiones)], medias[int(0.975 * repeticiones) - 1]


def holm(valores_p: list[float]) -> list[float]:
    """Valores p ajustados por Holm."""
    ajustados, previo = [0.0] * len(valores_p), 0.0
    for k, i in enumerate(sorted(range(len(valores_p)), key=valores_p.__getitem__)):
        previo = max(previo, min(1.0, (len(valores_p) - k) * valores_p[i]))
        ajustados[i] = previo
    return ajustados


def comparar(agente: list[dict], rival: list[dict], perfil: str) -> dict:
    """Agente frente a un rival en un perfil, semilla por semilla."""
    from scipy.stats import wilcoxon

    rival = {r["semilla"]: medidas(r) for r in rival if r["perfil"] == perfil}
    pares = [(medidas(r), rival[r["semilla"]]) for r in agente if r["perfil"] == perfil]
    post = [a["postprueba"] - b["postprueba"] for a, b in pares]
    deja = [a["deja_la_unidad"] - b["deja_la_unidad"] for a, b in pares]
    media_agente = statistics.mean(a["postprueba"] for a, _ in pares)
    media_rival = statistics.mean(b["postprueba"] for _, b in pares)
    return {
        "perfil": perfil,
        "agente": media_agente,
        "rival": media_rival,
        "razon": media_agente / media_rival if media_rival else float("inf"),
        "diferencia": statistics.mean(post),
        "intervalo": intervalo(post),
        "p": wilcoxon(post, alternative="greater").pvalue if any(post) else 1.0,
        "deja": statistics.mean(deja),
        "intervalo_deja": intervalo(deja),
    }


def cargar(carpeta, semillas=None) -> dict[str, list[dict]]:
    """Trazas por condición, opcionalmente solo de algunas semillas."""
    rutas = {c: Path(carpeta) / f"{c}.jsonl" for c in CONDICIONES}
    return {c: [r for r in leer(ruta) if semillas is None or r["semilla"] in semillas] for c, ruta in rutas.items() if ruta.exists()}


def pruebas(trazas: dict[str, list[dict]]) -> list[tuple[str, str, dict]]:
    """H1 y H2 en cada perfil, con los valores p ajustados por Holm y si se cumple cada una."""
    resultado = [(h, rival, comparar(trazas["agente"], trazas[rival], perfil)) for h, rival in HIPOTESIS for perfil in PERFILES]
    for (h, _, c), p in zip(resultado, holm([c["p"] for _, _, c in resultado])):
        c["p_holm"] = p
        c["cumple"] = p < NIVEL and (c["razon"] >= MEJORA_H1 if h == "H1" else c["intervalo_deja"][1] <= MARGEN_DE_ABANDONO)
    return resultado


def informe(carpeta, semillas=None) -> str:
    """Tablas en Markdown: medidas por condición y perfil, y las pruebas de H1 y H2."""
    trazas = cargar(carpeta, semillas)
    lineas = ["| Condición | Perfil | Postprueba | Deja la unidad | Ejercicios abandonados | Práctica completada | Soluciones por ejercicio | Nivel de ayuda |",
              "|---|---|---|---|---|---|---|---|"]
    for condicion, registros in trazas.items():
        for perfil in PERFILES:
            m = [medidas(r) for r in registros if r["perfil"] == perfil]
            media = {k: statistics.mean(x[k] for x in m) for k in m[0]}
            lineas.append(f"| {condicion} | {perfil} | {media['postprueba']:.3f} | {media['deja_la_unidad']:.1%} | {media['abandonados']:.1%} "
                          f"| {media['completados']:.1%} | {media['soluciones']:.2f} | {media['nivel_de_ayuda']:.2f} |")
    lineas += ["", "| Hipótesis | Rival | Perfil | Agente | Rival | Razón | Diferencia [IC 95%] | p (Holm) | Deja la unidad: diferencia [IC 95%] | Se cumple |",
               "|---|---|---|---|---|---|---|---|---|---|"]
    for h, rival, c in pruebas(trazas):
        lineas.append(f"| {h} | {rival} | {c['perfil']} | {c['agente']:.3f} | {c['rival']:.3f} | {c['razon']:.2f} "
                      f"| {c['diferencia']:+.3f} [{c['intervalo'][0]:+.3f}, {c['intervalo'][1]:+.3f}] | {c['p_holm']:.4f} "
                      f"| {c['deja']:+.1%} [{c['intervalo_deja'][0]:+.1%}, {c['intervalo_deja'][1]:+.1%}] | {'sí' if c['cumple'] else 'no'} |")
    return "\n".join(lineas) + "\n"


def casos_de_sensibilidad() -> dict[str, dict]:
    """Pruebas de cada caso de sensibilidad; la base son las semillas del desarrollo con los parámetros sin cambiar."""
    casos = {"base": cargar(TRAZAS / "desarrollo", SEMILLAS_DE_SENSIBILIDAD)}
    casos |= {nombre: cargar(TRAZAS / "sensibilidad" / nombre) for nombre in SENSIBILIDAD}
    return {nombre: pruebas(trazas) for nombre, trazas in casos.items()}


def resumen_de_sensibilidad(casos: dict[str, list]) -> str:
    """Una fila por caso de sensibilidad; cada celda trae bajo / medio / alto."""
    lineas = ["| Cambio | H1: razón agente/pipeline | H2 escalera: diferencia en postprueba | H2 escalera: deja la unidad, límite superior "
              "| H2 escalera ritmo 2: diferencia en postprueba | Se cumple H1 | Se cumple H2 |", "|---|---|---|---|---|---|---|"]
    for nombre, resultado in casos.items():
        h1, contra_escalera, contra_ritmo2 = ([c for _, r, c in resultado if r == rival] for _, rival in HIPOTESIS)
        columnas = [
            [format(c["razon"], ".2f") for c in h1],
            [format(c["diferencia"], "+.3f") for c in contra_escalera],
            [format(c["intervalo_deja"][1], "+.1%") for c in contra_escalera],
            [format(c["diferencia"], "+.3f") for c in contra_ritmo2],
            ["sí" if c["cumple"] else "no" for c in h1],
            ["sí" if a["cumple"] or b["cumple"] else "no" for a, b in zip(contra_escalera, contra_ritmo2)],
        ]
        lineas.append(f"| {nombre} | " + " | ".join(" / ".join(columna) for columna in columnas) + " |")
    return "\n".join(lineas) + "\n"


def escribir(ruta, texto: str) -> None:
    """Guarda un resultado y lo muestra."""
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    Path(ruta).write_text(texto, encoding="utf-8")
    print(texto)


def main(etapa: str) -> None:
    """Corre una etapa (desarrollo, reserva, sensibilidad o figuras) o todas en orden."""
    if etapa == "todo":
        for cada_una in ("desarrollo", "reserva", "sensibilidad", "figuras"):
            main(cada_una)
    elif etapa in ("desarrollo", "reserva"):
        correr(TRAZAS / etapa, semillas=SEMILLAS_DE_DESARROLLO if etapa == "desarrollo" else SEMILLAS_RESERVADAS)
        escribir(RESULTADOS / etapa / "resumen.md", informe(TRAZAS / etapa))
    elif etapa == "sensibilidad":
        for nombre, cambios in SENSIBILIDAD.items():
            correr(TRAZAS / "sensibilidad" / nombre, CONDICIONES_DE_SENSIBILIDAD, SEMILLAS_DE_SENSIBILIDAD, cambios=cambios)
            escribir(RESULTADOS / "sensibilidad" / f"{nombre}.md", informe(TRAZAS / "sensibilidad" / nombre))
        escribir(RESULTADOS / "sensibilidad" / "resumen.md", resumen_de_sensibilidad(casos_de_sensibilidad()))
    elif etapa == "figuras":
        from .figuras import todas

        todas()
    else:
        raise SystemExit("Uso: python -m agente_ia_dia.experimento todo|desarrollo|reserva|sensibilidad|figuras")


if __name__ == "__main__":
    import sys

    main(sys.argv[1] if len(sys.argv) > 1 else "")
