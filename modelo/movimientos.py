from modelo.tablero import Estado, TAM
from dataclasses import replace

_DESPLAZAMIENTOS = (
    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
    (1, -2), (1, 2), (2, -1), (2, 1),
)

SALTOS = {
    (fila, columna): tuple(
        (fila + df, columna + dc)
        for df, dc in _DESPLAZAMIENTOS
        if 0 <= fila + df < TAM and 0 <= columna + dc < TAM
    )
    for fila in range(TAM)
    for columna in range(TAM)
}


def movimientos(e: Estado, jugador: str) -> list[tuple]:
    pos = e.verde if jugador == "verde" else e.rojo
    pos_rival = e.rojo if jugador == "verde" else e.verde
    return [destino for destino in SALTOS[pos] if destino != pos_rival]


def aplicar(e: Estado, destino: tuple) -> Estado:
    jugador = e.turno
    monedas = dict(e.monedas)          # copia: no tocar e.monedas
    valor = monedas.pop(destino, 0)    # 0 si no hay moneda; la quita de la copia
    pos_rival = e.rojo if jugador == "verde" else e.verde

    assert 0 <= destino[0] < TAM and 0 <= destino[1] < TAM and destino != pos_rival

    if jugador == "verde":
        return replace(e, turno="rojo",
                       verde=destino,
                       puntos_verde=e.puntos_verde+valor,
                       monedas=monedas)
    else:
        return replace(e, turno="verde",
                       rojo=destino,
                       puntos_rojo=e.puntos_rojo+valor,
                       monedas=monedas)
