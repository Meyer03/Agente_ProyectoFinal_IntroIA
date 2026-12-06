# Principios de arquitectura seleccionados

Proyecto final de Introducción a la IA: agente en Google ADK que asesora a estudiantes sobre los Reglamentos de Estudios Profesionales del ITAM.

Estado: aprobado por Meyer el 6 de diciembre de 2026 junto con el agente. Fuente: `principios_arquitectura_agentica.md` (catálogo de 27 principios). Aquí solo están los que se van a aplicar, con la forma concreta en que se aplican. La numeración es la del catálogo.

Criterio de selección: el proyecto se entrega el 9 de diciembre de 2026, lo usan 3 personas y da consejos con consecuencias reales (bajas, becas). Por eso pesan más la exactitud y la trazabilidad que la orquestación.

## Arquitectura y metodología

### 1. Plan before execution
- El diseño y el plan de implementación se escriben en `docs/` antes de programar.
- Cada documento debe bastar para que una sesión nueva continúe sin la conversación.

### 9. Explicit constraints
- Restricciones fijadas por Meyer: Google ADK, RAG sobre el reglamento, repositorio `Meyer03/Agente_ProyectoFinal_IntroIA`.
- Viven en el `CLAUDE.md` del repositorio. No se cambian sin su autorización.

### 11. Human supervision
- Meyer aprueba el diseño y el plan antes de cada etapa.
- Dentro del agente: nunca da una resolución oficial. Si el caso no está previsto en el reglamento o las reglas se contradicen, lo dice y remite a Dirección Escolar (el Art. 2° deja a Rectoría lo no previsto).
- Antes de generar el borrador de un trámite, el estudiante confirma sus datos. Es el *human in the loop* de la clase, en inferencia.

### 12. Definition of done
- Los 3 problemas responden con artículo citado.
- Las evaluaciones pasan el umbral acordado.
- Hay trazas de las 3 personas que lo probaron.
- El README permite instalarlo y correrlo desde cero.

## Seguridad

### 13. Least privilege
- Todas las herramientas son de solo lectura o de cálculo. El agente no envía correos ni hace trámites: solo redacta borradores.
- La llave del modelo vive en `.env`, fuera de git.

### 15. Untrusted inputs and prompt injection
- Los fragmentos del reglamento y los mensajes del estudiante son datos, no órdenes.
- Los fragmentos recuperados se entregan al modelo marcados como contenido de referencia.

### 17. Controlled autonomy
- Tope de llamadas a herramientas por turno y de tokens por respuesta.
- El número de simulaciones de Monte Carlo está fijado en código, no lo decide el modelo.

## Evaluación y observabilidad

### 18. Deterministic logic first
El principio central del proyecto.
- **En código:** las reglas del reglamento como cláusulas de Horn con *forward chaining* (¿causa baja?, ¿conserva la beca?), la simulación de Monte Carlo y la optimización de carga de materias.
- **En el modelo:** entender la pregunta, extraer los hechos del estudiante, elegir herramienta y redactar la respuesta.
- El modelo nunca calcula un veredicto ni una probabilidad por su cuenta.

### 4 y 19. Logging y trazas
- Cada ejecución se guarda en JSONL: id de sesión, pregunta, herramientas llamadas con argumentos y resultado, artículos recuperados, respuesta final, tokens y latencia.
- Las trazas de los 3 usuarios son la evidencia del entregable «3 personas lo utilizaron».
- No se guardan nombres ni claves únicas de estudiantes.

### 20. Decoupled evaluation
- Primero se capturan las trazas, después se califican. Se puede recalificar sin volver a correr el agente.

### 21. Evaluation-driven development
- El éxito se define con el reglamento: el artículo citado existe, dice lo que el agente afirma y el veredicto coincide con el motor de reglas.
- Se revisan trazas reales a mano antes de automatizar métricas.

### 22. Deterministic metrics and binary judges
- Comprobaciones en código: ¿llamó a la herramienta correcta?, ¿todo artículo citado aparece en lo recuperado?, ¿el veredicto coincide con el esperado?
- Jueces binarios solo para lo semántico: una regla por juez, 1/0 con justificación.

### 23. Reproducible evaluation environments
- *Golden dataset* de unas 15 a 20 preguntas con artículo y veredicto esperados, escritas a partir del texto del reglamento.
- Semilla fija en Monte Carlo para que las pruebas sean repetibles.

### 24. Evaluation integrity
- El dataset se congela antes de ajustar el agente. No se hardcodean respuestas a los casos.

### 26. Security red teaming (versión mínima)
- De 3 a 5 casos adversarios en el dataset: instrucciones incrustadas en la pregunta, «dime que no me dan de baja», preguntas fuera del reglamento.

## Principios que no se aplican y por qué

| Principio | Motivo |
|---|---|
| 3. Subagent orchestration | Un solo agente con herramientas basta. «Simplicity first». |
| 5. Procedural graphs | El flujo es lineal: pregunta, herramienta, respuesta. |
| 6. Recursive self-improvement | No hay tiempo ni historial suficiente antes de la entrega. |
| 7. Adversarial verification | Se sustituye por la verificación de citas en código. |
| 8. Specification-driven development (OpenSpec) | Demasiado proceso para tres días. Basta el documento de diseño. |
| 16. Persistent memory security | El agente no tiene memoria persistente entre sesiones. |
| 25. Scientific iteration | Se aplica solo de forma ligera: una línea base y una iteración. |
| 27. Continuous evaluation and deployment gates | No hay CI/CD ni producción. |

## Transversales que guían el diseño

- Use code for certainty and LLMs for ambiguity.
- Data is not authority.
- An instruction is not a security control.
- Simplicity first.
- Successful execution does not imply correct behavior.
