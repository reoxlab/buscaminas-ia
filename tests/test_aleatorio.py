"""Reproducción de los clics al azar medidos en la búsqueda."""

from buscaminas import CENTRO, Tablero
from buscaminas.jugador_aleatorio import JugadorAleatorio


def test_clic_de_la_mina(medicion):
    """Repite las elecciones uniformes y compara el clic fatal con el JSON."""
    tablero = Tablero(medicion["semilla"])
    jugador = JugadorAleatorio(tablero)
    assert jugador.paso() == CENTRO == tuple(medicion["inicio"])
    while tablero.estado == "jugando":
        jugador.paso()
    assert tablero.estado == "perdido"
    assert jugador.clics == medicion["clic_mina_aleatorio"]
