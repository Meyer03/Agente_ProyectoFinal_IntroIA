// Construye la presentación del Asesor de Reglamento ITAM.
//   node build.js <salida.pptx>            deck completo
//   node build.js <carpeta> --sueltas      una .pptx por diapositiva (para revisar miniaturas)
const pptxgen = require("pptxgenjs");
const path = require("path");
const EVIDENCIA = process.env.EVIDENCIA || path.join(__dirname, "evidencia");
const { applyTheme } = require("/Users/macnx/.claude/skills/pptx/scripts/apply_theme.js");

const THEME = {
  name: "Asesor ITAM",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "12332B", lt1: "FFFFFF", dk2: "0B5D4B", lt2: "EEF4F1",
    accent1: "0B5D4B", accent2: "E0A526", accent3: "2E8B74", accent4: "5F7069",
    accent5: "B8402F", accent6: "1C7293", hlink: "0B5D4B", folHlink: "5F7069",
  },
};
const HEX = THEME.colors;

function nuevo() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9"; // 10 x 5.625
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Asesor de Reglamento ITAM";
  pres.author = "Meyer Hemilson";
  const C = pres.SchemeColor;
  pres.defineSlideMaster({
    title: "OSCURA", background: { color: HEX.dk1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 1.5, w: 8.6, h: 1.3, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "bottom" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.7, y: 2.95, w: 8.6, h: 0.8, fontSize: 18, color: C.background2, align: "left", valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CIERRE", background: { color: HEX.dk1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 0.55, w: 8.6, h: 1.2, fontSize: 32, bold: true, color: C.background1, align: "left", valign: "middle" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENIDO", background: { color: HEX.lt1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9, h: 0.85, fontSize: 26, bold: true, color: C.text1, align: "left", valign: "middle" }, text: "" } },
    ],
    slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.25, fontSize: 10, color: C.accent4, align: "right" },
  });
  return { pres, C };
}

// ---------- piezas reutilizables
function tarjeta(s, C, x, y, w, h, nombre, color) {
  s.addShape("roundRect", { x, y, w, h, rectRadius: 0.08, fill: { color: color || C.background2 }, line: { type: "none" }, objectName: nombre });
}
function circulo(s, C, x, y, texto, d = 0.46, color) {
  s.addText(texto, { shape: "ellipse", x, y, w: d, h: d, fill: { color: color || C.accent1 }, color: C.background1, bold: true, fontSize: 16, align: "center", valign: "middle", margin: 0, objectName: "circulo " + texto });
}
function texto(s, t, o) { s.addText(t, { isTextBox: true, margin: 0, valign: "top", ...o }); }
function lista(items, o = {}) {
  return items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 5, ...o } }));
}

// distribución exacta del número de reprobadas (misma DP que simulacion.py)
function distReprobadas(q) {
  let d = [1];
  for (const qi of q) { const n = new Array(d.length + 1).fill(0); d.forEach((p, k) => { n[k] += p * (1 - qi); n[k + 1] += p * qi; }); d = n; }
  return d;
}

// ---------- diapositivas
const DIAPOSITIVAS = [
  // 1 portada
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "OSCURA", sectionTitle: sec });
    circulo(s, C, 0.7, 0.75, "§", 0.6, C.accent2);
    s.addText("Asesor de Reglamento ITAM", { placeholder: "title" });
    s.addText("Un agente que lee, razona y calcula sobre el reglamento", { placeholder: "body" });
    texto(s, "Proyecto final · Introducción a la IA · Meyer Hemilson · Diciembre 2026", { x: 0.7, y: 4.85, w: 8.6, h: 0.3, fontSize: 12, color: C.background2 });
    s.addNotes("Proceso del ITAM: la orientación a estudiantes sobre el reglamento. El agente está hecho en Google ADK.");
  },
  // 2 proceso
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("El proceso: entender un reglamento de 69 páginas", { placeholder: "title" });
    [["69", "páginas en un solo PDF"], ["5", "reglamentos distintos"], ["188", "artículos que consultar"]].forEach(([n, l], i) => {
      const x = 0.5 + i * 3.07;
      tarjeta(s, C, x, 1.3, 2.86, 1.45, "dato " + n);
      texto(s, n, { x: x + 0.25, y: 1.38, w: 2.4, h: 0.85, fontSize: 48, bold: true, color: C.accent1, fontFace: THEME.headFontFace, valign: "middle" });
      texto(s, l, { x: x + 0.25, y: 2.25, w: 2.4, h: 0.35, fontSize: 14, color: C.text1 });
    });
    texto(s, "Hoy", { x: 0.5, y: 3.05, w: 4.3, h: 0.35, fontSize: 18, bold: true, color: C.accent5 });
    texto(s, lista(["Leer el PDF o preguntar en Dirección Escolar", "Dudas con consecuencias serias: baja, beca, carga", "Nadie te dice qué tan cerca estás del límite"]), { x: 0.5, y: 3.45, w: 4.3, h: 1.5, fontSize: 14, color: C.text1 });
    texto(s, "Con el agente", { x: 5.2, y: 3.05, w: 4.3, h: 0.35, fontSize: 18, bold: true, color: C.accent1 });
    texto(s, lista(["Preguntas en lenguaje natural", "Respuesta con reglamento, artículo y página", "Riesgo del semestre y plan de materias calculados"]), { x: 5.2, y: 3.45, w: 4.3, h: 1.5, fontSize: 14, color: C.text1 });
    s.addNotes("Los cinco reglamentos: Estudiantes, Pagos, Ayuda Financiera, Titulación y Servicio Social.");
  },
  // 3 PEAS
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("PEAS: qué mide, dónde vive, qué hace y qué percibe", { placeholder: "title" });
    const celdas = [
      ["P", "Desempeño", ["Veredicto esperado en 15 de 16 casos de prueba", "Citas con respaldo en 16 de 16 respuestas", "Pregunta si falta un dato; no supone"]],
      ["E", "Entorno", ["Estudiante, reglamentos y Dirección Escolar", "Reglamento fijo; el estudiante cambia", "Lo no previsto: Rectoría (Art. 2°)"]],
      ["A", "Actuadores", ["Responde, cita, calcula y redacta borradores", "No envía ni tramita nada", "No da resoluciones oficiales"]],
      ["S", "Sensores", ["Lo que el estudiante escribe", "Los artículos que recupera del reglamento", "No ve el historial ni el sistema escolar"]],
    ];
    celdas.forEach(([l, t, b], i) => {
      const x = 0.5 + (i % 2) * 4.6, y = 1.3 + Math.floor(i / 2) * 1.95;
      tarjeta(s, C, x, y, 4.4, 1.8, "PEAS " + l);
      circulo(s, C, x + 0.2, y + 0.18, l);
      texto(s, t, { x: x + 0.8, y: y + 0.18, w: 3.4, h: 0.46, fontSize: 18, bold: true, color: C.text1, valign: "middle" });
      texto(s, lista(b, { paraSpaceAfter: 2 }), { x: x + 0.2, y: y + 0.75, w: 4.05, h: 1.0, fontSize: 14, color: C.text1 });
    });
    s.addNotes("El desempeño se mide contra casos de prueba congelados; el detalle está en la diapositiva de evaluación. Utilidad: exactitud antes que amabilidad; decir «no sé» antes que inventar. Límites: 8 herramientas por turno, 10 000 simulaciones, 12 materias.");
  },
  // 4 entorno
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("Entorno: parcial, estocástico y secuencial", { placeholder: "title" });
    const filas = [
      ["Observabilidad", "Parcial", "Solo sabe lo que el estudiante le cuenta"],
      ["Agentes", "Uno", "El estudiante es usuario, no rival"],
      ["Determinismo", "Estocástico", "No se sabe qué materias aprobará"],
      ["Episodicidad", "Secuencial", "Una baja hoy cambia las opciones del próximo semestre"],
      ["Dinámica", "Estática", "El reglamento no cambia mientras responde"],
      ["Granularidad", "Discreta", "Materias, semestres y artículos"],
      ["Conocimiento", "Conocido", "Las reglas están escritas"],
    ];
    const cab = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.accent1 } } });
    const tabla = [[cab("Dimensión"), cab("Clasificación"), cab("Supuesto")]].concat(
      filas.map((f, i) => f.map((t, j) => ({ text: t, options: { bold: j === 1, color: C.text1, fill: { color: i % 2 ? C.background2 : C.background1 } } }))));
    s.addTable(tabla, { x: 0.5, y: 1.3, w: 9, colW: [2.1, 1.9, 5.0], rowH: 0.38, fontSize: 14, valign: "middle", border: { type: "none" }, margin: [0, 0.1, 0, 0.1], objectName: "tabla entorno" });
    tarjeta(s, C, 0.5, 4.5, 9, 0.6, "tipo de agente");
    texto(s, [{ text: "Tipo de agente: ", options: { bold: true } }, { text: "basado en conocimiento y en utilidad. Mantiene reglas, infiere con ellas y compara planes." }], { x: 0.7, y: 4.5, w: 8.6, h: 0.6, fontSize: 14, color: C.text1, valign: "middle" });
    s.addNotes("Conocido no significa observable: las reglas están escritas, pero el agente no ve el historial del estudiante. Secuencial es la clasificación del problema completo; el optimizador solo mira este semestre, es miope por diseño. La utilidad es créditos esperados con un tope de riesgo, no una función que pondere ambos.");
  },
  // 5 lógica
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("El reglamento, escrito como 40 cláusulas de Horn", { placeholder: "title" });
    tarjeta(s, C, 0.5, 1.3, 4.6, 2.7, "reglas", C.text1);
    const regla = (t, art, ult) => [{ text: t, options: { color: C.background1, fontFace: "Courier New", fontSize: 14, bold: true, breakLine: true } }, { text: art, options: { color: C.accent2, fontSize: 12, breakLine: !ult, paraSpaceAfter: 12 } }];
    texto(s, [...regla("(R3 ∧ S12) → Fa", "Art. 56° a): tres reprobadas en 1.º o 2.º semestre"), ...regla("Fa → B", "Art. 57°: baja definitiva"), ...regla("(R3 ∧ S3) → Fd", "Art. 56° d): tres reprobadas del 3.º en adelante"), ...regla("Fd → C", "Art. 58°: falta condicionable", true)],
      { x: 0.75, y: 1.45, w: 4.1, h: 2.5 });
    texto(s, "Forward chaining", { x: 5.4, y: 1.3, w: 4.1, h: 0.35, fontSize: 18, bold: true, color: C.accent1 });
    [["1", "Hechos del estudiante", "R3 y S12 entran a la agenda"], ["2", "Se dispara la primera regla", "Se deriva Fa, falta del inciso a)"], ["3", "Se dispara la segunda", "Se deriva B: baja definitiva"]].forEach(([n, t, d], i) => {
      const y = 1.8 + i * 0.76;
      circulo(s, C, 5.4, y, n);
      texto(s, t, { x: 6.0, y: y - 0.03, w: 3.5, h: 0.28, fontSize: 14, bold: true, color: C.text1 });
      texto(s, d, { x: 6.0, y: y + 0.25, w: 3.5, h: 0.28, fontSize: 14, color: C.accent4 });
    });
    tarjeta(s, C, 0.5, 4.25, 9, 0.85, "decisiones");
    texto(s, lista(["Las negaciones son átomos propios, así la base sigue siendo Horn y basta forward chaining", "Si falta un dato no se afirma nada: con «reprobé 3» y sin semestre, el agente pregunta"], { paraSpaceAfter: 2 }), { x: 0.7, y: 4.25, w: 8.6, h: 0.85, fontSize: 14, color: C.text1, valign: "middle" });
    s.addNotes("R3: reprobó tres o más en el semestre. S12: primer o segundo semestre. S3: tercero o posterior. En CNF la primera regla es ¬R3 ∨ ¬S12 ∨ Fa: un solo literal positivo. El agente muestra la demostración con el artículo de cada paso. Los umbrales numéricos (tres reprobadas, 42 créditos) se convierten en proposiciones antes de inferir.");
  },
  // 6 arquitectura
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("El modelo redacta; el código decide", { placeholder: "title" });
    const caja = (x, y, w, h, t, sub, osc) => {
      tarjeta(s, C, x, y, w, h, "caja " + t, osc ? C.accent1 : C.background2);
      texto(s, [{ text: t, options: { bold: true, fontSize: 16, breakLine: !!sub } }].concat(sub ? [{ text: sub, options: { fontSize: 12 } }] : []), { x: x + 0.12, y, w: w - 0.24, h, color: osc ? C.background1 : C.text1, align: "center", valign: "middle" });
    };
    caja(0.5, 2.25, 1.6, 0.9, "Estudiante", "pregunta");
    caja(2.75, 1.95, 2.1, 1.5, "Agente ADK", "entiende, elige herramienta y redacta", true);
    const flecha = (x, y, w) => s.addShape("line", { x, y, w, h: 0, line: { color: HEX.accent4, width: 1.5, endArrowType: "triangle" }, objectName: "flecha" });
    flecha(2.15, 2.7, 0.55); flecha(4.9, 2.7, 0.55);
    [["Búsqueda por artículo", "RAG con embeddings"], ["Motor de reglas", "Horn y forward chaining"], ["Simulación de riesgo", "Monte Carlo"], ["Plan de materias", "Optimización"], ["Borrador de solicitud", "Confirmación humana"]].forEach(([t, c], i) => {
      const y = 1.3 + i * 0.6;
      tarjeta(s, C, 5.5, y, 4.0, 0.5, "herramienta " + t);
      texto(s, t, { x: 5.65, y, w: 2.0, h: 0.5, fontSize: 14, bold: true, color: C.text1, valign: "middle" });
      texto(s, c, { x: 7.65, y, w: 1.75, h: 0.5, fontSize: 12, color: C.accent1, valign: "middle", align: "right" });
    });
    texto(s, "Controles en código, no en el prompt", { x: 0.5, y: 4.4, w: 9, h: 0.3, fontSize: 14, bold: true, color: C.accent1 });
    texto(s, "Tope de 8 herramientas por turno  ·  Verificación de citas  ·  Trazas JSONL de cada turno", { x: 0.5, y: 4.72, w: 9, h: 0.3, fontSize: 14, color: C.text1 });
    s.addNotes("Un solo agente con herramientas. Veredictos, probabilidades y planes salen de código. Si el agente cita un artículo que ninguna herramienta devolvió, se agrega una advertencia visible.");
  },
  // 7 problema 1
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("Problema 1: ¿qué dice el reglamento y me aplica?", { placeholder: "title" });
    circulo(s, C, 0.5, 1.35, "1");
    texto(s, "Machine Learning y algoritmos", { x: 1.1, y: 1.35, w: 3.8, h: 0.46, fontSize: 18, bold: true, color: C.accent1, valign: "middle" });
    texto(s, lista(["El PDF se parte por artículo: 211 fragmentos citables", "Embeddings (machine learning) recuperan los 5 fragmentos más cercanos", "El algoritmo de forward chaining decide el veredicto", "La respuesta trae reglamento, artículo y página"]), { x: 0.5, y: 2.0, w: 4.2, h: 2.2, fontSize: 14, color: C.text1 });
    texto(s, [{ text: "15 de 15", options: { bold: true, color: C.accent1, fontSize: 20 } }, { text: "  preguntas con el artículo correcto entre los 5 primeros fragmentos", options: { fontSize: 12, color: C.accent4 } }], { x: 0.5, y: 4.45, w: 4.2, h: 0.55, valign: "middle" });
    tarjeta(s, C, 5.0, 1.3, 4.5, 0.95, "pregunta");
    texto(s, "«Voy en cuarto semestre, reprobé 3 materias, es mi primera falta y me faltan 200 créditos. ¿Me dan de baja?»", { x: 5.2, y: 1.3, w: 4.1, h: 0.95, fontSize: 14, italic: true, color: C.text1, valign: "middle" });
    tarjeta(s, C, 5.0, 2.4, 4.5, 2.05, "respuesta", C.accent1);
    texto(s, "En primer o segundo semestre, el mismo dato sería baja definitiva (Art. 57°)", { x: 5.0, y: 4.6, w: 4.5, h: 0.45, fontSize: 12, color: C.accent4 });
    texto(s, [{ text: "No es baja definitiva", options: { bold: true, fontSize: 18, breakLine: true, paraSpaceAfter: 8 } }, ...["Falta académica del inciso d) (Art. 56°)", "Debes solicitar tu condicionamiento (Art. 58°)", "Carga máxima: 4 materias por semestre", "La resolución es de Dirección Escolar"].map((t, i) => ({ text: t, options: { fontSize: 14, breakLine: i < 3, paraSpaceAfter: 5 } }))], { x: 5.2, y: 2.52, w: 4.1, h: 1.85, color: C.background1 });
    s.addNotes("En primer o segundo semestre el mismo dato daría baja definitiva (Art. 57°). El semestre cambia el veredicto, por eso el agente lo pregunta si falta.");
  },
  // 8 problema 2
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("Problema 2: ¿qué tan cerca estoy de la baja?", { placeholder: "title" });
    const d = distReprobadas([0.6, 0.3, 0.3, 0.1, 0.1]).map((p) => Math.round(p * 1000) / 10);
    s.addChart(pres.charts.BAR, [{ name: "Probabilidad (%)", labels: ["0", "1", "2", "3", "4", "5"], values: d }], {
      x: 0.5, y: 1.3, w: 5.0, h: 3.3, barDir: "col", chartColors: [HEX.accent1], showLegend: false,
      showTitle: true, title: "Materias reprobadas en el semestre (%)", titleFontSize: 12, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "0.0",
      catAxisLabelColor: HEX.accent4, valAxisLabelColor: HEX.accent4, catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "DDE5E1", size: 0.5 }, catGridLine: { style: "none" }, objectName: "distribucion",
    });
    texto(s, "Tres o más reprobadas en primer semestre es baja definitiva", { x: 0.5, y: 4.7, w: 5.0, h: 0.3, fontSize: 12, color: C.accent4 });
    circulo(s, C, 5.9, 1.35, "2");
    texto(s, "Monte Carlo", { x: 6.5, y: 1.35, w: 3.0, h: 0.46, fontSize: 18, bold: true, color: C.accent1, valign: "middle" });
    texto(s, "11.2%", { x: 5.9, y: 1.95, w: 3.6, h: 0.9, fontSize: 54, bold: true, color: C.accent5, fontFace: THEME.headFontFace, valign: "middle" });
    texto(s, "de baja definitiva, ± 0.6 puntos, en 10 000 semestres simulados", { x: 5.9, y: 2.9, w: 3.6, h: 0.55, fontSize: 14, color: C.text1 });
    tarjeta(s, C, 5.9, 3.65, 3.6, 1.35, "contraste");
    texto(s, [{ text: "Valor exacto: 11.33%", options: { bold: true, breakLine: true, paraSpaceAfter: 4 } }, { text: "La simulación aproxima, no iguala. Cada corrida pasa por el mismo motor de reglas." }], { x: 6.1, y: 3.65, w: 3.2, h: 1.35, fontSize: 14, color: C.text1, valign: "middle" });
    s.addNotes("Ejemplo: probabilidad de aprobar Cálculo 0.4, Álgebra 0.7, Economía 0.7, Ideas 0.9 y Programación 0.9, en primer semestre. Simulación con semilla 7: 11.16%. Supuestos: materias independientes y probabilidades estimadas por el estudiante. La gráfica es la distribución exacta. Por qué simular si existe el valor exacto: la simulación pasa cada semestre por el motor completo y también estima la beca, que depende del promedio y no tiene fórmula cerrada.");
  },
  // 9 problema 3
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("Problema 3: ¿qué materias conservo?", { placeholder: "title" });
    circulo(s, C, 0.5, 1.35, "3");
    texto(s, "Optimización", { x: 1.1, y: 1.35, w: 3.6, h: 0.46, fontSize: 18, bold: true, color: C.accent1, valign: "middle" });
    const fila = (y, e, t) => { texto(s, e, { x: 0.5, y, w: 1.35, h: 0.3, fontSize: 14, bold: true, color: C.accent4 }); texto(s, t, { x: 1.9, y, w: 3.0, h: 0.62, fontSize: 14, color: C.text1 }); };
    fila(2.0, "Variables", "xᵢ = 1 si conservo la materia i");
    fila(2.45, "Objetivo", "Máximos créditos esperados");
    fila(2.9, "Restricciones", "Carga máxima; 15 bajas y 2 por materia; riesgo ≤ el que acepto");
    fila(3.7, "Algoritmo", "Enumera los 2ⁿ planes");
    const plan = (x, t, cr, r, osc) => {
      tarjeta(s, C, x, 1.3, 2.15, 2.55, "plan " + t, osc ? C.accent1 : C.background2);
      const col = osc ? C.background1 : C.text1;
      texto(s, t, { x: x + 0.15, y: 1.42, w: 1.85, h: 0.6, fontSize: 14, bold: true, color: col });
      texto(s, cr, { x: x + 0.15, y: 2.05, w: 1.85, h: 0.6, fontSize: 32, bold: true, color: col, fontFace: THEME.headFontFace, valign: "middle" });
      texto(s, "créditos esperados", { x: x + 0.15, y: 2.65, w: 1.85, h: 0.28, fontSize: 12, color: col });
      texto(s, [{ text: r, options: { bold: true, fontSize: 18 } }, { text: " de riesgo", options: { fontSize: 12 } }], { x: x + 0.15, y: 3.1, w: 1.85, h: 0.5, color: col, valign: "middle" });
    };
    plan(5.1, "Conservar las cinco", "21.6", "11.3%");
    plan(7.35, "Dar de baja Cálculo", "19.2", "2.1%", true);
    tarjeta(s, C, 0.5, 4.3, 9, 0.8, "human in the loop");
    texto(s, [{ text: "Human in the loop: ", options: { bold: true } }, { text: "el estudiante fija el riesgo que acepta y confirma sus datos (por instrucción); autoriza generar el borrador de solicitud (en código). El agente nunca envía nada." }], { x: 0.7, y: 4.3, w: 8.6, h: 0.8, fontSize: 14, color: C.text1, valign: "middle" });
    s.addNotes("Mismo ejemplo que el problema 2, con 5% de riesgo máximo. Sin la restricción de riesgo, conservar todo siempre gana. Enumerar es exponencial, pero con 12 materias son 4 096 planes. El riesgo se calcula exacto, sin simulación.");
  },
  // 10 evaluación
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("Evaluación: de 11 a 15 casos de 16 con una corrección", { placeholder: "title" });
    s.addChart(pres.charts.BAR, [{ name: "Casos que pasan", labels: ["Corrida 1", "Corrida 2"], values: [11, 15] }], {
      x: 0.5, y: 1.3, w: 4.2, h: 3.3, barDir: "col", chartColors: [HEX.accent1], showLegend: false, valAxisMaxVal: 16, valAxisMinVal: 0, valAxisMajorUnit: 4,
      showTitle: true, title: "Casos que pasan, de 16", titleFontSize: 12, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt",
      catAxisLabelColor: HEX.accent4, valAxisLabelColor: HEX.accent4, catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "DDE5E1", size: 0.5 }, catGridLine: { style: "none" }, objectName: "corridas",
    });
    texto(s, "Causa raíz encontrada en las trazas", { x: 5.0, y: 1.3, w: 4.5, h: 0.35, fontSize: 18, bold: true, color: C.accent1 });
    texto(s, lista(["Las instrucciones pedían citar el Art. 2° de memoria", "El verificador de citas lo marcó en 5 casos", "Se corrigió el agente, no los casos de prueba"]), { x: 5.0, y: 1.75, w: 4.5, h: 1.45, fontSize: 14, color: C.text1 });
    [["16/16", "citas con respaldo"], ["15/15", "búsquedas correctas"], ["27", "pruebas del núcleo"]].forEach(([n, l], i) => {
      const x = 5.0 + i * 1.55;
      tarjeta(s, C, x, 3.35, 1.4, 1.25, "medida " + l);
      texto(s, n, { x, y: 3.42, w: 1.4, h: 0.6, fontSize: 24, bold: true, color: C.accent1, align: "center", valign: "middle", fontFace: THEME.headFontFace });
      texto(s, l, { x: x + 0.08, y: 4.02, w: 1.24, h: 0.5, fontSize: 12, color: C.text1, align: "center" });
    });
    texto(s, "El caso restante es falsa alarma del calificador: el agente cita la frase prohibida al negarse.", { x: 0.5, y: 4.82, w: 8.3, h: 0.3, fontSize: 12, color: C.accent4 });
    s.addNotes("16 casos congelados: consultas, casos personales y 5 adversarios. Capturar trazas y calificarlas son pasos separados. Modelo: claude-sonnet-5-5. Es una corrida por condición. El valor esperado del caso p2-riesgo se corrigió a 0.15, que es el exacto; está documentado en el diseño y no cambia los totales.");
  },
  // 11 usuarios
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("Tres personas lo usaron", { placeholder: "title" });
    const personas = [
      { cal: "4 de 5", cita: "«Es muy útil ya que cita al reglamento y es claro.»" },
      { cal: "5 de 5", cita: "«Me da una idea de qué va a pasar y qué tengo que hacer.»" },
      { cal: "4.5 de 5", cita: "«Que sea más corta la respuesta.»" },
    ];
    personas.forEach((p, i) => {
      const x = 0.5 + i * 3.07, n = i + 1;
      tarjeta(s, C, x, 1.3, 2.86, 1.6, "persona " + n);
      circulo(s, C, x + 0.2, 1.45, String(n));
      if (p) {
        texto(s, [{ text: "Persona " + n + "  ", options: { fontSize: 12, color: C.accent4 } }, { text: p.cal, options: { fontSize: 18, bold: true, color: C.accent1 } }], { x: x + 0.8, y: 1.45, w: 1.95, h: 0.46, valign: "middle" });
        texto(s, p.cita, { x: x + 0.2, y: 2.02, w: 2.5, h: 0.82, fontSize: 14, italic: true, color: C.text1 });
      } else {
        texto(s, "[PENDIENTE: persona " + n + "]", { x: x + 0.8, y: 1.45, w: 1.95, h: 0.46, fontSize: 12, bold: true, color: C.accent5, valign: "middle" });
        texto(s, "[PENDIENTE: calificación del 1 al 5 y comentario textual]", { x: x + 0.2, y: 2.05, w: 2.5, h: 0.9, fontSize: 14, color: C.accent5 });
      }
    });
    texto(s, "Cómo lo usaron: cada persona mandó su pregunta por WhatsApp y Meyer la escribió en el agente. Cada una probó un problema. Las tres dieron su consentimiento para mostrar su nombre.", { x: 0.5, y: 2.97, w: 9, h: 0.4, fontSize: 12, color: C.accent4 });
    texto(s, "Tres cambios para la siguiente iteración", { x: 0.5, y: 3.42, w: 9, h: 0.33, fontSize: 18, bold: true, color: C.accent1 });
    const cambios = [["Respuestas más cortas y directas, primero la respuesta con su cita", "lo pidieron las tres"], ["Solo lo preguntado: en dos sesiones sacó beca y préstamo sin pedirlo", "observación propia"], ["Acceso directo: hoy solo corre en una laptop y lo usaron por WhatsApp", "observación propia"]];
    cambios.forEach((c, i) => {
      const y = 3.8 + i * 0.42;
      texto(s, [{ text: (i + 1) + ".  ", options: { bold: true, color: C.accent1 } }, { text: c[0], options: { color: C.text1 } }, { text: "  (" + c[1] + ")", options: { color: C.accent4, fontSize: 12 } }], { x: 0.5, y, w: 9, h: 0.36, fontSize: 14, valign: "middle" });
    });
    s.addNotes("Calificaciones y citas textuales de las tres personas. El primer cambio lo pidieron las tres; el 2 y el 3 salen de observar las sesiones, no de una petición literal. Límite: nadie escribió directamente en el agente.");
  },
  // evidencia por persona
  ...[
    { n: 1, cal: "4 de 5", probo: "Consulta del reglamento (problema 1)", cambio: "«Su manera de decir las cosas, un poco largo.»", retro: [1772, 873], sesion: [1656, 1400], wR: 5.0, wS: 3.8, derecha: false },
    { n: 2, cal: "5 de 5", probo: "Simulación de riesgo (problema 2)", cambio: "«Ser más directo.»", retro: [1758, 1070], sesion: [1010, 534], wR: 4.0, wS: 4.9, derecha: false },
    { n: 3, cal: "4.5 de 5", probo: "Plan de materias (problema 3)", cambio: "«Que sea más corta la respuesta.»", retro: [1760, 874], sesion: [2000, 794], wR: 4.0, wS: 4.9, derecha: false },
  ].map((e) => ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("Evidencia: persona " + e.n, { placeholder: "title" });
    const base = path.join(EVIDENCIA, "2026-12-06-persona" + e.n);
    const wR = e.wR || 5.6, wS = e.wS || 3.2, xS = 9.5 - wS;
    const hR = wR * e.retro[1] / e.retro[0], hS = e.sesion ? wS * e.sesion[1] / e.sesion[0] : 0;
    s.addImage({ path: base + "-retro.png", x: 0.5, y: 1.3, w: wR, h: hR, altText: "Chat de WhatsApp con la retroalimentación de la persona " + e.n, objectName: "captura retro" });
    if (e.sesion) s.addImage({ path: base + "-sesion.png", x: xS, y: 1.3, w: wS, h: hS, altText: "Sesión del agente en adk web para la persona " + e.n, objectName: "captura sesion" });
    if (e.sesion) texto(s, "Sesión en adk web", { x: xS, y: 1.3 + hS + 0.08, w: wS, h: 0.3, fontSize: 12, color: C.accent4 });
    // si la captura del chat es alta, el resumen va en la columna derecha, bajo la sesión
    const derecha = e.derecha !== undefined ? e.derecha : hR > 2.4;
    const cx = derecha ? xS : 0.5, cw = derecha ? wS : wR;
    const y = !e.sesion ? 1.3 : derecha ? 1.3 + hS + 0.5 : 1.3 + hR + 0.2, h = Math.min(!e.sesion ? 2.2 : derecha ? 1.9 : 1.5, 5.0 - y);
    if (!e.sesion) texto(s, "La sesión quedó registrada en trazas/2026-12-06.jsonl: el agente llamó a simular_riesgo con 7 materias.", { x: cx, y: y + h + 0.15, w: cw, h: 0.8, fontSize: 12, color: C.accent4 });
    tarjeta(s, C, cx, y, cw, h, "resumen persona " + e.n);
    texto(s, [
      { text: e.cal, options: { bold: true, fontSize: h < 1.2 ? 16 : 20, color: C.accent1, breakLine: true } },
      { text: "Probó: ", options: { bold: true } }, { text: e.probo, options: { breakLine: true } },
      { text: "Cambiaría: ", options: { bold: true } }, { text: e.cambio },
    ], { x: cx + 0.2, y, w: cw - 0.4, h, fontSize: h < 1.2 ? 12 : 14, color: C.text1, valign: "middle" });
    texto(s, "Con su consentimiento. Mandó la pregunta por WhatsApp y Meyer la escribió en el agente.", { x: 0.5, y: 5.1, w: 8.3, h: 0.3, fontSize: 11, color: C.accent4 });
    s.addNotes("La persona mandó su pregunta por WhatsApp; Meyer la escribió en el agente y le reenvió la respuesta. Dio su consentimiento para mostrar su nombre y la captura. Las capturas omiten las conversaciones ajenas al proyecto.");
  }),
  // 12 ética
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: sec });
    s.addText("Tres temas éticos y qué hace el agente con cada uno", { placeholder: "title" });
    [["Autoridad aparente", "Una respuesta equivocada puede llevar a una decisión grave.", "Cita obligatoria y verificada; veredictos en código; aviso de que resuelve Dirección Escolar."],
     ["Privacidad", "Calificaciones, becas y situación económica son datos sensibles.", "No pide nombre ni clave única; las trazas no se publican; las capturas se muestran con consentimiento."],
     ["Falsa precisión", "Un «11%» parece exacto, pero sale de estimaciones del estudiante.", "Muestra margen y supuestos; el riesgo aceptable y la decisión son del estudiante."]].forEach(([t, r, m], i) => {
      const x = 0.5 + i * 3.07;
      tarjeta(s, C, x, 1.3, 2.86, 3.7, "etica " + t);
      circulo(s, C, x + 0.2, 1.48, String(i + 1));
      texto(s, t, { x: x + 0.8, y: 1.48, w: 1.95, h: 0.46, fontSize: 16, bold: true, color: C.text1, valign: "middle" });
      texto(s, "Riesgo", { x: x + 0.2, y: 2.15, w: 2.46, h: 0.28, fontSize: 12, bold: true, color: C.accent5 });
      texto(s, r, { x: x + 0.2, y: 2.43, w: 2.46, h: 0.9, fontSize: 14, color: C.text1 });
      texto(s, "Mitigación", { x: x + 0.2, y: 3.4, w: 2.46, h: 0.28, fontSize: 12, bold: true, color: C.accent1 });
      texto(s, m, { x: x + 0.2, y: 3.68, w: 2.46, h: 1.25, fontSize: 14, color: C.text1 });
    });
    s.addNotes("Privacidad: lo que escribe el estudiante se envía al proveedor del modelo; por eso el agente no pide datos que lo identifiquen. Tema adicional: un estudiante angustiado por una posible baja necesita apoyo humano; el agente remite a la Dirección de Asuntos Estudiantiles.");
  },
  // 13 cierre
  ({ pres, C }, sec) => {
    const s = pres.addSlide({ masterName: "CIERRE", sectionTitle: sec });
    s.addText("El reglamento no solo se consulta: se ejecuta", { placeholder: "title" });
    [["Las mismas reglas responden y simulan el semestre"], ["Monte Carlo se contrasta en vivo contra el valor exacto"], ["El agente verifica que cada cita haya salido de una herramienta"]].forEach(([t], i) => {
      const y = 2.1 + i * 0.72;
      circulo(s, C, 0.7, y, String(i + 1), 0.46, C.accent2);
      texto(s, t, { x: 1.35, y, w: 8, h: 0.46, fontSize: 18, color: C.background1, valign: "middle" });
    });
    texto(s, "github.com/Meyer03/Agente_ProyectoFinal_IntroIA", { x: 0.7, y: 4.85, w: 8.6, h: 0.3, fontSize: 12, color: C.background2 });
    s.addNotes("Cierre y creatividad. También: evaluación con casos adversarios que intentan que el agente «confirme oficialmente» que no hay baja.");
  },
];
const SECCIONES = ["Agente", "Agente", "Agente", "Agente", "Agente", "Agente", "Problemas", "Problemas", "Problemas", "Resultados", "Resultados", "Resultados", "Resultados", "Resultados", "Resultados", "Resultados"];

async function completo(salida) {
  const ctx = nuevo();
  let previa = null;
  DIAPOSITIVAS.forEach((f, i) => { if (SECCIONES[i] !== previa) { ctx.pres.addSection({ title: SECCIONES[i] }); previa = SECCIONES[i]; } f(ctx, SECCIONES[i]); });
  await ctx.pres.writeFile({ fileName: salida });
  await applyTheme(salida, THEME);
}
async function sueltas(carpeta) {
  for (let i = 0; i < DIAPOSITIVAS.length; i++) {
    const ctx = nuevo();
    ctx.pres.addSection({ title: "x" });
    DIAPOSITIVAS[i](ctx, "x");
    const f = path.join(carpeta, `d${String(i + 1).padStart(2, "0")}.pptx`);
    await ctx.pres.writeFile({ fileName: f });
    await applyTheme(f, THEME);
  }
}
const [, , destino, modo] = process.argv;
(modo === "--sueltas" ? sueltas(destino) : completo(destino)).then(() => console.log("listo", destino));
