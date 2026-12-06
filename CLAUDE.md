# Asesor de Reglamento ITAM

Agente de Google ADK para el proyecto final de Introducción a la IA. Entrega: 9 de diciembre de 2026.

## Restricciones (no cambiar sin autorización de Meyer)
- Framework: Google ADK. Modelo: Claude vía LiteLLM, configurado en `.env`.
- Un solo agente con herramientas. No agregar subagentes.
- Los veredictos, probabilidades y planes se calculan en código, nunca en el prompt.
- Toda regla de `asesor_itam/reglas.py` cita su artículo y sale del PDF de `datos/`.
- Las herramientas no envían ni tramitan nada.
- Los casos de `evals/` están congelados: no se editan para que el agente pase.

## Antes de dar algo por terminado
- `.venv/bin/python -m pytest tests -q`
- `.venv/bin/python -m evals.recuperacion`
- Si cambió el agente: `evals.correr` y `evals.calificar`.

## Documentos
- `docs/2026-12-06-principios-arquitectura-seleccionados.md`
- `docs/2026-12-06-diseno.md`
- `docs/2026-12-06-material-presentacion.md`
