# Buscaminas de Reox Lab

Se comparan dos partidas de un tablero de 16 × 16 con 40 minas. Las dos
empiezan en la casilla (7, 7). Al abrirla se colocan las minas a partir de la
semilla y se deja libre la zona de 3 × 3. Un cero abre sus vecinas en cascada.
Se gana al revelar todas las casillas seguras y se pierde al abrir una mina.

Con la **semilla 37**, el jugador aleatorio pisa una mina en el **clic 8**.
El solucionador registra **135 deducciones**, revela **215 casillas** y localiza
**39 minas**. Quedan dos soluciones compatibles con lo que se ve en el tablero.
Las casillas **(14, 15)** y **(15, 15)** comparten la última mina. Las coordenadas
se expresan como (fila, columna) y empiezan en cero. [Medición y búsqueda](docs/semilla.md)

## Juego

Desde la raíz del proyecto, con Python 3.10 o posterior y las dependencias
instaladas, se puede ejecutar el juego con estos comandos.

```bash
python -m pip install -r requirements.txt
PYTHONPATH=src python -m buscaminas.juego --semilla 37
```

El paquete también se puede instalar con `python -m pip install .`.

| Control | Acción |
| --- | --- |
| `1` o «Aleatorio» | Inicia la partida con clics automáticos uniformes. |
| `2` o «Lógico» | Inicia la partida que avanza por deducciones. |
| `R` o «Reiniciar» | Reinicia la modalidad actual con la misma semilla. |
| Espacio o «Paso» | Ejecuta un paso. En el modo lógico se muestra la regla aplicada. |
| Clic en una casilla dorada o su botón | Resuelve la elección cuando aparece el 50/50. |
| Escape | Cierra la ventana. |

## Pruebas, semilla y vídeo

```bash
/home/rixuko/venvs/autodromo/bin/python -m pytest tests/ -v
PYTHONPATH=src /home/rixuko/venvs/autodromo/bin/python scripts/buscar_semilla.py
PYTHONPATH=src /home/rixuko/venvs/autodromo/bin/python scripts/render_video.py
```

En Magi, pytest 9.2.0 recopiló 21 pruebas y devolvió `21 passed in 0.11s`.
El [MP4](video/buscaminas-9x16.mp4) se generó a 720 × 1280, 30 fps y 36 segundos.
[Procedimiento de render y medición](docs/video.md)

| Ruta | Contenido |
| --- | --- |
| `src/buscaminas/` | Motor, jugador aleatorio, solucionador, interfaz Pygame y render. |
| `scripts/` | Búsqueda de semilla y generación del MP4. |
| `tests/` | Pruebas del motor, las reglas y ambas partidas. |
| `docs/` | [Recuento de deducciones](docs/deducciones.md), medición de la semilla y render. |
| `data/resultado_semilla.json` | Medición reproducible en formato JSON. |
| `graphify-out/` | Grafo local del código, ignorado por Git. |

## Referencia

El formato de la comparación y las tres reglas se tomaron del reel de Rafael
Espigares (@hieratico.ia). Se usó la descripción aportada en el encargo porque
el enlace no se pudo abrir durante la ejecución. [Reel de referencia](https://www.instagram.com/reel/DgfbktHNtoG/)
