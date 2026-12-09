"""Compara la utilidad del issue 3 con la diferencia de puntos."""

import argparse
import random
from collections import Counter
from unittest.mock import patch

from modelo.heuristica import utilidad
from modelo.minimax import PROFUNDIDAD, mejor_jugada
from modelo.movimientos import aplicar
from modelo.tablero import Estado, estado_inicial, ganador, terminado


def solo_puntos(e: Estado) -> float:
    return e.puntos_verde - e.puntos_rojo


def jugar(nivel: str, semilla: int, color: str, limite: int) -> str:
    estado = estado_inicial(random.Random(semilla))
    generadores = {"verde": random.Random(2 * semilla), "rojo": random.Random(2 * semilla + 1)}
    for _ in range(limite):
        evaluador = utilidad if estado.turno == color else solo_puntos
        with patch("modelo.minimax.utilidad", evaluador):
            destino = mejor_jugada(estado, nivel, generadores[estado.turno])
        estado = aplicar(estado, destino)
        if terminado(estado):
            resultado = ganador(estado)
            if resultado == "empate":
                return "empates"
            return "victorias" if resultado == color else "derrotas"
    return "inconclusas"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semillas", type=int, default=20, help="Tableros por nivel")
    parser.add_argument("--limite", type=int, default=200, help="Saltos máximos por partida")
    parser.add_argument("--nivel", choices=PROFUNDIDAD, help="Por defecto se prueban los tres")
    args = parser.parse_args()
    if args.semillas < 1 or args.limite < 1:
        parser.error("--semillas y --limite deben ser positivos")

    niveles = [args.nivel] if args.nivel else PROFUNDIDAD
    for nivel in niveles:
        total = Counter()
        for color in ("verde", "rojo"):
            resultados = Counter(
                jugar(nivel, semilla, color, args.limite)
                for semilla in range(args.semillas)
            )
            total.update(resultados)
            print(nivel, color, dict(resultados), flush=True)
        porcentaje = total["victorias"] / total.total()
        print(f"{nivel}: {total['victorias']}/{total.total()} victorias ({porcentaje:.1%})", flush=True)


if __name__ == "__main__":
    main()
