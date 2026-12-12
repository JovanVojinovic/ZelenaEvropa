// Igra zagonetke (dnevna ili „Vježbaj"): stanje sa servera + zapis u pregledaču (ze_v1).
// Isti hook koriste stranica /zagonetka i traka na mapi, pa se napredak ne gubi između stranica ni pri osvježavanju.
// Server ne pamti ništa: svaki zahtjev nosi otkrivene tragove, pogrešne pokušaje i broj pomoći (vidi docs/napredak.md).
import { useCallback, useEffect, useRef, useState } from 'react'
import { posalji, preuzmi } from './api'
import { procitajIzabranuDrzavu, procitajZagonetku, sacuvajZagonetku } from './lib/lokalno'
import {
  DNEVNA, VJEZBA, brojDanasnje, istiDanNaServeru, novaIgra, posleStanja, poslePokusaja, smijeTrazitiNoviDan,
  upisiUIstoriju, uToku, zahtjevIgre, zapisZaPrikaz,
} from './zagonetka.js'

const PORUKA_GRESKE = 'Zagonetka trenutno nije dostupna. Pokušaj ponovo za koji minut.'

// samoSacuvana: ne traži ništa od servera pri otvaranju (traka na mapi prikazuje sačuvano stanje)
// Na stranici /zagonetka se dnevna igra iz prošlog dana ne prikazuje (zapisZaPrikaz), a `potvrdjeno` kaže da je
// stanje stiglo od servera u ovoj posjeti (tek tada se prikazuje odbrojavanje).
export function useIgra(vrsta, { samoSacuvana = false } = {}) {
  const [zapis, setZapis] = useState(() => {
    const sacuvana = procitajZagonetku()[vrsta]
    return samoSacuvana ? sacuvana : zapisZaPrikaz(sacuvana, vrsta, brojDanasnje())
  })
  const [zauzeto, setZauzeto] = useState(false)
  const [greska, setGreska] = useState(null)
  const [potvrdjeno, setPotvrdjeno] = useState(false)
  const zapisRef = useRef(zapis)
  const noviDanTrazenZa = useRef(null)

  // Poziva se samo sa odgovorom servera
  const sacuvaj = useCallback((novi) => {
    zapisRef.current = novi
    setZapis(novi)
    setPotvrdjeno(true)
    const izmjene = { [vrsta]: novi, aktivna: vrsta }
    if (vrsta === DNEVNA && novi.stanje?.kraj) {
      izmjene.istorija = upisiUIstoriju(procitajZagonetku().istorija, novi.stanje)
    }
    sacuvajZagonetku(izmjene)
  }, [vrsta])

  const ucitaj = useCallback(async (z) => {
    setZauzeto(true)
    setGreska(null)
    try {
      const stanje = await posalji('/api/zagonetka/stanje', zahtjevIgre(z))
      sacuvaj(posleStanja(z, stanje))
    } catch (e) {
      // Sačuvana igra koju server više ne prihvata (npr. preksinoćnja): počinje današnja
      if (vrsta === DNEVNA && (e.status === 410 || e.status === 422) && z.otkriveni.length) {
        const nova = novaIgra({ ref: procitajIzabranuDrzavu() })
        try {
          sacuvaj(posleStanja(nova, await posalji('/api/zagonetka/stanje', zahtjevIgre({ ...nova, broj: null }))))
        } catch {
          setGreska(PORUKA_GRESKE)
        }
      } else {
        setGreska(PORUKA_GRESKE)
      }
    } finally {
      setZauzeto(false)
    }
  }, [sacuvaj, vrsta])

  const novaVjezba = useCallback(async () => {
    setZauzeto(true)
    setGreska(null)
    try {
      const { vjezba } = await posalji('/api/zagonetka/vjezba')
      const z = novaIgra({ vjezba, ref: procitajIzabranuDrzavu() })
      sacuvaj(posleStanja(z, await posalji('/api/zagonetka/stanje', zahtjevIgre(z))))
    } catch {
      setGreska(PORUKA_GRESKE)
    } finally {
      setZauzeto(false)
    }
  }, [sacuvaj])

  // Otvaranje: nastavlja se sačuvana igra (današnja ili vježba), inače počinje nova
  useEffect(() => {
    if (samoSacuvana) return
    const sacuvana = zapisRef.current
    if (vrsta === VJEZBA) {
      if (sacuvana) ucitaj(sacuvana)
      else novaVjezba()
      return
    }
    if (sacuvana && sacuvana.broj === brojDanasnje()) ucitaj(sacuvana)
    else ucitaj({ ...novaIgra({ ref: procitajIzabranuDrzavu() }), broj: null })
  }, [vrsta, samoSacuvana, ucitaj, novaVjezba])

  // Vraća odgovor servera ({ tacno, km, smjer, … }) ili null kad nije uspjelo
  const pogadjaj = useCallback(async (iso3) => {
    const z = zapisRef.current
    if (!z?.stanje || z.stanje.kraj) return null
    setZauzeto(true)
    setGreska(null)
    try {
      const odgovor = await posalji('/api/zagonetka/pokusaj', { ...zahtjevIgre(z), pokusaj: iso3 })
      sacuvaj(poslePokusaja(z, odgovor))
      return odgovor
    } catch (e) {
      if (e.status === 409) await ucitaj(z) // već pogađano ili igra gotova (npr. u drugoj kartici pregledača)
      else setGreska(PORUKA_GRESKE)
      return null
    } finally {
      setZauzeto(false)
    }
  }, [sacuvaj, ucitaj])

  const pomoc = useCallback(() => {
    const z = zapisRef.current
    if (!z?.stanje?.pomoc_dozvoljena) return
    ucitaj({ ...z, pomoci: z.pomoci + 1 })
  }, [ucitaj])

  // Odbrojavanje do sljedeće dnevne zagonetke je isteklo: današnje stanje se traži od servera (bez ponovnog
  // učitavanja stranice), najviše jednom za isto vrijeme. Ako server i dalje šalje istu zagonetku (sat pregledača
  // žuri), igra se nastavlja; inače počinje nova, a prošla ostaje u statistici.
  const noviDan = useCallback(async () => {
    const z = zapisRef.current
    const cilj = z?.stanje?.sljedeca
    if (vrsta !== DNEVNA || !smijeTrazitiNoviDan(cilj, noviDanTrazenZa.current)) return
    noviDanTrazenZa.current = cilj
    setPotvrdjeno(false)
    setZapis(null)
    setZauzeto(true)
    setGreska(null)
    const nova = novaIgra({ ref: procitajIzabranuDrzavu() })
    try {
      const stanje = await posalji('/api/zagonetka/stanje', zahtjevIgre({ ...nova, broj: null }))
      if (istiDanNaServeru(z, stanje)) {
        setZapis(z)
        setPotvrdjeno(true)
      } else {
        sacuvaj(posleStanja(nova, stanje))
      }
    } catch {
      setGreska(PORUKA_GRESKE)
    } finally {
      setZauzeto(false)
    }
  }, [sacuvaj, vrsta])

  return { zapis, zauzeto, greska, potvrdjeno, pogadjaj, pomoc, novaVjezba, noviDan }
}

// Naše 41 države (iso3, naziv) za polje za pogađanje
export function useDrzaveZagonetke() {
  const [drzave, setDrzave] = useState([])
  useEffect(() => {
    preuzmi('/api/drzave').then((l) => setDrzave(l.map((d) => ({ iso3: d.iso3, naziv: d.naziv })))).catch(() => {})
  }, [])
  return drzave
}

// Koja igra je u toku na stranici sa mapom (posljednja igrana); jučerašnja dnevna se još može završiti, starija ne
export function igraUToku() {
  const z = procitajZagonetku()
  const igra = z[z.aktivna]
  if (!uToku(igra)) return null
  if (z.aktivna === DNEVNA && igra.broj < brojDanasnje() - 1) return null
  return z.aktivna
}
