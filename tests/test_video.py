"""Pruebas de los rótulos y del metraje codificado."""

import json
import os
import subprocess

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from buscaminas.video import pregunta_par, renderizar, rotulos_par


@pytest.mark.parametrize("par,rotulos,pregunta", [
    (((14, 15), (15, 15)), ("Arriba", "Abajo"), "50/50: ¿arriba o abajo?"),
    (((5, 3), (5, 4)), ("Izquierda", "Derecha"), "50/50: ¿izquierda o derecha?"),
    (((5, 4), (5, 3)), ("Derecha", "Izquierda"), "50/50: ¿izquierda o derecha?"),
    (((5, 3), (6, 4)), ("Primera", "Segunda"), "50/50: ¿cuál de las dos?"),
])
def test_textos_del_par(par, rotulos, pregunta):
    """Comprueba los rótulos y la pregunta esperados para el par recibido."""
    assert rotulos_par(par) == rotulos
    assert pregunta_par(par) == pregunta


def test_metraje_de_la_demostracion(tmp_path):
    """Codifica en el directorio temporal y mide el metraje de la semilla 37."""
    destino = tmp_path / "prueba.mp4"
    renderizar(37, destino)
    resultado = subprocess.run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=nb_frames:format=duration", "-of", "json", str(destino),
    ], check=True, capture_output=True, text=True)
    medicion = json.loads(resultado.stdout)
    assert int(medicion["streams"][0]["nb_frames"]) == 1080
    assert float(medicion["format"]["duration"]) == 36.0
