"""Tests de dijkstra-bidireccional: misma ruta óptima que Dijkstra y A*.

Se corren con ``python3 -m pytest test_modelo.py`` o directamente con
``python3 test_modelo.py`` (sin pytest) desde esta carpeta.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo import medir

_MEDICION = None


def medicion():
    """Devuelve la medición compartida, calculándola una sola vez."""
    global _MEDICION
    if _MEDICION is None:
        _MEDICION = medir()
    return _MEDICION

def test_misma_distancia_optima():
    """Bidireccional, A* y Dijkstra dan la misma distancia óptima."""
    m = medicion()
    d = m["dijkstra"]["distancia_m"]
    assert abs(m["bidi"]["distancia_m"] - d) < 0.01
    assert abs(m["astar"]["distancia_m"] - d) < 0.01


def test_ruta_valida():
    """La ruta bidireccional va de Catedral a Estadio por calles reales."""
    m = medicion()
    ruta = m["bidi"]["ruta"]
    assert ruta[0] == m["origen"] and ruta[-1] == m["destino"]
    calles = set()
    for a, b, _, unico in m["aristas_vista"]:
        calles.add((a, b))
        if not unico:
            calles.add((b, a))
    for par in zip(ruta, ruta[1:]):
        assert par in calles


def test_menos_que_dijkstra_solo():
    """Las dos manchas revisan menos calles que Dijkstra solo."""
    m = medicion()
    assert m["bidi"]["calles"] < m["dijkstra"]["calles_revisadas"]

if __name__ == "__main__":
    for nombre, funcion in sorted(globals().items()):
        if nombre.startswith("test_"):
            funcion()
            print(f"OK {nombre}")
    print("todos los tests en verde")
