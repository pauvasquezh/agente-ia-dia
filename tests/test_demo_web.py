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


def test_la_creencia_sube_despues_de_dos_ejercicios_sin_errores():
    sesion = Sesion()
    primero = sesion.entregar("cajero", [])
    assert primero["final"] == "resuelto" and primero["creencia"]["ciclos"] == "medio" and primero["racha"]["ciclos"] == 1
    assert sesion.entregar("primos", [])["creencia"]["ciclos"] == "alto"
