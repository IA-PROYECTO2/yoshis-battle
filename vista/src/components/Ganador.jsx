const RESULTADOS = {
  verde: 'Ganó la máquina',
  rojo: '¡Ganaste!',
  empate: 'Empate',
}

export default function Ganador({ ganador, nuevaPartida }) {
  return (
    <section aria-labelledby="resultado">
      <h2 id="resultado" role="status">{RESULTADOS[ganador]}</h2>
      <button onClick={nuevaPartida}>Nueva partida</button>
    </section>
  )
}
