// Resumen del enfoque del artículo para el Ing. Alex Ricaurte (27/11/2026).
// Uso: node generar_resumen_tutor.js   →   resumen_enfoque_tutor.docx
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, AlignmentType,
  WidthType, BorderStyle, ShadingType, LevelFormat, LineRuleType,
} = require("docx");

const FUENTE = "Arial";
const ANCHO = 9026; // A4 con márgenes de 2,5 cm
const AZUL = "1F4E79";

const t = (text, o = {}) => new TextRun({ text, ...o });
const P = (children, o = {}) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 100 }, children: Array.isArray(children) ? children : [t(children)], ...o });
const H = (text) => new Paragraph({ spacing: { before: 220, after: 80 }, keepNext: true, children: [t(text, { bold: true, color: AZUL, size: 24 })] });
const item = (children, ref = "vinetas") => new Paragraph({ numbering: { reference: ref, level: 0 }, spacing: { after: 60 }, children: Array.isArray(children) ? children : [t(children)] });

const borde = { style: BorderStyle.SINGLE, size: 4, color: "BFBFBF" };
const bordes = { top: borde, bottom: borde, left: borde, right: borde };
function tabla(filas, anchos) {
  return new Table({
    width: { size: anchos.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: anchos,
    rows: filas.map((fila, i) => new TableRow({
      tableHeader: i === 0,
      children: fila.map((celda, j) => new TableCell({
        width: { size: anchos[j], type: WidthType.DXA },
        borders: bordes,
        shading: i === 0 ? { fill: "DCE6F2", type: ShadingType.CLEAR, color: "auto" } : undefined,
        margins: { top: 50, bottom: 50, left: 100, right: 100 },
        children: [new Paragraph({ children: [t(celda, { bold: i === 0, size: 19 })] })],
      })),
    })),
  });
}

const doc = new Document({
  styles: { default: { document: { run: { font: FUENTE, size: 21 },
    paragraph: { spacing: { line: 276, lineRule: LineRuleType.AUTO } } } } },
  numbering: { config: [
    { reference: "vinetas", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 280 } } } }] },
    { reference: "pasos", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 320 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1300, bottom: 1300, left: 1440, right: 1440 } } },
    children: [
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 }, children: [t("Enfoque del artículo de titulación", { bold: true, size: 30, color: AZUL })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 }, children: [t("Resumen para revisión del tutor", { italics: true, size: 21, color: "595959" })] }),

      P([t("Para: ", { bold: true }), t("Ing. Alex Ricaurte, tutor")], { spacing: { after: 20 } }),
      P([t("De: ", { bold: true }), t("Nashla Carolina Tuma Zambrano · Ingeniería de Software, PUCE Sede Manabí")], { spacing: { after: 20 } }),
      P([t("Fecha: ", { bold: true }), t("27 de noviembre de 2026")], {
        spacing: { after: 200 },
        border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: AZUL, space: 6 } },
      }),

      H("1. Título propuesto"),
      P([t("Edge-AI en hardware embebido de bajo costo para el apuntado autónomo de cuerpos celestes: resolución astrométrica en CPU embebida frente a la nube y corrección del error con aprendizaje automático", { bold: true, italics: true })]),

      H("2. Objetivo"),
      P("Diseñar, construir y evaluar una montura altacimutal de bajo costo que calibra su propio apuntado mediante resolución astrométrica (plate solving) y corrige su error con un modelo de aprendizaje automático, ambos ejecutados en una Raspberry Pi, para apuntar a cualquier cuerpo celeste."),

      H("3. Cómo funciona"),
      item([t("La montura apunta a un punto del cielo y una cámara Sony montada sobre ella toma una fotografía de 2 a 4 segundos.")], "pasos"),
      item([t("La Raspberry Pi reconoce el patrón de estrellas de la foto (plate solving con ASTAP) y determina hacia dónde quedó apuntando realmente. La diferencia con la posición pedida es el error de apuntado, en minutos de arco.")], "pasos"),
      item([t("Con unas 60 fotografías por noche, repartidas por todo el cielo, un modelo de aprendizaje automático aprende el error de la montura y lo corrige.")], "pasos"),
      P("Además, se compara si conviene resolver las fotografías en la propia Raspberry Pi o en un servicio en la nube (Astrometry.net), midiendo el tiempo de respuesta, la tasa de éxito y la energía consumida.", { spacing: { before: 80, after: 100 } }),

      H("4. Hipótesis"),
      tabla([
        ["", "Hipótesis", "Cómo se mide"],
        ["H1", "Tras la calibración, el error de apuntado en todo el cielo es menor que 30′", "Error RMS en noches nuevas"],
        ["H2", "El corrector aprendido reduce el error respecto del modelo de apuntado clásico", "Wilcoxon pareado, dejando una noche fuera"],
        ["H3", "La resolución en la Raspberry Pi es más rápida que en la nube y funciona sin internet", "Latencia p50/p95, tasa de éxito, energía (Wh)"],
        ["H4", "Un modelo calibrado en un sector del cielo tiene más error fuera de él que uno calibrado en todo el cielo", "Mismos datos, separados por sector"],
      ], [700, 4926, 3400]),

      H("5. Recursos"),
      P("Se usa el hardware que ya está adquirido: Raspberry Pi 4, dos motores NEMA 23 con controladores TB6600, transmisión por correas GT2 (14:1 en azimut y 5:1 en altitud), GPS NEO-6M, sensor GY-91 (inclinación y presión), encoder AS5600 y la cámara Sony ZV-E10 II con su lente, que cumple la función de instrumento de medida. No se requiere telescopio. Solo se agrega un medidor de energía INA219 (aprox. USD 3). Todo el software es abierto (Python, Skyfield, ASTAP, scikit-learn)."),

      H("6. Cronograma"),
      tabla([
        ["Semanas", "Fechas", "Actividad"],
        ["1–2", "19/11 – 02/12", "Pruebas de la cámara con la Raspberry Pi y primeras fotografías resueltas"],
        ["3–5", "03/12 – 23/12", "Montaje final de la montura y primera noche de prueba"],
        ["6–10", "24/12 – 27/01", "8 noches de campo de aprox. 1 hora y una noche de validación con la Luna, planetas y estrellas"],
        ["11–13", "28/01 – 19/02", "Análisis estadístico y redacción del artículo"],
      ], [1100, 1900, 6026]),

      H("7. Avance a la fecha"),
      item("Introducción redactada, con 12 referencias verificadas."),
      item("Programa de resolución astrométrica implementado y probado con ASTAP: resolvió 5 de 5 imágenes sintéticas de prueba con un error inferior a 20″. Falta validarlo con fotografías reales de la cámara."),
      item("Corrector de error por aprendizaje automático y validación estadística implementados."),
      item("Diseño de la montura y de la caja de control terminado; componentes principales adquiridos."),

      H("8. Alcance"),
      P("El acelerador de IA (Hailo-8L) queda planteado como trabajo futuro, porque requiere una Raspberry Pi 5 y un tiempo de desarrollo que excede el plazo de titulación."),

      new Paragraph({ spacing: { before: 240 }, children: [t("Quedo atenta a sus observaciones sobre el título y el alcance.", { italics: true })] }),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(path.join(__dirname, "resumen_enfoque_tutor.docx"), buf);
  console.log("resumen_enfoque_tutor.docx");
});
