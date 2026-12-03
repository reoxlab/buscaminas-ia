"""Busca y registra una semilla para las dos partidas de la demostración."""

import argparse
import json
from pathlib import Path

from buscaminas import CENTRO, Tablero
from buscaminas.jugador_aleatorio import JugadorAleatorio
from buscaminas.solucionador import analizar_atasco, resolver

RAIZ = Path(__file__).resolve().parents[1]


def buscar(limite: int) -> dict:
    """Examina semillas de 1 a limite inclusive y devuelve la primera medición válida."""
    for semilla in range(1, limite + 1):
        aleatorio = JugadorAleatorio(Tablero(semilla))
        while aleatorio.tablero.estado == "jugando" and aleatorio.clics < 12:
            aleatorio.paso()
        if aleatorio.tablero.estado != "perdido" or aleatorio.clics < 6:
            continue
        logico = Tablero(semilla)
        seguras, minas, total = resolver(logico)
        if not seguras:
            continue
        atasco = analizar_atasco(logico)
        if atasco.par_5050 is not None:
            return {
                "semilla": semilla,
                "inicio": CENTRO,
                "clic_mina_aleatorio": aleatorio.clics,
                "deducciones": total,
                "par_5050": atasco.par_5050,
                "n_soluciones": atasco.n_soluciones,
                "casillas_reveladas": len(logico.reveladas),
                "minas_localizadas": len(minas),
            }
    raise SystemExit(f"Sin coincidencias entre 1 y {limite}")


def guardar(resultado: dict) -> None:
    """Escribe la medición en JSON y Markdown dentro del proyecto. No devuelve valor."""
    (RAIZ / "data/resultado_semilla.json").write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (RAIZ / "docs/semilla.md").write_text(f"""# Semilla {resultado['semilla']}

Se exploran las semillas en orden ascendente desde 1 hasta la primera coincidencia.
Ambas partidas empiezan en {resultado['inicio']}. Las coordenadas se expresan como
(fila, columna), desde cero. La siembra se hace al abrir esa casilla.

El jugador aleatorio utiliza un generador separado inicializado con la misma semilla.
Después de la apertura fija elige uniformemente entre casillas tapadas sin bandera.
Se conserva la semilla si explota entre los clics 6 y 12, ambos inclusive. El
solucionador parte de un tablero idéntico y aplica A, B y C hasta agotar las reglas.
Se exige al menos una apertura deducida además del primer clic y un par certificado.

| Medición | Valor |
| --- | --- |
| Semillas examinadas | 1–{resultado['semilla']} |
| Clic de la mina | {resultado['clic_mina_aleatorio']} |
| Deducciones | {resultado['deducciones']} |
| Par 50/50 | {resultado['par_5050']} |
| Soluciones de la frontera | {resultado['n_soluciones']} |
| Casillas reveladas al detenerse | {resultado['casillas_reveladas']} |
| Minas localizadas | {resultado['minas_localizadas']} |
""", encoding="utf-8")


def main() -> None:
    """Lee el límite de semillas, guarda la primera coincidencia e imprime la medición."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limite", type=int, default=10_000)
    resultado = buscar(parser.parse_args().limite)
    guardar(resultado)
    print(json.dumps(resultado, ensure_ascii=False))


if __name__ == "__main__":
    main()
