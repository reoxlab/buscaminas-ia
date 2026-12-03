# Render vertical

Se usó Pygame 2.6.1 desde `/home/rixuko/venvs/autodromo/bin/python` en Magi.
Con `SDL_VIDEODRIVER=dummy` se dibujó sobre superficies de Pygame sin abrir
ventana. Se enviaron los fotogramas RGB directamente al ffmpeg del sistema
y se codificó el MP4 en H.264 con formato de píxel YUV 4:2:0.

```bash
PYTHONPATH=src /home/rixuko/venvs/autodromo/bin/python scripts/render_video.py
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size \
  -of json video/buscaminas-9x16.mp4
md5sum video/buscaminas-9x16.mp4
```

| Medición | Valor |
| --- | --- |
| Archivo | [buscaminas-9x16.mp4](../video/buscaminas-9x16.mp4) |
| Resolución | 720 × 1280 píxeles |
| Frecuencia | 30 fps |
| Fotogramas | 1080 |
| Duración | 36.000000 s |
| Tamaño | 483 823 bytes |
| MD5 | `c4ee0f91fb02308da22e5c82a5f3585f` |

En el cierre se muestran el clic 8 de la partida aleatoria y las 135
deducciones de la lógica. Como las casillas del par comparten columna,
se mantienen resaltadas en el tablero y sus coordenadas se disponen en
dos rótulos, de izquierda a derecha.
