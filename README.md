# Dijkstra bidireccional en Morelia: cierre de la serie — Reox Lab

Vídeo corto de la serie **Algoritmos en Morelia**: Dijkstra bidireccional (con parada por mu) contra A* y Dijkstra en la ruta Catedral → Estadio Morelos del primer vídeo de la serie.

## Cifras medidas

- Ruta óptima: **4,32 km** (idéntica en los tres)
- Calles revisadas: bidireccional **9 368**, A* **1 668**, Dijkstra **23 560**
- Encuentro a **1,55 km** de la Catedral en línea recta

## Cómo correr

```sh
python3 modelo.py       # mide e imprime las cifras (cifras.json)
python3 test_modelo.py  # tests del modelo
python3 render.py       # vídeo 1080×1920, 45 s (necesita ffmpeg y PIL)
```

El grafo vial (`datos/morelia.json.gz`, 64 115 nodos y 77 782 tramos) se
descargó de OpenStreetMap con `descargar_grafo.py` (Overpass API) y se
reutiliza en toda la serie. La música es el tema propio de Reox Lab
(CC0 1.0), variante «ambiente» derivada del slug.

## Datos y licencias

Calles © colaboradores de OpenStreetMap, licencia ODbL.
Código y vídeo: Reox Lab. Simulado con Python.
