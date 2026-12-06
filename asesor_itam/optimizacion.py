"""Optimización: ¿con qué materias me quedo y cuáles doy de baja?

Semanas 9 y 10 del curso.

  Variables de decisión   x_i ∈ {0,1}   1 = conservo la materia i, 0 = la doy de baja
  Función objetivo        max Σ x_i · p_i · c_i          créditos que espero aprobar
  Restricciones
     Σ x_i ≤ carga_maxima                                 (Art. 13°, 58° y 59°)
     Σ (1 - x_i) ≤ 15 - bajas_totales                     (Art. 55°: máximo 15 bajas)
     x_i = 1 si la materia ya tiene 2 bajas               (Art. 55°: máximo 2 bajas por materia)
     x_i = 1 si ya pasó la fecha límite de bajas          (Art. 55°)
     P(falta académica | x) ≤ riesgo_maximo               (lo fija el estudiante)

Las restricciones dicen qué se permite; el objetivo ordena lo permitido. Sin la restricción de
riesgo, conservar todo siempre sería óptimo.

Se resuelve por enumeración exhaustiva de los 2^n subconjuntos: es exponencial, pero con n ≤ 12
materias son a lo más 4096 casos y se obtiene el óptimo global, no un óptimo local.
P(falta) se calcula exacto (sin simulación) con la distribución Poisson-binomial.
"""
from itertools import product

from .simulacion import Materia, dist_reprobadas

MAX_MATERIAS = 12


def p_falta(materias: list[Materia], na_acumuladas: int = 0, avance_menor_50: bool = False) -> float:
    """Probabilidad exacta de incurrir en alguna falta académica del Art. 56° con estas materias.

    No hay falta  ⇔  aprueba todas las que ya reprobó antes (inciso b)  Y  reprueba menos del umbral
    entre las demás (incisos a/d: 3; inciso c: las que falten para llegar a 10 NA).
    """
    umbral = 3
    if avance_menor_50:
        umbral = min(umbral, max(1, 10 - na_acumuladas))
    p_repetidas = 1.0
    for m in materias:
        if m.na_previas >= 1:
            p_repetidas *= m.p_aprobar
    dist = dist_reprobadas([1 - m.p_aprobar for m in materias if m.na_previas == 0])
    return 1 - p_repetidas * sum(dist[:umbral])


def optimizar(materias: list[Materia], carga_maxima: int, riesgo_maximo: float, bajas_totales: int = 0,
              na_acumuladas: int = 0, avance_menor_50: bool = False, plazo_de_baja_abierto: bool = True) -> dict:
    if len(materias) > MAX_MATERIAS:
        raise ValueError(f"Máximo {MAX_MATERIAS} materias")
    bajas_disponibles = max(0, 15 - bajas_totales)

    def plan(x) -> dict:
        conserva = [m for m, xi in zip(materias, x) if xi]
        return {
            "conserva": [m.nombre for m in conserva],
            "da_de_baja": [m.nombre for m, xi in zip(materias, x) if not xi],
            "creditos_esperados": round(sum(m.p_aprobar * m.creditos for m in conserva), 2),
            "p_falta_academica": round(p_falta(conserva, na_acumuladas, avance_menor_50), 4),
        }

    def factible(x) -> bool:
        bajas = [m for m, xi in zip(materias, x) if not xi]
        if sum(x) > carga_maxima or len(bajas) > bajas_disponibles:
            return False
        if bajas and not plazo_de_baja_abierto:
            return False
        return all(m.bajas_previas < 2 for m in bajas)

    todos = [plan(x) for x in product((1, 0), repeat=len(materias)) if factible(x)]
    dentro = [p for p in todos if p["p_falta_academica"] <= riesgo_maximo]
    orden = lambda p: (-p["creditos_esperados"], p["p_falta_academica"])  # noqa: E731
    dentro.sort(key=orden)
    actual = plan((1,) * len(materias))
    resultado = {
        "plan_actual_sin_bajas": actual,
        "plan_actual_es_factible": sum(1 for _ in materias) <= carga_maxima,
        "planes_evaluados": 2 ** len(materias),
        "planes_factibles": len(todos),
        "riesgo_maximo": riesgo_maximo,
    }
    if dentro:
        resultado["optimo"] = dentro[0]
        resultado["alternativas"] = dentro[1:3]
    else:
        # ningún plan cumple el riesgo pedido: se informa el de menor riesgo, sin presentarlo como óptimo
        resultado["optimo"] = None
        resultado["menor_riesgo_posible"] = min(todos, key=lambda p: (p["p_falta_academica"], -p["creditos_esperados"])) if todos else None
    return resultado
