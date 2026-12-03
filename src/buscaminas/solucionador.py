"""Deducciones locales y análisis de las asignaciones de la frontera."""

from dataclasses import dataclass
from itertools import combinations
from random import Random
from typing import Iterator

from .tablero import CENTRO, Casilla, Tablero

# Topes de enumeración para fronteras ordinarias, grandes y asignaciones guardadas.
LIMITE_NODOS = 100_000
LIMITE_NODOS_GRANDE = 20_000
LIMITE_SOLUCIONES = 10_000


@dataclass(frozen=True)
class Restriccion:
    """Conjunto de casillas tapadas y número de minas que contiene."""

    casillas: frozenset[Casilla]
    minas: int


@dataclass(frozen=True)
class Deduccion:
    """Clasificación individual de una casilla y regla que la demuestra."""

    casilla: Casilla
    mina: bool
    regla: str


@dataclass(frozen=True)
class Atasco:
    """Resultado de la enumeración. Si es parcial, el conteo es observado."""

    atascado: bool
    n_soluciones: int
    par_5050: tuple[Casilla, Casilla] | None
    evidencia: tuple[Restriccion, ...]
    completo: bool


def restricciones(tablero: Tablero) -> tuple[Restriccion, ...]:
    """Extrae las ecuaciones visibles del tablero, tomando las banderas como correctas."""
    resultado = {}
    for casilla, numero in sorted(tablero.reveladas.items()):
        vecinas = tablero.vecinas(casilla)
        tapadas = frozenset(c for c in vecinas if c not in tablero.reveladas and c not in tablero.banderas)
        faltan = numero - sum(c in tablero.banderas for c in vecinas)
        if faltan < 0 or faltan > len(tapadas):
            raise ValueError("Las banderas contradicen un número visible")
        if tapadas:
            resultado[Restriccion(tapadas, faltan)] = None
    return tuple(resultado)


def deducir(ecuaciones: tuple[Restriccion, ...]) -> tuple[Deduccion, ...]:
    """Clasifica casillas a partir de las ecuaciones, una vez por casilla.

    Devuelve primero las minas y luego las seguras, en orden de fila y columna.
    Si dos ecuaciones exigen distintas cantidades para las mismas casillas,
    lanza ValueError antes de aplicar las reglas.
    """
    pruebas = {}

    def registrar(casillas: frozenset[Casilla], minas: int, regla: str) -> None:
        """Registra la clasificación si el conjunto contiene cero minas o está lleno."""
        if minas < 0 or minas > len(casillas):
            raise ValueError("Restricciones contradictorias")
        if minas in (0, len(casillas)):
            for casilla in casillas:
                prueba = pruebas.setdefault(casilla, Deduccion(casilla, minas > 0, regla))
                if prueba.mina != (minas > 0):
                    raise ValueError("Deducciones contradictorias")

    minas_por_conjunto = {}
    for ecuacion in ecuaciones:
        if minas_por_conjunto.setdefault(ecuacion.casillas, ecuacion.minas) != ecuacion.minas:
            raise ValueError("Restricciones contradictorias")
    for ecuacion in ecuaciones:
        registrar(ecuacion.casillas, ecuacion.minas, "A" if ecuacion.minas else "B")
    for primera, segunda in combinations(ecuaciones, 2):
        if segunda.casillas < primera.casillas:
            primera, segunda = segunda, primera
        if primera.casillas < segunda.casillas:
            registrar(segunda.casillas - primera.casillas, segunda.minas - primera.minas, "C")
    return tuple(sorted(pruebas.values(), key=orden_deduccion))


def orden_deduccion(prueba: Deduccion) -> tuple[bool, Casilla]:
    """Devuelve la clave que ordena minas antes de seguras y desempata por coordenada."""
    return not prueba.mina, prueba.casilla


def analizar_atasco(tablero: Tablero) -> Atasco:
    """Analiza un tablero sembrado tras agotar A, B y C.

    Cuenta asignaciones de la frontera compatibles con las minas sin localizar.
    Limita la búsqueda a 10 000 asignaciones y 100 000 nodos. Con más de 25
    variables recorre ramas en orden seudoaleatorio y limita a 20 000 nodos.
    Devuelve un Atasco con el conteo observado. Una búsqueda truncada se
    informa como atasco y solo se certifican pares con una enumeración completa.
    Con cero minas restantes y frontera vacía, se cuenta la asignación vacía.
    """
    ecuaciones = restricciones(tablero)
    tapadas = set(tablero.tapadas())
    restantes = tablero.minas_restantes
    if tablero.estado != "jugando" or not tablero.reveladas or not tapadas or restantes < 0 or deducir(ecuaciones):
        return Atasco(False, 0, None, (), True)
    firmas = {c: [] for c in sorted(set().union(*(e.casillas for e in ecuaciones)))}
    for indice, ecuacion in enumerate(ecuaciones):
        for casilla in ecuacion.casillas:
            firmas[casilla].append(indice)
    frontera = sorted(firmas, key=lambda c: (-len(firmas[c]), c))
    libres = len(tapadas) - len(frontera)
    faltan = [e.minas for e in ecuaciones]
    huecos = [len(e.casillas) for e in ecuaciones]
    soluciones = []
    nodos = 0
    completo = True
    grande = len(frontera) > 25
    limite_nodos = LIMITE_NODOS_GRANDE if grande else LIMITE_NODOS
    azar = Random(tablero.semilla)

    def explorar(posicion: int, minas: int, mascara: int) -> None:
        """Extiende la asignación parcial codificada en bits dentro de los límites.

        La posición cuenta variables asignadas y minas cuenta sus valores uno.
        La máscara guarda esas minas en bits. No devuelve valor, guarda las
        máscaras factibles y marca truncamiento si se alcanza algún tope.
        """
        nonlocal nodos, completo
        if minas > restantes or minas + len(frontera) - posicion + libres < restantes:
            return
        if nodos >= limite_nodos or len(soluciones) >= LIMITE_SOLUCIONES:
            completo = False
            return
        nodos += 1
        if posicion == len(frontera):
            soluciones.append(mascara)
            return
        indices = firmas[frontera[posicion]]
        valores = (1, 0) if grande and azar.randrange(2) else (0, 1)
        for valor in valores:
            for indice in indices:
                faltan[indice] -= valor
                huecos[indice] -= 1
            if all(0 <= faltan[i] <= huecos[i] for i in indices):
                explorar(posicion + 1, minas + valor, mascara | (valor << posicion))
            for indice in indices:
                faltan[indice] += valor
                huecos[indice] += 1

    explorar(0, 0, 0)
    if completo and len(soluciones) > 1:
        bits = {c: 1 << i for i, c in enumerate(frontera)}
        for a, b in combinations(sorted(frontera), 2):
            if firmas[a] != firmas[b]:
                continue
            mascara = bits[a] | bits[b]
            if {s & mascara for s in soluciones} == {bits[a], bits[b]}:
                return Atasco(True, len(soluciones), (a, b), tuple(ecuaciones[i] for i in firmas[a]), True)
    # Incluso con una única asignación de frontera, el exterior puede ser ambiguo.
    ambiguo = any(0 < restantes - s.bit_count() < libres for s in soluciones)
    return Atasco(not completo or len(soluciones) > 1 or ambiguo, len(soluciones), None, (), completo)


def pasos_logicos(tablero: Tablero, inicio: Casilla = CENTRO) -> Iterator[Deduccion]:
    """Abre inicio si hace falta y aplica A, B y C sobre el tablero.

    Emite las pruebas hasta que se agotan las reglas o termina la partida.
    Si una cascada abre una segura ya probada, conserva su deducción mientras
    la partida siga en curso y omite el clic redundante.
    """
    if tablero.minas is None:
        tablero.revelar(inicio)
    while tablero.estado == "jugando":
        pruebas = deducir(restricciones(tablero))
        if not pruebas:
            return
        for prueba in pruebas:
            if prueba.mina:
                tablero.bandera(prueba.casilla)
            elif prueba.casilla not in tablero.reveladas:
                tablero.revelar(prueba.casilla)
            yield prueba
            if tablero.estado != "jugando":
                return


def resolver(tablero: Tablero, inicio: Casilla = CENTRO) -> tuple[list[Casilla], list[Casilla], int]:
    """Consume las deducciones del tablero y devuelve seguras, minas y total.

    Ambas listas preservan el orden de aplicación de sus respectivas jugadas.
    """
    seguras, minas = [], []
    for prueba in pasos_logicos(tablero, inicio):
        (minas if prueba.mina else seguras).append(prueba.casilla)
    return seguras, minas, len(seguras) + len(minas)
