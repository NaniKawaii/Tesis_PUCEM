"""Resolución astrométrica (*plate solving*): convierte una foto del cielo en un error de apuntado.

Es el instrumento de medida del artículo (`docs/13`). El ciclo de cada apuntado es:

1. La montura recibe la orden de ir a `(az, alt)` y se detiene.
2. La Sony toma una foto de 2-4 s (`camara.py`).
3. ASTAP reconoce el patrón de estrellas y devuelve **adónde apunta de verdad** el centro de
   la foto, en ascensión recta y declinación (J2000).
4. Aquí se pasa eso a altitud y azimut para ese instante y ese lugar, y se resta lo que se
   pidió. La diferencia es el error de apuntado, en minutos de arco.

Detalles que importan para la medida:

- **Refracción.** El solver devuelve posiciones de catálogo, sin atmósfera. Para compararlas
  con la montura hay que pasarlas a posición *aparente*, que sí incluye la refracción. Se
  calcula con la presión y la temperatura del BMP280 del GY-91, no se aprende: es uno de los
  cuatro términos físicos del error (`docs/10` §5.3).
- **Sin internet.** Todo esto corre en la Raspberry Pi. Las efemérides (`de421.bsp`) solo hacen
  falta para la posición de la Tierra (aberración); se descargan una vez.
- **Comprobado con el ASTAP real (26/11/2026).** `astap_cli` 2024.01.04 con la base W08
  resolvió 5 fotos sintéticas de 27° × 18° a 62"/px, dibujadas con el catálogo BSC5, con una
  pista errada en 3°: el centro salió con 1-18" de error, en 0,03-0,04 s en un PC x86. Su
  `.ini` real está en `tests/datos/astap_cielo0.ini`. Falta lo mismo con una foto **real** de
  la Sony, con ruido, contaminación lumínica y estrellas movidas, y medir el tiempo en la Pi 4.

Uso en la Pi, para probar una foto:

    python -m telescopio.astrometria foto.jpg --hora 2026-11-28T01:30:00-05:00 --fov 18
"""

from __future__ import annotations

import math
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

import numpy as np
from skyfield.api import Loader, Star, wgs84

from .config import Sitio


@dataclass
class Solucion:
    """Lo que devuelve un *solver* sobre una foto."""

    resuelta: bool
    ra_deg: float = math.nan  # centro de la imagen, J2000
    dec_deg: float = math.nan
    escala_arcsec_px: float = math.nan
    rotacion_deg: float = math.nan
    segundos: float = math.nan  # latencia de la resolución (P3 del artículo)
    solver: str = "astap"
    mensaje: str = ""


# ------------------------------------------------------------------ lectura de ASTAP

def _valores_ini(texto: str) -> dict[str, str]:
    valores = {}
    for linea in texto.splitlines():
        if "=" in linea:
            clave, _, valor = linea.partition("=")
            valores[clave.strip().upper()] = valor.strip().strip("'\"")
    return valores


def centro_desde_wcs(crval1: float, crval2: float, crpix1: float, crpix2: float,
                     cd: np.ndarray, x: float, y: float) -> tuple[float, float]:
    """RA y Dec (grados) del píxel `(x, y)` con una solución WCS en proyección gnomónica (TAN).

    ASTAP pone el píxel de referencia en el centro de la imagen, así que normalmente
    `CRVAL` ya es el centro y esta función devuelve `CRVAL` tal cual. Se calcula igual por si
    el píxel de referencia no está en el centro.
    """
    xi, eta = np.radians(cd @ np.array([x - crpix1, y - crpix2]))
    a0, d0 = math.radians(crval1), math.radians(crval2)
    denom = math.cos(d0) - eta * math.sin(d0)
    ra = a0 + math.atan2(xi, denom)
    dec = math.atan2(math.sin(d0) + eta * math.cos(d0), math.hypot(xi, denom))
    return math.degrees(ra) % 360.0, math.degrees(dec)


def leer_ini_astap(ruta: str | Path, ancho_px: int | None = None,
                   alto_px: int | None = None) -> Solucion:
    """Lee el `.ini` que ASTAP escribe junto a la imagen.

    Con `ancho_px` y `alto_px` se calcula el centro exacto de la imagen; sin ellos se toma
    `CRVAL`, que en ASTAP ya es el centro.
    """
    ruta = Path(ruta)
    if not ruta.exists():
        return Solucion(False, mensaje=f"ASTAP no escribió {ruta.name}")
    v = _valores_ini(ruta.read_text(errors="replace"))
    if v.get("PLTSOLVD", "T").upper().startswith("F") or "CRVAL1" not in v:
        return Solucion(False, mensaje=v.get("ERROR") or v.get("WARNING") or "sin solución")

    ra, dec = float(v["CRVAL1"]), float(v["CRVAL2"])
    if all(k in v for k in ("CD1_1", "CD1_2", "CD2_1", "CD2_2")):
        cd = np.array([[float(v["CD1_1"]), float(v["CD1_2"])],
                       [float(v["CD2_1"]), float(v["CD2_2"])]])
    else:
        cdelt1, cdelt2 = float(v.get("CDELT1", "nan")), float(v.get("CDELT2", "nan"))
        rot = math.radians(float(v.get("CROTA2", "0")))
        cd = np.array([[cdelt1 * math.cos(rot), -cdelt2 * math.sin(rot)],
                       [cdelt1 * math.sin(rot), cdelt2 * math.cos(rot)]])
    if ancho_px and alto_px and "CRPIX1" in v and np.all(np.isfinite(cd)):
        ra, dec = centro_desde_wcs(ra, dec, float(v["CRPIX1"]), float(v["CRPIX2"]), cd,
                                   (ancho_px + 1) / 2, (alto_px + 1) / 2)
    escala = 3600.0 * math.sqrt(abs(np.linalg.det(cd))) if np.all(np.isfinite(cd)) else math.nan
    rotacion = math.degrees(math.atan2(cd[1, 0], cd[1, 1])) if np.all(np.isfinite(cd)) else math.nan
    return Solucion(True, ra, dec, escala, rotacion, mensaje=v.get("WARNING", ""))


def comando_astap(imagen: str | Path, *, ejecutable: str = "astap_cli",
                  ra_aprox_deg: float | None = None, dec_aprox_deg: float | None = None,
                  radio_deg: float = 30.0, fov_deg: float = 0.0,
                  base_datos: str | None = None, carpeta_base: str | None = None,
                  reduccion: int = 0) -> list[str]:
    """La línea de comandos de ASTAP.

    Unidades de ASTAP, que no son las obvias: `-ra` va en **horas**, `-spd` es la distancia
    al polo sur (**declinación + 90**) y `-fov` es el **alto** de la imagen en grados (0 =
    automático). Con la posición pedida a la montura como pista y un radio de búsqueda
    amplio, ASTAP encuentra la solución aunque la montura se haya equivocado varios grados.
    """
    cmd = [ejecutable, "-f", str(imagen), "-r", f"{radio_deg:g}", "-fov", f"{fov_deg:g}"]
    if ra_aprox_deg is not None and dec_aprox_deg is not None:
        cmd += ["-ra", f"{(ra_aprox_deg % 360.0) / 15.0:.6f}",
                "-spd", f"{dec_aprox_deg + 90.0:.6f}"]
    if base_datos:
        cmd += ["-D", base_datos]
    if carpeta_base:
        cmd += ["-d", str(carpeta_base)]
    if reduccion:
        cmd += ["-z", str(reduccion)]
    return cmd


def resolver_astap(imagen: str | Path, *, ancho_px: int | None = None,
                   alto_px: int | None = None, tiempo_max_s: float = 120.0,
                   ejecutar: Callable = subprocess.run, **opciones) -> Solucion:
    """Resuelve una foto con ASTAP en la propia Pi y mide cuánto tarda.

    `ejecutar` existe para las pruebas: permite sustituir el programa real.
    """
    imagen = Path(imagen)
    ini = imagen.with_suffix(".ini")
    ini.unlink(missing_ok=True)
    inicio = time.perf_counter()
    try:
        ejecutar(comando_astap(imagen, **opciones), capture_output=True, text=True,
                 timeout=tiempo_max_s, check=False)
    except FileNotFoundError:
        return Solucion(False, mensaje="ASTAP no está instalado (astap_cli)")
    except subprocess.TimeoutExpired:
        return Solucion(False, segundos=time.perf_counter() - inicio,
                        mensaje=f"sin respuesta en {tiempo_max_s:g} s")
    solucion = leer_ini_astap(ini, ancho_px, alto_px)
    solucion.segundos = time.perf_counter() - inicio
    return solucion


# ------------------------------------------------------------------ coordenadas

class Conversor:
    """Pasa entre el cielo (RA/Dec J2000) y la montura (azimut/altitud aparentes).

    Usa las mismas efemérides que `astro.py`, para que el objeto calculado y el error medido
    salgan del mismo modelo del cielo.
    """

    def __init__(self, dir_datos: str, sitio: Sitio):
        cargador = Loader(dir_datos, verbose=False)
        self._ts = cargador.timescale()
        self._tierra = cargador("de421.bsp")["earth"]
        self._lugar = wgs84.latlon(sitio.latitud, sitio.longitud, elevation_m=sitio.elevacion_m)
        self._observador = self._tierra + self._lugar

    def radec_a_altaz(self, ra_deg: float, dec_deg: float, instante: datetime,
                      temperatura_c: float | None = None,
                      presion_hpa: float | None = None) -> tuple[float, float]:
        """Posición de catálogo → (azimut, altitud) aparentes, en grados.

        Con presión y temperatura se aplica la refracción; sin ellas, no. Para comparar con
        la montura en campo hay que pasarlas: la montura apunta a donde se **ve** el objeto.
        """
        t = self._ts.from_datetime(instante)
        estrella = Star(ra_hours=(ra_deg % 360.0) / 15.0, dec_degrees=dec_deg)
        aparente = self._observador.at(t).observe(estrella).apparent()
        if presion_hpa is None:
            alt, az, _ = aparente.altaz()
        else:
            alt, az, _ = aparente.altaz(
                temperature_C=10.0 if temperatura_c is None else temperatura_c,
                pressure_mbar=presion_hpa)
        return float(az.degrees), float(alt.degrees)

    def altaz_a_radec(self, az_deg: float, alt_deg: float,
                      instante: datetime) -> tuple[float, float]:
        """(azimut, altitud) → RA y Dec J2000 aproximados: la pista que se le da a ASTAP.

        No incluye refracción ni aberración; sobra, porque ASTAP busca en un radio de
        decenas de grados.
        """
        t = self._ts.from_datetime(instante)
        posicion = self._observador.at(t).from_altaz(alt_degrees=alt_deg, az_degrees=az_deg)
        ra, dec, _ = posicion.radec()
        return float(ra.hours * 15.0), float(dec.degrees)


# ------------------------------------------------------------------ el error

def _envolver_180(grados: float) -> float:
    return (grados + 180.0) % 360.0 - 180.0


def separacion_arcmin(az1: float, alt1: float, az2: float, alt2: float) -> float:
    """Separación angular en el cielo entre dos direcciones, en minutos de arco."""
    a1, h1, a2, h2 = map(math.radians, (az1, alt1, az2, alt2))
    c = math.sin(h1) * math.sin(h2) + math.cos(h1) * math.cos(h2) * math.cos(a1 - a2)
    return math.degrees(math.acos(max(-1.0, min(1.0, c)))) * 60.0


def error_de_apuntado(az_pedido: float, alt_pedido: float, az_medido: float,
                      alt_medido: float) -> tuple[float, float, float]:
    """`(d_az, d_alt, separación)` en minutos de arco.

    Mismo convenio que `registro.RegistroSeguimiento`: `d = medido - pedido`, en coordenadas
    de eje. Es decir, `d_az` **no** va multiplicado por cos(alt); la separación real en el
    cielo es el tercer valor, que es la que se reporta.
    """
    d_az = _envolver_180(az_medido - az_pedido) * 60.0
    d_alt = (alt_medido - alt_pedido) * 60.0
    return d_az, d_alt, separacion_arcmin(az_pedido, alt_pedido, az_medido, alt_medido)


# ------------------------------------------------------------------ prueba desde la consola

def main(argv: list[str] | None = None) -> int:
    import argparse

    from .config import cargar_config

    pa = argparse.ArgumentParser(description="Resuelve una foto del cielo y dice adónde apunta.")
    pa.add_argument("imagen")
    pa.add_argument("--hora", help="hora de la foto, ISO 8601 con zona (p. ej. "
                    "2026-11-28T01:30:00-05:00); sin ella solo se da RA/Dec")
    pa.add_argument("--fov", type=float, default=0.0, help="alto de la foto en grados (0 = auto)")
    pa.add_argument("--base", default=None, help="base de estrellas de ASTAP (w08, d50, ...)")
    pa.add_argument("--carpeta-base", default=None,
                    help="carpeta de la base de estrellas, si no está en la de ASTAP")
    pa.add_argument("--astap", default="astap_cli")
    a = pa.parse_args(argv)

    s = resolver_astap(a.imagen, ejecutable=a.astap, fov_deg=a.fov, base_datos=a.base,
                       carpeta_base=a.carpeta_base, radio_deg=180.0)
    if not s.resuelta:
        print(f"Sin solución: {s.mensaje}")
        return 1
    print(f"Centro: RA {s.ra_deg:.4f}°  Dec {s.dec_deg:+.4f}°  ·  {s.escala_arcsec_px:.1f}\"/px  "
          f"·  resuelta en {s.segundos:.2f} s")
    if a.hora:
        cfg = cargar_config()
        az, alt = Conversor(cfg.dir_efemerides, cfg.sitio).radec_a_altaz(
            s.ra_deg, s.dec_deg, datetime.fromisoformat(a.hora), temperatura_c=25.0,
            presion_hpa=1010.0)
        print(f"Desde {cfg.sitio.latitud:.4f}, {cfg.sitio.longitud:.4f}: "
              f"azimut {az:.2f}°  altitud {alt:.2f}°")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
