const NIVELES = [
  ['principiante', 'Principiante'],
  ['intermedio', 'Intermedio'],
  ['experto', 'Experto'],
]

export default function SelectorNivel({ elegirNivel, deshabilitado }) {
  return (
    <section aria-labelledby="titulo-nivel">
      <h2 id="titulo-nivel">Elige la dificultad</h2>
      <div className="niveles">
        {NIVELES.map(([nivel, etiqueta]) => (
          <button key={nivel} disabled={deshabilitado} onClick={() => elegirNivel(nivel)}>
            {etiqueta}
          </button>
        ))}
      </div>
    </section>
  )
}
