import random
from dataclasses import dataclass

TAM = 8
NUM_MONEDAS_NORMALES = 9

# Verde -> jugador máquina
# Rojo -> jugador humano
@dataclass(frozen=True)
class Estado:
    verde: tuple        # pareja (fila, col)
    rojo: tuple         # lo mismo xd
    monedas: dict       # diccionario (pos -> valor)
    puntos_verde: int   # no necesita explicacion
    puntos_rojo: int    # tampoco
    turno: str          # "verde"/"rojo"


def estado_inicial(rng: random.Random) -> Estado:
    posiciones = [
        (f, c)
        for f in range(TAM)
        for c in range(TAM)]

    monedas = inicializar_monedas(rng, posiciones)
    pos_verde, pos_rojo = inicializar_posiciones(rng, posiciones)

    return Estado(pos_verde, pos_rojo, monedas, 0, 0, "verde")


# Ojo: quita de `posiciones` las casillas que ocupa, para que
# inicializar_posiciones no ponga un Yoshi sobre una moneda.
def inicializar_monedas(rng, posiciones) -> dict:
    ct = TAM // 2 # centro del tablero

    monedas_especiales = [(f, c) for f in (ct-1, ct) for c in (ct-1, ct)] # posicion de las monedas especiales
    for pos in monedas_especiales:
        posiciones.remove(pos)
    
    monedas_normales = rng.sample(posiciones, NUM_MONEDAS_NORMALES)
    for pos in monedas_normales:
        posiciones.remove(pos)

    monedas = {pos:1 for pos in monedas_normales}
    monedas.update({pos:3 for pos in monedas_especiales})

    return monedas

def inicializar_posiciones(rng, posiciones):
    pos_verde, pos_rojo = rng.sample(posiciones, 2)
    posiciones.remove(pos_verde)
    posiciones.remove(pos_rojo)
    return pos_verde, pos_rojo

def terminado(e: Estado) -> bool:
    return not e.monedas


def ganador(e: Estado) -> str | None:
    if not terminado(e):
        return None
    if e.puntos_verde > e.puntos_rojo:
        return "verde"
    if e.puntos_rojo > e.puntos_verde:
        return "rojo"
    return "empate"  # imposible con 21 puntos en juego, pero se deja por seguridad
