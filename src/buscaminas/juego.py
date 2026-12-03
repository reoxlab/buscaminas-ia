"""Interfaz Pygame del enfrentamiento entre azar y deducción."""

import argparse
from random import SystemRandom

import pygame as pg

from .jugador_aleatorio import JugadorAleatorio
from .solucionador import analizar_atasco, pasos_logicos
from .tablero import CENTRO, Tablero
from .video import ANCHO, CARBON, CLARO, DORADO, ORIGEN_X, PAPEL, VINO, Vista, botones_par, casilla_en

ALTO_JUEGO = 704
BOTONES = (
    (pg.Rect(36, 650, 153, 40), "1  Aleatorio", pg.K_1),
    (pg.Rect(201, 650, 132, 40), "2  Lógico", pg.K_2),
    (pg.Rect(345, 650, 138, 40), "R  Reiniciar", pg.K_r),
    (pg.Rect(495, 650, 189, 40), "Espacio  Paso", pg.K_SPACE),
)
SEMILLA_MAXIMA = 2 ** 31


def nueva_semilla() -> int:
    """Genera una semilla aleatoria nueva con entropía del sistema.

    Usa SystemRandom, que toma entropía del sistema operativo y no depende
    de la hora ni de ninguna semilla previa. Devuelve un entero entre 1 y
    SEMILLA_MAXIMA menos uno, válido para Tablero y JugadorAleatorio.
    """
    return SystemRandom().randrange(1, SEMILLA_MAXIMA)


def texto_semilla(semilla: int) -> str:
    """Devuelve el rótulo con la semilla que se muestra siempre en el panel."""
    return f"Semilla {semilla}"


class Partida:
    """Control de una modalidad y sus acciones visibles."""

    def __init__(self, semilla: int, modo: int):
        """Reinicia la modalidad 1 o 2 con la semilla indicada. No devuelve valor."""
        self.semilla = semilla
        self.modo = modo
        self.tablero = Tablero(semilla)
        self.azar = JugadorAleatorio(self.tablero)
        self.pasos = pasos_logicos(self.tablero)
        self.deducciones = 0
        self.ultima = None
        self.atasco = None
        self.regla = ""

    def paso(self) -> None:
        """Avanza una acción, salvo si el tablero terminó o espera una elección."""
        if self.tablero.estado != "jugando" or self.atasco is not None:
            return
        if self.modo == 1:
            self.ultima = self.azar.paso()
        elif self.tablero.minas is None:
            self.tablero.revelar(CENTRO)
            self.ultima = CENTRO
        else:
            prueba = next(self.pasos, None)
            if prueba is None:
                self.atasco = analizar_atasco(self.tablero)
            else:
                self.ultima = prueba.casilla
                self.deducciones += 1
                self.regla = f"Regla {prueba.regla} · {'mina' if prueba.mina else 'segura'} {prueba.casilla}"

    def elegir(self, posicion: tuple[int, int]) -> None:
        """Pulsa un miembro del par desde el tablero o desde su botón inferior."""
        if self.atasco is None or self.atasco.par_5050 is None:
            return
        par = self.atasco.par_5050
        casilla = casilla_en(posicion)
        for boton, opcion in zip(botones_par(), par):
            if boton.collidepoint(posicion):
                casilla = opcion
                break
        if casilla in par:
            self.tablero.revelar(casilla)
            self.ultima = casilla
            self.atasco = None
            self.pasos = pasos_logicos(self.tablero)
            self.regla = ""

    def dibujar(self, pantalla: pg.Surface, vista: Vista) -> None:
        """Dibuja el estado de la modalidad, la semilla y los cuatro controles.

        La semilla se escribe siempre arriba a la derecha del panel, en la
        misma línea del título, para poder repetir la partida en cualquier
        momento. El mensaje inferior queda para la regla o el estado.
        No devuelve valor.
        """
        if self.modo == 1:
            titulo, contador = "Clics al azar", f"Clics: {self.azar.clics}"
        else:
            titulo, contador = "IA lógica", f"Deducciones: {self.deducciones}"
        mensaje = self.regla
        if self.tablero.estado == "perdido":
            mensaje = f"Mina al clic {self.azar.clics}" if self.modo == 1 else "La casilla elegida era una mina"
        elif self.tablero.estado == "ganado":
            mensaje = "Victoria"
        elif self.atasco is not None:
            mensaje = "Sin más deducciones"
        panel = pantalla.subsurface((0, 0, ANCHO, 640))
        vista.panel(panel, self.tablero, titulo, contador,
                    ultima=self.ultima, par=self.atasco.par_5050 if self.atasco else None,
                    mensaje=mensaje)
        semilla = vista.texto.render(texto_semilla(self.semilla), True, CARBON)
        panel.blit(semilla, (ANCHO - ORIGEN_X - semilla.get_width(), 16))
        pg.draw.rect(pantalla, CLARO, (0, 640, ANCHO, ALTO_JUEGO - 640))
        for rect, rotulo, tecla in BOTONES:
            activo = (self.modo, tecla) in ((1, pg.K_1), (2, pg.K_2))
            pg.draw.rect(pantalla, VINO if activo else PAPEL, rect, border_radius=6)
            if activo:
                pg.draw.rect(pantalla, DORADO, rect, 1, border_radius=6)
            vista.texto_en(pantalla, rotulo, rect.centerx, rect.y + 8,
                          color=PAPEL if activo else CARBON, centrado=True)


def jugar(semilla: int | None = None) -> None:
    """Abre la ventana y atiende eventos hasta salir.

    Sin semilla, cada tablero nuevo usa una semilla aleatoria distinta: la
    inicial y cada reinicio con R. Cambiar de modo con 1 o 2 conserva la
    semilla del tablero actual. Con una semilla fijada, todos los tableros
    usan esa semilla. No devuelve valor.
    """
    fija = semilla is not None
    semilla_actual = semilla if fija else nueva_semilla()
    pg.display.init()
    try:
        pantalla = pg.display.set_mode((ANCHO, ALTO_JUEGO))
        pg.display.set_caption("Buscaminas · Reox Lab")
        vista = Vista()
        reloj = pg.time.Clock()
        partida = Partida(semilla_actual, 1)
        siguiente = pg.time.get_ticks() + 700
        while True:
            for evento in pg.event.get():
                tecla = None
                if evento.type == pg.QUIT:
                    return
                if evento.type == pg.KEYDOWN:
                    tecla = evento.key
                if evento.type == pg.MOUSEBUTTONDOWN and evento.button == 1:
                    tecla = next((clave for rect, _, clave in BOTONES if rect.collidepoint(evento.pos)), None)
                    if tecla is None:
                        partida.elegir(evento.pos)
                if tecla == pg.K_ESCAPE:
                    return
                if tecla in (pg.K_1, pg.K_2, pg.K_r):
                    if tecla == pg.K_r and not fija:
                        semilla_actual = nueva_semilla()
                    modo = {pg.K_1: 1, pg.K_2: 2}.get(tecla, partida.modo)
                    partida = Partida(semilla_actual, modo)
                    siguiente = pg.time.get_ticks() + 700
                elif tecla == pg.K_SPACE:
                    partida.paso()
                    siguiente = pg.time.get_ticks() + 700
            if partida.modo == 1 and partida.tablero.estado == "jugando" and pg.time.get_ticks() >= siguiente:
                partida.paso()
                siguiente = pg.time.get_ticks() + 700
            partida.dibujar(pantalla, vista)
            pg.display.flip()
            reloj.tick(30)
    finally:
        pg.quit()


def main() -> None:
    """Lee la semilla de la línea de comandos y abre el juego.

    Sin --semilla, cada tablero usa una semilla aleatoria nueva, visible
    siempre en pantalla para poder repetir la partida. No devuelve valor.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semilla", type=int, default=None,
                        help="fija la semilla de todos los tableros; sin ella, cada tablero usa una aleatoria")
    jugar(parser.parse_args().semilla)


if __name__ == "__main__":
    main()
