"""Figuras del experimento para el informe, como PNG en resultados/figuras."""

import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .experimento import CONDICIONES, MEJORA_H1, PERFILES, RESULTADOS, TRAZAS, cargar, casos_de_sensibilidad, intervalo, medidas

CARPETA = RESULTADOS / "figuras"
AZUL, NARANJA, AQUA, GRIS, OSCURO, TEXTO = "#257de0", "#f47230", "#00b894", "#c4c4c4", "#555555", "#666666"
NOMBRES = {"agente": "Agente", "sin_replanificar": "Sin replanificar", "sin_planificar": "Sin planificar",
           "pipeline_fijo": "Pipeline fijo", "escalera": "Escalera", "escalera_ritmo2": "Escalera ritmo 2", "aleatoria": "Aleatoria"}
COLORES = {"agente": AZUL, "escalera": NARANJA, "escalera_ritmo2": AQUA, "pipeline_fijo": OSCURO}
CASOS = {"base": "Base", "dependencia_0": "Dependencia 0 (base 0,05)", "dependencia_0.10": "Dependencia 0,10",
         "aprende_solucion_0.01": "Aprende con la solución 0,01 (base 0,03)", "aprende_solucion_0.06": "Aprende con la solución 0,06",
         "abandono_0.025": "Abandono por ciclo 0,025 (base 0,05)", "abandono_0.10": "Abandono por ciclo 0,10",
         "corrige_menos": "Corrige menos tras pregunta o pista", "corrige_mas": "Corrige más tras pregunta o pista"}


def estilo(eje) -> None:
    """Ejes sobrios: sin marco arriba ni a la derecha y grilla tenue."""
    eje.spines[["top", "right"]].set_visible(False)
    eje.spines[["left", "bottom"]].set_color(GRIS)
    eje.tick_params(colors=TEXTO, labelsize=9)
    eje.grid(color="#e6e6e6", linewidth=0.8)
    eje.set_axisbelow(True)


def por_perfil(etapa: str) -> dict:
    """Medidas de cada episodio, por condición y perfil."""
    return {(c, p): [medidas(r) for r in registros if r["perfil"] == p] for c, registros in cargar(TRAZAS / etapa).items() for p in PERFILES}


def postprueba_y_abandono(etapa: str) -> None:
    """Postprueba frente a estudiantes que dejan la unidad, un punto por condición."""
    datos = por_perfil(etapa)
    figura, ejes = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True)
    for eje, perfil in zip(ejes, PERFILES):
        for condicion in CONDICIONES:
            m = datos[(condicion, perfil)]
            x = 100 * statistics.mean(e["deja_la_unidad"] for e in m)
            y = statistics.mean(e["postprueba"] for e in m)
            eje.scatter(x, y, s=70, color=COLORES.get(condicion, GRIS), edgecolor="white", linewidth=1.5,
                        zorder=4 if condicion in COLORES else 3, label=NOMBRES[condicion] if condicion in COLORES else None)
        eje.set_title(f"Perfil {perfil}", fontsize=10, color=TEXTO)
        eje.set_xlabel("Estudiantes que dejan la unidad (%)", fontsize=9, color=TEXTO)
        eje.set_xlim(-2, 32)
        estilo(eje)
    ejes[0].set_ylabel("Postprueba (proporción resuelta)", fontsize=9, color=TEXTO)
    ejes[0].scatter([], [], s=70, color=GRIS, label="Sin replanificar, sin planificar y aleatoria")
    figura.legend(*ejes[0].get_legend_handles_labels(), loc="lower center", ncol=5, frameon=False, fontsize=9)
    figura.suptitle(f"Lo que aprenden y cuántos abandonan ({'semillas 1 a 200' if etapa == 'desarrollo' else 'semillas reservadas 201 a 300'})", fontsize=11)
    figura.tight_layout(rect=(0, 0.07, 1, 1))
    figura.savefig(CARPETA / f"postprueba_y_abandono_{etapa}.png", dpi=200)
    plt.close(figura)


def postprueba_por_condicion(etapa: str) -> None:
    """Postprueba media de cada condición con su intervalo de 95%."""
    datos = por_perfil(etapa)
    figura, ejes = plt.subplots(1, 3, figsize=(12, 3.8), sharex=True)
    orden = list(reversed(CONDICIONES))
    for eje, perfil in zip(ejes, PERFILES):
        for fila, condicion in enumerate(orden):
            valores = [e["postprueba"] for e in datos[(condicion, perfil)]]
            media, (bajo, alto) = statistics.mean(valores), intervalo(valores, 2_000)
            eje.barh(fila, media, height=0.6, color=AZUL if condicion == "agente" else GRIS)
            eje.errorbar(media, fila, xerr=[[media - bajo], [alto - media]], color=TEXTO, capsize=3, linewidth=1)
        eje.set_yticks(range(len(orden)), [NOMBRES[c] for c in orden] if perfil == PERFILES[0] else [])
        eje.set_title(f"Perfil {perfil}", fontsize=10, color=TEXTO)
        eje.set_xlabel("Postprueba (proporción resuelta)", fontsize=9, color=TEXTO)
        eje.set_xlim(0, 1)
        estilo(eje)
        eje.grid(axis="y", visible=False)
    figura.suptitle(f"Postprueba por condición ({'semillas 1 a 200' if etapa == 'desarrollo' else 'semillas reservadas 201 a 300'})", fontsize=11)
    figura.tight_layout()
    figura.savefig(CARPETA / f"postprueba_por_condicion_{etapa}.png", dpi=200)
    plt.close(figura)


def sensibilidad_h1() -> None:
    """Mejora del agente sobre el pipeline fijo en cada caso de sensibilidad, con el umbral de H1."""
    casos = casos_de_sensibilidad()
    figura, eje = plt.subplots(figsize=(8, 4.8))
    filas = list(reversed(CASOS))
    for perfil, color, corrimiento in zip(PERFILES, (AZUL, NARANJA, AQUA), (0.2, 0, -0.2)):
        razones = [next(c["razon"] for h, _, c in casos[nombre] if h == "H1" and c["perfil"] == perfil) for nombre in filas]
        eje.scatter(razones, [f + corrimiento for f in range(len(filas))], s=50, color=color, edgecolor="white", linewidth=1.5, label=f"Perfil {perfil}", zorder=3)
    eje.axvline(MEJORA_H1, color=TEXTO, linestyle="--", linewidth=1)
    eje.annotate("Umbral de H1 (30% más)", (MEJORA_H1, -0.6), xytext=(4, 0), textcoords="offset points", fontsize=8, color=TEXTO)
    eje.set_yticks(range(len(filas)), [CASOS[n] for n in filas])
    eje.set_xlabel("Postprueba del agente / postprueba del pipeline fijo", fontsize=9, color=TEXTO)
    eje.legend(frameon=False, fontsize=8, loc="lower right")
    estilo(eje)
    eje.set_title("Sensibilidad de H1 a los parámetros del estudiante simulado", fontsize=11)
    figura.tight_layout()
    figura.savefig(CARPETA / "sensibilidad_h1.png", dpi=200)
    plt.close(figura)


def todas() -> None:
    """Todas las figuras del informe."""
    CARPETA.mkdir(parents=True, exist_ok=True)
    for etapa in ("desarrollo", "reserva"):
        postprueba_y_abandono(etapa)
        postprueba_por_condicion(etapa)
    sensibilidad_h1()
