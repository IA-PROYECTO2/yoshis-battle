from collections import deque

from modelo.movimientos import SALTOS
from modelo.tablero import Estado


def _distancias_desde(origen: tuple) -> dict[tuple, int]:
    distancias = {origen: 0}
    pendientes = deque([origen])
    while pendientes:
        casilla = pendientes.popleft()
        for destino in SALTOS[casilla]:
            if destino not in distancias:
                distancias[destino] = distancias[casilla] + 1
                pendientes.append(destino)
    return distancias


_DISTANCIAS = {casilla: _distancias_desde(casilla) for casilla in SALTOS}


def utilidad(e: Estado) -> float:
    return e.puntos_verde - e.puntos_rojo
