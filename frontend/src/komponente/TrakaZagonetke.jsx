// Traka zagonetke na dnu stranice sa mapom, dok je igra u toku (dnevna ili „Vježbaj"):
// trenutni trag (skraćen, klik ga otvara), listići, „Odgovara X od 41", pogađanje i „← Nazad na zagonetku".
// Stoji u toku stranice ispod mape (ne preko nje), pa ne prekriva legendu, tabelu ni dugmad mape;
// na telefonu se lijepi za dno ekrana i može se skupiti.
import { useState } from 'react'
import { bezPokreta } from '../pokret'
import { Link } from 'react-router-dom'
import { ChevronDown, ChevronUp, Puzzle } from 'lucide-react'
import { procitajZagonetku } from '../lib/lokalno'
import { useDrzaveZagonetke, useIgra } from '../useIgra'
import { DNEVNA, VJEZBA, brojDanasnje, formatirajKm, uToku } from '../zagonetka.js'
import PoljePogadjanja from './PoljePogadjanja'
import { Listici, Odgovara, Strelica } from './DijeloviZagonetke'

const TRAJANJE_SLAVLJA_MS = 1100 // let (0,6 s) + ~0,5 s: „Pogođeno!" se pojavi dok listovi još padaju

// Koja igra je u toku (posljednja igrana); jučerašnja dnevna se još može završiti, starija ne
function igraUToku() {
  const z = procitajZagonetku()
  const igra = z[z.aktivna]
  if (!uToku(igra)) return null
  if (z.aktivna === DNEVNA && igra.broj < brojDanasnje() - 1) return null
  return z.aktivna
}

function Traka({ vrsta, naPogodak }) {
  const { zapis, zauzeto, greska, pogadjaj } = useIgra(vrsta, { samoSacuvana: true })
  const drzave = useDrzaveZagonetke()
  const [otvorenTrag, setOtvorenTrag] = useState(false)
  // Na telefonu traka počinje skupljena (inače bi prekrila veliki dio mape); otvara se dugmetom
  const [skupljeno, setSkupljeno] = useState(() => Boolean(window.matchMedia?.('(max-width: 900px)').matches))
  const [posljednji, setPosljednji] = useState(null)
  // Posle pogotka mapa prvo leti do države i slavi (~1,5 s), pa traka tek onda pokaže da je pogođeno
  const [slavi, setSlavi] = useState(false)

  const s = zapis?.stanje
  if (!s) return null
  const trag = s.tragovi[s.tragovi.length - 1]
  const nazad = vrsta === VJEZBA ? '/zagonetka?rezim=vjezba' : '/zagonetka'
  const naPokusaj = async (iso3) => {
    const odgovor = await pogadjaj(iso3)
    setPosljednji(odgovor)
    setOtvorenTrag(false)
    if (odgovor?.tacno) {
      naPogodak?.(iso3)
      if (!bezPokreta()) {
        setSlavi(true)
        setTimeout(() => setSlavi(false), TRAJANJE_SLAVLJA_MS)
      }
    }
  }

  return (
    <section className={`traka-zagonetke kartica${skupljeno ? ' skupljeno' : ''}`} aria-label="Zagonetka u toku">
      <div className="traka-vrh">
        <span className="traka-naziv">
          <Puzzle size={16} strokeWidth={2} aria-hidden="true" />
          {vrsta === VJEZBA ? 'Vježba' : `Zagonetka #${s.broj}`}
        </span>
        <Listici broj={s.listici} najvise={s.najvise_listica} mali />
        {!s.kraj && <Odgovara broj={s.odgovara} ukupno={s.ukupno_drzava} />}
        <Link className="dugme-link mali traka-nazad" to={nazad}>← Nazad na zagonetku</Link>
        <button type="button" className="dugme-ikona traka-skupi" onClick={() => setSkupljeno(!skupljeno)}
          aria-expanded={!skupljeno} aria-label={skupljeno ? 'Prikaži zagonetku' : 'Skupi zagonetku'}>
          {skupljeno ? <ChevronUp size={18} strokeWidth={2} /> : <ChevronDown size={18} strokeWidth={2} />}
        </button>
      </div>
      {!skupljeno && (
        s.kraj && !slavi ? (
          <p className="traka-kraj">
            {s.pogodjeno ? 'Pogođeno! ' : 'Igra je završena. '}
            <Link to={nazad}>Pogledaj rješenje i šta si naučio →</Link>
          </p>
        ) : (
          <div className="traka-tijelo">
            <button type="button" className={`traka-trag${otvorenTrag ? ' otvoren' : ''}`}
              onClick={() => setOtvorenTrag(!otvorenTrag)} aria-expanded={otvorenTrag}
              title={otvorenTrag ? 'Skrati trag' : 'Prikaži cijeli trag'}>
              <span className="traka-trag-tekst"><b>Trag {trag.redni}:</b> {trag.tekst}</span>
            </button>
            <PoljePogadjanja drzave={drzave} pogadjane={zapis.pokusaji.map((p) => p.iso3)} naPokusaj={naPokusaj}
              onemoguceno={zauzeto || slavi} kompaktno />
          </div>
        )
      )}
      {!skupljeno && !s.kraj && posljednji && !posljednji.tacno && (
        <p className="traka-pokusaj" role="status">
          Nije {posljednji.naziv} · <Strelica stepeni={posljednji.smjer_stepeni ?? 0} velicina={14} />{' '}
          {formatirajKm(posljednji.km ?? 0)}, na {posljednji.smjer}. Otkriven je novi trag.
        </p>
      )}
      {greska && <p className="poruka poruka-greska" role="alert">{greska}</p>}
    </section>
  )
}

// naPogodak(iso3): stranica sa mapom leti do pogođene države i slavi (obris i listići)
export default function TrakaZagonetke({ naPogodak }) {
  const [vrsta] = useState(igraUToku)
  return vrsta ? <Traka vrsta={vrsta} naPogodak={naPogodak} /> : null
}
