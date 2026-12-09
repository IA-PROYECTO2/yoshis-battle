import random

from modelo.tablero import estado_inicial, terminado, ganador
from modelo.movimientos import movimientos, aplicar
from modelo.minimax import mejor_jugada, PROFUNDIDAD


class Api:
    def __init__(self):
        self._e = None
        self._nivel = None

    def nuevo_juego(self, nivel, semilla=None):
        if nivel not in PROFUNDIDAD:
            return {"error": f"Nivel invalido: {nivel}"}
        self._nivel = nivel
        self._e = estado_inicial(random.Random(semilla))
        return self.estado()

    def estado(self):
        e = self._e
        if e is None:
            return {"error": "No hay partida"}
        fin = terminado(e)
        movs = movimientos(e, "rojo") if e.turno == "rojo" and not fin else []
        return {
            "nivel": self._nivel,
            "verde": list(e.verde),
            "rojo": list(e.rojo),
            "monedas": [{"pos": list(p), "valor": v} for p, v in e.monedas.items()],
            "puntos": {"verde": e.puntos_verde, "rojo": e.puntos_rojo},
            "turno": e.turno,
            "movimientos": [list(m) for m in movs],
            "terminado": fin,
            "ganador": ganador(e),
        }

    def turno_maquina(self):
        if self._e is None or terminado(self._e) or self._e.turno != "verde":
            return {**self.estado(), "error": "No es turno de la maquina"}
        self._e = aplicar(self._e, mejor_jugada(self._e, self._nivel))
        return self.estado()

    def mover_humano(self, f, c):
        e = self._e
        if e is None or terminado(e) or e.turno != "rojo":
            return {**self.estado(), "error": "No es turno del humano"}
        if (f, c) not in movimientos(e, "rojo"):
            return {**self.estado(), "error": "Movimiento invalido"}
        self._e = aplicar(e, (f, c))
        return self.estado()
