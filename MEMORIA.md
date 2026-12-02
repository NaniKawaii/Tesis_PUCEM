# Memoria del artículo · decisiones vigentes

Este archivo junta **todo lo que Nashla ha decidido y pedido** sobre el artículo (enfoque,
hardware, IA, bibliografía). Lo vigente va arriba; el historial, con fechas absolutas, va al
final. Cada conversación que cambie algo relevante actualiza este archivo.

> Regla del repositorio: los resultados del artículo salen **solo de mediciones reales**.
> Nada de valores estimados, ni siquiera provisionales.

> ⚠️ Este archivo nació en la rama `claude/project-thread-zcrk5b` (PR #1, sin fusionar) y se
> trae aquí actualizado. **Fusionar ese PR o cerrarlo** para que no queden dos versiones.

## Versión vigente (2026-12-02): enfoque B, holgura y error periódico

Acordado con el Ing. Ricaurte en la reunión del **01/12/2026**. Documento completo, compras y
cronograma: **[`docs/16-enfoque-B-holgura-y-error-periodico.md`](docs/16-enfoque-B-holgura-y-error-periodico.md)**.

**Qué es:** un artículo científico; es la modalidad del **proyecto final de titulación** de
Nashla ("tesis" = este artículo).
Autora: Nashla Carolina Tuma Zambrano, Ingeniería de Software, PUCE Sede Manabí.
Tutor y coautor: Ing. Alex Fernando Ricaurte Segovia (desde el 17/11/2026). Tutor anterior: Ing.
Diego Paul Corrales Vargas, Mg.
**Plazo:** el plan nuevo va de **diciembre de 2026 a mayo de 2027** (2 meses de construcción, 1
de puesta a punto, 2 de campaña, 1 de escritura). El plazo anterior era ~19/02/2027: **confirmar
con la universidad** que se extiende.
**Se califica con la rúbrica del lector** (`docs/07`): el 57 % de la nota exige datos medidos.

**Título:** *Apuntado de precisión en el borde: corrección aprendida de errores mecánicos en una
montura astrofotográfica de bajo costo.*

**Pregunta:** ¿puede un modelo de apuntado informado por la física, con corrección aprendida del
error residual y entrenado con pocos puntos de calibración, llevar una montura de bajo costo con
reductora y cámara mirrorless a ≤ 10 arcmin, y cómo cambia el resultado cuando la percepción
corre en CPU, en un NPU de borde o en la nube?

**Idea central:** la IA ya no reconoce estrellas: **modela el error mecánico** (holgura y error
periódico de una **caja reductora**) a partir de los residuales del plate solving y del AS5600
en el eje de salida.

**Hipótesis:**
- **H1:** físico + residual aprendido reduce el RMS ≥ 50 % frente al paramétrico solo, con ≤ 30
  puntos de calibración.
- **H2:** la compensación lleva la montura a ≤ 10 arcmin, como una GoTo comercial.
- **H3:** percepción en Hailo-8L ≥ 5× menos latencia que en CPU, sin empeorar el error.
- **H4:** la nube iguala la latencia del borde, pero pierde en energía y disponibilidad.

**Diseño:** 3 sustratos (CPU, Hailo-8L, nube) × compensación (sin/con) × 3 niveles de cielo ×
15 episodios = **270 episodios**. Líneas base: modelo paramétrico solo y una GoTo comercial.
ANOVA de dos vías con Tukey o modelo mixto, **preinscrito**.

**Instrumento:** NEMA 23 + TB6600 a **1/32** con **reductora**, **Raspberry Pi 5 + Hailo-8L**,
Sony ZV-E10 II por **UVC a 1080p**, AS5600 en el eje de salida (holgura y error periódico),
GY-91, GPS.

### Lo que se conserva del trabajo anterior

- `telescopio/astrometria.py` (ASTAP, coordenadas, refracción, error): es la percepción en CPU.
- `telescopio/aprendizaje.py`: el modelo clásico es el "modelo informado por la física" y el
  corrector sobre el residuo es el "residual aprendido". Validación dejando una noche fuera.
- `telescopio/simulador.py`: hay que agregarle **holgura y error periódico**.
- La montura y la caja de control se **rediseñan** para las reductoras.
- La Introducción de `articulo/articulo_v3.docx` hay que **reescribirla** para el título nuevo.

### Pendientes abiertos (cerrar con el Ing. Ricaurte)

1. Plazo hasta mayo de 2027 confirmado con la universidad.
2. Pi 5: ¿préstamo del ingeniero? Hailo-8L: ¿quién lo compra?
3. Reductora: relación, holgura, y si reemplaza o se suma a las correas GT2.
4. Montura GoTo comercial para la línea base: cuál y de quién.
5. Definición de los "tres niveles de cielo".
6. La lente: ¿sirve la que tiene Nashla (parecida al 17-70)?
7. PC x86 para compilar el modelo del Hailo.
8. **Riesgo 1:** que el video UVC (exposición corta) muestre suficientes estrellas para resolver.
   Probarlo la primera semana; si no, foto fija por USB para medir.
9. Verificar las referencias nuevas (Changchun 2026, la tesis de Brno 2026, APEX/MLTPC 2024).

## Hardware vigente

| Parte | Qué | Estado |
|---|---|---|
| Motores y drivers | 2 NEMA 23 (eje de 8 mm) + 2 TB6600, a **1/32** | Comprados |
| Reductoras | 2 cajas planetarias para NEMA 23 | **Por comprar** (relación por decidir) |
| Control | **Raspberry Pi 5 (8 GB) + Hailo-8L AI HAT+** | Pi 5: del ingeniero (confirmar) · Hailo: por comprar |
| Cámara | Sony ZV-E10 II + lente de Nashla, por UVC | Comprada |
| Sensores | GPS NEO-6M, GY-91, **2 ×** AS5600 en los ejes de salida | 1 AS5600 comprado, falta el segundo |
| Energía | **Fuente de 24 V** para los TB6600; 5,1 V / 5 A para la Pi 5; INA219 | Por comprar |
| Montura | Rediseño para las reductoras | **Por rediseñar** |
| Respaldo | Raspberry Pi 4 (2 GB) | Comprada |

## Documentos de referencia

- **Enfoque vigente: [`docs/16`](docs/16-enfoque-B-holgura-y-error-periodico.md)**
- Rúbrica del lector: [`docs/07-rubrica-lector.md`](docs/07-rubrica-lector.md)
- Repositorio del ingeniero (revisión del 27/11): en el chat del 28/11; su lista de materiales
  está resumida en `docs/14` y `docs/16`.
- Carpeta de Drive del prototipo ("Documentos del prototipo"): `1d7qDmtDRzI8jfuuY-uAzdwhhF4mIsLfk`

## Enfoques anteriores (superados)

<details>
<summary>Enfoque del 06/11 al 27/11 (preentrenamiento en simulación, luego plate solving con la Sony y CPU frente a nube)</summary>

Del 19/11 al 01/12 el enfoque vigente fue el de [`docs/13`](docs/13-tema-solido.md): plate
solving con la Sony, CPU de la Pi 4 frente a nube, y corrector aprendido. Lo que sigue es el
enfoque anterior a ese, tal como estaba escrito.

### Versión vigente (2026-11-06, tarde)

**Qué es:** un artículo científico para la revista *Esprint Investigación*. Es la modalidad del
**proyecto final de titulación** de Nashla; cuando ella dice "tesis" se refiere a esto, no a un
documento por capítulos.
Autora: Nashla Carolina Tuma Zambrano, Ingeniería de Software, PUCE Sede Manabí.
Tutor: Ing. Alex Ricaurte (desde el 17/11/2026). Tutor anterior: Ing. Diego Paul Corrales Vargas, Mg.

**Plazo: 15 semanas** desde el 2026-11-06 → termina alrededor del **19/02/2027**.

**Se califica con la rúbrica del lector** (`09_01 RUBRICA-CALIFICACIÓN LECTOR-.xlsx`): 35 ítems,
Sí = 2 · Parcialmente = 1 · No = 0, nota = (Sí·2 + P)/2 − 5, **máximo 30 puntos**. No hay ítems
de formato. **20 de los 35 ítems (57 % de la nota) exigen datos medidos reales.** Análisis
completo en [`docs/07-rubrica-lector.md`](docs/07-rubrica-lector.md).

**Aporte vigente** (decidido el 2026-11-06, sustituye el alcance anterior):

> Pre-entrenar en simulación con **aleatorización de dominio** reduce la cantidad de **noches
> reales** que hace falta para que un modelo de aprendizaje automático corrija el error de
> apuntado de una montura altacimutal de bajo costo.

**Diseño definitivo completo: [`docs/08-diseno-definitivo.md`](docs/08-diseno-definitivo.md).**
Ese documento es la fuente de verdad del enfoque; lo que sigue es el resumen.

- **La IA aprende el residuo, no la posición.** Skyfield da la posición, un modelo de apuntado
  clásico quita los términos trigonométricos conocidos, y la IA predice lo que queda.
- **El error se parte en dos** (incorporado el 2026-11-06 a raíz de una pregunta de Nashla):
  los términos **de sesión** (desfases de índice, desnivel del trípode, cero de azimut) cambian
  en cada montaje y **se calibran** con una alineación rápida de 2–3 puntos más la lectura del
  GY-91; los términos **persistentes** (flexión, holgura, no perpendicularidad, deriva térmica)
  son los que **aprende la IA** y los únicos comparables entre noches. Sin esta separación, la
  validación dejando una noche fuera no sería válida.
- **La simulación no aprende el cielo**, que Skyfield ya resuelve: aprende **qué forma tienen
  las funciones de error de apuntado** en general, para que con la montura real solo haya que
  averiguar cuál miembro de la familia es. Una noche es un arco, no la bóveda: el cuello de
  botella es la **cobertura del cielo**, no el número de filas.
- **Cuatro modelos, en orden:** modelo clásico → Ridge → LightGBM → MLP. **Nada de LSTM** (es
  regresión, no secuencia).
- **Dos formas de entrenar, no tres:** solo datos reales, frente a simulación + ajuste fino.
- **Validación dejando una noche fuera.** Nunca partición aleatoria de filas.
- **Detección (cámara):** Hough frente a un detector aprendido, como **instrumento de medida**,
  no como contribución. Etiquetado automático con Skyfield + ajuste de círculo.
- **Mínimo 6 noches, objetivo 8.** Con 5 noches la prueba de Wilcoxon pareada no puede bajar de
  p = 0,0625 a dos colas, así que es **matemáticamente incapaz** de dar significancia.
- **Título propuesto** (17 palabras, dentro del límite de 18 de la revista): **"Preentrenamiento
  en simulación para corregir el apuntado de monturas de bajo costo con menos noches de
  observación"**. En inglés: *"Simulation pre-training to correct the pointing of low-cost mounts
  with fewer observation nights"*. Alternativas y el porqué de cada bloque, en `docs/08` §8.
  (Una propuesta anterior de 19 palabras se pasaba del límite y quedó descartada.)

**La brecha está confirmada en Scopus** (búsquedas del 2026-11-06 con la cuenta de la PUCE):
el campo núcleo "telescopio + error de apuntado + ML" tiene **12 documentos en toda Scopus**,
ninguno en monturas de bajo costo; el cruce "sim-to-real + apuntado" devuelve **3 documentos,
ninguno pertinente**. Números y cadenas en `docs/08`, §1.

#### Descartado (va a trabajo futuro)

| Se quita | Razón |
|---|---|
| M2: predicción de trayectoria (Kalman / LightGBM / LSTM) | Skyfield ya predice la Luna; es un problema resuelto |
| Aprendizaje por refuerzo (PPO, Gymnasium) | No cabe en 15 semanas; Nousiainen et al. (2022) ya ocupó el nicho |
| Cruzar modelos × formas de entrenar (9 condiciones) | Destruye la potencia estadística: la diferencia crítica de Nemenyi sube a ≈ 4,3 sobre un rango de 1 a 9 |
| Estudio de usabilidad con 20 participantes y SUS | La rúbrica no tiene ningún ítem de usabilidad |
| Tercera forma de entrenar | Quedan dos |

#### Pendientes abiertos

1. **Confirmar el recorte con el tutor.** Quitar el estudio de usabilidad cambia un objetivo del
   plan aprobado, y el cambio de título puede necesitar trámite. **Es lo primero.**
2. **Decidir la cámara.** Raspberry Pi HQ Camera + lente de ~28 mm (≈ 160 px de Luna, 50–80 USD,
   directo a la Pi, sin capturadora HDMI ni SDK de Sony) frente a Sony ZV-E10 II + Tamron 17-70
   (~1 700 USD, precios sin verificar, dos dependencias sin probar). La rúbrica no da puntos por
   la cámara.
3. Comprar lo que **bloquea la impresión 3D**: poleas GT2 20T y rodamiento giratorio de 4″.
4. Leer **He et al. (2026, FinalKAN)** y **Bergerhoff (2024, EUSIPCO)** antes de redactar.
5. Agregar al software: simulador de montura con aleatorización de dominio, captura de cámara,
   registrador del dataset y el corrector de residuo. **Empezar por el simulador**: no depende
   de hardware.
6. Incorporar las 7 referencias nuevas de `docs/08`, §11, y completar en Scopus las que están
   incompletas.
7. Fusionar o cerrar el PR #1.

> No escribir código nuevo sin el OK de Nashla.

### Hardware vigente

| Parte | Qué | Estado |
|---|---|---|
| Montura | Altacimutal impresa en PETG, reducciones 14:1 (az) y 5:1 (alt), barra Vixen | Diseñada ([`montura/`](montura/LEEME.md)), **sin imprimir** |
| Motores y drivers | 2 NEMA 23 + 2 TB6600 a 16 micropasos | **Comprados** |
| Control | Raspberry Pi 4 (2 GB) | **Comprada** |
| Sensores | GPS NEO-6M, GY-91, AS5600, fines de carrera | Comprados / en proforma |
| Energía | LiFePO4 12,8 V 12 Ah + step-down 5,1 V | Comprada / en proforma |
| Cámara | **Por decidir** (ver pendiente 2) | Sin comprar |

- **No comprar** NEMA 17 + TMC2209 + reducción 1:100: ya hay NEMA 23 + TB6600 y la montura está
  diseñada para ellos.
- Pico/Arduino para los pulsos: solo si la prueba de banco muestra tirones.
- La pantalla TFT de 5″, el BMS 2S y el indicador 2S no hacen falta.

### Cómo no depender del clima

La Luna se ve **de día** buena parte del mes (tardes cerca del primer cuarto, mañanas cerca del
último), y es brillante de sobra para detectarla contra el cielo azul. Las sesiones diurnas son
datos válidos de E1, E3 y E4, porque el error de la montura es el mismo apunte a donde apunte.
Incluirlas desde el principio, no como parche: en Portoviejo las noches despejadas son un riesgo
real entre enero y abril.

### Documentos de referencia

- Rúbrica del lector y mapeo ítem por ítem: [`docs/07-rubrica-lector.md`](docs/07-rubrica-lector.md)
- **Diseño definitivo: [`docs/08-diseno-definitivo.md`](docs/08-diseno-definitivo.md)**
- Diseño de investigación anterior (alcance de 3 módulos, **superado**): https://claude.ai/artifact/4XbEmnoXNMFJLUJhT8dVS1
- Bibliografía Scopus (24 referencias + cadenas de búsqueda): https://claude.ai/artifact/FEWEZ6H28HfpPHiWjPHY2t
- Carpeta de Drive de la tesis (Artículo v1, v2, v2.1): https://drive.google.com/drive/folders/1K1phWblEYKiIeQ4W515I4zOXwpfBdLNP


</details>

## Historial

- **2026-11-04:** Nashla cambia el título del Artículo v2.1 en Drive.
- **2026-11-06:** nuevo enfoque: cámara en la montura en vez de telescopio, app web, seguir la
  Luna desde Ecuador y comparar varios modelos de IA.
- **2026-11-06:** se propone que la IA corrija el error de la montura (Ridge / LightGBM /
  LSTM). Nashla confirma que la IA cumple los tres papeles: detectar, predecir y corregir.
- **2026-11-06:** pide comparar tres formas de entrenar (A supervisado, B simulación + ajuste
  fino, C refuerzo); se recomienda como eje del artículo.
- **2026-11-06:** se integra el equipo de otro chat: Sony ZV-E10 II + Tamron 17-70, capturadora
  HDMI, plate solving como referencia; se descarta cambiar los motores.
- **2026-11-06:** se entrega la bibliografía Scopus (24 referencias verificadas).
- **2026-11-06 (tarde):** Nashla reinicia el trabajo en un chat nuevo y aclara que "tesis"
  significa su proyecto de titulación por artículo científico.
- **2026-11-06 (tarde):** entrega la **rúbrica del lector**. Se descifra la fórmula (máximo 30
  puntos) y se establece que el 57 % de la nota exige datos reales.
- **2026-11-06 (tarde):** informa que el plazo es de **15 semanas** y pide un enfoque centrado
  en IA y en cómo entrenar modelos. Autoriza buscar en Scopus directamente.
- **2026-11-06 (tarde):** búsquedas en Scopus **confirman la brecha** (12 documentos en el campo
  núcleo, 0 en bajo costo, 0 en sim-to-real + apuntado) y aportan 7 referencias nuevas.
- **2026-11-06 (tarde):** Nashla aprueba el **enfoque definitivo**: aleatorización de dominio y
  pre-entrenamiento en simulación para reducir las noches reales necesarias. Se descartan M2, el
  refuerzo y el estudio de usabilidad.
- **2026-11-06 (tarde):** Nashla pregunta para qué sirve la simulación si el trípode funciona
  bien. La pregunta destapa un hueco del diseño: faltaba separar el error **de sesión** (se
  calibra en cada montaje) del **persistente** (lo aprende la IA). Se incorpora a `docs/08` §3 y
  §4, junto con el protocolo fijo de cada sesión y la analogía del robot bípedo para la defensa.
- **2026-11-06 (tarde):** se fija el **título** (17 palabras) y se documenta en `docs/08` §1 la
  comprobación de que el trabajo cumple los criterios de un artículo de investigación original,
  con la frontera explícita entre lo que ya es conocimiento establecido y lo que aporta.
- **2026-11-06 (tarde):** se reparte el trabajo en `docs/09-manos-a-la-obra.md` (tres frentes en
  paralelo; el de software no depende del hardware). Al revisar `prototipo/` aparecen tres
  desajustes que hay que corregir antes de generar datos: la reducción está en acople directo
  (1.0 en vez de 14:1 y 5:1), la validación cruzada parte las filas al azar en vez de dejar una
  noche fuera, y el esquema del registro es por apuntado en vez de por segundo. `docs/04` queda
  marcado como superado en su plan, aunque sigue vigente su parte técnica.
- **2026-11-06 (tarde):** primer código del enfoque nuevo: `errores.py` (modelo paramétrico
  compartido por el simulador y la alineación), `simulador.py` (aleatorización de dominio),
  `registro.py` con el esquema por segundo, y corrección de la reducción por defecto en
  `config.py`, que estaba en acople directo. 60 pruebas en verde. Al escribir las pruebas se
  midió que **sobre un arco corto los efectos no lineales son indistinguibles del modelo
  lineal** (razón 1,04 en 20 minutos frente a 3,13 en 4 horas): la cobertura del cielo, y no el
  número de filas, es lo que limita el aprendizaje. Queda en `docs/08` §4.
- **2026-11-06 (tarde):** se cierra el PR #1 sin fusionar. Solo aportaba la versión anterior de
  `MEMORIA.md` (alcance de 3 módulos x 3 modelos x 3 formas de entrenar, ya superado) y una
  línea del README que esta rama ya tiene. La rama `claude/project-thread-zcrk5b` queda en el
  remoto como registro histórico. Este archivo pasa a ser la única fuente de verdad.
- **2026-11-06 (tarde):** `aprendizaje.py` con los cuatro modelos (clásico, Ridge, boosting,
  MLP), alineación por sesión, validación dejando una noche fuera, curva de aprendizaje y
  Friedman + Nemenyi. Se usa `HistGradientBoostingRegressor` de scikit-learn en lugar de
  LightGBM: es el mismo algoritmo, ya es dependencia y evita compilar en la Raspberry Pi.
  **Resultado negativo medido:** la transferencia por residuo **empeora** el error en todos
  los casos, porque un modelo preentrenado sobre monturas diversas solo puede predecir la
  media de la familia (correlación −0,003 con el error real). **Reparación probada:**
  condicionar el modelo con 6 puntos de sondeo sube la correlación a +0,66 y baja el error de
  azimut de 3,70' a 2,86' sin ninguna noche real. **Pendiente de la decisión de Nashla**,
  porque cambia el método de `docs/08` §4.
- **2026-11-07:** Nashla autoriza rehacer la transferencia con condicionamiento por sondeo. Se
  implementa (`con_sondeo`, `sin_noches_reales`, `pointings_de_sondeo`, `analisis/e5_transferencia.py`)
  y **el resultado es negativo en las tres variantes**. Cambia el aporte del artículo.
  - La reparación del 06/11 **era una semilla afortunada**. Daba 2,92' con cero noches reales y
    p = 0,0078, el mínimo posible con 8 noches. Al repetir el mismo experimento con otras
    monturas sorteadas de la **misma** distribución, se sostuvo en 4 de 6 sorteos y se dio la
    vuelta en 2. También la correlación de +0,66 era inestable: entre semillas iba de 0,009 a
    0,737, en los dos sentidos.
  - Tercera variante, con los puntos de sondeo repartidos por todo el cielo (que es lo que se
    haría en campo): **peor**, por dos causas medidas. Los pointings a altitud alta corrompen
    la alineación de la sesión, porque el ajuste de 4 términos de sesión absorbe su error
    persistente, que es enorme por el factor `tan(h)` (punto ciego del cenit). Y reajustar los
    términos clásicos con 6 puntos está malísimamente condicionado: tiene rango completo, pero
    `sec(h)` y `tan(h)` son casi colineales y `lstsq` da coeficientes que explotan al
    extrapolar (RMS > 1 000'). **Tener rango no es estar bien condicionado.**
  - **Lo que sí se sostiene, 6 de 6 sorteos:** el corrector aprendido vence al modelo clásico,
    mediana 3,93' -> 3,50', 4 de 6 con p < 0,05. Ese es el resultado del artículo.
  - El sondeo queda implementado y **apagado por defecto**, con las mediciones en los
    docstrings, para poder reproducir el negativo en la Discusión.
  - Se retira de las pruebas el aserto estadístico del resultado negativo del 06/11: estaba
    colgado de una semilla (entre semillas el valor iba de 0,029 a 0,737, y la prueba exigía
    < 0,25). Lo sustituye una **identidad**, que no depende de la semilla: dos monturas
    distintas en las mismas posiciones producen las mismas entradas, así que ningún modelo sin
    sondeo puede distinguirlas. 101 pruebas en verde.
  - **Regla nueva del repositorio:** un valor de p sobre las noches de una montura no dice si
    el efecto se repetiría con otra montura. Todo experimento diseñado en simulación se repite
    con varios sorteos independientes y se publica en cuántos se sostiene. Queda en `docs/08`
    §6 y en `analisis/LEEME.md`.
- **2026-11-07 · PENDIENTE CON EL TUTOR:** el aporte (`docs/08` §1), la pregunta, H3, el
  objetivo general y el objetivo 4 (§2) y el título (§8) estaban construidos sobre el
  preentrenamiento y **ya no corresponden**. Quedan tachados, con propuesta de reemplazo al
  lado, y marcados para hablarlos con el Ing. Corrales. Título propuesto (16 palabras):
  "Corrección del apuntado de una montura altacimutal de bajo costo con aprendizaje automático
  sobre el residuo". H1, H2, H4 y los objetivos 1, 2, 3 y 5 se mantienen intactos.
- **2026-11-16:** el Ing. Corrales envía la propuesta *"Edge-AI en hardware embebido de bajo
  coste… estudio comparativo de inferencia en CPU, acelerador y nube"* (v3, 15 pp.). Revisada
  en `docs/10-revision-propuesta-edge-ai.md`. **Es otro proyecto, no una mejora de este:** 6
  meses, 90 episodios, dos manuscritos IEEE, y pregunta dónde ejecutar el plate solving, no si
  el corrector aprendido vence al clásico. No cabe en las 15 semanas.
  - **Cambiarse costaría ~USD 540–610:** deja sin uso los USD 256,54 del núcleo de la factura
    (NEMA 23, TB6600, Pi 4, GPS, GY-91, AS5600; ninguno aparece en la propuesta) y pide
    USD 283–353 de hardware nuevo, cuenta AWS y un PC x86_64 para compilar el HEF del Hailo.
    La Pi 5 y los NEMA 17 que la propuesta marca "en posesión" son del tutor, no de Nashla.
  - **La propuesta le da la razón a esta montura**, con sus propios números: su Figura 4 admite
    que el NEMA 17 *"no puede mover el tubo"* desequilibrado (0,28 N·m frente a los 4,91 N·m
    que pide), mientras esta montura da ~4,75 N·m en el eje de altitud. Y dice que la correa de
    5:1 es lo único que compra exactitud frente al error de ángulo de paso de ±5,4′, pero la
    deja fuera de su diseño: aquí ya está, con ±1,08′ en altitud y ±0,39′ en azimut.
  - **Cinco ideas que sí se adoptan** (`docs/10` §5): verificar con un solver independiente del
    propio, un tercer candidato para la decisión de la cámara (Camera Module 3 + guía de 50 mm,
    6,9″/px por ~80 USD), descomponer el error en cuatro términos físicos (periódico, flexión,
    refracción, backlash, con la regla de aproximarse siempre desde la misma dirección),
    reportar latencia en p50/p95 y medir la energía con un INA219.
  - **Pendiente con el tutor**, junto al pendiente 1 del 07/11: qué es la propuesta para la
    tesis (reemplazo, proyecto paralelo o trabajo futuro), quién pone el hardware, cuál sería
    la autoría, y si su estudio podría correr sobre esta montura en vez de sobre una nueva.
- **2026-11-16:** Nashla dice que ya no entiende cuál debe ser el enfoque, qué estudiar, qué
  programar ni qué construir, y pide un cronograma. Se escribe
  `docs/11-tu-articulo-en-una-pagina.md`, que **cierra todas las decisiones que estaban
  abiertas** en vez de dejarlas pendientes:
  - **Aporte y título fijados** (los del 07/11, que estaban propuestos pero sin confirmar): el
    corrector aprendido sobre el residuo vence al modelo clásico, 6 de 6 sorteos, 3,93' → 3,50'.
    Título de 16 palabras: "Corrección del apuntado de una montura altacimutal de bajo costo con
    aprendizaje automático sobre el residuo".
  - **Hipótesis: quedan tres.** La antigua H3 (preentrenamiento) se elimina sin reemplazo y la
    H4 pasa a ser H3. El objetivo 4 queda descriptivo, sin hipótesis asociada: cuantificar la
    curva de error frente al número de noches.
  - **Cámara decidida: Raspberry Pi HQ Camera + lente C-mount de 25–28 mm** (USD 50–90), que
    cierra el pendiente 2 de `docs/08` §13. **El criterio es el campo de visión, no la
    resolución:** 13° × 10° frente a los 1,9° × 1,0° de la Camera Module 3 con guía de 200 mm de
    la propuesta del tutor. Con un error de apuntado de ~1° antes de corregir, el campo estrecho
    deja la Luna fuera del cuadro en buena parte de los apuntados. La resolución de ~12"/px
    sobra: el efecto a medir es de 0,43' ≈ 26" ≈ 2 px, y un ajuste de círculo al limbo da ~6".
  - **Se anota que `articulo/articulo_v2.docx` corresponde al alcance anterior.** Se conserva
    formato, maquetación, bibliografía y buena parte de la Introducción; se reescriben título,
    resumen, pregunta, objetivos, hipótesis, metodología y resultados; se elimina el estudio de
    usabilidad con SUS.
  - **Cronograma recalculado desde el 16/11:** quedan 13,6 semanas. El de `docs/08` §9 arrancaba
    el 06/11 y el frente de hardware no se movió. Hito de no retorno: fin de la semana 5
    (20/12). Las noches caen sobre Navidad y Año Nuevo.
  - **Bloqueo real identificado:** no se han comprado las poleas GT2, el lazy susan ni la
    cámara. Sin ellos no hay montura y sin montura no hay mediciones.
- **2026-11-17:** se redacta `docs/12-propuesta-para-el-tutor.md`, la versión formal para enviar
  al Ing. Corrales, y se sube al Drive como documento aparte. A diferencia de `docs/11`, que
  está escrito para Nashla, este no menciona el reparto interno del trabajo y va en su voz.
  Contiene: el antecedente con las tres variantes fallidas y sus números, el aporte, título,
  pregunta, objetivos e hipótesis propuestos, la decisión de que la IA aprenda el residuo, el
  diseño experimental con la justificación de las 8 noches, lo que se retira con la consulta
  administrativa, el estado del prototipo, el cronograma de 13,6 semanas con sus riesgos, la
  respuesta a la propuesta de Edge-AI con las cuatro ideas que sí se adoptan y la oferta de que
  su estudio corra sobre esta montura, y **seis preguntas concretas** para que las responda
  punto por punto. La cuarta es la que Nashla pidió: si el aporte es suficiente o debe ampliarse.
- **2026-11-17:** **cambio de tutor.** El Ing. Alex Ricaurte asume la tutoría; el Ing. Diego
  Paul Corrales Vargas ya no participa en el trabajo.
  - Se rehace `docs/12-propuesta-para-el-tutor.md` dirigido al Ing. Ricaurte. Como es tutor
    nuevo, el documento ya no da por supuesto el historial: abre con el **estado del trabajo**
    y se refiere al enfoque anterior como "el enfoque aprobado inicialmente", sin nombrar a
    quien lo aprobó.
  - **Se retira del documento la sección sobre la propuesta Edge-AI**, porque era del tutor
    anterior y no corresponde pedirle a su sucesor que decida sobre ella. Las dos ideas
    metodológicas que sí se adoptan quedan integradas como decisiones propias: los **cuatro
    términos del error** (periódico, flexión, refracción, backlash, con la regla de aproximarse
    siempre desde la misma dirección) en §5, y la **verificación con un procedimiento distinto
    del que usa el corrector** en §6. La revisión completa de esa propuesta se conserva en
    `docs/10` como antecedente.
  - Las preguntas pasan de seis a seis, pero cambian: se fusionan las administrativas, se
    elimina la de Edge-AI y se agregan dos propias de un tutor nuevo: si desea figurar como
    coautor (lo pide la taxonomía CRediT de la revista) y cómo prefiere que se le reporten los
    avances.
  - En `articulo/generar_articulo.js` se quita el nombre del tutor anterior de la autoría y de
    la sección CRediT, y queda como marcador pendiente de confirmar.
  - **Pendiente de Nashla:** confirmar la escritura exacta del apellido del tutor y si lleva
    título académico (Mg., PhD) para la portada del artículo.
- **2026-11-19 · CORRECCIÓN:** la propuesta Edge-AI del 16/11 **es del Ing. Alex Ricaurte**, el
  tutor actual, no del Ing. Corrales. La atribución anterior fue una inferencia equivocada al
  revisarla; Nashla confirma que solo trabaja con Ricaurte. Él mismo lo dice en una nota de voz
  del 18/11: *"la propuesta que yo le envío"*, *"ahí le cambié"*. Se corrige `docs/10` y el
  README. **El análisis técnico no cambia** (sigue sin caber en 13 semanas y sigue dejando sin
  uso el hardware comprado); lo que cambia es el peso: no es la idea de un tercero, es la
  dirección que propone el tutor.
- **2026-11-19 · Reproducibilidad y tema nuevo.**
  - Una re-ejecución de `e5` dio "1 de 6" en vez de "6 de 6" y pareció que el resultado no se
    reproducía. **Falsa alarma:** se había corrido con sondeo de 6 puntos. Con los parámetros
    documentados (`--sondeo 0 --monturas 2 --noches 8`) sale 3,93' → 3,51', 6 de 6, 4 con
    p < 0,05. La fila de 6 noches da 4 de 6 en vez de 5 de 6 (scikit-learn 1.9.1); se anota en
    `docs/08`. El documento enviado al Ing. Ricaurte **no necesita corrección**.
  - `analisis/protocolo_cielo.py` gana `--sondeo` (por defecto 0, la condición del artículo).
    Su columna "arco" reproduce `e5` exactamente.
  - **Hallazgo:** entrenado sobre el arco de la Luna, el modelo **empeora** el apuntado en el
    resto del cielo (15,5-16,7' frente a 12,9' sin corregir). Entrenado con 60 apuntados
    resueltos por noche en todo el cielo, baja a 6,3-7,3'. En simulación, 8 noches, 6 sorteos.
  - Con datos de todo el cielo, el corrector aprendido le gana al clásico en 4 de 6 sorteos
    (1 significativo); con sondeo de 6, en 5 de 6 (2 significativos). Mejora pequeña y no
    garantizada: queda como pregunta (P2), no como promesa.
  - Nashla pide un **tema sólido** con lo ya comprado, incluida la **Sony ZV-E10 II + Tamron
    17-70**, y con objetivo **cuerpos celestes**. Se propone en `docs/13`: calibración por
    plate solving (ASTAP en la Pi 4) con la Sony, cuatro preguntas (P1 error en todo el
    cielo, P2 aprendido frente a clásico, P3 Pi frente a nube, P4 arco frente a cielo), y la
    respuesta que pidió el Ing. Ricaurte: qué le gusta, qué no y qué cambiaría de su propuesta.
  - Se retira la recomendación de la Pi HQ Camera de `docs/11`: la Sony ya es de Nashla.
  - **Pendiente:** probar en la semana 1 que la Pi dispara la Sony por USB (SDK de Sony o
    `gphoto2` en modo PC Remote; con `gphoto2` no hay confirmación publicada).

- **2026-11-20 · Título e Introducción del tema nuevo.** Nashla tiene que entregar la
  Introducción el viernes de la semana siguiente. Se escribe con el tema de `docs/13` en
  `articulo/generar_introduccion.js` → `introduccion_v3.docx` (917 palabras, 12 referencias, una
  cita o más por párrafo de antecedentes, oraciones cortas por el ítem 6 de la rúbrica).
  Referencias nuevas verificadas: Shi et al. (2016, edge computing), Kleijn (ASTAP) y Bergerhoff
  (2024), citado por su versión de arXiv porque no se pudo confirmar el DOI de EUSIPCO.
  **Se descartan dos de `docs/08` §11:** FinalKAN (He et al., 2026) no aparece en ninguna
  búsqueda, y el de SONG tiene el orden de autores en duda (la ficha de SPIE pone como primer
  autor a Zhaojin Cao). Nashla tiene otro lente "similar" al Tamron 17-70; falta la focal exacta
  para la Metodología, no para la Introducción.
- **2026-11-20 · El tutor pide tecnologías en el título.** Ricaurte responde a los títulos de
  `docs/13`: hay que sumar tecnologías "como te pasé". Reenvía su `Propuesta_Final_v3_ES.docx`
  (idéntico byte por byte al del 19/11) y un `hardware.zip` nuevo con su montura: Pi 5, 2 NEMA
  17 en acople directo, TMC2209, Camera Module 3 con guía de 200 mm, extrusión 2020, Hailo-8L
  opcional; carrito de USD 200 (+70 el Hailo). Se escribe `docs/14`: título con su estructura
  (opción A: *Edge-AI en hardware embebido de bajo costo... resolución astrométrica en CPU
  embebida frente a la nube y corrección del error con aprendizaje automático*), qué se
  adopta (INA219, condensadores de 100 µF, contrapeso, equilibrar primero, rocío) y qué no
  (cámara y guía: la Sony da 11-15"/px; los NEMA 17 directos solo mueven ~0,9 kg con el
  centro de masa a < 3 cm del eje; la correa ya está en la montura de Nashla; Hailo). La
  Introducción pasa a ese título, con "edge computing" nombrado y el corrector ejecutado en la
  Pi, para que "Edge-AI" quede sustentado.
- **2026-11-26 · Plate solving implementado y probado con ASTAP real.** Nashla pregunta cómo
  seguir avanzando. Se escribe `telescopio/astrometria.py`: lectura del `.ini` de ASTAP,
  línea de comandos con sus unidades (`-ra` en horas, `-spd` = Dec + 90, `-fov` = alto),
  conversión RA/Dec J2000 ↔ az/alt aparentes con Skyfield (refracción con la presión y
  temperatura del BMP280), error de apuntado con el convenio de `RegistroSeguimiento`, y un
  comando de consola para probar fotos en la Pi. Se instala `astap-cli` 2024.01.04 (paquete de
  Ubuntu) con la base W08 y se resuelven 5 fotos sintéticas dibujadas con el catálogo BSC5
  (27° × 18°, 62"/px, pista errada en 3°): **5 de 5, centro con 1-18" de error, 0,03-0,04 s
  con pista y 2,4 s a ciegas** en x86. El `.ini` real queda como prueba fija. 115 pruebas en
  verde. `docs/15` reúne las tres pruebas de la semana sin montura: fotos con la Sony, ASTAP
  en la Pi, y `gphoto2` con la Sony.
- **2026-11-27 · Artículo v3 y resumen para el tutor.** Nashla descarta la versión completa de
  la propuesta de Ricaurte (no comprará Pi 5 ni Hailo, no hay tiempo) y confirma su enfoque de
  `docs/13`. Se le escribe al tutor un resumen de 2 páginas solo con ese enfoque
  (`articulo/resumen_enfoque_tutor.docx`; el Hailo-8L queda como trabajo futuro). Para la
  entrega de la Introducción pide el artículo completo con las demás secciones vacías:
  `articulo/generar_articulo_v3.js` → `articulo_v3.docx` (11 páginas, formato Esprint): portada,
  resumen y abstract pendientes, palabras clave, Introducción escrita, y Metodología,
  Resultados, Discusión, Conclusiones, declaraciones y Referencias, cada una en su página con
  sus subtítulos y una guía [[ ]] de lo que va. `generar_introduccion.js` exporta el texto para
  que haya una sola fuente.
- **2026-11-28 · Ricaurte envía su repositorio completo (`smart-telescope-pi5`, revisión del
  27/11).** Novedades: (1) la propuesta Edge-AI es la misma de antes (solo cambia el formato de
  las tablas), pero **ahora con autores: Nashla primera autora y Ricaurte segundo**; (2) un
  **`Plan_Trabajo_Alumna.md` de 6 meses, del 1/12/2026 al 31/05/2027**, a 20 h/semana, con su
  hardware (Pi 5 y 2 NEMA 17 "en posesión", USD 173 por comprar, o 243 con Hailo) y revista
  IEEE TIM; (3) software (~715 líneas: plate solving con astrometry.net local, PID, motores,
  MQTT, panel, app móvil, Docker, firmware Arduino); (4) datos y ANOVA **sintéticos, bien
  rotulados como tales**, y presentación en inglés. **Choca con lo decidido el 27/11** (sin Pi 5
  ni Hailo, plazo ~19/02/2027): su plan termina 3 meses después del plazo y a esa fecha no
  tendría ningún dato medido (el plate solving empieza en febrero). Pendiente que Nashla le
  pregunte dos cosas: si el plazo de titulación puede ir hasta mayo, y si la Pi 5 y los NEMA 17
  son suyos y se los presta. Propuesta intermedia: su Pi 5 con la montura y la Sony de Nashla.

- **2026-12-02 · CAMBIO DE ENFOQUE: enfoque B.** Nashla se reunió con el Ing. Ricaurte el 01/12 y
  acordaron el enfoque B: *corrección aprendida de holgura y error periódico en una montura
  económica con reductora*. Título: *Apuntado de precisión en el borde: corrección aprendida de
  errores mecánicos en una montura astrofotográfica de bajo costo*. Se usa **Raspberry Pi 5 con
  Hailo-8L** (ya no la Pi 4), la Sony por UVC, AS5600 en el eje de salida, TB6600 a 1/32,
  reductora y fuente de 24 V. 270 episodios (3 sustratos × con/sin compensación × 3 niveles de
  cielo × 15). Plan de 6 meses, de diciembre a mayo. Se escribe `docs/16` (enfoque, lo que se
  conserva, compras, cronograma, decisiones abiertas y riesgos), se reescribe la sección vigente
  de esta memoria y el enfoque anterior queda archivado arriba. El documento original de la
  propuesta no apareció en el repositorio ni en Drive: se trabajó con el texto que Nashla pegó
  en el chat. Riesgo nuevo, el 1: el video UVC tiene exposiciones cortas y puede no mostrar
  estrellas suficientes para resolver.
