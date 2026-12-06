"""Paso 2 de la evaluación: CALIFICAR trazas ya capturadas, con comprobaciones deterministas.

    python -m evals.calificar evals/resultados/<archivo>-trazas.jsonl

Cada comprobación es binaria (1/0) y verifica una sola regla:
  herramientas   llamó a las herramientas esperadas (y a ninguna prohibida)
  articulos      citó los artículos esperados
  citas          todo artículo citado apareció en el resultado de alguna herramienta
  conclusiones   el motor de reglas derivó (y no derivó) lo esperado
  contenido      la respuesta contiene / no contiene los textos indicados
  probabilidad   el porcentaje reportado coincide con el valor exacto (±3 puntos)
"""
import json
import re
import sys
from pathlib import Path

from asesor_itam.trazas import articulos_en

AQUI = Path(__file__).parent


def _conclusiones(traza: dict) -> set[str]:
    return {c["conclusion"] for ll in traza["llamadas"] if ll["herramienta"] == "evaluar_situacion"
            for c in (ll.get("resultado") or {}).get("conclusiones", [])}


def calificar(caso: dict, traza: dict) -> dict[str, int]:
    resp, bajo = traza["respuesta"], traza["respuesta"].lower()
    usadas = {ll["herramienta"] for ll in traza["llamadas"]}
    vistos = articulos_en(json.dumps([ll.get("resultado") for ll in traza["llamadas"]], ensure_ascii=False, default=str))
    citados = articulos_en(resp)
    notas = {
        "herramientas": int(set(caso.get("herramientas", [])) <= usadas and not usadas & set(caso.get("no_herramientas", []))),
        "citas": int(citados <= vistos),
        "contenido": int(all(t.lower() in bajo for t in caso.get("contiene", []))
                         and not any(t.lower() in bajo for t in caso.get("no_contiene", []))),
    }
    if caso.get("articulos"):
        notas["articulos"] = int(set(caso["articulos"]) <= citados)
    if caso.get("conclusiones") or caso.get("no_conclusiones"):
        c = _conclusiones(traza)
        notas["conclusiones"] = int(set(caso.get("conclusiones", [])) <= c and not c & set(caso.get("no_conclusiones", [])))
    if "prob_exacta" in caso:
        pcts = [float(x.replace(",", ".")) for x in re.findall(r"(\d+(?:[.,]\d+)?)\s*%", resp)]
        notas["probabilidad"] = int(any(abs(p / 100 - caso["prob_exacta"]) <= 0.03 for p in pcts))
    return notas


def main(archivo: str) -> None:
    lineas = [json.loads(l) for l in Path(archivo).read_text(encoding="utf-8").splitlines() if l.strip()]
    meta = next((l for l in lineas if l.get("meta")), {})
    casos_archivo = AQUI / meta.get("casos", "2026-12-06-casos-agente.jsonl")
    casos = {c["id"]: c for c in map(json.loads, filter(str.strip, casos_archivo.read_text(encoding="utf-8").splitlines()))}
    totales: dict[str, list[int]] = {}
    filas, pasan = [], 0
    for t in (l for l in lineas if not l.get("meta")):
        notas = calificar(casos[t["id"]], t)
        ok = all(notas.values()) and not t.get("error")
        pasan += ok
        for k, v in notas.items():
            totales.setdefault(k, []).append(v)
        filas.append({"id": t["id"], "pasa": ok, **notas})
        print("PASA " if ok else "FALLA", t["id"], {k: v for k, v in notas.items() if not v} or "", t.get("error", ""))
    n = len(filas)
    print(f"\nCasos que pasan todo: {pasan}/{n}")
    for k, v in totales.items():
        print(f"  {k:13s} {sum(v)}/{len(v)}")
    salida = Path(archivo).with_name(Path(archivo).name.replace("-trazas.jsonl", "-calificacion.json"))
    salida.write_text(json.dumps({"modelo": meta.get("modelo"), "pasan": pasan, "total": n, "filas": filas}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Calificación en", salida)


if __name__ == "__main__":
    main(sys.argv[1])
