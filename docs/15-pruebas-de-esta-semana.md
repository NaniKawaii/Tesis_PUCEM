# Paso 15 · Pruebas de esta semana: la Sony, ASTAP y la Pi, sin montura

Escrito el **26/11/2026**. Son las semanas 1–2 del cronograma de [`13`](13-tema-solido.md) §5.
**Nada de esto necesita la montura**, así que se puede hacer mientras llegan las piezas.

> **Actualizado el 02/12/2026:** con el enfoque B ([`16`](16-enfoque-B-holgura-y-error-periodico.md))
> estas pruebas siguen valiendo, pero en la **Raspberry Pi 5**. Se suma una prueba: el **video de la
> Sony por USB (UVC)** de noche, para ver si muestra estrellas suficientes (riesgo 1 de `docs/16`).

---

## Lo que ya está hecho (de mi lado)

El programa que convierte una foto en un error de apuntado ya existe
(`prototipo/telescopio/astrometria.py`) y está probado con el **ASTAP real**:

| Prueba | Resultado |
|---|---|
| 5 fotos sintéticas de 27° × 18°, como la Sony a ~50 mm, con una pista equivocada en 3° | **5 de 5 resueltas**, centro con 1–18″ de error |
| Tiempo de resolución en un PC normal, con pista | 0,03–0,04 s |
| Tiempo sin ninguna pista (búsqueda en todo el cielo) | 2,4 s |
| Lectura de la respuesta de ASTAP | Comprobada con su archivo real |
| Pruebas automáticas del proyecto | 115 en verde |

Las fotos sintéticas son **dibujadas** con un catálogo de estrellas, no fotos de verdad.
Comprueban que el programa funciona, no que funcione con tu cámara. Eso es lo que falta, y
para eso son las pruebas de abajo.

---

## Prueba 1 · Fotos del cielo con la Sony (15 minutos, una noche despejada)

**Objetivo:** confirmar que tu lente y la exposición alcanzan para resolver.

**Ajustes de la cámara:**

| Ajuste | Valor | Por qué |
|---|---|---|
| Modo | Manual (M) | |
| Enfoque | **Manual, a infinito**: amplía la imagen en pantalla sobre una estrella brillante y gira el anillo hasta que sea un punto lo más pequeño posible | El autoenfoque no funciona con estrellas |
| Focal | ~50 mm (o la más cercana de tu lente) | Campo de ~27°: cualquier error de la montura cabe |
| Diafragma | El más abierto, o uno menos (f/2,8–f/4) | Más luz |
| ISO | 1600–3200 | |
| Tiempo | **2–4 s** | Más de ~6 s a 50 mm y las estrellas salen como rayitas |
| Formato | JPG fino (y RAW si quieres) | |
| Estabilizador | Apagado (está en trípode) | |
| Reducción de ruido en exposición larga | Apagada | Duplica el tiempo de cada foto |
| Disparo | Temporizador de 2 s | Para no mover la cámara al tocarla |

**Antes de salir:** pon el **reloj de la cámara en hora exacta**, con el del celular. La hora
de la foto es parte de la medida: 1 minuto de error son 15′ de cielo.

**Qué hacer:** con la cámara en el trípode, toma **5 fotos** en direcciones distintas, todas a
más de 30° sobre el horizonte. No hace falta apuntar a nada en especial: solo estrellas.

**Qué me envías:** las 5 fotos JPG, aquí en el chat. Las resuelvo con ASTAP desde aquí y te digo
si alcanzan. También me sirve saber **qué lente es** (lo que dice escrito en el anillo, por
ejemplo "18-55 mm") y a qué focal tomaste las fotos.

---

## Prueba 2 · ASTAP en la Raspberry Pi (1 hora, de día)

**Objetivo:** que la Pi resuelva una de tus fotos sola, sin internet. **Su tiempo es la
primera medición de la P3** (Pi frente a nube).

1. Instala ASTAP y el control de cámaras:

   ```bash
   sudo apt update
   sudo apt install astap-cli gphoto2
   ```

   Si `astap-cli` no aparece, descarga de [hnsky.org/astap.htm](https://www.hnsky.org/astap.htm)
   la versión de línea de comandos para **Raspberry Pi de 64 bits**.

2. Descarga de la misma página la base de estrellas **W08** (es pequeña, menos de 1 MB) y
   descomprímela en una carpeta, por ejemplo `~/astap`.

3. Copia una de tus fotos a la Pi y ejecuta, desde la carpeta `prototipo`:

   ```bash
   python -m telescopio.astrometria foto.jpg --hora 2026-11-28T01:30:00-05:00 \
       --fov 18 --base w08 --carpeta-base ~/astap
   ```

   Cambia la hora por la de tu foto (el `-05:00` es la hora de Ecuador) y `--fov` por el alto
   del campo: ~18° a 50 mm, ~13° a 70 mm.

**Qué me envías:** lo que imprima. Si sale `Centro: RA ... Dec ...` y el tiempo, funciona.

---

## Prueba 3 · ¿La Pi puede disparar la Sony? (30 minutos)

**Objetivo:** resolver el riesgo número 1 de [`13`](13-tema-solido.md) §6.

1. En el menú de la Sony busca la conexión USB y ponla en **"PC Remote"** (control remoto
   desde PC).
2. Conecta la cámara a la Pi con el cable USB-C.
3. En la Pi:

   ```bash
   gphoto2 --auto-detect
   gphoto2 --summary
   gphoto2 --capture-image-and-download --filename prueba.jpg
   ```

**Qué me envías:** lo que imprime cada comando, aunque sea un error. Con eso sé si vamos por
`gphoto2`, por el kit oficial de Sony o por la salida HDMI.

---

## Mientras tanto, de mi lado

Según lo que salga de las pruebas:

1. **El programa de la sesión:** mover la montura a 60 puntos repartidos por el cielo, tomar
   la foto, resolverla y guardar cada error en el mismo formato que ya usa el corrector.
2. **La condición de nube:** enviar la misma foto a Astrometry.net y medir su tiempo, para
   comparar con la Pi (P3).
3. **La captura con la Sony**, según cómo responda la Prueba 3.
