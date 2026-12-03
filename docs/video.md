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
| Códec | H.264 |
| Resolución | 720 × 1280 píxeles |
| Frecuencia | 30 fps |
| Fotogramas | 1080 |
| Duración | 36.000000 s |
| Tamaño | 481 800 bytes |
| MD5 | `fdca0400a4f9350283b85928a7db4208` |

En el cierre se muestran el clic 8 de la partida aleatoria y las 135
deducciones de la lógica. El par comparte columna, por lo que se pregunta
«50/50: ¿arriba o abajo?» y se rotulan las casillas resaltadas como
«Arriba (14, 15)» y «Abajo (15, 15)».

La duración se ajusta al cierre de ambas partidas. Se conserva la cadencia
de las jugadas y se mantienen 240 fotogramas de cierre, incluido el del
último cambio de imagen. Para la semilla 37, el cierre comienza en el
fotograma 840, con índices a partir de cero, y se obtiene un total de
1080 fotogramas.
