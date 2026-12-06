import random

import pytest

from modelo.movimientos import aplicar, movimientos
from modelo.tablero import TAM, Estado, estado_inicial, ganador, terminado

CENTRO = {(3, 3), (3, 4), (4, 3), (4, 4)}


def estado(verde, rojo, monedas=None, turno="verde", pv=0, pr=0):
    return Estado(verde, rojo, monedas or {}, pv, pr, turno)


# --- movimientos ---

@pytest.mark.parametrize("esquina", [(0, 0), (0, 7), (7, 0), (7, 7)])
def test_esquina_tiene_dos_saltos(esquina):
    e = estado(esquina, (3, 3))
    assert len(movimientos(e, "verde")) == 2


def test_centro_tiene_ocho_saltos():
    e = estado((3, 3), (0, 0))
    assert sorted(movimientos(e, "verde")) == sorted(
        [(1, 2), (1, 4), (2, 1), (2, 5), (4, 1), (4, 5), (5, 2), (5, 4)]
    )


def test_no_cae_sobre_el_rival():
    e = estado((0, 0), (1, 2))
    assert movimientos(e, "verde") == [(2, 1)]


def test_movimientos_del_rojo():
    e = estado((0, 0), (7, 7))
    assert sorted(movimientos(e, "rojo")) == [(5, 6), (6, 5)]


def test_siempre_hay_al_menos_un_movimiento():
    # Una esquina tiene 2 saltos y el rival solo bloquea 1: nunca se queda sin jugadas.
    casillas = [(f, c) for f in range(TAM) for c in range(TAM)]
    for v in casillas:
        for r in casillas:
            if v != r:
                assert movimientos(estado(v, r), "verde")


# --- aplicar ---

def test_tomar_moneda_suma_puntos_y_la_quita():
    e = estado((0, 0), (7, 7), {(1, 2): 1, (3, 3): 3})
    n = aplicar(e, (1, 2))
    assert n.verde == (1, 2)
    assert n.puntos_verde == 1
    assert (1, 2) not in n.monedas
    assert n.turno == "rojo"


def test_aplicar_no_modifica_el_original():
    e = estado((0, 0), (7, 7), {(1, 2): 1})
    aplicar(e, (1, 2))
    assert e.monedas == {(1, 2): 1}
    assert e.verde == (0, 0)
    assert e.puntos_verde == 0
    assert e.turno == "verde"


def test_casilla_sin_moneda_no_suma():
    e = estado((0, 0), (7, 7), {(3, 3): 3}, turno="rojo")
    n = aplicar(e, (6, 5))
    assert n.rojo == (6, 5)
    assert n.puntos_rojo == 0
    assert n.monedas == {(3, 3): 3}
    assert n.turno == "verde"


def test_moneda_especial_vale_tres():
    e = estado((1, 2), (7, 7), {(3, 3): 3})
    assert aplicar(e, (3, 3)).puntos_verde == 3


# --- estado inicial ---

@pytest.mark.parametrize("semilla", range(50))
def test_invariantes_estado_inicial(semilla):
    e = estado_inicial(random.Random(semilla))
    especiales = {p for p, v in e.monedas.items() if v == 3}
    normales = {p for p, v in e.monedas.items() if v == 1}

    assert especiales == CENTRO
    assert len(normales) == 9
    assert len(e.monedas) == 13
    assert e.verde != e.rojo
    assert e.verde not in e.monedas and e.rojo not in e.monedas
    for f, c in [e.verde, e.rojo, *e.monedas]:
        assert 0 <= f < TAM and 0 <= c < TAM
    assert (e.puntos_verde, e.puntos_rojo, e.turno) == (0, 0, "verde")


def test_misma_semilla_mismo_estado():
    assert estado_inicial(random.Random(7)) == estado_inicial(random.Random(7))


# --- fin del juego ---

def test_no_terminado_si_quedan_monedas():
    e = estado((0, 0), (7, 7), {(3, 3): 3}, pv=5, pr=2)
    assert not terminado(e)
    assert ganador(e) is None


@pytest.mark.parametrize("pv, pr, esperado", [(12, 9, "verde"), (8, 13, "rojo"), (5, 5, "empate")])
def test_ganador(pv, pr, esperado):
    e = estado((0, 0), (7, 7), {}, pv=pv, pr=pr)
    assert terminado(e)
    assert ganador(e) == esperado
