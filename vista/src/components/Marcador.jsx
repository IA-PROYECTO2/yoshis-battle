export default function Marcador({ puntos, turno, terminado }) {
  return (
    <section aria-label="Marcador" aria-live="polite" className="marcador">
      <span className="puntos-verde">Máquina (verde) <strong>{puntos.verde}</strong></span>
      <span className="puntos-rojo">Tú (rojo) <strong>{puntos.rojo}</strong></span>
      <span>{terminado ? 'Partida terminada' : turno === 'verde' ? 'Turno de la máquina' : 'Tu turno'}</span>
    </section>
  )
}
