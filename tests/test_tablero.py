"""Pruebas del motor y las invariantes de apertura."""

import pytest

from buscaminas import CENTRO, Tablero


def test_semilla_reproducible():
    """Comprueba que dos tableros nuevos tienen igual siembra y aperturas iniciales."""
    primero, segundo = Tablero(20), Tablero(20)
    assert primero.minas is None
    assert primero.revelar(CENTRO) == segundo.revelar(CENTRO)
    assert primero.minas == segundo.minas
    assert primero.reveladas == segundo.reveladas
    assert len(primero.minas) == 40


@pytest.mark.parametrize("inicio", [CENTRO, (0, 0), (0, 8), (15, 15)])
def test_primer_clic_seguro(inicio):
    """Comprueba que inicio y sus vecinas válidas quedan libres en centro y bordes."""
    tablero = Tablero(37)
    tablero.revelar(inicio)
    assert tablero.numero(inicio) == 0
    assert not tablero.minas.intersection({inicio, *tablero.vecinas(inicio)})


def test_cascada():
    """Verifica que una apertura con cero expande todos los ceros y sus bordes."""
    tablero = Tablero(2, filas=1, columnas=6, total_minas=1)
    tablero.minas = frozenset({(0, 5)})
    assert tablero.revelar((0, 0)) == tuple((0, c) for c in range(5))
    assert tuple(tablero.reveladas.values()) == (0, 0, 0, 0, 1)


def test_victoria():
    """Comprueba que abrir las 216 casillas seguras termina la partida."""
    tablero = Tablero(7)
    tablero.revelar(CENTRO)
    for casilla in tablero.casillas:
        if casilla not in tablero.minas:
            tablero.revelar(casilla)
    assert len(tablero.reveladas) == 216
    assert tablero.estado == "ganado"


def test_derrota():
    """Comprueba que pisar una mina termina la partida y registra la explosión."""
    tablero = Tablero(7)
    tablero.revelar(CENTRO)
    mina = min(tablero.minas)
    assert tablero.revelar(mina) == ()
    assert tablero.estado == "perdido"
    assert tablero.explosion == mina


def test_banderas():
    """Comprueba que una bandera protege una casilla y ajusta el contador."""
    tablero = Tablero(9)
    assert tablero.bandera(CENTRO)
    assert tablero.minas_restantes == 39
    assert tablero.revelar(CENTRO) == ()
    assert tablero.minas is None
    assert tablero.bandera(CENTRO)
    assert tablero.minas_restantes == 40
    assert tablero.revelar(CENTRO)
    assert not tablero.bandera(CENTRO)
