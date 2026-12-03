"""Casos exactos de dos casillas indistinguibles."""

from buscaminas import Tablero
from buscaminas import solucionador
from buscaminas.solucionador import Restriccion, analizar_atasco, resolver


def test_par_de_la_demostracion(medicion):
    """Reproduce la medición guardada y comprueba un par con exactamente una mina."""
    tablero = Tablero(medicion["semilla"])
    seguras, minas, total = resolver(tablero)
    atasco = analizar_atasco(tablero)
    assert seguras and atasco.atascado and atasco.completo
    assert atasco.par_5050 == tuple(map(tuple, medicion["par_5050"]))
    assert len(set(atasco.par_5050) & tablero.minas) == 1
    assert atasco.n_soluciones == medicion["n_soluciones"] > 1
    assert all(set(atasco.par_5050) <= prueba.casillas for prueba in atasco.evidencia)
    assert total == medicion["deducciones"]
    assert len(minas) == medicion["minas_localizadas"]
    assert len(tablero.reveladas) == medicion["casillas_reveladas"]


def test_par_minimo():
    """Comprueba dos soluciones para un uno que comparte sus dos vecinas tapadas."""
    tablero = Tablero(0, filas=1, columnas=4, total_minas=1)
    tablero.minas = frozenset({(0, 0)})
    tablero.reveladas = {(0, 1): 1}
    atasco = analizar_atasco(tablero)
    assert atasco.atascado and atasco.completo and atasco.n_soluciones == 2
    assert atasco.par_5050 == ((0, 0), (0, 2))
    assert atasco.evidencia == (Restriccion(frozenset(atasco.par_5050), 1),)


def test_atasco_con_busqueda_truncada(monkeypatch):
    """Reduce el tope con monkeypatch y verifica el atasco con una solución observada."""
    tablero = Tablero(0, filas=1, columnas=4, total_minas=1)
    tablero.minas = frozenset({(0, 0)})
    tablero.reveladas = {(0, 1): 1}
    monkeypatch.setattr(solucionador, "LIMITE_NODOS", 3)
    atasco = analizar_atasco(tablero)
    assert atasco.atascado
    assert not atasco.completo
    assert atasco.n_soluciones == 1
