"""Dibujo compartido y render vertical con las partidas del motor."""

import os
from pathlib import Path
import subprocess

import pygame as pg

from .jugador_aleatorio import JugadorAleatorio
from .solucionador import analizar_atasco, pasos_logicos
from .tablero import CENTRO, Casilla, Tablero

ANCHO, ALTO, FPS = 720, 1280, 30
VINO, DORADO, CARBON = "#80001E", "#CCA757", "#131315"
PAPEL, CLARO = "#F9F5EC", "#EAE2D6"
NUMEROS = ("", "#2044A0", "#246C32", "#BA302C", "#522C85", "#791D37", "#126D71", "#111111", "#555555")
LADO = 29
ORIGEN_X = (ANCHO - 16 * LADO) // 2
ORIGEN_Y = 92
PREGUNTA = "50/50: ¿izquierda o derecha?"
SEMILLA_DEMO = 37


class Vista:
    """Recursos tipográficos y superficies Pygame para el tablero clásico."""

    def __init__(self):
        """Carga las fuentes del sistema con respaldo de Pygame. No devuelve valor."""
        pg.font.init()
        self.titulo = pg.font.SysFont("dejavusans", 35, bold=True)
        self.texto = pg.font.SysFont("dejavusans", 20)
        self.numero = pg.font.SysFont("dejavusans", 18, bold=True)

    def texto_en(self, lienzo: pg.Surface, texto: str, x: int, y: int, *,
                 fuente=None, color=CARBON, centrado=False) -> None:
        """Dibuja texto en píxeles, con ancla superior izquierda o centro horizontal."""
        imagen = (fuente or self.texto).render(texto, True, color)
        lienzo.blit(imagen, (x - imagen.get_width() // 2 if centrado else x, y))

    def panel(self, lienzo: pg.Surface, tablero: Tablero, titulo: str, contador: str,
              *, ultima: Casilla | None = None, par=None, mensaje="", oscuro=False) -> None:
        """Dibuja un panel de 720×640 píxeles con título, tablero y estado.

        Marca la última acción con un borde y el par ambiguo con dos bordes dorados.
        Las opciones inferiores siguen el orden de par, de izquierda a derecha.
        """
        fondo = CARBON if oscuro else PAPEL
        tinta = PAPEL if oscuro else CARBON
        lienzo.fill(fondo)
        pg.draw.rect(lienzo, VINO, (0, 0, ANCHO, 6))
        self.texto_en(lienzo, titulo, ORIGEN_X, 16, fuente=self.titulo, color=tinta)
        self.texto_en(lienzo, contador, ORIGEN_X, 60, color=tinta)
        minas = self.texto.render(f"Minas restantes: {tablero.minas_restantes}", True, tinta)
        lienzo.blit(minas, (ANCHO - ORIGEN_X - minas.get_width(), 60))
        pg.draw.rect(lienzo, DORADO, (ORIGEN_X - 3, ORIGEN_Y - 3, 16 * LADO + 6, 16 * LADO + 6), 2)
        for casilla in tablero.casillas:
            fila, columna = casilla
            x, y = ORIGEN_X + columna * LADO, ORIGEN_Y + fila * LADO
            rect = pg.Rect(x, y, LADO - 1, LADO - 1)
            numero = tablero.reveladas.get(casilla)
            pg.draw.rect(lienzo, CLARO if numero is not None else "#C0B5A9", rect)
            if numero:
                self.texto_en(lienzo, str(numero), rect.centerx, y + 3,
                              fuente=self.numero, color=NUMEROS[numero], centrado=True)
            if casilla in tablero.banderas:
                pg.draw.line(lienzo, CARBON, (x + 9, y + 20), (x + 9, y + 6), 2)
                pg.draw.polygon(lienzo, VINO, [(x + 10, y + 6), (x + 22, y + 10), (x + 10, y + 14)])
            if casilla == tablero.explosion:
                pg.draw.rect(lienzo, VINO, rect)
                pg.draw.circle(lienzo, PAPEL, rect.center, 7)
            elif tablero.estado == "perdido" and tablero.minas and casilla in tablero.minas and casilla not in tablero.banderas:
                pg.draw.circle(lienzo, CARBON, rect.center, 4)
            if par and casilla in par:
                pg.draw.rect(lienzo, "#FFE49C", rect, 4)
                pg.draw.rect(lienzo, DORADO, rect, 2)
            elif casilla == ultima and casilla != tablero.explosion:
                pg.draw.rect(lienzo, VINO, rect, 2)
        self.texto_en(lienzo, PREGUNTA if par else mensaje, ANCHO // 2, 568, color=tinta, centrado=True)
        if par:
            for boton, casilla, opcion in zip(botones_par(), par, ("Izquierda", "Derecha")):
                pg.draw.rect(lienzo, DORADO, boton, border_radius=5)
                self.texto_en(lienzo, f"{opcion} {casilla}", boton.centerx, boton.y + 5, centrado=True)


def botones_par() -> tuple[pg.Rect, pg.Rect]:
    """Devuelve los rectángulos en píxeles para elegir los dos miembros del par."""
    return pg.Rect(ORIGEN_X, 599, 226, 34), pg.Rect(ORIGEN_X + 238, 599, 226, 34)


def casilla_en(posicion: tuple[int, int]) -> Casilla | None:
    """Traduce posición en píxeles a fila y columna, o None fuera del tablero."""
    x, y = posicion
    fila, columna = (y - ORIGEN_Y) // LADO, (x - ORIGEN_X) // LADO
    return (fila, columna) if 0 <= fila < 16 and 0 <= columna < 16 else None


def renderizar(semilla: int, destino: Path) -> None:
    """Codifica 36 segundos a 30 fps desde superficies RGB, sin abrir ventana.

    Avanza ambas partidas reales en intervalos fijos y congela el cierre
    para que se lea la pregunta. Requiere ffmpeg con libx264.
    """
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    vista = Vista()
    lienzo = pg.Surface((ANCHO, ALTO))
    arriba = lienzo.subsurface((0, 0, ANCHO, 640))
    abajo = lienzo.subsurface((0, 640, ANCHO, 640))
    azar = JugadorAleatorio(Tablero(semilla))
    logico = Tablero(semilla)
    pasos = pasos_logicos(logico)
    ultima_azar = ultima_logica = par = None
    pal = 0
    final_logico = False
    destino.parent.mkdir(parents=True, exist_ok=True)
    orden = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS),
        "-i", "-", "-an", "-c:v", "libx264", "-threads", "4", "-preset", "fast",
        "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(destino),
    ]
    with subprocess.Popen(orden, stdin=subprocess.PIPE) as ffmpeg:
        fotograma = b""
        for indice in range(36 * FPS):
            cambio = indice == 0
            if indice >= 24 and (indice - 24) % 29 == 0 and azar.tablero.estado == "jugando":
                ultima_azar = azar.paso()
                cambio = True
            if indice == 24:
                logico.revelar(CENTRO)
                ultima_logica = CENTRO
                cambio = True
            if indice >= 30 and (indice - 30) % 6 == 0 and not final_logico:
                prueba = next(pasos, None)
                if prueba is None:
                    par = analizar_atasco(logico).par_5050
                    final_logico = True
                else:
                    pal += 1
                    ultima_logica = prueba.casilla
                cambio = True
            if cambio:
                mensaje_azar = {"perdido": f"Mina al clic {azar.clics}", "ganado": "Victoria"}.get(
                    azar.tablero.estado, f"Semilla {semilla}"
                )
                mensaje_logico = "Victoria" if logico.estado == "ganado" else "Sin más deducciones"
                vista.panel(arriba, azar.tablero, "Clics al azar", f"Clics: {azar.clics}",
                            ultima=ultima_azar, mensaje=mensaje_azar)
                vista.panel(abajo, logico, "IA lógica", f"Deducciones: {pal}",
                            ultima=ultima_logica, par=par, oscuro=True,
                            mensaje=mensaje_logico if final_logico else f"Semilla {semilla}")
                fotograma = pg.image.tobytes(lienzo, "RGB")
            ffmpeg.stdin.write(fotograma)
        ffmpeg.stdin.close()
        if ffmpeg.wait():
            raise RuntimeError("ffmpeg no pudo codificar el vídeo")
