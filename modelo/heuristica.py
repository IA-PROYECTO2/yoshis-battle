from modelo.tablero import Estado


def utilidad(e: Estado) -> float:
    return e.puntos_verde - e.puntos_rojo
