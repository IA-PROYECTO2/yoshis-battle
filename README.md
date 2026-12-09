# Yoshi's battle

Proyecto 2 de Inteligencia Artificial (Univalle). Juego de dos adversarios: cada uno controla un Yoshi que se mueve como un caballo de ajedrez. Hay 4 monedas especiales en el centro (3 puntos) y 9 monedas normales aleatorias (1 punto). El juego termina cuando no quedan monedas y gana quien tenga más puntos. La máquina siempre empieza y juega con el Yoshi verde; el humano juega con el rojo. La máquina decide con minimax con decisiones imperfectas (corte por profundidad + heurística): principiante 2, intermedio 4, experto 6.

## Preparación

Instala uv y Node.js 20.19+ o 22.12+. Desde la raíz del repositorio
ejecuta estos comandos en orden. uv puede descargar Python 3.12 si
no se encuentra instalado.

```sh
uv sync --locked
npm --prefix vista ci
```

## Ejecución

Producción, desde la raíz del repositorio:

```sh
npm --prefix vista run build
uv run python main.py
```

Para desarrollo, ejecuta `npm --prefix vista run dev` en una terminal.
En otra, inicia la aplicación con `YOSHI_DEV=1 uv run python main.py`
en Linux o con los siguientes comandos en PowerShell:

```powershell
$env:YOSHI_DEV = '1'
uv run python main.py
Remove-Item Env:YOSHI_DEV
```

Ejecuta toda la suite con `uv run pytest -q`. Para repetir las partidas
completas en los tres niveles y ver los tiempos por jugada verde, usa
`uv run pytest -q -s pruebas/test_controller.py -k partida_completa`.

## Estructura (MVC)

Las clases y funciones del juego se organizan por responsabilidad.

| Parte | Ruta | Qué va ahí |
|---|---|---|
| Modelo | `modelo/tablero.py` | `TAM`, `Estado` (dataclass), `estado_inicial`, `terminado`, `ganador` |
| Modelo | `modelo/movimientos.py` | `movimientos` (saltos de caballo), `aplicar` |
| Modelo | `modelo/heuristica.py` | `utilidad` (desde la perspectiva del verde) |
| Modelo | `modelo/minimax.py` | `PROFUNDIDAD`, `mejor_jugada` (minimax con decisiones imperfectas) |
| Controlador | `controlador/controller.py` | clase `Api`, expuesta a la vista con pywebview |
| Vista | `vista/` | React + Vite (JS). Solo dibuja y llama a la `Api`; sin lógica de juego |
| Arranque | `main.py` | Ventana pywebview (Qt) |
| Pruebas | `pruebas/` | pytest |
| Informe | `informe/informe.tex` | Informe en LaTeX |

## Contrato de la API (propuesto)

Es el acuerdo entre controlador y vista para poder trabajar en paralelo; si se cambia, actualizar aquí.

Todas las posiciones son `[fila, columna]` (0 a 7). Cada método devuelve el estado; si hay un error se agrega la clave `"error"` con el mensaje.

- `nuevo_juego(nivel, semilla=None)`: `nivel` es `"principiante"`, `"intermedio"` o `"experto"`. Crea la partida.
- `estado()`: devuelve el estado actual.
- `turno_maquina()`: la máquina (verde) juega su mejor jugada. Solo válido si `turno == "verde"`.
- `mover_humano(f, c)`: el humano (rojo) mueve a `(f, c)`. Valida turno y movimiento.

```json
{
  "nivel": "principiante",
  "verde": [0, 1],
  "rojo": [5, 6],
  "monedas": [{"pos": [3, 3], "valor": 3}, {"pos": [1, 4], "valor": 1}],
  "puntos": {"verde": 0, "rojo": 0},
  "turno": "verde",
  "movimientos": [],
  "terminado": false,
  "ganador": null
}
```

`movimientos` son los destinos válidos del humano (vacío si no es su turno). `ganador` es `"verde"`, `"rojo"`, `"empate"` o `null`.

## Decisiones por confirmar

- Tamaño del tablero: el enunciado no lo indica; se propone 8x8 (`TAM`).
- ~~Qué pasa si un Yoshi no tiene movimientos legales.~~ Decidido: no puede pasar en 8x8. La casilla con menos saltos es una esquina (2) y el rival solo puede bloquear uno, así que siempre queda al menos un movimiento (lo comprueba `test_siempre_hay_al_menos_un_movimiento`). No se maneja el caso.
- Empate: hay 21 puntos en juego (impar), así que no puede haber empate; `ganador` igual devuelve `"empate"` si los puntos son iguales.
- Python: `.python-version` fija 3.12 porque PyQt6 no compila en el intérprete free-threaded (`3.14t`); `uv` lo descarga si no está.

## Reparto sugerido

1. Reglas y estado inicial + pruebas (`tablero.py`, `movimientos.py`, `test_movimientos.py`).
2. Minimax + poda alfa-beta + niveles (`minimax.py`).
3. Función de utilidad heurística (`heuristica.py`).
4. Tablero React y animación (`vista/src/components/Tablero.jsx`).
5. Marcador, selector de nivel y ganador (`vista/src/components/`).
6. Controlador e integración pywebview (`controller.py`, `vista/src/api.js`, `main.py`).
7. Informe (heurística) (`informe/informe.tex`).
8. Pruebas finales y entrega.
