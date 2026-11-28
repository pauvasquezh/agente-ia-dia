from agente_ia_dia.experimento import correr, holm, informe, intervalo


def test_holm_multiplica_por_los_que_quedan_y_no_baja():
    assert holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]


def test_el_intervalo_contiene_la_media():
    bajo, alto = intervalo([0.0, 0.25, 0.5, 0.25, 0.0, 0.5])
    assert bajo <= 0.25 <= alto


def test_el_informe_compara_al_agente_con_sus_rivales(tmp_path):
    correr(tmp_path, ["agente", "pipeline_fijo", "escalera", "escalera_ritmo2"], range(1, 2), procesos=3)
    texto = informe(tmp_path)
    assert texto.count("| H1 |") == 3
    assert texto.count("| H2 |") == 6


def test_los_cambios_reemplazan_parametros_del_estudiante():
    from agente_ia_dia.entorno import estudiante
    from agente_ia_dia.experimento import SENSIBILIDAD, correr_uno

    antes = estudiante.DEPENDENCIA
    correr_uno(("pipeline_fijo", "medio", 1), SENSIBILIDAD["dependencia_0"])
    cambiada = estudiante.DEPENDENCIA
    estudiante.DEPENDENCIA = antes
    assert cambiada == 0.0
