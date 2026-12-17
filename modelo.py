#!/usr/bin/env python3
"""Dijkstra bidireccional en Morelia: cierre de la serie (Reox Lab).

Buscar desde ambos extremos a la vez: una mancha sale de la Catedral y
otra entra desde el Estadio Morelos (sobre el grafo invertido, por los
sentidos únicos); cuando se encuentran, la ruta es óptima. Se compara
contra A* en la misma ruta del primer vídeo de la serie, sobre las
calles reales de OpenStreetMap.

Al ejecutarse imprime las cifras medidas y las guarda en cifras.json.
"""

import heapq
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo import adyacencia, astar, cargar_grafo, dijkstra, nodo_mas_cercano

CATEDRAL = (19.7026, -101.1949)
ESTADIO_MORELOS = (19.7328, -101.1819)


def grafo_invertido(nodos, aristas):
    """Adyacencia invertida: cada calle apunta a quien puede llegar a ti.

    Parámetros: nodos y aristas del grafo.
    Devuelve: dict {nodo: [(predecesor, longitud_m), ...]} para buscar
    hacia atrás desde el destino respetando sentidos únicos.
    """
    ady = {n: [] for n in nodos}
    for a, b, longitud, unico in aristas:
        ady[b].append((a, longitud))
        if not unico:
            ady[a].append((b, longitud))
    return ady


def dijkstra_bidireccional(ady, ady_inv, origen, destino):
    """Dijkstra desde ambos extremos hasta que las manchas se encuentran.

    Parámetros: adyacencia dirigida, adyacencia invertida, origen y
    destino. La parada correcta usa mu, la mejor ruta completa vista:
    se detiene cuando la suma de los frentes ya no puede mejorarla.
    Devuelve: dict con distancia_m óptima, ruta, calles revisadas por
    cada mancha en orden de exploración y nodo de encuentro.
    """
    dist_f, dist_b = {origen: 0.0}, {destino: 0.0}
    previo_f, previo_b = {}, {}
    cola_f = [(0.0, origen)]
    cola_b = [(0.0, destino)]
    cerrados_f, cerrados_b = set(), set()
    exploradas_f, exploradas_b = [], []
    mu = float("inf")
    encuentro = None

    def frente(cola, cerrados):
        """Distancia del frente vivo de una cola (inf si se agotó)."""
        while cola and cola[0][1] in cerrados:
            heapq.heappop(cola)
        return cola[0][0] if cola else float("inf")

    while cola_f and cola_b:
        if frente(cola_f, cerrados_f) + frente(cola_b, cerrados_b) >= mu:
            break
        # Se expande la mancha con el frente más cercano.
        if frente(cola_f, cerrados_f) <= frente(cola_b, cerrados_b):
            d, nodo = heapq.heappop(cola_f)
            if nodo in cerrados_f:
                continue
            cerrados_f.add(nodo)
            if nodo in dist_b and d + dist_b[nodo] < mu:
                mu, encuentro = d + dist_b[nodo], nodo
            for vecino, longitud in ady[nodo]:
                exploradas_f.append((nodo, vecino))
                nueva = d + longitud
                if nueva < dist_f.get(vecino, float("inf")):
                    dist_f[vecino] = nueva
                    previo_f[vecino] = nodo
                    heapq.heappush(cola_f, (nueva, vecino))
                    if vecino in dist_b and nueva + dist_b[vecino] < mu:
                        mu, encuentro = nueva + dist_b[vecino], vecino
        else:
            d, nodo = heapq.heappop(cola_b)
            if nodo in cerrados_b:
                continue
            cerrados_b.add(nodo)
            if nodo in dist_f and d + dist_f[nodo] < mu:
                mu, encuentro = d + dist_f[nodo], nodo
            for vecino, longitud in ady_inv[nodo]:
                exploradas_b.append((vecino, nodo))
                nueva = d + longitud
                if nueva < dist_b.get(vecino, float("inf")):
                    dist_b[vecino] = nueva
                    previo_b[vecino] = nodo
                    heapq.heappush(cola_b, (nueva, vecino))
                    if vecino in dist_f and nueva + dist_f[vecino] < mu:
                        mu, encuentro = nueva + dist_f[vecino], vecino

    ruta = []
    if encuentro is not None:
        nodo = encuentro
        izquierda = []
        while nodo is not None:
            izquierda.append(nodo)
            nodo = previo_f.get(nodo)
        ruta = izquierda[::-1]
        nodo = previo_b.get(encuentro)
        while nodo is not None:
            ruta.append(nodo)
            nodo = previo_b.get(nodo)
    return {"distancia_m": mu, "ruta": ruta, "encuentro": encuentro,
            "exploradas_f": exploradas_f, "exploradas_b": exploradas_b,
            "calles": len(exploradas_f) + len(exploradas_b)}


def medir():
    """Corre bidireccional, A* y Dijkstra en la ruta del primer vídeo.

    Devuelve: dict con nodos, vista, paneles y resultados de los tres
    métodos para cifras y tests.
    """
    nodos, aristas = cargar_grafo()
    ady = adyacencia(nodos, aristas, dirigida=True)
    ady_inv = grafo_invertido(nodos, aristas)
    origen = nodo_mas_cercano(nodos, *CATEDRAL)[0]
    destino = nodo_mas_cercano(nodos, *ESTADIO_MORELOS)[0]
    bidi = dijkstra_bidireccional(ady, ady_inv, origen, destino)
    res_astar = astar(ady, nodos, origen, destino)
    res_dijkstra = dijkstra(ady, origen, destino)

    # Intercala las dos manchas para animarlas creciendo a la vez.
    segmentos_bidi = []
    for i in range(max(len(bidi["exploradas_f"]),
                       len(bidi["exploradas_b"]))):
        if i < len(bidi["exploradas_f"]):
            a, b = bidi["exploradas_f"][i]
            segmentos_bidi.append((a, b, "dorado", 3))
        if i < len(bidi["exploradas_b"]):
            a, b = bidi["exploradas_b"][i]
            segmentos_bidi.append((a, b, "teal", 3))
    marcas = [(origen, "Catedral", "blanco", 13),
              (destino, "Estadio Morelos", "vino", 13),
              (bidi["encuentro"], "se encuentran aquí", "blanco", 12)]
    paneles = [
        {"nombre": "Bidireccional · dos manchas",
         "segmentos": segmentos_bidi, "marcas": marcas,
         "rutas": [(bidi["ruta"], "vino")],
         "contador": {"plantilla": "{v} calles revisadas", "inicio": 0,
                      "fin": bidi["calles"]}},
        {"nombre": "A* · una mancha con brújula",
         "segmentos": [(a, b, "dorado", 3)
                       for a, b in res_astar["exploradas"]],
         "marcas": marcas[:2], "rutas": [(res_astar["ruta"], "vino")],
         "contador": {"plantilla": "{v} calles revisadas", "inicio": 0,
                      "fin": res_astar["calles_revisadas"]}},
    ]
    ids_vista = {origen, destino}
    for a, b in bidi["exploradas_f"] + bidi["exploradas_b"]:
        ids_vista.add(a)
        ids_vista.add(b)
    for a, b in res_astar["exploradas"]:
        ids_vista.add(a)
        ids_vista.add(b)
    return {
        "nodos": nodos, "aristas_vista": aristas,
        "recuadro_ids": list(ids_vista), "paneles": paneles,
        "origen": origen, "destino": destino,
        "bidi": bidi, "astar": res_astar, "dijkstra": res_dijkstra,
    }


def cifras(medicion):
    """Extrae las cifras publicables de una medición.

    Parámetros: el dict de ``medir``.
    Devuelve: dict JSON-serializable con calles de cada método, cociente
    contra A*, ruta óptima y distancia del encuentro desde la Catedral.
    """
    bidi, res_astar = medicion["bidi"], medicion["astar"]
    nodos = medicion["nodos"]
    from grafo import haversine_m
    encuentro = bidi["encuentro"]
    dist_encuentro = haversine_m(*nodos[medicion["origen"]],
                                 *nodos[encuentro]) / 1000.0
    return {
        "ruta_km": bidi["distancia_m"] / 1000.0,
        "calles_bidireccional": bidi["calles"],
        "calles_astar": res_astar["calles_revisadas"],
        "calles_dijkstra": medicion["dijkstra"]["calles_revisadas"],
        "cociente_vs_astar": res_astar["calles_revisadas"] / bidi["calles"],
        "encuentro_km_desde_catedral": dist_encuentro,
    }


def main():
    """Mide, guarda cifras.json junto a este archivo e imprime el resumen."""
    datos = cifras(medir())
    ruta = Path(__file__).resolve().parent / "cifras.json"
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False))
    print(f"ruta óptima: {datos['ruta_km']:.2f} km")
    print(f"calles: bidireccional {datos['calles_bidireccional']}, "
          f"A* {datos['calles_astar']}, Dijkstra "
          f"{datos['calles_dijkstra']}")
    print(f"encuentro a {datos['encuentro_km_desde_catedral']:.2f} km "
          f"de la Catedral (línea recta)")


if __name__ == "__main__":
    main()
