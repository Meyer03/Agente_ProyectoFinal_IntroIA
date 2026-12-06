"""Monte Carlo: ¿qué tan probable es que este semestre termine en falta académica o sin beca?

Semana 11 del curso. Cada simulación sortea si el estudiante aprueba cada materia (según la
probabilidad que él mismo estima) y qué calificación saca; el resultado se pasa por el MISMO motor
de reglas (reglas.py). La probabilidad de cada consecuencia es la fracción de simulaciones donde
el motor la deriva.

Supuestos de modelado (declarados, semana 9):
  - Las materias son independientes entre sí.
  - La calificación de una materia aprobada es una normal(calif_esperada, 0.8) redondeada a 6..10.
  - El avance de créditos no cambia dentro del semestre simulado.
"""
import math
import random
from dataclasses import dataclass, replace

from .reglas import Situacion, encadenar, percibir

N_SIMULACIONES = 10_000  # fijo en código: el modelo no decide cuánto cómputo gastar
DESV_CALIF = 0.8
SEGUIMIENTO = [
    "baja_definitiva", "falta_56a", "falta_56b", "falta_56c", "falta_56d", "falta_condicionable",
    "no_cumple_requisito_academico_beca", "no_cumple_requisito_academico_prestamo",
]


@dataclass
class Materia:
    nombre: str
    p_aprobar: float
    creditos: int = 6
    na_previas: int = 0  # veces que ya la reprobó
    bajas_previas: int = 0  # veces que ya la dio de baja
    calif_esperada: float = 8.0  # si la aprueba


def _resultado(base: Situacion, materias: list[Materia], aprobadas_previas: int, rng: random.Random) -> Situacion:
    reprobadas, suma, n_aprob = 0, 0.0, 0
    max_na = base.max_na_misma_materia or 0
    for m in materias:
        if rng.random() < m.p_aprobar:
            n_aprob += 1
            suma += min(10, max(6, round(rng.gauss(m.calif_esperada, DESV_CALIF))))
        else:
            reprobadas += 1
            max_na = max(max_na, m.na_previas + 1)
    promedio = base.promedio
    if promedio is not None and aprobadas_previas + n_aprob > 0:
        promedio = (promedio * aprobadas_previas + suma) / (aprobadas_previas + n_aprob)
    return replace(
        base,
        reprobadas_este_semestre=reprobadas,
        max_na_misma_materia=max_na,
        na_acumuladas=(base.na_acumuladas or 0) + reprobadas,
        promedio=promedio,
    )


def simular(base: Situacion, materias: list[Materia], aprobadas_previas: int = 0,
            n: int = N_SIMULACIONES, semilla: int | None = None) -> dict:
    """base describe al estudiante ANTES de las calificaciones de este semestre."""
    rng = random.Random(semilla)
    cuenta = dict.fromkeys(SEGUIMIENTO, 0)
    cache: dict[frozenset, set] = {}
    hist_reprobadas = [0] * (len(materias) + 1)
    for _ in range(n):
        s = _resultado(base, materias, aprobadas_previas, rng)
        hist_reprobadas[s.reprobadas_este_semestre] += 1
        hechos = frozenset(percibir(s))
        if hechos not in cache:
            cache[hechos] = encadenar(set(hechos))[0]
        for c in SEGUIMIENTO:
            if c in cache[hechos]:
                cuenta[c] += 1

    def prob(k: int) -> dict:
        p = k / n
        return {"probabilidad": round(p, 4), "margen_95": round(1.96 * math.sqrt(p * (1 - p) / n), 4)}

    return {
        "simulaciones": n,
        "probabilidades": {c: prob(k) for c, k in cuenta.items()},
        "distribucion_reprobadas": {str(i): round(k / n, 4) for i, k in enumerate(hist_reprobadas) if k},
        "exacto_p_reprobar_3_o_mas": round(1 - sum(dist_reprobadas([1 - m.p_aprobar for m in materias])[:3]), 4),
        "supuestos": [
            "Las materias son independientes entre sí.",
            "Las probabilidades de aprobar son la estimación del propio estudiante.",
            f"Calificación al aprobar: normal(calificación esperada, {DESV_CALIF}) redondeada entre 6 y 10.",
        ],
    }


def dist_reprobadas(q: list[float]) -> list[float]:
    """Distribución exacta del número de reprobadas (Poisson-binomial) por programación dinámica, O(n²).

    Sirve para contrastar la estimación de Monte Carlo con el valor exacto.
    """
    dist = [1.0]
    for qi in q:
        nueva = [0.0] * (len(dist) + 1)
        for k, pk in enumerate(dist):
            nueva[k] += pk * (1 - qi)
            nueva[k + 1] += pk * qi
        dist = nueva
    return dist
