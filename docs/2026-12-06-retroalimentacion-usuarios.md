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

## Persona 2

Pendiente.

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

1. **Respuestas más cortas.** Dar primero la respuesta en una o dos líneas con su cita y ofrecer el detalle solo si el estudiante lo pide. Origen: lo pidieron las personas 1 y 3. En la sesión 3 el agente agregó beca, préstamo y baja temporal sin que se le preguntara.
2. **Acceso directo.** Las dos personas lo usaron a través de Meyer por WhatsApp, porque el agente solo corre en su laptop. Origen: observación de Claude sobre cómo ocurrieron las sesiones, no una petición de los usuarios.
3. Pendiente.

Las capturas de WhatsApp omiten la conversación ajena al proyecto. Las de las personas 1 y 3 conservan el encabezado con el nombre del contacto, a petición de Meyer; la franja gris con tres puntos marca cada tramo omitido. En la de la persona 1 se omitió también la respuesta completa del agente, que se ve en la captura de la sesión.
