"""Verificación de las reglas y de las deducciones contra minas reales."""

import pytest

from buscaminas import Tablero
from buscaminas.solucionador import Restriccion, analizar_atasco, deducir, pasos_logicos, resolver, restricciones


@pytest.mark.parametrize("semilla", [1, 7, 18, 37, 82])
def test_deducciones_validas(semilla):
    """Comprueba cada prueba de la semilla indicada y que solo se pulsen seguras."""
    tablero = Tablero(semilla)
    vistas = set()
    for prueba in pasos_logicos(tablero):
        assert (prueba.casilla in tablero.minas) == prueba.mina
        assert prueba.casilla not in vistas
        vistas.add(prueba.casilla)
        assert tablero.estado != "perdido"
        assert prueba.casilla in (tablero.banderas if prueba.mina else tablero.reveladas)
    assert vistas
    assert tablero.estado == "ganado" or not deducir(restricciones(tablero))


def test_reglas_basicas():
    """Comprueba A y B con un uno visible entre una mina y una casilla segura."""
    tablero = Tablero(0, filas=1, columnas=4, total_minas=1)
    mina, numero, segura = (0, 0), (0, 1), (0, 2)
    tablero.minas = frozenset({mina})
    tablero.reveladas = {numero: 1, segura: 0}
    pruebas = deducir(restricciones(tablero))
    assert [(p.casilla, p.mina, p.regla) for p in pruebas] == [(mina, True, "A"), ((0, 3), False, "B")]
    tablero.reveladas = {numero: 1}
    tablero.bandera(mina)
    prueba, = deducir(restricciones(tablero))
    assert (prueba.casilla, prueba.mina, prueba.regla) == (segura, False, "B")


@pytest.mark.parametrize("minas,es_mina", [(1, False), (3, True)])
def test_cruce_en_tablero(minas, es_mina):
    """Comprueba ambos extremos de C con dos números contiguos construidos a mano."""
    tablero = Tablero(0, filas=3, columnas=4, total_minas=minas)
    tablero.minas = frozenset({(1, 0), (0, 2), (1, 2)} if es_mina else {(1, 0)})
    tablero.reveladas = {c: tablero.numero(c) for c in [(0, 0), (0, 1)]}
    pruebas = deducir(restricciones(tablero))
    assert [(p.casilla, p.mina, p.regla) for p in pruebas] == [
        ((0, 2), es_mina, "C"), ((1, 2), es_mina, "C")
    ]


def test_prueba_repetida():
    """Comprueba que las pruebas repetidas de una casilla solo cuentan una vez."""
    a, b = (0, 0), (0, 1)
    pruebas = deducir((Restriccion(frozenset({a, b}), 0), Restriccion(frozenset({a}), 0)))
    assert [prueba.casilla for prueba in pruebas] == [a, b]


@pytest.mark.parametrize("cantidad", [3, 2])
def test_restricciones_contradictorias(cantidad):
    """Exige ValueError para un conjunto de la cantidad indicada con dos conteos."""
    casillas = frozenset((0, columna) for columna in range(cantidad))
    with pytest.raises(ValueError, match="^Restricciones contradictorias$"):
        deducir((Restriccion(casillas, 1), Restriccion(casillas, 2)))


def test_asignacion_sin_minas_restantes():
    """Comprueba que la semilla 63 tiene una asignación completa sin minas pendientes."""
    tablero = Tablero(63)
    resolver(tablero)
    assert tablero.minas_restantes == 0
    assert len(tablero.tapadas()) == 1
    assert not restricciones(tablero)
    atasco = analizar_atasco(tablero)
    assert atasco.n_soluciones == 1
    assert atasco.completo
