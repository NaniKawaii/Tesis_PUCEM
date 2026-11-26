import math
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest

from telescopio.astrometria import (
    Conversor,
    centro_desde_wcs,
    comando_astap,
    error_de_apuntado,
    leer_ini_astap,
    resolver_astap,
    separacion_arcmin,
)
from telescopio.config import Config

cfg = Config()
hay_efemerides = pytest.mark.skipif(
    not (Path(cfg.dir_efemerides) / "de421.bsp").exists(),
    reason="falta de421.bsp (se descarga al ejecutar el servidor)")

INSTANTE = datetime(2027, 1, 15, 3, 0, tzinfo=timezone.utc)
ESCALA = 15.0 / 3600.0  # 15"/px, la Sony a ~50 mm


def _ini(ruta: Path, **extra) -> Path:
    valores = {"PLTSOLVD": "T", "CRPIX1": "3096.5", "CRPIX2": "2064.5",
               "CRVAL1": "83.822", "CRVAL2": "-5.391",
               "CD1_1": f"{-ESCALA}", "CD1_2": "0", "CD2_1": "0", "CD2_2": f"{ESCALA}"}
    valores.update(extra)
    ruta.write_text("\n".join(f"{k}={v}" for k, v in valores.items()) + "\n")
    return ruta


# ------------------------------------------------------------------ lectura

def test_lee_la_solucion_del_ini(tmp_path):
    s = leer_ini_astap(_ini(tmp_path / "foto.ini"), 6192, 4128)
    assert s.resuelta
    assert s.ra_deg == pytest.approx(83.822) and s.dec_deg == pytest.approx(-5.391)
    assert s.escala_arcsec_px == pytest.approx(15.0)


def test_sin_solucion_no_inventa_coordenadas(tmp_path):
    s = leer_ini_astap(_ini(tmp_path / "foto.ini", PLTSOLVD="F", ERROR="No solution found"))
    assert not s.resuelta and math.isnan(s.ra_deg) and "No solution" in s.mensaje
    assert not leer_ini_astap(tmp_path / "no_existe.ini").resuelta


def test_el_centro_sale_aunque_el_pixel_de_referencia_no_este_al_medio():
    cd = np.array([[-ESCALA, 0.0], [0.0, ESCALA]])
    # 240 px a 15"/px en Dec son 1 grado exacto en la proyección
    ra, dec = centro_desde_wcs(100.0, 0.0, 500.0, 500.0 - 240.0, cd, 500.0, 500.0)
    assert ra == pytest.approx(100.0, abs=1e-9)
    assert dec == pytest.approx(math.degrees(math.atan(math.radians(1.0))), abs=1e-6)


def test_unidades_de_astap():
    cmd = comando_astap("foto.jpg", ra_aprox_deg=180.0, dec_aprox_deg=-1.0, radio_deg=30)
    assert cmd[cmd.index("-ra") + 1] == "12.000000"   # horas, no grados
    assert cmd[cmd.index("-spd") + 1] == "89.000000"  # declinación + 90
    assert cmd[cmd.index("-r") + 1] == "30"


def test_resolver_mide_la_latencia_y_lee_el_resultado(tmp_path):
    imagen = tmp_path / "foto.jpg"
    imagen.write_bytes(b"")

    def astap_falso(cmd, **_):
        _ini(imagen.with_suffix(".ini"))
        return subprocess.CompletedProcess(cmd, 0)

    s = resolver_astap(imagen, ejecutar=astap_falso)
    assert s.resuelta and s.segundos >= 0 and s.solver == "astap"


def test_resolver_sin_astap_instalado_no_rompe(tmp_path):
    def ausente(cmd, **_):
        raise FileNotFoundError(cmd[0])

    s = resolver_astap(tmp_path / "foto.jpg", ejecutar=ausente)
    assert not s.resuelta and "no está instalado" in s.mensaje


# ------------------------------------------------------------------ el error

def test_el_error_cruza_el_norte_sin_saltar_360_grados():
    d_az, d_alt, sep = error_de_apuntado(359.9, 30.0, 0.1, 30.0)
    assert d_az == pytest.approx(12.0)  # 0,2° = 12'
    assert d_alt == 0.0
    assert sep == pytest.approx(12.0 * math.cos(math.radians(30.0)), rel=1e-3)


def test_la_separacion_en_el_cielo_se_encoge_con_la_altitud():
    # El mismo error de eje en azimut es menos cielo cuanto más alto se apunta
    assert separacion_arcmin(0, 60, 1, 60) < separacion_arcmin(0, 10, 1, 10)


# ------------------------------------------------------------------ coordenadas

@hay_efemerides
def test_ida_y_vuelta_entre_el_cielo_y_la_montura():
    c = Conversor(cfg.dir_efemerides, cfg.sitio)
    for az, alt in [(10, 25), (120, 45), (250, 60), (300, 15)]:
        ra, dec = c.altaz_a_radec(az, alt, INSTANTE)
        az2, alt2 = c.radec_a_altaz(ra, dec, INSTANTE)
        # Sin refracción, la única diferencia es la aberración: menos de 1'
        assert separacion_arcmin(az, alt, az2, alt2) < 1.0


@hay_efemerides
def test_la_refraccion_levanta_lo_que_esta_bajo():
    c = Conversor(cfg.dir_efemerides, cfg.sitio)
    ra, dec = c.altaz_a_radec(90, 10, INSTANTE)
    _, sin = c.radec_a_altaz(ra, dec, INSTANTE)
    _, con = c.radec_a_altaz(ra, dec, INSTANTE, temperatura_c=25, presion_hpa=1010)
    assert 3.0 < (con - sin) * 60 < 7.0  # a 10° la refracción es de unos 5'


@hay_efemerides
def test_ciclo_completo_recupera_el_error_de_la_montura(tmp_path):
    """Montura que se equivoca +6' en azimut y -4' en altitud: la foto lo tiene que decir."""
    c = Conversor(cfg.dir_efemerides, cfg.sitio)
    az_pedido, alt_pedido = 140.0, 40.0
    ra_real, dec_real = c.altaz_a_radec(az_pedido + 0.1, alt_pedido - 4 / 60, INSTANTE)
    imagen = tmp_path / "foto.jpg"
    imagen.write_bytes(b"")

    def astap_falso(cmd, **_):
        _ini(imagen.with_suffix(".ini"), CRVAL1=f"{ra_real}", CRVAL2=f"{dec_real}")
        return subprocess.CompletedProcess(cmd, 0)

    ra_pista, dec_pista = c.altaz_a_radec(az_pedido, alt_pedido, INSTANTE)
    s = resolver_astap(imagen, ejecutar=astap_falso, ra_aprox_deg=ra_pista,
                       dec_aprox_deg=dec_pista)
    az_m, alt_m = c.radec_a_altaz(s.ra_deg, s.dec_deg, INSTANTE)
    d_az, d_alt, _ = error_de_apuntado(az_pedido, alt_pedido, az_m, alt_m)
    assert d_az == pytest.approx(6.0, abs=0.6)
    assert d_alt == pytest.approx(-4.0, abs=0.6)


def test_lee_un_ini_escrito_por_el_astap_real():
    """Salida real de astap_cli 2024.01.04 (W08) sobre una foto sintética de Orión.

    La foto se dibujó con el catálogo BSC5 centrada en RA 83,8° y Dec −5,4°, a 62"/px, y se
    le dio a ASTAP una pista errada en 3°. Así se fijó el formato del `.ini` (26/11/2026).
    """
    s = leer_ini_astap(Path(__file__).parent / "datos" / "astap_cielo0.ini", 1548, 1032)
    assert s.resuelta
    assert separacion_arcmin(83.8, -5.4, s.ra_deg, s.dec_deg) < 0.1  # menos de 6"
    assert s.escala_arcsec_px == pytest.approx(62.0, abs=0.1)
