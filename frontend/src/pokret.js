// Pomoćno za animacije: poštovanje "smanji pokret" i "odbrojavanje" brojki
import { useEffect, useState } from 'react'

export function bezPokreta() {
  return typeof window !== 'undefined' && Boolean(window.matchMedia?.('(prefers-reduced-motion: reduce)').matches)
}

// Broj "odbroji" od nule do cilja (~600 ms, ease-out). Za novu vrijednost komponentu treba ponovo montirati (key).
export function useOdbrojavanje(cilj, trajanje = 600) {
  const odmah = cilj === null || cilj === undefined || bezPokreta()
  const [vrijednost, setVrijednost] = useState(odmah ? cilj : 0)

  useEffect(() => {
    if (odmah) return
    let okvir
    const pocetak = performance.now()
    const korak = (sad) => {
      const t = Math.min(1, (sad - pocetak) / trajanje)
      setVrijednost(cilj * (1 - Math.pow(1 - t, 3)))
      if (t < 1) okvir = requestAnimationFrame(korak)
    }
    okvir = requestAnimationFrame(korak)
    return () => cancelAnimationFrame(okvir)
  }, [cilj, trajanje, odmah])

  return odmah ? cilj : vrijednost
}
