# Paso 16 · Enfoque B: corrección aprendida de la holgura y el error periódico

Acordado con el **Ing. Alex Ricaurte el 01/12/2026**. Escrito el **02/12/2026**. **Reemplaza el
enfoque de [`13`](13-tema-solido.md)** como tema de la tesis.

> **En una línea:** la IA deja de reconocer estrellas y pasa a **modelar el error mecánico de la
> montura** a partir de lo que mide el plate solving. Se agrega una **caja reductora**, que hace
> de la holgura el error dominante, y se compara dónde conviene correr la percepción: **CPU,
> Hailo-8L o nube**.

---

## 1. El tema

**Título:**

> **Apuntado de precisión en el borde: corrección aprendida de errores mecánicos en una montura
> astrofotográfica de bajo costo**

**Pregunta de investigación:**

> ¿Puede un modelo de apuntado informado por la física, con corrección aprendida del error
> residual y entrenado con pocos puntos de calibración, llevar una montura de bajo costo con
> reductora y cámara mirrorless a 10 arcmin o menos, y cómo cambia ese resultado cuando la
> percepción corre en CPU, en un NPU de borde o en la nube?

**Por qué tiene impacto.** La corrección aprendida del apuntado existe, pero solo en telescopios
profesionales, con cientos o miles de puntos de calibración y cómputo de sobra: el South Pole
Telescope (2025), el telescopio de 1 m de Changchun (2026) y APEX con MLTPC (2024). Nadie lo ha
hecho en una montura de bajo costo, con **pocos puntos**, con la **holgura de una reductora**
como error dominante y con la percepción **compitiendo por el mismo cómputo**.

### Hipótesis

| | Hipótesis | Cómo se mide |
|---|---|---|
| **H1** | El modelo físico más el residual aprendido reduce el error RMS **al menos 50 %** frente al modelo paramétrico solo, con **30 puntos de calibración o menos** | Error RMS y p95 en arcmin |
| **H2** | La compensación aprendida lleva la montura con reductora a **10 arcmin o menos**, igualando una montura GoTo comercial | Frente a una GoTo comercial |
| **H3** | Pasar la percepción de la CPU al **Hailo-8L** reduce la latencia **al menos 5×** sin empeorar el error, porque el error lo domina la mecánica | Latencia p50 y p95 |
| **H4** | La **nube** iguala la latencia del borde, pero pierde en **energía y disponibilidad** durante una noche completa | Wh por sesión, tasa de resolución |

### Diseño experimental

- **Factores:** 3 sustratos (CPU, Hailo-8L, nube) × compensación (sin, con) × 3 niveles de cielo.
- **Tamaño:** 15 episodios por celda → **270 episodios**.
- **Métricas:** error RMS y p95 (arcmin), latencia p50 y p95, energía por sesión (Wh), costo por
  mil inferencias, tasa de resolución y número de puntos de calibración necesarios.
- **Líneas base:** el modelo paramétrico solo y una montura GoTo comercial.
- **Estadística:** modelo mixto o ANOVA de dos vías con Tukey, **preinscrita** antes de medir.

### El instrumento

NEMA 23 con TB6600 a **1/32**, **Raspberry Pi 5 con Hailo-8L**, Sony ZV-E10 II por **USB (UVC)
a 1080p** para el lazo, **AS5600 en el eje de salida** para medir holgura y error periódico,
GY-91 para nivelar y GPS para la hora y el sitio. El modelo base absorbe la geometría y la
refracción; el aprendizaje corrige el residual con la lectura del encoder y los residuales del
plate solving.

---

## 2. Lo que ya está hecho y sirve tal cual

Buena noticia: el corazón del enfoque nuevo **ya está programado y probado**.

| Pieza del enfoque B | Lo que ya existe | Estado |
|---|---|---|
| Percepción en CPU (plate solving) | `telescopio/astrometria.py`: ASTAP, coordenadas, refracción, error en arcmin | ✅ Probado con ASTAP real (5 de 5) |
| "Modelo informado por la física" | Modelo de apuntado clásico en `telescopio/aprendizaje.py` | ✅ |
| "Residual aprendido" | Ridge, gradient boosting y MLP sobre el residuo | ✅ |
| Validación y estadística | Dejando una noche fuera, Wilcoxon, Friedman/Nemenyi | ✅ (falta ANOVA de dos vías / modelo mixto) |
| Simulador de montura | `telescopio/simulador.py` | ✅ Hay que **agregarle holgura y error periódico** |
| Montura y caja de control | Diseño en `montura/` | ⚠️ Hay que **rediseñarla para las reductoras** |
| Circuito | Esquema con TB6600, GPS, GY-91, AS5600 | ⚠️ Ajustar: Pi 5, 24 V, segundo AS5600 |
| Introducción del artículo | `articulo/articulo_v3.docx` | ⚠️ Hay que **reescribirla** para el título nuevo |

---

## 3. Lista de compras

> Los precios son **aproximados**: hay que cotizarlos. Los marcados "su BOM" salen de la lista
> del Ing. Ricaurte del 27/11.

### Lo que ya tienes

| Componente | Nota |
|---|---|
| 2 × NEMA 23 JK57HS76-3004 | Eje de **8 mm**: la reductora tiene que aceptar esa entrada |
| 2 × TB6600 | Pasar los interruptores DIP de 1/16 a **1/32** |
| GPS NEO-6M, GY-91 | Sin cambios |
| 1 × AS5600 | Hace falta un segundo (abajo) |
| Sony ZV-E10 II y tu lente | La propuesta dice que "falta la lente", pero tú tienes una parecida al 17-70: **confírmalo con el ingeniero** |
| Lo de la proforma de Megatrónica | Rodamientos, crimpadora, cables, step-down XL4015, microSD, disipadores, finales de carrera |
| Raspberry Pi 4 | Queda de **respaldo** y para pruebas de banco |

### Lo que se pide prestado o hay que confirmar

| Componente | Nota |
|---|---|
| **Raspberry Pi 5, 8 GB** | Figura como propia del Ing. Ricaurte. **Confirmar el préstamo** |
| **Montura GoTo comercial** | Es la línea base de H2. **¿Quién la pone?** |
| **PC x86 con Linux** | El compilador del Hailo solo corre en x86. Puede servir tu laptop si es un PC normal (no Mac con chip M) |

### Lo que hay que comprar

| # | Componente | Especificación | Aprox. USD | Prioridad |
|---|---|---|---|---|
| 1 | **2 × caja reductora planetaria para NEMA 23** | Entrada para eje de 8 mm. Relación y holgura **a decidir con el ingeniero** (§5); pedir al vendedor el dato de holgura en arcmin | Cotizar | 🔴 Alta: define el rediseño |
| 2 | **Hailo-8L AI HAT+** (13 TOPS) | Solo para Pi 5 | ~70 (su BOM) | 🔴 Alta |
| 3 | **Fuente de 24 V** | ≥ 5 A (120 W), para los TB6600 | 15–20 | 🔴 Alta |
| 4 | **Fuente para la Pi 5** | Oficial de 27 W USB-C para el banco; en campo, un step-down de 24 V a 5,1 V y 5 A | ~12 | 🟡 Media |
| 5 | **Active Cooler para Pi 5** | Es compatible con el AI HAT+ | ~5 | 🟡 Media |
| 6 | **Segundo AS5600** con imán diametral | Uno por eje de salida. Comparten dirección I²C: usar el segundo bus de la Pi 5 o un multiplexor TCA9548A (~3 USD) | ~10 | 🟡 Media |
| 7 | **INA219** | Energía por sesión (H4) | ~5 (su BOM) | 🟡 Media |
| 8 | **Cable USB-C a USB-A 3.0** de buena calidad | Para el video UVC de la Sony | ~8 | 🟡 Media |
| 9 | Material del **marco nuevo** | Según el rediseño: perfil de aluminio, filamento PETG, tornillería | Según diseño | 🟢 Después del rediseño |

La propuesta estima el total entre **USD 250 y 600**; baja si la lente ya está.

> **Las correas GT2 de la proforma** pueden quedar sin uso si la reductora se acopla directo al
> eje. Se decide con la §5.

---

## 4. Paso a paso y cronograma: diciembre 2026 a mayo 2027

La propuesta reparte **2 meses de construcción, 1 de puesta a punto, 2 de campaña y 1 de
escritura**.

### Diciembre · Decisiones, compras y pruebas sin montura

**Semana 1–2 (1 al 14/12)**

1. Confirmar con el ingeniero las preguntas de la §5. **Sin la reductora definida no se puede
   rediseñar el marco.**
2. Pedir las compras 🔴: las reductoras, el Hailo y la fuente de 24 V.
3. **Probar la Sony por USB (UVC) en la Pi**, de noche: ¿se ven estrellas en el video a 1080p?
   Ver el riesgo 1 (§6). Es la prueba más importante del mes.
4. Instalar ASTAP en la Pi y resolver fotos de la Sony
   ([`15`](15-pruebas-de-esta-semana.md), sigue valiendo).
5. Leer el AS5600 desde la Pi.

**Semana 3–4 (15 al 31/12)**

6. **Rediseñar la montura para las reductoras** (yo hago el CAD con las medidas reales).
7. Empezar la impresión.
8. Agregar al simulador la **holgura y el error periódico**, para probar H1 con 30 puntos
   antes de tener la montura (lo hago yo).

### Enero · Montaje y banco

9. Montar la mecánica y la electrónica: TB6600 a 1/32, 24 V, Pi 5 con Active Cooler y Hailo.
10. AS5600 en los ejes de salida. **Primera medición real: la holgura y el error periódico en
    el banco.** Son los primeros datos del artículo.
11. Montar la cadena del Hailo: un detector de estrellas compilado en el PC x86.

### Febrero · Puesta a punto

12. Lazo completo: video → plate solving → error → corrección.
13. Calibración con 30 puntos o menos; modelo paramétrico y residual aprendido.
14. Percepción funcionando en las tres condiciones: CPU, Hailo y nube.
15. **Preinscribir el análisis estadístico** antes de la campaña.
16. Reescribir la Introducción y escribir la Metodología.

### Marzo y abril · Campaña

17. Los **270 episodios**: 3 sustratos × con y sin compensación × 3 niveles de cielo × 15.
18. La línea base con la GoTo comercial.
19. Energía por sesión con el INA219.

### Mayo · Análisis y escritura

20. Modelo mixto o ANOVA con Tukey; figuras.
21. Resultados, Discusión, Conclusiones, Resumen y Abstract.
22. Dataset abierto, CAD y software.

---

## 5. Decisiones que hay que cerrar con el Ing. Ricaurte

1. **El plazo.** El plan termina en **mayo de 2027**; antes trabajábamos con febrero. ¿Está
   confirmado con la universidad?
2. **La Pi 5:** ¿es préstamo? **El Hailo:** ¿quién lo compra?
3. **La reductora:** ¿qué relación (por ejemplo 10:1) y qué holgura? ¿**Reemplaza las correas**
   o se suma a ellas?
4. **La montura GoTo comercial** de la línea base: ¿cuál, y de quién?
5. **"Tres niveles de cielo":** ¿cómo se definen? ¿Despejado, parcialmente nublado y bruma? ¿O
   el brillo del cielo?
6. **La lente:** ¿sirve la que ya tienes?
7. **El PC x86** para compilar el Hailo.

---

## 6. Riesgos

| # | Riesgo | Qué hacer |
|---|---|---|
| 1 | **El video UVC tiene exposiciones cortas** (una fracción de 1/30 s a 30 cuadros por segundo). En una foto de 2–4 s se ven cientos de estrellas; en un cuadro de video puede que solo las más brillantes, y el plate solving podría fallar | **Probarlo la primera semana.** Si falla: el video para el lazo y una **foto fija** por USB para medir el error |
| 2 | **Noches despejadas.** 270 episodios en marzo y abril, que es temporada de lluvias en Manabí | Definir cuántos episodios caben en una noche; aprovechar cualquier hora despejada; los "niveles de cielo" pueden incluir cielo parcial |
| 3 | **El Hailo necesita un PC x86** y una red neuronal compilada | Si no se consigue, la condición del Hailo se reporta como "no medida", como prevé su propio plan |
| 4 | **La reductora no llega a tiempo** (importada) | Pedirla la primera semana de diciembre |
| 5 | **Referencias nuevas sin verificar** (Changchun 2026, la tesis de Brno 2026) | Verificarlas antes de citarlas, como se hizo con las demás |
