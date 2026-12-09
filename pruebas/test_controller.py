import json

from controlador.controller import Api


def test_partida_completa():
    api = Api()
    est = api.nuevo_juego("principiante", 1)
    while not est["terminado"]:
        json.dumps(est)
        if est["turno"] == "verde":
            est = api.turno_maquina()
        else:
            est = api.mover_humano(*est["movimientos"][0])
        assert "error" not in est
    json.dumps(est)
    assert est["ganador"] is not None


def test_mover_invalido():
    api = Api()
    api.nuevo_juego("principiante", 1)
    assert "error" in api.mover_humano(0, 0)  # turno verde
    api.turno_maquina()
    assert "error" in api.mover_humano(-1, -1)  # casilla ilegal


def test_nivel_invalido():
    assert "error" in Api().nuevo_juego("dios")
