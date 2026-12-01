import random
from dataclasses import dataclass

TAM = 8


@dataclass(frozen=True)
class Estado:
    verde: tuple
    rojo: tuple
    monedas: dict
    puntos_verde: int
    puntos_rojo: int
    turno: str


def estado_inicial(rng: random.Random) -> Estado:
    pass


def terminado(e: Estado) -> bool:
    pass


def ganador(e: Estado) -> str | None:
    pass
