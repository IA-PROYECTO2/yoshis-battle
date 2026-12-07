import math
import random

from modelo.tablero import Estado, terminado
from modelo.heuristica import utilidad
from modelo.movimientos import movimientos, aplicar

PROFUNDIDAD = {"principiante": 2, "intermedio": 4, "experto": 6}
GANAR = 1000   


def mejor_jugada(e: Estado, nivel: str, rng: random.Random | None = None) -> tuple:
    rng = rng or random.Random()
    _, siguiente = minimax(e, PROFUNDIDAD[nivel], -math.inf, math.inf, rng)
    return siguiente.verde if e.turno == "verde" else siguiente.rojo   # casilla a la que salta


# Valor de una hoja
def evaluar(e: Estado) -> float:
    if terminado(e):
        dif = e.puntos_verde - e.puntos_rojo
        if dif > 0:
            return GANAR + dif
        if dif < 0:
            return -GANAR + dif
        return 0
    return utilidad(e)


# Primero las jugadas que toman moneda (las de 3 antes que las de 1): así se
# encuentra antes un buen valor y la poda corta más.
def ordenar(e: Estado, movs: list[tuple]) -> list[tuple]:
    return sorted(movs, key=lambda m: e.monedas.get(m, 0), reverse=True)


# Devuelve (valor, mejor_hijo):
#   valor      -> utilidad del nodo vista desde verde (verde maximiza, rojo minimiza)
#   mejor_hijo -> estado al que lleva la mejor jugada desde `e` (None en una hoja)
# alfa: lo mejor que verde ya tiene asegurado en este camino
# beta: lo mejor que rojo ya tiene asegurado en este camino
# rng:  solo se pasa en la raíz; baraja las jugadas para desempatar al azar
def minimax(e: Estado, profundidad: int, alfa: float, beta: float,
            rng: random.Random | None = None) -> tuple[float, Estado | None]:
    if terminado(e) or profundidad == 0:
        return evaluar(e), None

    movs = movimientos(e, e.turno)
    if rng:
        rng.shuffle(movs)
    movs = ordenar(e, movs)

    mejor_hijo = None

    if e.turno == "verde":   # MAX
        valor = -math.inf
        for mov in movs:
            hijo = aplicar(e, mov)
            v, _ = minimax(hijo, profundidad - 1, alfa, beta)
            if v > valor:
                valor, mejor_hijo = v, hijo
            alfa = max(alfa, valor)
            if alfa >= beta:
                break        # rojo nunca dejaría llegar aquí: se podan los hermanos
    else:                    # MIN
        valor = math.inf
        for mov in movs:
            hijo = aplicar(e, mov)
            v, _ = minimax(hijo, profundidad - 1, alfa, beta)
            if v < valor:
                valor, mejor_hijo = v, hijo
            beta = min(beta, valor)
            if alfa >= beta:
                break        # verde nunca elegiría este camino: se podan los hermanos

    return valor, mejor_hijo
