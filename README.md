# YouTube Lyrics Overlay

Programa de escritorio en Python para mostrar letras de canciones (con sincronización cuando haya LRC) como una superposición transparente y always-on-top, ideal para cantar mientras juegas.

## Características
- Pega un enlace de YouTube y muestra letras automáticamente
- Busca letras en LRCLIB (sincronizadas si están disponibles) y hace fallback a Genius
- Reproduce el audio con VLC (opcional), mostrando la línea actual sincronizada
- Ventana PyQt transparente, sin bordes, movable, always-on-top
- Ajustes de opacidad y tamaño de fuente

## Requisitos
- Python 3.9+
- Dependencias:
  ```bash
  pip install -r requirements.txt
  ```
- Token de Genius (opcional) para mejorar el fallback de letras: exporta `GENIUS_TOKEN` o pásalo por CLI

## Uso
```bash
python -m ytlyrics_overlay "https://www.youtube.com/watch?v=VIDEO_ID" --opacity 0.8 --font-size 28 --genius-token "YOUR_TOKEN"
```

- `--no-audio`: inicia solo el overlay de letras (útil si ya reproduces audio en otro lado)

## Notas técnicas
- Extracción YouTube: yt-dlp para metadata y stream
- Letras: LRCLIB primero (sincronizadas o texto plano). Genius como fallback si se provee token
- Reproductor: `python-vlc` (solo audio)
- UI: PyQt5, ventana transparente y sin bordes

## Limitaciones
- En algunos juegos fullscreen exclusivos el overlay puede no aparecer por encima
- La sincronización depende de la disponibilidad/calidad del LRC
- Reproducir directamente desde YouTube puede necesitar buffer; puedes usar `--no-audio` y reproducir por tu cuenta

## Licencia
MIT
