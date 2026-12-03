"""Pruebas de las modalidades de juego sin abrir una ventana."""

import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame as pg

from buscaminas.juego import ALTO_JUEGO, Partida, jugar, nueva_semilla, texto_semilla
from buscaminas.solucionador import resolver
from buscaminas.tablero import CENTRO, Tablero
from buscaminas.video import ANCHO, LADO, ORIGEN_X, ORIGEN_Y, PAPEL, Vista, botones_par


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


def test_nueva_semilla_distinta_cada_vez():
    """Comprueba que dos semillas generadas seguidas son distintas y válidas."""
    primera, segunda = nueva_semilla(), nueva_semilla()
    assert 1 <= primera < 2 ** 31
    assert 1 <= segunda < 2 ** 31
    assert primera != segunda


def test_semillas_aleatorias_dan_tableros_distintos():
    """Comprueba que dos tableros con semillas generadas no comparten las minas."""
    primero = Tablero(nueva_semilla())
    segundo = Tablero(nueva_semilla())
    primero.revelar(CENTRO)
    segundo.revelar(CENTRO)
    assert primero.semilla != segundo.semilla
    assert primero.minas != segundo.minas


def test_texto_semilla():
    """Comprueba el rótulo con la semilla que se muestra siempre en el panel."""
    assert texto_semilla(123456) == "Semilla 123456"


def test_dibujar_muestra_la_semilla():
    """Comprueba que el panel dibuja la semilla arriba a la derecha."""
    pg.font.init()
    vista = Vista()
    pantalla = pg.Surface((ANCHO, ALTO_JUEGO))
    Partida(37, 1).dibujar(pantalla, vista)
    papel = pg.Color(PAPEL)
    zona = [pantalla.get_at((x, y))
            for x in range(ANCHO - ORIGEN_X - 120, ANCHO - ORIGEN_X)
            for y in range(16, 40)]
    assert any(pixel != papel for pixel in zona)


def _semillas_de_jugar(monkeypatch, semilla, teclas):
    """Ejecuta jugar con teclas puestas en cola y devuelve las (semilla, modo) creadas.

    Espía Partida para registrar cada tablero que crea el bucle, sin abrir
    ventana real. Las teclas se procesan en orden y Escape cierra el juego.
    """
    creadas = []
    original = Partida

    def espiar(semilla_creada, modo):
        """Registra la semilla y el modo y crea la partida real. No devuelve valor."""
        creadas.append((semilla_creada, modo))
        return original(semilla_creada, modo)

    monkeypatch.setattr("buscaminas.juego.Partida", espiar)
    pg.init()
    for tecla in teclas:
        pg.event.post(pg.event.Event(pg.KEYDOWN, key=tecla))
    pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
    jugar(semilla)
    return creadas


def test_jugar_sin_semilla_reinicia_con_otra(monkeypatch):
    """Comprueba que R genera un tablero nuevo con semilla distinta sin --semilla."""
    creadas = _semillas_de_jugar(monkeypatch, None, [pg.K_r])
    assert len(creadas) == 2
    assert creadas[0][0] != creadas[1][0]
    assert creadas[0][1] == creadas[1][1] == 1


def test_jugar_sin_semilla_cambia_de_modo_con_la_misma(monkeypatch):
    """Comprueba que 1 y 2 juegan el mismo tablero sin --semilla."""
    creadas = _semillas_de_jugar(monkeypatch, None, [pg.K_2])
    assert len(creadas) == 2
    assert creadas[0][0] == creadas[1][0]
    assert [modo for _, modo in creadas] == [1, 2]


def test_jugar_con_semilla_fija_repite_el_tablero(monkeypatch):
    """Comprueba que con semilla fijada R y el cambio de modo repiten la 37."""
    creadas = _semillas_de_jugar(monkeypatch, 37, [pg.K_2, pg.K_r])
    assert creadas == [(37, 1), (37, 2), (37, 2)]
