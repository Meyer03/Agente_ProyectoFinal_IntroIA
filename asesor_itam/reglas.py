"""Base de conocimiento del reglamento en lógica proposicional (cláusulas de Horn).

Semanas 3 a 5 del curso: KB + motor de inferencia con forward chaining.

  percibir(situacion)  ->  hechos (átomos verdaderos)        "sensores": números -> proposiciones
  encadenar(hechos)    ->  hechos derivados + demostración    forward chaining con agenda

Cada regla es una cláusula de Horn  (p1 ∧ p2 ∧ ... ∧ pn) → q  y cita el artículo del que sale.
Las negaciones se representan con átomos positivos propios ("avance_menor_50"), así toda la KB
sigue siendo Horn y el encadenamiento es lineal en el tamaño de la KB.

Cuando falta un dato NO se afirma ni el átomo ni su contrario: el motor no adivina. Lo que no se
puede derivar se reporta como dato faltante para que el agente lo pregunte.
"""
from dataclasses import dataclass, fields

RE = "Reglamento de Estudiantes de Licenciatura"
AF = "Reglamento de Ayuda Financiera"


@dataclass(frozen=True)
class Regla:
    premisas: tuple[str, ...]
    conclusion: str
    fuente: str  # artículo(s) del reglamento


@dataclass
class Situacion:
    """Lo que el estudiante cuenta de sí mismo. None = no lo sabemos."""

    semestre_actual: int | None = None  # 1 = primer semestre inscrito
    es_verano: bool | None = None
    reprobadas_este_semestre: int | None = None  # materias curriculares con NA en el semestre
    max_na_misma_materia: int | None = None  # el mayor número de NA acumuladas en una sola materia
    na_acumuladas: int | None = None  # total de NA en la carrera (incluye este semestre)
    avance_creditos_pct: float | None = None  # % de créditos del plan ya cubiertos
    creditos_faltantes: int | None = None
    materias_faltantes: int | None = None
    faltas_academicas_previas: int | None = None  # faltas (b), (c), (d) anteriores
    en_acompanamiento: bool | None = None  # en reducción de carga por una falta previa
    solicito_condicionamiento: bool | None = None
    promedio: float | None = None
    creditos_obligatorios_primer_ano: int | None = None
    meses_desde_inscripcion: int | None = None
    bajas_totales: int | None = None
    bajas_de_esta_materia: int | None = None
    semanas_para_fin_de_cursos: float | None = None


# --------------------------------------------------------------------------- sensores
def percibir(s: Situacion) -> set[str]:
    """Convierte los datos numéricos en proposiciones. Cada umbral sale de un artículo."""
    h: set[str] = set()

    def si(cond, atomo_v: str, atomo_f: str | None = None):
        if cond is None:
            return
        if cond:
            h.add(atomo_v)
        elif atomo_f:
            h.add(atomo_f)

    def cmp(valor, prueba):
        return None if valor is None else prueba(valor)

    si(cmp(s.semestre_actual, lambda v: v <= 2), "primer_o_segundo_semestre", "tercer_semestre_o_posterior")
    si(cmp(s.semestre_actual, lambda v: v <= 6), "dentro_de_seis_semestres", "despues_de_seis_semestres")
    si(s.es_verano, "periodo_verano", "periodo_semestral")
    si(cmp(s.reprobadas_este_semestre, lambda v: v >= 3), "reprobo_3_o_mas_en_semestre")
    si(cmp(s.max_na_misma_materia, lambda v: v >= 2), "dos_na_misma_materia")
    si(cmp(s.na_acumuladas, lambda v: v >= 10), "diez_na_acumuladas")
    si(cmp(s.na_acumuladas, lambda v: v == 0), "sin_materias_reprobadas", "con_materias_reprobadas")
    si(cmp(s.avance_creditos_pct, lambda v: v < 50), "avance_menor_50")
    si(cmp(s.avance_creditos_pct, lambda v: v >= 65), "avance_65_o_mas", "avance_menor_65")
    si(cmp(s.creditos_faltantes, lambda v: v <= 42), "faltan_42_creditos_o_menos", "faltan_mas_de_42_creditos")
    si(cmp(s.materias_faltantes, lambda v: v <= 8), "faltan_8_materias_o_menos")
    if s.faltas_academicas_previas is not None:
        n = s.faltas_academicas_previas
        h.add({0: "primera_falta", 1: "segunda_falta", 2: "tercera_falta"}.get(n, "cuarta_falta_o_mas"))
    si(s.en_acompanamiento, "en_acompanamiento", "sin_acompanamiento")
    si(s.solicito_condicionamiento, "solicito_condicionamiento", "no_solicito_condicionamiento")
    si(cmp(s.promedio, lambda v: v >= 9), "promedio_9_o_mas", "promedio_menor_9")
    si(cmp(s.promedio, lambda v: v >= 8.5), "promedio_8_5_o_mas", "promedio_menor_8_5")
    si(cmp(s.promedio, lambda v: v >= 8), "promedio_8_o_mas", "promedio_menor_8")
    si(cmp(s.meses_desde_inscripcion, lambda v: v >= 12), "doce_meses_cumplidos")
    si(cmp(s.creditos_obligatorios_primer_ano, lambda v: v < 46), "menos_de_46_creditos_obligatorios")
    si(cmp(s.bajas_totales, lambda v: v >= 15), "quince_bajas_totales", "menos_de_15_bajas")
    si(cmp(s.bajas_de_esta_materia, lambda v: v >= 2), "dos_bajas_de_esta_materia", "menos_de_2_bajas_de_esta_materia")
    si(cmp(s.semanas_para_fin_de_cursos, lambda v: v >= 2), "faltan_2_semanas_o_mas")
    si(cmp(s.semanas_para_fin_de_cursos, lambda v: v >= 1), "falta_1_semana_o_mas")
    si(cmp(s.semanas_para_fin_de_cursos, lambda v: v < 2), "faltan_menos_de_2_semanas")
    si(cmp(s.semanas_para_fin_de_cursos, lambda v: v < 1), "falta_menos_de_1_semana")
    return h


# --------------------------------------------------------------------------- base de conocimiento
def R(premisas: str, conclusion: str, fuente: str) -> Regla:
    return Regla(tuple(premisas.split()), conclusion, fuente)


KB: list[Regla] = [
    # Faltas académicas (Art. 56°)
    R("reprobo_3_o_mas_en_semestre primer_o_segundo_semestre", "falta_56a", f"{RE}, Art. 56° a)"),
    R("dos_na_misma_materia", "falta_56b", f"{RE}, Art. 56° b)"),
    R("diez_na_acumuladas avance_menor_50", "falta_56c", f"{RE}, Art. 56° c)"),
    R("reprobo_3_o_mas_en_semestre tercer_semestre_o_posterior", "falta_56d", f"{RE}, Art. 56° d)"),
    R("falta_56b", "falta_condicionable", f"{RE}, Art. 58°"),
    R("falta_56c", "falta_condicionable", f"{RE}, Art. 58°"),
    R("falta_56d", "falta_condicionable", f"{RE}, Art. 58°"),
    # Consecuencias
    R("falta_56a", "baja_definitiva", f"{RE}, Art. 57° y 76° a)"),
    R("falta_condicionable", "debe_solicitar_condicionamiento", f"{RE}, Art. 58° a)"),
    R("falta_condicionable no_solicito_condicionamiento", "baja_definitiva", f"{RE}, Art. 76° e)"),
    R("falta_condicionable faltan_42_creditos_o_menos", "condicionamiento_lo_define_direccion_escolar", f"{RE}, Art. 61°"),
    R("falta_condicionable faltan_mas_de_42_creditos primera_falta", "regimen_art_58", f"{RE}, Art. 58°"),
    R("falta_condicionable faltan_mas_de_42_creditos segunda_falta", "regimen_art_59", f"{RE}, Art. 59°"),
    R("falta_condicionable faltan_mas_de_42_creditos tercera_falta", "regimen_art_60", f"{RE}, Art. 60°"),
    R("regimen_art_58", "carga_maxima_4_materias", f"{RE}, Art. 58°"),
    R("regimen_art_59 sin_acompanamiento", "carga_maxima_4_materias", f"{RE}, Art. 59°"),
    R("regimen_art_59 en_acompanamiento", "carga_maxima_3_materias", f"{RE}, Art. 59°"),
    R("regimen_art_60", "decide_comite_de_divisiones", f"{RE}, Art. 60°"),
    R("regimen_art_60 avance_65_o_mas", "caso_elegible_ante_comite", f"{RE}, Art. 60°"),
    R("regimen_art_60 avance_menor_65", "comite_no_considera_el_caso", f"{RE}, Art. 60°"),
    R("falta_condicionable cuarta_falta_o_mas", "caso_no_previsto", f"{RE}, Art. 2°"),
    R("doce_meses_cumplidos menos_de_46_creditos_obligatorios", "baja_definitiva", f"{RE}, Art. 76° c)"),
    # Ayuda financiera (solo el requisito académico; necesidad económica y fondos no se pueden deducir)
    R("sin_materias_reprobadas promedio_9_o_mas dentro_de_seis_semestres", "cumple_requisito_academico_beca", f"{AF}, Art. 9° b)"),
    R("con_materias_reprobadas", "no_cumple_requisito_academico_beca", f"{AF}, Art. 9° b)"),
    R("promedio_menor_9", "no_cumple_requisito_academico_beca", f"{AF}, Art. 9° b)"),
    R("despues_de_seis_semestres", "fuera_del_periodo_de_beca", f"{AF}, Art. 9° b)"),
    R("sin_materias_reprobadas promedio_8_o_mas", "cumple_requisito_academico_prestamo", f"{AF}, Art. 10° b)"),
    R("con_materias_reprobadas", "no_cumple_requisito_academico_prestamo", f"{AF}, Art. 10° b)"),
    R("promedio_menor_8", "no_cumple_requisito_academico_prestamo", f"{AF}, Art. 10° b)"),
    # Sobrecarga (Art. 14°)
    R("periodo_semestral promedio_8_5_o_mas", "puede_solicitar_sobrecarga", f"{RE}, Art. 14°"),
    R("periodo_semestral promedio_menor_8_5", "sobrecarga_requiere_excepcion", f"{RE}, Art. 14°"),
    R("periodo_semestral faltan_8_materias_o_menos", "sobrecarga_sin_autorizacion", f"{RE}, Art. 14°"),
    R("periodo_verano", "sobrecarga_no_autorizada_en_verano", f"{RE}, Art. 14°"),
    # Baja de una materia (Art. 55°)
    R("periodo_semestral faltan_2_semanas_o_mas", "dentro_del_plazo_de_baja", f"{RE}, Art. 55°"),
    R("periodo_verano falta_1_semana_o_mas", "dentro_del_plazo_de_baja", f"{RE}, Art. 55°"),
    R("periodo_semestral faltan_menos_de_2_semanas", "baja_de_materia_no_procede", f"{RE}, Art. 55°"),
    R("periodo_verano falta_menos_de_1_semana", "baja_de_materia_no_procede", f"{RE}, Art. 55°"),
    R("dos_bajas_de_esta_materia", "baja_de_materia_no_procede", f"{RE}, Art. 55°"),
    R("quince_bajas_totales", "baja_de_materia_no_procede", f"{RE}, Art. 55°"),
    R("dentro_del_plazo_de_baja menos_de_2_bajas_de_esta_materia menos_de_15_bajas", "puede_dar_de_baja_la_materia", f"{RE}, Art. 55°"),
]

# Conclusiones que le importan al estudiante, con su redacción.
CONCLUSIONES = {
    "baja_definitiva": "Causa baja definitiva.",
    "falta_56a": "Falta académica del inciso a): tres o más reprobadas en primer o segundo semestre.",
    "falta_56b": "Falta académica del inciso b): dos NA en una misma materia.",
    "falta_56c": "Falta académica del inciso c): diez NA antes de cubrir el 50% de los créditos.",
    "falta_56d": "Falta académica del inciso d): tres o más NA en un semestre, del tercero en adelante.",
    "debe_solicitar_condicionamiento": "Debe solicitar su condicionamiento para continuar.",
    "regimen_art_58": "Primera falta: puede continuar con aprobación de Dirección Escolar y entrevista con la Dirección del Programa.",
    "regimen_art_59": "Segunda falta: puede continuar con autorización de Dirección Escolar.",
    "regimen_art_60": "Tercera falta: solo continúa si lo aprueba el Comité; su decisión es inapelable.",
    "carga_maxima_4_materias": "Carga máxima: 4 materias por semestre y 1 en verano.",
    "carga_maxima_3_materias": "Carga máxima: 3 materias por semestre y 1 en verano.",
    "decide_comite_de_divisiones": "El caso lo decide el Comité de Divisiones Académicas y Dirección Escolar.",
    "caso_elegible_ante_comite": "Cumple el avance mínimo de 65% para que el Comité considere el caso (falta la recomendación de la Dirección del Programa).",
    "comite_no_considera_el_caso": "El Comité solo considera casos con avance de 65% o más: este no lo cumple.",
    "condicionamiento_lo_define_direccion_escolar": "Le faltan 42 créditos o menos: Dirección Escolar define el condicionamiento según el caso.",
    "caso_no_previsto": "El reglamento no prevé una cuarta falta: lo resuelve Rectoría (Art. 2°).",
    "cumple_requisito_academico_beca": "Cumple el requisito académico de la beca (no garantiza la beca: faltan necesidad económica, autorización y fondos).",
    "no_cumple_requisito_academico_beca": "No cumple el requisito académico de la beca.",
    "fuera_del_periodo_de_beca": "La beca cubre solo los seis primeros semestres.",
    "cumple_requisito_academico_prestamo": "Cumple el requisito académico del préstamo reembolsable.",
    "no_cumple_requisito_academico_prestamo": "No cumple el requisito académico del préstamo reembolsable.",
    "puede_solicitar_sobrecarga": "Puede solicitar sobrecarga a Dirección Escolar.",
    "sobrecarga_requiere_excepcion": "Con promedio menor a 8.5 la sobrecarga no procede, salvo que le falten 8 materias o menos.",
    "sobrecarga_sin_autorizacion": "Le faltan 8 materias o menos: puede exceder la carga sin autorización.",
    "sobrecarga_no_autorizada_en_verano": "En verano no se autoriza sobrecarga.",
    "puede_dar_de_baja_la_materia": "Puede dar de baja la materia.",
    "baja_de_materia_no_procede": "La baja de la materia no procede.",
}

# Qué dato hace falta para poder decidir cada tema.
DATOS_POR_TEMA = {
    "faltas_academicas": ["semestre_actual", "reprobadas_este_semestre", "max_na_misma_materia", "na_acumuladas",
                          "avance_creditos_pct", "creditos_faltantes", "faltas_academicas_previas"],
    "beca": ["na_acumuladas", "promedio", "semestre_actual"],
    "prestamo": ["na_acumuladas", "promedio"],
    "sobrecarga": ["es_verano", "promedio", "materias_faltantes"],
    "baja_materia": ["es_verano", "semanas_para_fin_de_cursos", "bajas_de_esta_materia", "bajas_totales"],
}


# --------------------------------------------------------------------------- motor de inferencia
def encadenar(hechos: set[str], kb: list[Regla] = KB) -> tuple[set[str], list[dict]]:
    """Forward chaining para cláusulas de Horn (AIMA, PL-FC-ENTAILS).

    Mantiene por regla cuántas premisas faltan; cada hecho de la agenda descuenta las reglas donde
    aparece y, al llegar a cero, la conclusión entra a la agenda. Regresa todos los hechos y la
    demostración: la lista ordenada de reglas que se dispararon.
    """
    faltan = [len(r.premisas) for r in kb]
    conocidos: set[str] = set()
    agenda = sorted(hechos)
    pasos: list[dict] = []
    while agenda:
        p = agenda.pop(0)
        if p in conocidos:
            continue
        conocidos.add(p)
        for i, r in enumerate(kb):
            if p in r.premisas:
                faltan[i] -= r.premisas.count(p)
                if faltan[i] == 0:
                    if r.conclusion not in conocidos:
                        pasos.append({"si": list(r.premisas), "entonces": r.conclusion, "fuente": r.fuente})
                    agenda.append(r.conclusion)
    return conocidos, pasos


def evaluar(s: Situacion, temas: list[str] | None = None) -> dict:
    """Percibe, encadena y resume. Es lo que usa la herramienta del agente y la simulación."""
    hechos = percibir(s)
    derivados, pasos = encadenar(hechos)
    conclusiones = [
        {"conclusion": c, "texto": CONCLUSIONES[c], "fuentes": sorted({p["fuente"] for p in pasos if p["entonces"] == c})}
        for c in CONCLUSIONES if c in derivados
    ]
    temas = temas or list(DATOS_POR_TEMA)
    faltantes = sorted({d for t in temas for d in DATOS_POR_TEMA.get(t, []) if getattr(s, d) is None})
    return {
        "hechos": sorted(hechos),
        "conclusiones": conclusiones,
        "demostracion": pasos,
        "datos_faltantes": faltantes,
        "derivados": derivados,
    }


CAMPOS = [f.name for f in fields(Situacion)]
