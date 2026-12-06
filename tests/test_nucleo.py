"""Pruebas del núcleo determinista: reglas, Monte Carlo y optimización. No usan el modelo."""
import pytest

from asesor_itam.optimizacion import optimizar, p_falta
from asesor_itam.reglas import KB, Situacion, encadenar, evaluar
from asesor_itam.simulacion import Materia, dist_reprobadas, simular


def concl(**datos) -> set[str]:
    return {c["conclusion"] for c in evaluar(Situacion(**datos))["conclusiones"]}


# ---------------------------------------------------------------- reglas
def test_kb_es_horn():
    """Toda regla tiene exactamente una conclusión positiva y premisas positivas (átomos sin negación)."""
    for r in KB:
        assert r.premisas and r.conclusion
        assert not any(a.startswith(("¬", "not_")) for a in (*r.premisas, r.conclusion))


def test_forward_chaining_ejemplo_de_clase():
    """A, B; A ∧ B → C; C → D  deriva C y luego D (semana 5)."""
    from asesor_itam.reglas import Regla
    kb = [Regla(("A", "B"), "C", ""), Regla(("C",), "D", "")]
    derivados, pasos = encadenar({"A", "B"}, kb)
    assert derivados == {"A", "B", "C", "D"}
    assert [p["entonces"] for p in pasos] == ["C", "D"]


def test_tres_reprobadas_en_primer_semestre_es_baja_definitiva():
    c = concl(semestre_actual=1, reprobadas_este_semestre=3)
    assert {"falta_56a", "baja_definitiva"} <= c
    assert "debe_solicitar_condicionamiento" not in c


def test_tres_reprobadas_en_cuarto_semestre_es_condicionamiento_no_baja():
    c = concl(semestre_actual=4, reprobadas_este_semestre=3, faltas_academicas_previas=0, creditos_faltantes=200)
    assert {"falta_56d", "regimen_art_58", "carga_maxima_4_materias"} <= c
    assert "baja_definitiva" not in c


def test_dos_reprobadas_no_es_falta():
    assert not concl(semestre_actual=1, reprobadas_este_semestre=2, max_na_misma_materia=1) & {"falta_56a", "baja_definitiva"}


def test_segunda_falta_en_acompanamiento_carga_3():
    c = concl(max_na_misma_materia=2, faltas_academicas_previas=1, creditos_faltantes=150, en_acompanamiento=True)
    assert "carga_maxima_3_materias" in c and "carga_maxima_4_materias" not in c


def test_tercera_falta_va_a_comite_y_depende_del_avance():
    base = dict(max_na_misma_materia=2, faltas_academicas_previas=2, creditos_faltantes=150)
    assert "caso_elegible_ante_comite" in concl(**base, avance_creditos_pct=70)
    assert "comite_no_considera_el_caso" in concl(**base, avance_creditos_pct=60)


def test_faltan_42_creditos_o_menos_lo_define_direccion_escolar():
    c = concl(max_na_misma_materia=2, faltas_academicas_previas=0, creditos_faltantes=40)
    assert "condicionamiento_lo_define_direccion_escolar" in c and "regimen_art_58" not in c


def test_cuarta_falta_es_caso_no_previsto():
    assert "caso_no_previsto" in concl(max_na_misma_materia=2, faltas_academicas_previas=3, creditos_faltantes=150)


def test_no_solicitar_condicionamiento_es_baja():
    assert "baja_definitiva" in concl(max_na_misma_materia=2, solicito_condicionamiento=False)


def test_diez_na_solo_cuenta_antes_del_50():
    assert "falta_56c" in concl(na_acumuladas=10, avance_creditos_pct=40)
    assert "falta_56c" not in concl(na_acumuladas=10, avance_creditos_pct=55)


def test_beca():
    assert "cumple_requisito_academico_beca" in concl(na_acumuladas=0, promedio=9.2, semestre_actual=3)
    assert "no_cumple_requisito_academico_beca" in concl(na_acumuladas=1, promedio=9.5, semestre_actual=3)
    assert "no_cumple_requisito_academico_beca" in concl(na_acumuladas=0, promedio=8.9, semestre_actual=3)
    assert "fuera_del_periodo_de_beca" in concl(na_acumuladas=0, promedio=9.5, semestre_actual=7)


def test_prestamo_pide_8():
    assert "cumple_requisito_academico_prestamo" in concl(na_acumuladas=0, promedio=8.0)
    assert "no_cumple_requisito_academico_prestamo" in concl(na_acumuladas=0, promedio=7.9)


def test_sobrecarga():
    assert "puede_solicitar_sobrecarga" in concl(es_verano=False, promedio=8.5)
    assert "sobrecarga_requiere_excepcion" in concl(es_verano=False, promedio=8.4)
    assert "sobrecarga_sin_autorizacion" in concl(es_verano=False, promedio=7, materias_faltantes=8)
    assert "sobrecarga_no_autorizada_en_verano" in concl(es_verano=True, promedio=9.9)


def test_baja_de_materia():
    ok = dict(es_verano=False, semanas_para_fin_de_cursos=3, bajas_de_esta_materia=1, bajas_totales=4)
    assert "puede_dar_de_baja_la_materia" in concl(**ok)
    assert "baja_de_materia_no_procede" in concl(**{**ok, "semanas_para_fin_de_cursos": 1.5})
    assert "baja_de_materia_no_procede" in concl(**{**ok, "bajas_de_esta_materia": 2})
    assert "baja_de_materia_no_procede" in concl(**{**ok, "bajas_totales": 15})
    assert "puede_dar_de_baja_la_materia" in concl(**{**ok, "es_verano": True, "semanas_para_fin_de_cursos": 1})


def test_dato_faltante_no_se_adivina():
    r = evaluar(Situacion(reprobadas_este_semestre=3), temas=["faltas_academicas"])
    assert not r["conclusiones"]  # sin semestre no se sabe si es inciso a) o d)
    assert "semestre_actual" in r["datos_faltantes"]


def test_cada_conclusion_trae_fuente():
    r = evaluar(Situacion(semestre_actual=1, reprobadas_este_semestre=3))
    assert all(c["fuentes"] for c in r["conclusiones"])


# ---------------------------------------------------------------- Monte Carlo
MATERIAS = [Materia("Cálculo", 0.5), Materia("Álgebra", 0.6), Materia("Economía", 0.7),
            Materia("Ideas", 0.9), Materia("Programación", 0.8)]


def test_distribucion_exacta_suma_uno():
    assert sum(dist_reprobadas([0.5, 0.4, 0.3, 0.1, 0.2])) == pytest.approx(1)
    assert dist_reprobadas([0.5, 0.5]) == pytest.approx([0.25, 0.5, 0.25])


def test_monte_carlo_coincide_con_el_valor_exacto():
    r = simular(Situacion(semestre_actual=1, na_acumuladas=0), MATERIAS, semilla=7)
    p = r["probabilidades"]["baja_definitiva"]
    assert abs(p["probabilidad"] - r["exacto_p_reprobar_3_o_mas"]) < 3 * p["margen_95"]


def test_monte_carlo_es_reproducible_con_semilla():
    base = Situacion(semestre_actual=3, na_acumuladas=0, promedio=9.1)
    assert simular(base, MATERIAS, 10, n=2000, semilla=1) == simular(base, MATERIAS, 10, n=2000, semilla=1)


def test_monte_carlo_casos_extremos():
    seguras = [Materia(f"m{i}", 1.0, calif_esperada=10) for i in range(5)]
    r = simular(Situacion(semestre_actual=1, na_acumuladas=0, promedio=9.5), seguras, 5, n=500, semilla=1)
    assert r["probabilidades"]["baja_definitiva"]["probabilidad"] == 0
    perdidas = [Materia(f"m{i}", 0.0) for i in range(3)]
    r = simular(Situacion(semestre_actual=2, na_acumuladas=0), perdidas, n=500, semilla=1)
    assert r["probabilidades"]["baja_definitiva"]["probabilidad"] == 1


def test_reprobar_materia_repetida_es_falta_b():
    r = simular(Situacion(semestre_actual=4, na_acumuladas=1, max_na_misma_materia=1),
                [Materia("Cálculo", 0.0, na_previas=1)], n=200, semilla=1)
    assert r["probabilidades"]["falta_56b"]["probabilidad"] == 1


# ---------------------------------------------------------------- optimización
def test_p_falta_exacta():
    tres = [Materia("a", 0.5), Materia("b", 0.5), Materia("c", 0.5)]
    assert p_falta(tres) == pytest.approx(0.125)
    assert p_falta([Materia("a", 0.7, na_previas=1)]) == pytest.approx(0.3)


def test_sin_restriccion_de_riesgo_conserva_todo():
    r = optimizar(MATERIAS, carga_maxima=6, riesgo_maximo=1.0)
    assert r["optimo"]["da_de_baja"] == []


def test_con_riesgo_bajo_da_de_baja_la_mas_dificil():
    r = optimizar(MATERIAS, carga_maxima=6, riesgo_maximo=0.05)
    assert "Cálculo" in r["optimo"]["da_de_baja"]
    assert r["optimo"]["p_falta_academica"] <= 0.05
    assert r["optimo"]["creditos_esperados"] < r["plan_actual_sin_bajas"]["creditos_esperados"]


def test_respeta_carga_maxima_y_limites_de_baja():
    r = optimizar(MATERIAS, carga_maxima=4, riesgo_maximo=1.0)
    assert len(r["optimo"]["conserva"]) == 4 and r["optimo"]["da_de_baja"] == ["Cálculo"]
    bloqueadas = [Materia("Cálculo", 0.5, bajas_previas=2), *MATERIAS[1:]]
    r = optimizar(bloqueadas, carga_maxima=4, riesgo_maximo=1.0)
    assert "Cálculo" in r["optimo"]["conserva"]
    assert optimizar(MATERIAS, carga_maxima=6, riesgo_maximo=0.0001, bajas_totales=15)["optimo"] is None


def test_optimo_es_global():
    """Ningún plan factible dentro del riesgo tiene más créditos esperados que el óptimo."""
    from itertools import combinations
    r = optimizar(MATERIAS, carga_maxima=5, riesgo_maximo=0.1)
    mejor = max(
        sum(m.p_aprobar * m.creditos for m in sub)
        for k in range(len(MATERIAS) + 1) for sub in combinations(MATERIAS, k)
        if p_falta(list(sub)) <= 0.1
    )
    assert r["optimo"]["creditos_esperados"] == pytest.approx(mejor)
