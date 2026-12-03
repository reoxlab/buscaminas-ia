"""Pruebas de las modalidades de juego sin abrir una ventana."""

import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from buscaminas.juego import Partida
from buscaminas.solucionador import resolver
from buscaminas.tablero import Tablero
from buscaminas.video import LADO, ORIGEN_X, ORIGEN_Y, botones_par


@pytest.fixture
def partida_atascada():
    """Devuelve la partida lógica de la semilla 37 o falla si no llega al atasco."""
    partida = Partida(37, 2)
    for _ in range(256):
        partida.paso()
        if partida.atasco is not None:
            return partida
    pytest.fail("La partida lógica no llegó al atasco")


def test_partida_aleatoria():
    """Comprueba la derrota de la semilla 37 en el octavo clic."""
    partida = Partida(37, 1)
    for _ in range(256):
        partida.paso()
        if partida.tablero.estado != "jugando":
            break
    assert partida.tablero.estado == "perdido"
    assert partida.azar.clics == 8
    assert partida.tablero.explosion == (0, 12)


def test_partida_logica(partida_atascada):
    """Comprueba el conteo y el par certificado de la partida hasta el atasco."""
    assert partida_atascada.deducciones == 135
    assert partida_atascada.atasco.atascado
    assert partida_atascada.atasco.par_5050 == ((14, 15), (15, 15))


@pytest.mark.parametrize("por_boton", [False, True], ids=["casilla", "boton"])
@pytest.mark.parametrize("casilla,estado", [((14, 15), "ganado"), ((15, 15), "perdido")])
def test_elegir(partida_atascada, por_boton, casilla, estado):
    """Verifica el estado esperado al elegir la casilla indicada por tablero o botón."""
    if por_boton:
        indice = partida_atascada.atasco.par_5050.index(casilla)
        posicion = botones_par()[indice].center
    else:
        fila, columna = casilla
        posicion = (ORIGEN_X + columna * LADO + LADO // 2,
                    ORIGEN_Y + fila * LADO + LADO // 2)
    partida_atascada.elegir(posicion)
    assert partida_atascada.tablero.estado == estado
    if estado == "ganado":
        assert len(partida_atascada.tablero.reveladas) == 216
    else:
        assert partida_atascada.tablero.explosion == (15, 15)


def test_conteo_hasta_la_victoria():
    """Verifica que la semilla 152 cuenta 123 deducciones y que el total no crece."""
    tablero = Tablero(152)
    _, _, total = resolver(tablero)
    assert tablero.estado == "ganado"
    assert total == 123

    partida = Partida(152, 2)
    for _ in range(256):
        partida.paso()
        if partida.tablero.estado == "ganado":
            break
    assert partida.tablero.estado == "ganado"
    assert partida.deducciones == total
    for _ in range(5):
        partida.paso()
        assert partida.deducciones == total
