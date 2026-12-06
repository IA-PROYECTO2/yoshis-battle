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
    """Estima la ventaja del verde para los cortes de profundidad de minimax."""
    distancias_verde = _DISTANCIAS[e.verde]
    distancias_rojo = _DISTANCIAS[e.rojo]
    ventaja_monedas = sum(
        valor * (1 / (1 + distancias_verde[pos]) - 1 / (1 + distancias_rojo[pos]))
        for pos, valor in e.monedas.items()
    )
    # Si un Yoshi bloquea un salto del rival, el rival también bloquea uno suyo.
    ventaja_movilidad = len(SALTOS[e.verde]) - len(SALTOS[e.rojo])
    diferencia_puntos = e.puntos_verde - e.puntos_rojo
    return diferencia_puntos + 0.5 * ventaja_monedas + 0.025 * ventaja_movilidad
