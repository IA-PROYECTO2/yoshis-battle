import math
import random

import pytest

from modelo.minimax import GANAR, PROFUNDIDAD, evaluar, mejor_jugada, minimax
from modelo.movimientos import aplicar, movimientos
from modelo.tablero import Estado, estado_inicial, ganador, terminado

NIVELES = list(PROFUNDIDAD)


def estado(verde, rojo, monedas=None, turno="verde", pv=0, pr=0):
    return Estado(verde, rojo, monedas or {}, pv, pr, turno)


# Minimax sin poda, solo para comparar: la poda no debe cambiar el valor.
def sin_poda(e, profundidad):
    if terminado(e) or profundidad == 0:
        return evaluar(e)
    valores = [sin_poda(aplicar(e, m), profundidad - 1) for m in movimientos(e, e.turno)]
    return max(valores) if e.turno == "verde" else min(valores)


# --- elige bien ---

@pytest.mark.parametrize("nivel", NIVELES)
def test_toma_moneda_de_tres_a_un_salto(nivel):
    e = estado((1, 2), (7, 7), {(3, 3): 3, (0, 7): 1, (7, 0): 1})
    assert mejor_jugada(e, nivel, random.Random(0)) == (3, 3)


def test_rojo_tambien_toma_la_moneda():
    e = estado((0, 0), (5, 5), {(3, 4): 3, (0, 7): 1}, turno="rojo")
    assert mejor_jugada(e, "principiante", random.Random(0)) == (3, 4)


@pytest.mark.parametrize("nivel", NIVELES)
def test_mejor_jugada_es_un_salto_valido(nivel):
    e = estado_inicial(random.Random(3))
    assert mejor_jugada(e, nivel, random.Random(0)) in movimientos(e, "verde")


def test_ganar_pesa_mas_que_cualquier_diferencia():
    gana_por_uno = estado((0, 0), (7, 7), {}, pv=11, pr=10)
    pierde_por_uno = estado((0, 0), (7, 7), {}, pv=10, pr=11)
    a_medias = estado((0, 0), (7, 7), {(3, 3): 3}, pv=18, pr=0)
    assert evaluar(gana_por_uno) == GANAR + 1
    assert evaluar(pierde_por_uno) == -GANAR - 1
    assert evaluar(gana_por_uno) > evaluar(a_medias) > evaluar(pierde_por_uno)


# --- poda alfa-beta ---

@pytest.mark.parametrize("profundidad", [1, 2, 3, 4])
@pytest.mark.parametrize("semilla", range(5))
def test_poda_da_el_mismo_valor_que_sin_poda(semilla, profundidad):
    e = estado_inicial(random.Random(semilla))
    valor, _ = minimax(e, profundidad, -math.inf, math.inf)
    assert valor == sin_poda(e, profundidad)


def test_poda_da_el_mismo_valor_en_experto():
    e = estado_inicial(random.Random(0))
    valor, _ = minimax(e, PROFUNDIDAD["experto"], -math.inf, math.inf)
    assert valor == sin_poda(e, PROFUNDIDAD["experto"])


@pytest.mark.parametrize("profundidad", [2, 3, 4, 5])
@pytest.mark.parametrize("semilla", range(5))
def test_poda_con_utilidad_variada(monkeypatch, semilla, profundidad):
    # Con la heurística real casi todo vale 0 y un error en la poda pasaría
    # inadvertido. Esta utilidad da un valor distinto (y fijo) a cada estado.
    def ruido(e):
        return hash((e.verde, e.rojo, tuple(sorted(e.monedas)), e.puntos_verde, e.puntos_rojo)) % 201 - 100
    monkeypatch.setattr("modelo.minimax.utilidad", ruido)
    e = estado_inicial(random.Random(semilla))
    valor, _ = minimax(e, profundidad, -math.inf, math.inf)
    assert valor == sin_poda(e, profundidad)


def test_poda_con_rojo_en_la_raiz():
    inicio = estado_inicial(random.Random(1))
    e = aplicar(inicio, movimientos(inicio, "verde")[0])
    assert e.turno == "rojo"
    valor, _ = minimax(e, 4, -math.inf, math.inf)
    assert valor == sin_poda(e, 4)


# --- empates y partidas completas ---

def test_desempata_al_azar():
    # Ninguna moneda al alcance en 2 plies: todas las jugadas valen lo mismo.
    e = estado((0, 0), (7, 7), {(4, 4): 3})
    elegidas = {mejor_jugada(e, "principiante", random.Random(s)) for s in range(20)}
    assert elegidas == set(movimientos(e, "verde"))


@pytest.mark.parametrize("nivel, semilla", [("principiante", s) for s in range(5)] + [("intermedio", 0)])
def test_partida_maquina_contra_maquina_termina(nivel, semilla):
    rng = random.Random(semilla)
    e = estado_inicial(rng)
    for _ in range(1000):
        if terminado(e):
            break
        destino = mejor_jugada(e, nivel, rng)
        assert destino in movimientos(e, e.turno)
        e = aplicar(e, destino)
    assert terminado(e)
    assert e.puntos_verde + e.puntos_rojo == 21
    assert ganador(e) in ("verde", "rojo")
