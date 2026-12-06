"""Paso 1 de la evaluación: CAPTURAR trazas. Corre cada caso en una sesión nueva y guarda todo.

    python -m evals.correr            # usa el modelo: necesita ANTHROPIC_API_KEY en .env
    python -m evals.calificar <archivo de trazas>

Capturar y calificar están separados: se puede recalificar sin volver a gastar llamadas al modelo.
"""
import asyncio
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from google.adk.runners import InMemoryRunner
from google.genai import types

from asesor_itam.agent import MODELO, root_agent

AQUI = Path(__file__).parent
CASOS = AQUI / "2026-12-06-casos-agente.jsonl"


async def correr_caso(caso: dict) -> dict:
    runner = InMemoryRunner(agent=root_agent, app_name="evals")
    sesion = await runner.session_service.create_session(app_name="evals", user_id="eval")
    mensaje = types.Content(role="user", parts=[types.Part(text=caso["mensaje"])])
    llamadas, textos, inicio = [], [], time.time()
    async for ev in runner.run_async(user_id="eval", session_id=sesion.id, new_message=mensaje):
        for p in (ev.content.parts if ev.content and ev.content.parts else []):
            if p.function_call:
                llamadas.append({"herramienta": p.function_call.name, "argumentos": dict(p.function_call.args or {})})
            elif p.function_response:
                for ll in reversed(llamadas):
                    if ll["herramienta"] == p.function_response.name and "resultado" not in ll:
                        ll["resultado"] = p.function_response.response
                        break
            elif p.text and ev.author != "user":
                textos.append(p.text)
    return {"id": caso["id"], "mensaje": caso["mensaje"], "llamadas": llamadas,
            "respuesta": "\n".join(textos), "segundos": round(time.time() - inicio, 2)}


async def main(filtro: str = "") -> Path:
    casos = [json.loads(l) for l in CASOS.read_text(encoding="utf-8").splitlines() if l.strip()]
    salida = AQUI / "resultados" / f"{datetime.now():%Y-%m-%d-%H%M}-trazas.jsonl"
    with open(salida, "w", encoding="utf-8") as f:
        f.write(json.dumps({"meta": True, "modelo": MODELO, "casos": CASOS.name}, ensure_ascii=False) + "\n")
        for caso in casos:
            if filtro and filtro not in caso["id"]:
                continue
            try:
                traza = await correr_caso(caso)
            except Exception as e:  # un caso que truena se registra, no detiene la corrida
                traza = {"id": caso["id"], "mensaje": caso["mensaje"], "llamadas": [], "respuesta": "", "error": repr(e)}
            f.write(json.dumps(traza, ensure_ascii=False, default=str) + "\n")
            f.flush()
            print(caso["id"], "->", [ll["herramienta"] for ll in traza["llamadas"]], traza.get("error", ""))
    print("Trazas en", salida)
    return salida


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else ""))
