import json
import random
from time import perf_counter

import pytest

from controlador import controller
from controlador.controller import Api


@pytest.mark.parametrize(
    ("nivel", "profundidad"),
    [("principiante", 2), ("intermedio", 4), ("experto", 6)],
)
def test_partida_completa(nivel, profundidad, monkeypatch):
    assert controller.PROFUNDIDAD[nivel] == profundidad
    azar_maquina = random.Random(8)
    azar_humano = random.Random(9)
    mejor_jugada = controller.mejor_jugada

    # Se conserva minimax real y solo se fija el desempate para repetir la partida.
    def jugada_reproducible(estado, dificultad):
        return mejor_jugada(estado, dificultad, azar_maquina)

    monkeypatch.setattr(controller, "mejor_jugada", jugada_reproducible)
    api = Api()
    estado = api.nuevo_juego(nivel, semilla=7)
    assert estado["turno"] == "verde"
    assert estado["nivel"] == nivel
    assert estado["puntos"] == {"verde": 0, "rojo": 0}
    assert estado["movimientos"] == []

    monedas = {tuple(moneda["pos"]): moneda["valor"] for moneda in estado["monedas"]}
    assert {pos for pos, valor in monedas.items() if valor == 3} == {
        (3, 3), (3, 4), (4, 3), (4, 4)
    }
    assert list(monedas.values()).count(1) == 9
    assert len(estado["monedas"]) == 13
    posiciones = [tuple(estado["verde"]), tuple(estado["rojo"]), *monedas]
    assert len(set(posiciones)) == len(posiciones)
    assert all(0 <= fila < 8 and 0 <= columna < 8 for fila, columna in posiciones)

    tiempos_ms = []
    for total_jugadas in range(1, 301):
        jugador = estado["turno"]
        rival = "rojo" if jugador == "verde" else "verde"
        assert estado["ganador"] is None
        origen = estado[jugador]
        puntos_esperados = estado["puntos"].copy()
        posicion_rival = estado[rival]
        if jugador == "verde":
            inicio = perf_counter()
            siguiente = api.turno_maquina()
            tiempos_ms.append((perf_counter() - inicio) * 1000)
        else:
            opciones = estado["movimientos"].copy()
            assert opciones
            azar_humano.shuffle(opciones)
            destino_humano = max(opciones, key=lambda pos: monedas.get(tuple(pos), 0))
            siguiente = api.mover_humano(*destino_humano)
            assert siguiente["rojo"] == destino_humano

        assert "error" not in siguiente
        json.dumps(siguiente)
        destino = siguiente[jugador]
        assert sorted(abs(a - b) for a, b in zip(origen, destino, strict=True)) == [1, 2]
        assert all(0 <= coordenada < 8 for coordenada in destino)
        assert siguiente[rival] == posicion_rival
        assert destino != posicion_rival
        assert siguiente["turno"] == rival

        puntos_esperados[jugador] += monedas.pop(tuple(destino), 0)
        assert siguiente["puntos"] == puntos_esperados
        monedas_reportadas = {
            tuple(moneda["pos"]): moneda["valor"] for moneda in siguiente["monedas"]
        }
        assert len(siguiente["monedas"]) == len(monedas)
        assert monedas_reportadas == monedas
        assert siguiente["terminado"] == (not monedas)
        estado = siguiente
        if estado["terminado"]:
            break
    else:
        pytest.fail(f"La partida en {nivel} no terminó después de 300 jugadas")

    assert sum(estado["puntos"].values()) == 21
    assert estado["ganador"] == max(estado["puntos"], key=estado["puntos"].get)
    assert estado["movimientos"] == []
    assert "error" in api.turno_maquina()
    assert "error" in api.mover_humano(0, 0)
    assert api.estado() == estado

    tiempos = ", ".join(f"{duracion:.2f}" for duracion in tiempos_ms)
    print(f"{nivel} | {total_jugadas} saltos | {estado['puntos']} | "
          f"{estado['ganador']} | jugadas verdes (ms): {tiempos}")


def test_mover_invalido():
    api = Api()
    api.nuevo_juego("principiante", 1)
    assert "error" in api.mover_humano(0, 0)  # turno verde
    api.turno_maquina()
    assert "error" in api.mover_humano(-1, -1)  # casilla ilegal


def test_nivel_invalido():
    assert "error" in Api().nuevo_juego("dios")
