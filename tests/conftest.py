"""Medición compartida por las pruebas de la demostración."""

import json
from pathlib import Path

import pytest


@pytest.fixture
def medicion() -> dict:
    """Lee y devuelve el registro JSON producido por la búsqueda de semilla."""
    ruta = Path(__file__).resolve().parents[1] / "data/resultado_semilla.json"
    return json.loads(ruta.read_text(encoding="utf-8"))
