"""Evalúa solo la recuperación (sin modelo): ¿el artículo esperado sale entre los 5 primeros?

    python -m evals.recuperacion
"""
import json
from pathlib import Path

from asesor_itam import rag

CASOS = Path(__file__).parent / "2026-12-06-recuperacion.jsonl"


def main() -> float:
    casos = [json.loads(l) for l in CASOS.read_text(encoding="utf-8").splitlines() if l.strip()]
    aciertos = 0
    for c in casos:
        top = [(f["reglamento"], f["articulo"]) for f in rag.buscar(c["pregunta"], k=5)]
        ok = any((c["reglamento"], a) in top for a in c["articulos"])
        aciertos += ok
        print("OK  " if ok else "FALLA", c["pregunta"], "->", [a for _, a in top])
    print(f"\nrecall@5 = {aciertos}/{len(casos)} = {aciertos / len(casos):.0%}")
    return aciertos / len(casos)


if __name__ == "__main__":
    main()
