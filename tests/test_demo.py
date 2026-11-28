import random

from agente_ia_dia.agente.agente_planificador import AgentePlanificador
from agente_ia_dia.demo import EstudianteSinAvance, Mostrar
from agente_ia_dia.entorno.ejercicios import COMPONENTES, cargar_banco
from agente_ia_dia.entorno.episodio import trabajar


def test_la_demo_muestra_cada_decision_y_llega_a_la_solucion(capsys):
    estudiante = EstudianteSinAvance(dict.fromkeys(COMPONENTES, 0.0), random.Random(1))
    registro = trabajar(estudiante, cargar_banco()["cajero"], Mostrar(AgentePlanificador()), 10)
    salida = capsys.readouterr().out
    assert registro["resuelto"]
    assert [ciclo["ayuda"] for ciclo in registro["ciclos"]] == ["pregunta", "pista", "caso", "solucion", None]
    assert salida.count("Decide") == 4
    assert "Plan" in salida and "Creencia" in salida
