// Artículo v3 (tema de docs/13 y docs/14) con el formato de Esprint Investigación.
// Uso: node generar_articulo_v3.js   →   articulo_v3.docx
//
// Hoy solo la Introducción está escrita. Cada sección siguiente empieza en su propia página
// con sus subtítulos y una guía [[ ]] de lo que va ahí. Lo que está entre [[ ]] se resalta en
// amarillo y SOLO se reemplaza con datos medidos: nada de valores estimados.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Footer, AlignmentType, LineRuleType, PageNumber,
} = require("docx");
const { TITULO, TITLE, INTRO, REFS } = require("./generar_introduccion.js");

const FUENTE = "Times New Roman";
const TAM = 24; // 12 pt

function runs(texto, base = {}) {
  return texto.split(/(\[\[.*?\]\]|_[^_]+_)/).filter(Boolean).map((s) => {
    if (s.startsWith("[[")) return new TextRun({ ...base, text: s, highlight: "yellow" });
    if (s.startsWith("_") && s.endsWith("_")) return new TextRun({ ...base, text: s.slice(1, -1), italics: true });
    return new TextRun({ ...base, text: s });
  });
}
const P = (t) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, children: runs(t) });
const centro = (t, run = {}, par = {}) => new Paragraph({ alignment: AlignmentType.CENTER, children: runs(t, run), ...par });
const H1 = (t, nuevaPagina = false) => new Paragraph({ pageBreakBefore: nuevaPagina, spacing: { before: 240, after: 120 }, keepNext: true, children: [new TextRun({ text: t, bold: true })] });
const H2 = (t) => new Paragraph({ spacing: { before: 120, after: 60 }, keepNext: true, children: [new TextRun({ text: t, bold: true, italics: true })] });
const etiqueta = (nombre, texto) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, children: [new TextRun({ text: nombre, bold: true }), ...runs(texto)] });

// Una sección por escribir: sus subtítulos, cada uno con la guía de lo que va.
const seccion = (titulo, subsecciones) => [
  H1(titulo, true),
  ...subsecciones.flatMap(([sub, guia]) => [H2(sub), P(`[[${guia}]]`)]),
];

const cuerpo = [
  // ------------------------------------------------------------ portada
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [new TextRun({ text: TITULO, bold: true, size: 28 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 }, children: [new TextRun({ text: TITLE, italics: true })] }),
  centro("Nashla Carolina Tuma Zambrano¹*, [[Confirmar coautoría del tutor: Ing. Alex Ricaurte²]]"),
  centro("¹ Pontificia Universidad Católica del Ecuador, Sede Manabí, Facultad de Ingeniería, Portoviejo, Ecuador, 130107", { size: 20 }),
  centro("² [[Filiación del tutor: institución, ciudad, país, código postal]]", { size: 20 }),
  centro("ntuma6749@pucesm.edu.ec, ORCID: [[0000-0000-0000-0000]]", { size: 20 }),
  centro("[[correo institucional del tutor]], ORCID: [[0000-0000-0000-0000]]", { size: 20 }),
  centro("*Correspondencia: ntuma6749@pucesm.edu.ec", { size: 20 }),
  new Paragraph({ spacing: { before: 200 }, children: [new TextRun({ text: "Tipo de contribución: ", bold: true }), new TextRun("Artículo de investigación")] }),

  // ------------------------------------------------------------ resumen
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { before: 200 }, children: [new TextRun({ text: "Resumen: ", bold: true }),
    ...runs("[[Se escribe al final, con los resultados medidos. Un párrafo de hasta 250 palabras con las cinco partes: problema, objetivo, metodología, resultados principales con sus valores y p, y conclusión.]]")] }),
  etiqueta("Palabras clave: ", "aprendizaje automático, computación en el borde, montura altacimutal, Raspberry Pi, resolución astrométrica."),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { before: 200 }, children: [new TextRun({ text: "Abstract: ", bold: true }),
    ...runs("[[Traducción al inglés del resumen final.]]")] }),
  etiqueta("Keywords: ", "alt-azimuth mount, edge computing, machine learning, plate solving, Raspberry Pi."),

  // ------------------------------------------------------------ 1. Introducción (escrita)
  H1("1. Introducción", true),
  ...INTRO.map(P),

  // ------------------------------------------------------------ por escribir
  ...seccion("2. Metodología", [
    ["2.1. Diseño de la montura y del sistema embebido", "Montura altacimutal impresa en 3D (PETG, perfil 2040), motores NEMA 23 con controladores TB6600 a 16 micropasos, transmisión GT2 de 14:1 en azimut y 5:1 en altitud, Raspberry Pi 4, GPS NEO-6M, GY-91 y AS5600. Ecuación de resolución angular, figura del modelo 3D, esquema de conexiones y tabla de componentes con costos."],
    ["2.2. Medición del error por resolución astrométrica", "Cámara Sony ZV-E10 II con su lente (modelo y focal por confirmar), exposición, campo y escala de imagen. Resolución con ASTAP en la Raspberry Pi y conversión de RA/Dec a altitud y azimut aparentes con Skyfield, con refracción por presión y temperatura. Verificación con un segundo solver (Astrometry.net)."],
    ["2.3. Modelos de corrección del error", "Alineación de sesión, modelo de apuntado clásico como línea base y corrector aprendido sobre el residuo (Ridge, gradient boosting y MLP). Los cuatro términos físicos del error."],
    ["2.4. Resolución en la Raspberry Pi frente a la nube", "Mismas imágenes resueltas en la CPU de la Raspberry Pi (ASTAP) y en el servicio en la nube (Astrometry.net). Latencia p50 y p95, tasa de éxito y energía por sesión medida con INA219."],
    ["2.5. Procedimiento experimental", "Lugar, fechas y número de noches, protocolo de 60 apuntados repartidos por el cielo, noches de prueba y noche de validación con cuerpos celestes."],
    ["2.6. Análisis estadístico", "Validación dejando una noche fuera, prueba de Wilcoxon pareada, nivel de significancia y software usado."],
  ]),
  ...seccion("3. Resultados", [
    ["3.1. Sistema construido", "Fotografía del prototipo, costo total y resolución angular de cada eje."],
    ["3.2. Error de apuntado en todo el cielo (H1)", "Error RMS en noches nuevas, con tabla y figura. Solo datos medidos."],
    ["3.3. Corrector aprendido frente al modelo clásico (H2)", "Error de cada modelo, diferencia, valor p y tamaño del efecto."],
    ["3.4. Raspberry Pi frente a la nube (H3)", "Latencia p50 y p95, tasa de éxito y energía de cada condición."],
    ["3.5. Calibración por sector frente a todo el cielo (H4)", "Error dentro y fuera del sector de calibración."],
  ]),
  ...seccion("4. Discusión", [
    ["4.1. Interpretación de los resultados", "Qué significan los resultados de H1 a H4 frente a los trabajos de la Introducción (Barends et al., 2025; Chichura et al., 2025; Zariski et al., 2024)."],
    ["4.2. Limitaciones", "Número de noches, una sola montura, condiciones del cielo y lo que no se midió."],
    ["4.3. Trabajo futuro", "Acelerador de IA (Hailo-8L) sobre Raspberry Pi 5, más monturas y más noches."],
  ]),
  ...seccion("5. Conclusiones", [
    ["5.1. Conclusiones", "Una conclusión por objetivo e hipótesis, sustentada en los datos medidos."],
  ]),

  // ------------------------------------------------------------ declaraciones
  H1("Conflicto de interés", true), P("[[Declarar si existe o no conflicto de interés.]]"),
  H1("Fuente de financiamiento"), P("[[Indicar si el trabajo tuvo financiamiento o fue autofinanciado.]]"),
  H1("Contribución de autoría (CRediT)"), P("[[Rol de cada autor según la taxonomía CRediT.]]"),
  H1("Agradecimiento"), P("[[Opcional.]]"),
  H1("Declaración de uso de herramientas de inteligencia artificial"), P("[[Declarar qué herramientas de inteligencia artificial se usaron y para qué, según la guía de la revista.]]"),

  // ------------------------------------------------------------ referencias
  H1("Referencias", true),
  ...REFS.map((r) => new Paragraph({ alignment: AlignmentType.LEFT, indent: { left: 709, hanging: 709 }, children: runs(r) })),
];

const doc = new Document({
  styles: { default: { document: { run: { font: FUENTE, size: TAM },
    paragraph: { spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 120 } } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1417, bottom: 1417, left: 1417, right: 1417 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 20 })] })] }) },
    children: cuerpo,
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(path.join(__dirname, "articulo_v3.docx"), buf);
  console.log("articulo_v3.docx");
});
