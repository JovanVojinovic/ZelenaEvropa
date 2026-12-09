import { useEffect, useState } from 'react'

// true tek kad je `aktivno` neprekidno tačno bar `ms` milisekundi.
// Tako kratko učitavanje (podaci stignu za djelić sekunde) ne bljesne porukom.
export function useKasnjenje(aktivno, ms) {
  const [proslo, setProslo] = useState(false)
  useEffect(() => {
    if (!aktivno) return undefined
    const tajmer = setTimeout(() => setProslo(true), ms)
    return () => {
      clearTimeout(tajmer)
      setProslo(false)
    }
  }, [aktivno, ms])
  return aktivno && proslo
}
