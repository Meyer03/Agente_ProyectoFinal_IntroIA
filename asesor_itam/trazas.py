"""Trazas en JSONL, límite de herramientas por turno y verificación de citas.

Cada línea de trazas/AAAA-MM-DD.jsonl es un evento: usuario, herramienta, modelo o respuesta.
Sirven como evidencia de uso y para calificar después sin volver a correr al agente.
No se guardan nombres ni claves únicas: el agente no los pide.
"""
import json
import re
import time
from datetime import datetime
from pathlib import Path

from google.genai import types

TRAZAS_DIR = Path(__file__).resolve().parent.parent / "trazas"
MAX_HERRAMIENTAS_POR_TURNO = 8
_ART = re.compile(r"Art(?:[ií]culos?|s?\.)\s*(\d+)", re.IGNORECASE)
_LISTA = re.compile(r"Art(?:[ií]culos?|s?\.)\s*((?:\d+\s*[°º]?\s*(?:,|y|e|al?)?\s*)+)", re.IGNORECASE)


def articulos_en(texto: str) -> set[int]:
    """Números de artículo mencionados, incluidas listas como 'artículos 58°, 59° y 60°'."""
    return {int(n) for lista in _LISTA.findall(texto) for n in re.findall(r"\d+", lista)}


def escribir(evento: dict) -> None:
    TRAZAS_DIR.mkdir(exist_ok=True)
    evento = {"ts": datetime.now().isoformat(timespec="milliseconds"), **evento}
    with open(TRAZAS_DIR / f"{datetime.now():%Y-%m-%d}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(evento, ensure_ascii=False, default=str) + "\n")


def _ids(ctx) -> dict:
    return {"sesion": ctx.session.id, "ejecucion": ctx.invocation_id}


def antes_del_agente(callback_context):
    ctx = callback_context
    ctx.state["temp:herramientas"] = 0
    ctx.state["temp:inicio"] = time.time()
    texto = " ".join(p.text for p in (ctx.user_content.parts if ctx.user_content else []) if p.text)
    escribir({**_ids(ctx), "tipo": "usuario", "texto": texto})


def antes_de_herramienta(tool, args, tool_context):
    """Tope de llamadas por turno: un control en código, no una instrucción en el prompt."""
    n = tool_context.state.get("temp:herramientas", 0) + 1
    tool_context.state["temp:herramientas"] = n
    if n > MAX_HERRAMIENTAS_POR_TURNO:
        escribir({**_ids(tool_context), "tipo": "limite", "herramienta": tool.name})
        return {"error": "Límite de herramientas por turno alcanzado. Responde con lo que ya tienes."}


def despues_de_herramienta(tool, args, tool_context, tool_response):
    salida = json.dumps(tool_response, ensure_ascii=False, default=str)
    vistos = set(tool_context.state.get("articulos_vistos", [])) | articulos_en(salida)
    tool_context.state["articulos_vistos"] = sorted(vistos)
    escribir({**_ids(tool_context), "tipo": "herramienta", "herramienta": tool.name, "argumentos": args,
              "resultado": tool_response})


def despues_del_modelo(callback_context, llm_response):
    """Registra tokens y verifica que cada artículo citado haya salido de una herramienta."""
    ctx = callback_context
    if llm_response.partial or not llm_response.content or not llm_response.content.parts:
        return None
    partes = llm_response.content.parts
    uso = llm_response.usage_metadata
    tokens = {"entrada": getattr(uso, "prompt_token_count", None), "salida": getattr(uso, "candidates_token_count", None)} if uso else {}
    if any(p.function_call for p in partes):
        escribir({**_ids(ctx), "tipo": "modelo", "llama": [p.function_call.name for p in partes if p.function_call], "tokens": tokens})
        return None
    texto = "".join(p.text or "" for p in partes)
    sin_respaldo = sorted(articulos_en(texto) - set(ctx.state.get("articulos_vistos", [])))
    escribir({**_ids(ctx), "tipo": "respuesta", "texto": texto, "tokens": tokens,
              "segundos": round(time.time() - ctx.state.get("temp:inicio", time.time()), 2),
              "citas_sin_respaldo": sin_respaldo})
    if sin_respaldo:
        nota = ("\n\n> Verificación automática: no encontré en el reglamento consultado el respaldo de "
                f"{', '.join(f'Art. {n}°' for n in sin_respaldo)}. Confírmalo con Dirección Escolar antes de actuar.")
        llm_response.content = types.Content(role="model", parts=[types.Part(text=texto + nota)])
        return llm_response
    return None
