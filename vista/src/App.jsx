import { useCallback, useEffect, useRef, useState } from 'react'
import Ganador from './components/Ganador.jsx'
import Marcador from './components/Marcador.jsx'
import SelectorNivel from './components/SelectorNivel.jsx'
import Tablero from './components/Tablero.jsx'
import './app.css'

const RETARDO_MAQUINA = 250

export default function App() {
  const [api, setApi] = useState(() => window.pywebview?.api)
  const [partida, setPartida] = useState(null)
  const [ocupado, setOcupado] = useState(false)
  const [error, setError] = useState('')
  const solicitudActiva = useRef(false)

  useEffect(() => {
    const conectar = () => setApi(window.pywebview?.api)
    window.addEventListener('pywebviewready', conectar)
    conectar()
    return () => window.removeEventListener('pywebviewready', conectar)
  }, [])

  const solicitar = useCallback(async (metodo, ...args) => {
    if (!api || solicitudActiva.current) return
    solicitudActiva.current = true
    setOcupado(true)
    setError('')
    try {
      const respuesta = await api[metodo](...args)
      if (respuesta?.error) throw new Error(respuesta.error)
      if (!respuesta?.puntos) throw new Error('El controlador no devolvió el estado de la partida.')
      setPartida(respuesta)
    } catch (fallo) {
      setError(fallo.message || 'No se pudo completar la jugada.')
    } finally {
      solicitudActiva.current = false
      setOcupado(false)
    }
  }, [api])

  const turnoMaquina = Boolean(partida && !partida.terminado && partida.turno === 'verde')

  useEffect(() => {
    if (!api || !turnoMaquina || error || ocupado) return
    const temporizador = window.setTimeout(() => solicitar('turno_maquina'), RETARDO_MAQUINA)
    return () => window.clearTimeout(temporizador)
  }, [api, error, ocupado, partida, solicitar, turnoMaquina])

  return (
    <main>
      <h1>Yoshi's battle</h1>
      {error && (
        <div>
          <p role="alert">{error}</p>
          {turnoMaquina && <button onClick={() => setError('')}>Reintentar turno</button>}
        </div>
      )}
      {!partida ? (
        <>
          {!api && <p role="status">Esperando conexión con el juego…</p>}
          <SelectorNivel elegirNivel={nivel => solicitar('nuevo_juego', nivel)} deshabilitado={!api || ocupado} />
        </>
      ) : (
        <>
          <Marcador puntos={partida.puntos} turno={partida.turno} terminado={partida.terminado} />
          <Tablero
            partida={partida}
            onMover={(f, c) => solicitar('mover_humano', f, c)}
            bloqueado={ocupado || turnoMaquina || partida.terminado}
            pensando={ocupado && turnoMaquina}
          />
          {partida.terminado && (
            <Ganador ganador={partida.ganador} nuevaPartida={() => {
              setError('')
              setPartida(null)
            }} />
          )}
        </>
      )}
    </main>
  )
}
