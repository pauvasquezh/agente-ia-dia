from agente_ia_dia.demo_web import BANCO, Sesion


def indice(ejercicio: str, errado: str) -> int:
    return next(i for i, error in enumerate(BANCO[ejercicio].errores) if error.errado == errado)


def test_si_el_estudiante_no_corrige_nada_el_agente_sube_hasta_la_solucion():
    sesion = Sesion()
    ayudas = [sesion.entregar("cajero", [indice("cajero", "range(1, cantidad)")])["ayuda"]]
    ayudas += [sesion.responder([])["ayuda"] for _ in range(3)]
    assert ayudas == ["pregunta", "pista", "caso", "solucion"]


def test_al_corregir_el_error_el_ejercicio_queda_resuelto():
    sesion = Sesion()
    error = indice("cajero", "range(1, cantidad)")
    paso = sesion.entregar("cajero", [error])
    assert paso["aprobados"] < paso["casos"] and any(linea["marca"] for linea in paso["codigo"])
    assert sesion.responder([0])["final"] == "resuelto"


def test_el_simulador_puede_sortear_los_errores_del_primer_intento():
    sesion = Sesion()
    paso = sesion.entregar("cajero", None)
    assert len(paso["errores"]) == len(sesion.errores)
    assert (paso.get("final") == "resuelto") == (not sesion.errores)


def test_el_mismo_perfil_y_la_misma_semilla_dan_el_mismo_estudiante():
    primero, segundo, otro = Sesion("bajo", 201).estado(), Sesion("bajo", 201).estado(), Sesion("bajo", 202).estado()
    assert primero["perfil"] == "bajo" and primero["semilla"] == 201
    assert primero["dominio"] == segundo["dominio"] != otro["dominio"]
    assert all(0.45 <= dominio <= 0.65 for dominio in primero["dominio"].values())


def test_el_dominio_real_solo_cambia_cuando_decide_el_simulador():
    sesion = Sesion("medio", 201)
    antes = sesion.estado()["dominio"]
    assert sesion.entregar("cajero", [indice("cajero", "range(1, cantidad)")])["dominio"] == antes
    assert sesion.responder([0])["dominio"] == antes
    assert sesion.entregar("primos", None)["dominio"] != antes


def test_la_creencia_sube_despues_de_dos_ejercicios_sin_errores():
    sesion = Sesion()
    primero = sesion.entregar("cajero", [])
    assert primero["final"] == "resuelto" and primero["creencia"]["ciclos"] == "medio" and primero["racha"]["ciclos"] == 1
    assert sesion.entregar("primos", [])["creencia"]["ciclos"] == "alto"
