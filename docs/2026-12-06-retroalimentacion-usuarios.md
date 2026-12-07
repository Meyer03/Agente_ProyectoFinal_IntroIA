# Retroalimentación de usuarios

Rubro «tres personas lo utilizaron». Solo se registra lo que cada persona dijo; nada se completa por suposición.

## Persona 1 (6 de diciembre de 2026)

- **Cómo lo usó:** planteó su duda por WhatsApp; Meyer la escribió en el agente (`adk web`) y le reenvió la respuesta completa.
- **Pregunta:** «¿Cuántas bajas se pueden dar?»
- **Respuesta del agente:** hasta 15 bajas en la carrera y 2 por materia, con cita al Reglamento de Estudiantes, Art. 55°, p. 22. Usó `buscar_reglamento`.
- **Calificación:** 4 de 5.
- **Comentario:** «me parece que el agente es muy útil ya que cita al reglamento y es claro.»
- **Qué cambiaría:** «únicamente su manera de decir las cosas, un poco largo.»
- **Evidencia:** `docs/evidencia/2026-12-06-persona1-sesion.png` y `docs/evidencia/2026-12-06-persona1-retro.png`.
- **Alcance:** solo probó el problema 1 (consulta del reglamento). No probó simulación ni optimización.

## Persona 2 (6 de diciembre de 2026)

- **Cómo lo usó:** mandó su pregunta por WhatsApp; Meyer la escribió en el agente (`adk web`), respondió las preguntas de seguimiento y le reenvió la respuesta.
- **Pregunta:** «Simula mi riesgo de falta académica. Voy en 5 semestre, tengo 3 materias reprobadas en total y llevo estas materias: 4 (confianza alta), 2 (confianza media), 1 (confianza baja).»
- **Qué hizo el agente:** repitió los datos y pidió confirmación (7 materias, reprobadas de semestres anteriores, una de confianza media ya reprobada una vez, promedio 8.7). Usó `simular_riesgo`, `buscar_reglamento` y `evaluar_situacion`.
- **Respuesta:** 17.7% ± 0.8 de falta por reprobar 3 o más materias (inciso d), 30.1% ± 0.9 por reprobar dos veces la misma materia (inciso b), 36.2% ± 0.9 cualquiera de las dos, 0% de baja definitiva.
- **Calificación:** 5 de 5.
- **Comentario:** «me parece que el agente me sirve porque me da una idea de que va a pasar y que tengo que hacer»
- **Qué cambiaría:** «ser más directo»
- **Evidencia:** `docs/evidencia/2026-12-06-persona2-sesion.png` (recortada a la confirmación de datos, las herramientas y la tabla de resultados) y `docs/evidencia/2026-12-06-persona2-retro.png`.
- **Alcance:** probó el problema 2 (simulación Monte Carlo).

## Persona 3 (6 de diciembre de 2026)

- **Cómo lo usó:** mandó su pregunta por WhatsApp; Meyer la escribió en el agente (`adk web`), respondió las preguntas de seguimiento y le reenvió la respuesta.
- **Pregunta:** «Llevo Cálculo (confianza baja), Álgebra (confianza media), Economía (confianza media), Ideas (confianza alta) y Programación (confianza alta), todas de 6 créditos. Mi carga máxima es 6 materias y no llevo bajas. Acepto como máximo 5% de riesgo de falta académica. ¿Cuáles conservo y cuáles doy de baja?»
- **Qué hizo el agente:** repitió los datos y pidió confirmación, preguntó semestre, reprobadas previas y si el plazo de bajas seguía abierto. Con quinto semestre, 2 reprobadas y plazo cerrado, usó `optimizar_carga`, `simular_riesgo`, `evaluar_situacion` y `buscar_reglamento`.
- **Respuesta:** con el plazo cerrado ningún plan cumple el 5%; conservar las cinco es la única opción, con 11.3% de riesgo de falta académica y 21.6 créditos esperados.
- **Calificación:** 4.5 de 5.
- **Qué cambiaría:** «que sea más corta la respuesta.»
- **Evidencia:** `docs/evidencia/2026-12-06-persona3-sesion.png` y `docs/evidencia/2026-12-06-persona3-retro.png`.
- **Alcance:** probó el problema 3 (optimización); el agente corrió también la simulación.

## Cambios para la siguiente iteración

1. **Respuestas más cortas y directas.** Dar primero la respuesta en una o dos líneas con su cita y ofrecer el detalle solo si el estudiante lo pide. Origen: lo pidieron las tres personas («un poco largo», «ser más directo», «que sea más corta»).
2. **Responder solo lo preguntado.** En las sesiones 2 y 3 el agente agregó beca y préstamo sin que se le preguntara; en la 2, además, dio dos cifras para lo mismo (17.7% simulado y 17.8% exacto) sin distinguirlas. Origen: lectura de Claude de las sesiones, como forma concreta de «ser más directo»; no es una petición literal.
3. **Acceso directo.** Las tres personas lo usaron a través de Meyer por WhatsApp, porque el agente solo corre en su laptop. Origen: observación de Claude sobre cómo ocurrieron las sesiones, no una petición de los usuarios.

Las capturas de WhatsApp omiten la conversación ajena al proyecto. Las tres conservan el encabezado con el nombre del contacto, a petición de Meyer y con el consentimiento de las tres personas (confirmado por Meyer el 7 de diciembre de 2026); la franja gris con tres puntos marca cada tramo omitido. En la de la persona 1 se omitió también la respuesta completa del agente, que se ve en la captura de la sesión.
