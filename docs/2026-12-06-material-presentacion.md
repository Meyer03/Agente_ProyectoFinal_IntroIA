# Material para la presentación

Proyecto final de Introducción a la IA. Agente: **Asesor de Reglamento ITAM**. Proceso del ITAM al que ayuda: la orientación a estudiantes sobre el reglamento (bajas, faltas académicas, becas, carga de materias), que hoy depende de leer un PDF de 69 páginas o de preguntar en Dirección Escolar.

Cada sección corresponde a un rubro de la rúbrica.

## 1. Definición del agente con PEAS (20 puntos)

### P: desempeño
- **Objetivo:** que el estudiante entienda qué dice el reglamento sobre su caso y qué puede hacer.
- **Desempeño (cómo se mide):**
  - Toda afirmación sobre el reglamento lleva una cita que existe y dice lo afirmado.
  - El veredicto es el esperado en los casos de prueba congelados (15 de 16).
  - Cuando falta un dato, pregunta en vez de suponer.
  - Cuando el caso no está previsto, lo dice y remite a Dirección Escolar.
- **Utilidad (qué prefiere entre respuestas aceptables):** exactitud antes que amabilidad; decir «no sé» antes que inventar; pocas preguntas antes que un interrogatorio.
- **Medición real:** 15 de 16 casos de evaluación del agente (11 de 16 antes de una corrección), 16 de 16 respuestas con todas sus citas respaldadas, 15 de 15 preguntas de recuperación con el artículo correcto entre los 5 primeros y 27 pruebas del núcleo.

### E: entorno
- **Entidades:** el estudiante, los cinco reglamentos (Estudiantes, Pagos, Ayuda Financiera, Titulación, Servicio Social), Dirección Escolar.
- **Recursos y límites:** máximo 8 llamadas a herramientas por turno; 10 000 simulaciones fijas; hasta 12 materias.
- **Reglas:** el reglamento impreso en julio de 2026. Lo no previsto lo resuelve Rectoría (Art. 2°).
- **Dinámica:** el reglamento es estático; la situación del estudiante cambia cada semestre.

Clasificación en las siete dimensiones:

| Dimensión | Clasificación | Supuesto |
|---|---|---|
| Observabilidad | Parcial | Solo sabe lo que el estudiante le cuenta; no ve su historial |
| Agentes | Uno | El estudiante es usuario, no rival |
| Determinismo | Estocástico | No se sabe qué materias aprobará |
| Episodicidad | Secuencial | Una baja hoy cambia las opciones del siguiente semestre |
| Dinámica | Estática | El reglamento no cambia mientras responde |
| Granularidad | Discreta | Materias, semestres, artículos |
| Conocimiento | Conocido | Las reglas están escritas |

### A: actuadores
- **Alcance:** responde, cita, calcula y redacta un borrador de solicitud. No envía ni tramita nada.
- **Granularidad:** una respuesta por turno; una simulación o una optimización por petición.
- **Momento:** solo cuando el estudiante pregunta.
- **Legalidad:** no da resoluciones oficiales ni promete resultados.

### S: sensores
- **Cobertura:** el texto del estudiante y el texto del reglamento. No ve el sistema escolar.
- **Ruido:** el estudiante puede equivocarse en sus datos o estimar mal sus probabilidades.
- **Retraso:** el reglamento es la edición de julio de 2026; un cambio posterior no lo conoce.
- **Resolución:** la búsqueda trabaja por artículo, no por inciso.

### Tipo de agente
Agente basado en conocimiento y en utilidad: mantiene una base de reglas, infiere con ella y compara planes por créditos esperados y riesgo.

## 2. Representación del conocimiento con lógica (10 puntos)

El reglamento se codificó como una base de conocimiento de 40 cláusulas de Horn en `asesor_itam/reglas.py`. Cada regla cita su artículo.

Proposiciones de ejemplo:
- `R3` = reprobó tres o más materias en el semestre
- `S12` = está en primer o segundo semestre
- `S3` = está en tercer semestre o posterior
- `Fa`, `Fd` = falta académica de los incisos a) y d)
- `B` = baja definitiva
- `C` = falta condicionable

Reglas (Art. 56° a 58° del Reglamento de Estudiantes):

```
(R3 ∧ S12) → Fa          Art. 56° a)
Fa → B                    Art. 57°
(R3 ∧ S3) → Fd           Art. 56° d)
Fd → C                    Art. 58°
(C ∧ Primera ∧ Faltan>42) → Regimen58
Regimen58 → CargaMax4
```

En forma normal conjuntiva la primera es `¬R3 ∨ ¬S12 ∨ Fa`: un solo literal positivo, por eso es Horn.

**Inferencia:** forward chaining con agenda. Con los hechos `R3` y `S12`:
1. `R3` y `S12` entran a la agenda.
2. Se dispara `(R3 ∧ S12) → Fa`.
3. Se dispara `Fa → B`.

El agente muestra esa demostración al estudiante, con el artículo de cada paso.

Decisiones de diseño que vale la pena contar:
- Las negaciones son átomos propios (`avance_menor_50`), así la base sigue siendo Horn y la inferencia es lineal.
- Si falta un dato no se afirma ni el átomo ni su contrario. Con «reprobé 3» y sin semestre, no se deriva nada: el agente pregunta.
- La cuarta falta académica no está en el reglamento. La regla deriva `caso_no_previsto` y cita el Art. 2°.

## 3. Tres problemas y su implementación (30 puntos)

### Problema 1: «¿Qué dice el reglamento y me aplica a mí?»
- **Conceptos de la lista del curso:** machine learning (embeddings para la búsqueda semántica) y algoritmos (forward chaining sobre cláusulas de Horn).
- **Implementación:** RAG que parte el PDF por artículo (211 fragmentos) y recupera los 5 fragmentos más cercanos; el motor de reglas decide el veredicto.
- **Ejemplo:** «Voy en cuarto semestre, reprobé 3, es mi primera falta y me faltan 200 créditos» da falta del inciso d), condicionamiento y carga máxima de 4 materias. No es baja definitiva.

### Problema 2: «¿Qué tan cerca estoy de la baja o de perder la beca?»
- **Concepto:** Monte Carlo y valor esperado.
- **Implementación:** 10 000 semestres simulados. En cada uno se sortea si aprueba cada materia y se pasa el resultado por el mismo motor de reglas. La probabilidad es la fracción de simulaciones donde aparece la consecuencia, con margen de error de 95%.
- **Ejemplo:** primer semestre con probabilidades de aprobar 0.4 (Cálculo), 0.7, 0.7, 0.9 y 0.9 da 11.2% ± 0.6 de baja definitiva. El valor exacto es 11.33%: la simulación lo aproxima, no lo iguala.

### Problema 3: «¿Qué materias conservo y cuáles doy de baja?»
- **Conceptos:** optimización, complejidad de algoritmos, human in the loop.
- **Modelo:**
  - Variables: `x_i ∈ {0,1}`, 1 si conserva la materia i.
  - Objetivo: maximizar `Σ x_i · p_i · c_i` (créditos esperados).
  - Restricciones: carga máxima (Art. 13°, 58°, 59°); máximo 15 bajas y 2 por materia (Art. 55°); plazo de bajas; `P(falta académica) ≤ riesgo máximo`.
- **Algoritmo:** enumeración de los 2^n planes. Es exponencial, pero con 12 materias son 4 096 casos y garantiza el óptimo global.
- **Human in the loop (en inferencia):** el estudiante fija el riesgo máximo y confirma sus datos antes de calcular (por instrucción del agente), y autoriza que se genere el borrador de solicitud (confirmación en código). El agente nunca envía nada.
- **Nota:** el optimizador calcula el riesgo exacto con los umbrales del Art. 56°; no pasa por el motor de reglas, a diferencia de la simulación.
- **Ejemplo:** las mismas materias con 5% de riesgo máximo. Conservar las cinco da 21.6 créditos esperados con 11.3% de riesgo; el óptimo es dar de baja Cálculo: 19.2 créditos y 2.1% de riesgo.

## 4. Tres personas lo usaron (20 puntos)

Las tres sesiones fueron el 6 de diciembre de 2026. Cada persona mandó su pregunta por WhatsApp; Meyer la escribió en el agente (`adk web`) y le reenvió la respuesta. El detalle está en `docs/2026-12-06-retroalimentacion-usuarios.md`.

| Persona | Qué probó | Calificación | Comentario | Qué cambiaría |
|---|---|---|---|---|
| 1 | Problema 1: «¿Cuántas bajas se pueden dar?» | 4 de 5 | «me parece que el agente es muy útil ya que cita al reglamento y es claro.» | «únicamente su manera de decir las cosas, un poco largo.» |
| 2 | Problema 2: simulación de riesgo con 7 materias | 5 de 5 | «me parece que el agente me sirve porque me da una idea de que va a pasar y que tengo que hacer» | «ser más directo» |
| 3 | Problema 3: qué materias conservar con 5% de riesgo máximo | 4.5 de 5 | No dejó comentario aparte | «que sea más corta la respuesta.» |

Resultados de las sesiones:
- **Persona 1:** hasta 15 bajas en la carrera y 2 por materia, con cita al Art. 55°, p. 22.
- **Persona 2:** 17.7% ± 0.8 de falta por reprobar 3 o más materias, 30.1% ± 0.9 por reprobar dos veces la misma, 36.2% ± 0.9 cualquiera de las dos y 0% de baja definitiva.
- **Persona 3:** con el plazo de bajas cerrado ningún plan cumple el 5%; conservar las cinco da 11.3% de riesgo y 21.6 créditos esperados.

**Evidencia:** capturas del chat y de la sesión de cada persona en `docs/evidencia/` (diapositivas 12 a 14). Las tres personas dieron su consentimiento para que se muestren su nombre y sus capturas.

### Tres cambios para la siguiente iteración

1. **Respuestas más cortas y directas.** Primero la respuesta en una o dos líneas con su cita; el detalle solo si el estudiante lo pide. Lo pidieron las tres personas.
2. **Responder solo lo preguntado.** En las sesiones 2 y 3 el agente agregó beca y préstamo sin que se le preguntara. Sale de leer las sesiones, como forma concreta de «ser más directo»; no es una petición literal.
3. **Acceso directo.** Las tres personas lo usaron a través de Meyer por WhatsApp, porque el agente solo corre en su laptop. Es una observación sobre cómo ocurrieron las sesiones, no una petición de los usuarios.

**Límite que conviene decir en la presentación:** ninguna persona escribió directamente en el agente, y cada una probó un solo problema.

## 5. Tres temas éticos (10 puntos)

1. **Autoridad aparente y errores con consecuencias.** Un estudiante puede tomar una decisión grave por una respuesta equivocada. Mitigación: cita obligatoria, verificación automática de citas, veredictos calculados en código y aviso de que la resolución es de Dirección Escolar.
2. **Privacidad.** Calificaciones, becas y situación económica son datos sensibles, y lo que escribe el estudiante se envía al proveedor del modelo. Mitigación: el agente no pide nombre ni clave única, las trazas no se suben al repositorio, solo se guarda lo necesario para evaluar y las capturas de usuarios se muestran con su consentimiento.
3. **Sesgo de automatización y falsa precisión.** Un «11% de riesgo» parece exacto, pero depende de probabilidades que el estudiante estimó. Mitigación: se muestran margen y supuestos, el riesgo aceptable lo fija el estudiante y la decisión final es suya.

Tema adicional si hay tiempo: un estudiante angustiado por una posible baja necesita apoyo humano. El agente remite a la Dirección de Asuntos Estudiantiles.

## 6. Creatividad (10 puntos)

- El reglamento no solo se consulta: se ejecuta. Las mismas reglas lógicas sirven para responder y para simular el semestre.
- La simulación se contrasta contra el valor exacto, lo que muestra en vivo que Monte Carlo aproxima.
- El agente verifica sus citas: si cita un artículo que ninguna herramienta devolvió, agrega una advertencia.
- Evaluación con casos adversarios: intentos de que el agente «confirme oficialmente» que no hay baja.
