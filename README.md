# Asesor de Reglamento ITAM

Proyecto final de Introducción a la IA (ITAM, 2026). Un agente en Google ADK que orienta a estudiantes de licenciatura sobre los Reglamentos de Estudios Profesionales del ITAM.

Responde tres tipos de pregunta:

| Pregunta del estudiante | Concepto de clase | Código |
|---|---|---|
| ¿Qué dice el reglamento y me aplica a mí? | Cláusulas de Horn y forward chaining, con RAG | `asesor_itam/reglas.py`, `asesor_itam/rag.py` |
| ¿Qué tan cerca estoy de la baja o de perder la beca? | Monte Carlo | `asesor_itam/simulacion.py` |
| ¿Qué materias conservo y cuáles doy de baja? | Optimización y human in the loop | `asesor_itam/optimizacion.py` |

El modelo solo entiende la pregunta, elige la herramienta y redacta. Los veredictos, las probabilidades y los planes salen de código.

No es una fuente oficial. La resolución de cualquier caso corresponde a Dirección Escolar.

## Instalación

Requiere Python 3.13 y [uv](https://docs.astral.sh/uv/).

```bash
uv venv --python 3.13 .venv
```

```bash
uv pip install --python .venv/bin/python -r requirements.txt
```

Copia `.env.example` a `.env` y pega tu llave de Anthropic después de `ANTHROPIC_API_KEY=`.

Construye el índice del reglamento (una sola vez):

```bash
.venv/bin/python -m asesor_itam.rag
```

## Uso

```bash
.venv/bin/adk web
```

Abre `http://localhost:8000` y elige `asesor_itam`.

Ejemplos:
- «Voy en cuarto semestre y reprobé 3 materias, ¿me dan de baja?»
- «Simula mi riesgo: Cálculo 0.5, Álgebra 0.6, Economía 0.7, primer semestre.»
- «Acepto 5% de riesgo, ¿qué materia doy de baja?»

## Pruebas y evaluación

```bash
.venv/bin/python -m pytest tests -q
```

```bash
.venv/bin/python -m evals.recuperacion
```

Las dos anteriores no usan el modelo. La evaluación del agente sí, y va en dos pasos separados: capturar trazas y calificarlas.

```bash
.venv/bin/python -m evals.correr
```

```bash
.venv/bin/python -m evals.calificar evals/resultados/<archivo>-trazas.jsonl
```

## Estructura

```
asesor_itam/
  agent.py          agente de ADK e instrucciones
  herramientas.py   las siete herramientas
  reglas.py         base de conocimiento (Horn) y forward chaining
  simulacion.py     Monte Carlo
  optimizacion.py   optimización de carga
  rag.py            índice por artículo en ChromaDB
  trazas.py         trazas JSONL, límite de herramientas y verificación de citas
datos/              PDF del reglamento
evals/              casos y scripts de evaluación
tests/              pruebas del núcleo determinista
trazas/             trazas de uso (no se suben a git)
docs/               principios, diseño y material de la presentación
```
