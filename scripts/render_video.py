"""Genera el vídeo vertical del enfrentamiento reproducible."""

import argparse
from pathlib import Path

from buscaminas.video import SEMILLA_DEMO, renderizar

DESTINO = Path(__file__).resolve().parents[1] / "video/buscaminas-9x16.mp4"


def main() -> None:
    """Lee semilla y destino, y escribe el MP4. No devuelve valor."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semilla", type=int, default=SEMILLA_DEMO)
    parser.add_argument("--salida", type=Path, default=DESTINO)
    args = parser.parse_args()
    renderizar(args.semilla, args.salida)
    print(args.salida)


if __name__ == "__main__":
    main()
