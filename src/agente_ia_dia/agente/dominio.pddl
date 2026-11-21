; Modelo del agente: cada ayuda corrige un componente con su efecto más probable y cuesta 1 por ciclo más lo que revela.
(define (domain ayuda)
  (:requirements :strips :typing :negative-preconditions :conditional-effects :action-costs)
  (:types componente ayuda intento)
  (:constants ninguna pregunta pista caso solucion - ayuda)
  (:predicates
    (corregido ?c - componente)
    (dominio-bajo ?c - componente)
    (dominio-alto ?c - componente)
    (riesgo)
    (estancado)
    (habilitada ?a - ayuda)
    (intento ?i - intento)
    (siguiente ?i ?j - intento)
    (permite-solucion ?i - intento))
  (:functions (total-cost) - number)

  (:action esperar
    :parameters (?c - componente ?i ?j - intento)
    :precondition (and (habilitada ninguna) (not (riesgo)) (not (estancado)) (dominio-alto ?c)
                       (not (corregido ?c)) (intento ?i) (siguiente ?i ?j))
    :effect (and (corregido ?c) (not (intento ?i)) (intento ?j)
                 (habilitada ninguna) (habilitada pregunta) (habilitada pista) (habilitada caso) (habilitada solucion)
                 (increase (total-cost) 1)))

  (:action dar-pregunta
    :parameters (?c - componente ?i ?j - intento)
    :precondition (and (habilitada pregunta) (not (riesgo)) (not (estancado)) (not (dominio-bajo ?c))
                       (not (corregido ?c)) (intento ?i) (siguiente ?i ?j))
    :effect (and (corregido ?c) (not (intento ?i)) (intento ?j)
                 (habilitada ninguna) (habilitada pregunta) (habilitada pista) (habilitada caso) (habilitada solucion)
                 (increase (total-cost) 2)))

  (:action dar-pista
    :parameters (?c - componente ?i ?j - intento)
    :precondition (and (habilitada pista) (not (riesgo)) (not (estancado))
                       (not (corregido ?c)) (intento ?i) (siguiente ?i ?j))
    :effect (and (corregido ?c) (not (intento ?i)) (intento ?j)
                 (habilitada ninguna) (habilitada pregunta) (habilitada pista) (habilitada caso) (habilitada solucion)
                 (increase (total-cost) 3)))

  (:action dar-caso
    :parameters (?c - componente ?i ?j - intento)
    :precondition (and (habilitada caso) (not (estancado))
                       (not (corregido ?c)) (intento ?i) (siguiente ?i ?j))
    :effect (and (corregido ?c) (not (riesgo)) (not (intento ?i)) (intento ?j)
                 (habilitada ninguna) (habilitada pregunta) (habilitada pista) (habilitada caso) (habilitada solucion)
                 (increase (total-cost) 4)))

  (:action dar-solucion
    :parameters (?i ?j - intento)
    :precondition (and (habilitada solucion) (permite-solucion ?i) (intento ?i) (siguiente ?i ?j))
    :effect (and (forall (?c - componente) (corregido ?c)) (not (riesgo)) (not (estancado))
                 (not (intento ?i)) (intento ?j)
                 (habilitada ninguna) (habilitada pregunta) (habilitada pista) (habilitada caso) (habilitada solucion)
                 (increase (total-cost) 13))))
