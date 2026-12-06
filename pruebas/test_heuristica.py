import pytest

from modelo.heuristica import utilidad
from modelo.tablero import Estado


def test_moneda_especial_aporta_el_triple_que_moneda_normal():
    verde, rojo, moneda = (0, 0), (7, 7), (1, 2)
    normal = Estado(verde, rojo, {moneda: 1}, 0, 0, "verde")
    especial = Estado(verde, rojo, {moneda: 3}, 0, 0, "verde")
    assert utilidad(normal) > 0
    assert utilidad(especial) == pytest.approx(3 * utilidad(normal))


def test_utilidad_cambia_de_signo_al_intercambiar_colores():
    e = Estado((0, 0), (3, 3), {(1, 2): 3, (6, 6): 1}, 1, 3, "verde")
    inverso = Estado(e.rojo, e.verde, e.monedas, 3, 1, "rojo")
    assert utilidad(e) == pytest.approx(-utilidad(inverso))


def test_moneda_equidistante_y_movilidad():
    # La moneda está a un salto de ambos. Solo aportan puntos y movilidad.
    e = Estado((0, 0), (3, 3), {(1, 2): 3}, 3, 1, "verde")
    assert utilidad(e) == pytest.approx(2 + 0.025 * (2 - 8))
