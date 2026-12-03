"""Motor independiente de Pygame. Las coordenadas son (fila, columna)."""

from random import Random

Casilla = tuple[int, int]
CENTRO = (7, 7)


class Tablero:
    """Partida con siembra diferida hasta la primera apertura."""

    def __init__(self, semilla: int, filas: int = 16, columnas: int = 16, total_minas: int = 40):
        """Inicializa la partida con semilla, dimensiones en casillas y número de minas.

        No devuelve valor. Las dimensiones deben permitir excluir cualquier zona inicial.
        """
        if filas < 1 or columnas < 1:
            raise ValueError("Las dimensiones deben ser positivas")
        if not 0 <= total_minas <= filas * columnas - min(filas, 3) * min(columnas, 3):
            raise ValueError("Cantidad de minas incompatible con la zona inicial")
        self.semilla = semilla
        self.filas = filas
        self.columnas = columnas
        self.total_minas = total_minas
        self.casillas = tuple((f, c) for f in range(filas) for c in range(columnas))
        self.minas: frozenset[Casilla] | None = None
        self.reveladas: dict[Casilla, int] = {}
        self.banderas: set[Casilla] = set()
        self.estado = "jugando"
        self.explosion: Casilla | None = None

    @property
    def minas_restantes(self) -> int:
        """Devuelve el total menos las banderas, incluso si sobran marcas."""
        return self.total_minas - len(self.banderas)

    def vecinas(self, casilla: Casilla) -> tuple[Casilla, ...]:
        """Devuelve las vecinas de la casilla indicada, recortadas a los bordes."""
        fila, columna = casilla
        return tuple(
            (f, c)
            for f in range(max(0, fila - 1), min(self.filas, fila + 2))
            for c in range(max(0, columna - 1), min(self.columnas, columna + 2))
            if (f, c) != casilla
        )

    def tapadas(self) -> tuple[Casilla, ...]:
        """Devuelve las casillas sin abrir ni marcar en orden de fila y columna."""
        return tuple(c for c in self.casillas if c not in self.reveladas and c not in self.banderas)

    def numero(self, casilla: Casilla) -> int:
        """Cuenta las minas vecinas a la casilla tras la siembra."""
        if self.minas is None:
            raise ValueError("El tablero aún no tiene minas")
        return sum(c in self.minas for c in self.vecinas(casilla))

    def bandera(self, casilla: Casilla) -> bool:
        """Alterna la bandera de una casilla tapada y devuelve si hubo cambio."""
        if self.estado != "jugando" or casilla in self.reveladas or casilla not in self.casillas:
            return False
        self.banderas.symmetric_difference_update([casilla])
        return True

    def revelar(self, casilla: Casilla) -> tuple[Casilla, ...]:
        """Abre la casilla y devuelve las nuevas aperturas, en orden de expansión.

        El primer clic excluye la casilla y sus vecinas de la siembra. Una mina
        termina la partida y se registra en explosion, fuera de las aperturas seguras.
        """
        if self.estado != "jugando" or casilla not in self.tapadas():
            return ()
        if self.minas is None:
            libres = {casilla, *self.vecinas(casilla)}
            candidatas = [c for c in self.casillas if c not in libres]
            self.minas = frozenset(Random(self.semilla).sample(candidatas, self.total_minas))
        if casilla in self.minas:
            self.estado = "perdido"
            self.explosion = casilla
            return ()
        nuevas = []
        pendientes = [casilla]
        while pendientes:
            actual = pendientes.pop()
            if actual in self.reveladas or actual in self.banderas:
                continue
            numero = self.numero(actual)
            self.reveladas[actual] = numero
            nuevas.append(actual)
            if numero == 0:
                pendientes.extend(reversed(self.vecinas(actual)))
        if len(self.reveladas) == len(self.casillas) - self.total_minas:
            self.estado = "ganado"
        return tuple(nuevas)
