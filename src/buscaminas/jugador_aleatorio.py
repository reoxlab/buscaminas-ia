"""Jugador uniforme con un generador separado del de la siembra."""

from random import Random

from .tablero import CENTRO, Casilla, Tablero


class JugadorAleatorio:
    """Primera apertura fija y elecciones uniformes sucesivas."""

    def __init__(self, tablero: Tablero, inicio: Casilla = CENTRO):
        """Asocia un tablero nuevo y una casilla inicial válida. No devuelve valor."""
        self.tablero = tablero
        self.inicio = inicio
        self.azar = Random(tablero.semilla)
        self.clics = 0

    def paso(self) -> Casilla | None:
        """Pulsa una casilla y devuelve sus coordenadas, o None al terminar."""
        if self.tablero.estado != "jugando":
            return None
        casilla = self.azar.choice(self.tablero.tapadas()) if self.clics else self.inicio
        self.tablero.revelar(casilla)
        self.clics += 1
        return casilla
