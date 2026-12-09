export default function Tablero({ partida, onMover, bloqueado, pensando }) {
  const monedas = new Map(partida.monedas.map(({ pos, valor }) => [pos.join(','), valor]))
  const destinos = new Set(partida.movimientos.map(pos => pos.join(',')))

  return (
    <>
      <div className="tablero" role="group" aria-label="Tablero de juego">
        {Array.from({ length: 64 }, (_, indice) => {
          const fila = Math.floor(indice / 8)
          const columna = indice % 8
          const clave = `${fila},${columna}`
          const jugador = partida.verde.join(',') === clave ? 'verde'
            : partida.rojo.join(',') === clave ? 'rojo' : ''
          const moneda = monedas.get(clave)
          const legal = !bloqueado && destinos.has(clave)
          const descripcion = jugador || (moneda ? `moneda de ${moneda} puntos` : 'vacía')
          return (
            <button
              key={clave}
              className={`casilla ${(fila + columna) % 2 ? 'oscura' : 'clara'} ${legal ? 'valida' : ''}`}
              aria-label={`Fila ${fila + 1}, columna ${columna + 1}, ${descripcion}`}
              disabled={!legal}
              onClick={() => onMover(fila, columna)}
            >
              {moneda && <span className={`moneda moneda-${moneda}`}>{moneda}</span>}
            </button>
          )
        })}
        {['verde', 'rojo'].map(color => (
          <div
            key={color}
            className={`yoshi ${color}`}
            aria-hidden="true"
            style={{ top: `${partida[color][0] * 12.5}%`, left: `${partida[color][1] * 12.5}%` }}
          >
            {color === 'verde' ? 'M' : 'T'}
          </div>
        ))}
      </div>
      {pensando && <p role="status">La máquina está pensando…</p>}
    </>
  )
}
