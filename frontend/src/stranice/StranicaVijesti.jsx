import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Info, Newspaper } from 'lucide-react'
import { preuzmi } from '../api'
import Pojava from '../komponente/Pojava'
import { KarticaVijesti } from '../komponente/Vijesti'
import { NAPOMENA_VIJESTI } from '../lib/vijesti'
import { procitajMjesto } from '../lib/lokalno'

const NA_STRANICI = 30
const SVE = 'sve'
const NASLOVI_GRUPA = { crna_gora: 'Crna Gora', zapadni_balkan: 'Ostatak Zapadnog Balkana', evropa: 'Evropa' }

const poAzbuci = (a, b) => a.naziv.localeCompare(b.naziv, 'sr-Latn')

// Uzastopne vijesti iste grupe (Crna Gora → Zapadni Balkan → Evropa) idu pod isti naslov
function poGrupama(vijesti) {
  const grupe = []
  for (const v of vijesti) {
    const posljednja = grupe[grupe.length - 1]
    if (posljednja?.grupa === v.grupa) posljednja.vijesti.push(v)
    else grupe.push({ grupa: v.grupa, vijesti: [v] })
  }
  return grupe
}

function vrijemeAzuriranja(iso) {
  return new Date(iso).toLocaleString('sr-Latn-ME', { day: 'numeric', month: 'numeric', hour: '2-digit', minute: '2-digit' })
}

function Kostur() {
  return (
    <div className="vijesti-mreza" aria-hidden="true">
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <div key={i} className="kartica vijest-kartica">
          <span className="skeleton skeleton-red" style={{ width: '50%' }} />
          <span className="skeleton skeleton-naslov" />
          <span className="skeleton skeleton-red" />
          <span className="skeleton skeleton-red" style={{ width: '80%' }} />
        </div>
      ))}
    </div>
  )
}

export default function StranicaVijesti() {
  const [parametri, setParametri] = useSearchParams()
  const [drzave, setDrzave] = useState([])
  const [izvori, setIzvori] = useState([])
  // Učitane vijesti pamte filter za koji su stigle, pa se pri promjeni filtera stare ne prikazuju
  const [stanje, setStanje] = useState({ filter: null, vijesti: [], meta: null, greska: false })
  const [ucitavaJos, setUcitavaJos] = useState(false)
  const [sporo, setSporo] = useState(false)

  // Filter: iz adrese (?drzava=MNE ili ?drzava=sve), inače država izabrana u „Moj dan" (pregledač)
  const izAdrese = parametri.get('drzava')
  const filter = izAdrese ? (izAdrese.toLowerCase() === SVE ? SVE : izAdrese.toUpperCase()) : procitajMjesto().drzava
  const nazivi = useMemo(() => Object.fromEntries(drzave.map((d) => [d.iso3, d.naziv])), [drzave])

  useEffect(() => {
    const tajmer = setTimeout(() => setSporo(true), 4000)
    return () => clearTimeout(tajmer)
  }, [])

  useEffect(() => {
    preuzmi('/api/drzave').then((l) => setDrzave([...l].sort(poAzbuci))).catch(() => {})
    preuzmi('/api/vijesti/izvori').then(setIzvori).catch(() => {})
  }, [])

  useEffect(() => {
    let aktivno = true
    const upit = new URLSearchParams({ limit: NA_STRANICI })
    if (filter !== SVE) upit.set('drzava', filter)
    preuzmi(`/api/vijesti?${upit}`)
      .then((d) => aktivno && setStanje({ filter, vijesti: d.vijesti, meta: d, greska: false }))
      // 404 = nepoznata država u adresi (npr. ?drzava=XYZ); ostalo = server ne odgovara
      .catch((e) => aktivno && setStanje({ filter, vijesti: [], meta: null, greska: e.message === 'Greška 404' ? 'nepoznata' : 'server' }))
    return () => {
      aktivno = false
    }
  }, [filter])

  const tekuce = stanje.filter === filter ? stanje : null
  const meta = tekuce?.meta
  const vijesti = tekuce?.vijesti ?? []
  const sveDrzave = filter === SVE
  const nazivFiltera = sveDrzave ? null : (meta?.naziv_drzave ?? nazivi[filter] ?? filter)

  const izaberi = (vrijednost) => setParametri({ drzava: vrijednost })

  function ucitajJos() {
    setUcitavaJos(true)
    const upit = new URLSearchParams({ limit: NA_STRANICI, offset: vijesti.length })
    if (!sveDrzave) upit.set('drzava', filter)
    preuzmi(`/api/vijesti?${upit}`)
      .then((d) => setStanje((s) => (s.filter === filter ? { ...s, vijesti: [...s.vijesti, ...d.vijesti], meta: d } : s)))
      .catch(() => {})
      .finally(() => setUcitavaJos(false))
  }

  return (
    <section className="stranica-vijesti">
      <Pojava className="naslov-stranice">
        <div className="natpis">Vijesti</div>
        <h1>Vijesti o Zelenoj agendi</h1>
        <p className="podnaslov">
          Naslovi i kratki opisi iz Crne Gore, regiona i Evrope, o energiji, klimi, vazduhu i otpadu, sa linkom ka
          izvornom članku.
        </p>
      </Pojava>

      <Pojava className="kartica vijesti-filter">
        <label className="polje">
          <span>Država</span>
          <select value={sveDrzave ? SVE : filter} onChange={(e) => izaberi(e.target.value)}>
            <option value={SVE}>Sve države</option>
            {drzave.length === 0 && !sveDrzave && <option value={filter}>{nazivFiltera}</option>}
            {drzave.map((d) => (
              <option key={d.iso3} value={d.iso3}>{d.naziv}</option>
            ))}
          </select>
        </label>
        {meta && meta.ukupno > 0 && (
          <p className="sporedno vijesti-broj" role="status">
            Prikazano {vijesti.length} od {meta.ukupno} · posljednjih 60 dana
          </p>
        )}
      </Pojava>

      {sporo && !tekuce && (
        <p className="poruka" role="status">Server se pokreće, prvo učitavanje može trajati do jednog minuta…</p>
      )}
      {!tekuce && <Kostur />}
      {tekuce?.greska === 'server' && (
        <div className="kartica blok-greska" role="alert">Vijesti trenutno nisu dostupne. Pokušaj ponovo za nekoliko minuta.</div>
      )}
      {tekuce?.greska === 'nepoznata' && (
        <div className="kartica vijesti-prazno" role="alert">
          <p>Nepoznata država u adresi stranice.</p>
          <button type="button" className="dugme dugme-glavno" onClick={() => izaberi(SVE)}>Prikaži sve države</button>
        </div>
      )}

      {meta && meta.ukupno === 0 && (
        <div className="kartica vijesti-prazno">
          <span className="prazan-ikona" aria-hidden="true"><Newspaper size={22} strokeWidth={2} /></span>
          <p>
            {sveDrzave
              ? 'Trenutno nema vijesti. Vijesti se preuzimaju nekoliko puta dnevno.'
              : `Za državu ${nazivFiltera} nema vijesti u posljednjih 60 dana. Vijesti se označavaju po državi prema tome da li je pominju u naslovu ili opisu.`}
          </p>
          {!sveDrzave && (
            <button type="button" className="dugme dugme-glavno" onClick={() => izaberi(SVE)}>Prikaži sve države</button>
          )}
        </div>
      )}

      {vijesti.length > 0 && (sveDrzave
        ? poGrupama(vijesti).map((g, i) => (
          <section key={`${g.grupa}-${i}`} className="vijesti-grupa" aria-label={NASLOVI_GRUPA[g.grupa]}>
            <h2>{NASLOVI_GRUPA[g.grupa]}</h2>
            <div className="vijesti-mreza">
              {g.vijesti.map((v) => <KarticaVijesti key={v.id} vijest={v} nazivi={nazivi} />)}
            </div>
          </section>
        ))
        : (
          <div className="vijesti-mreza">
            {vijesti.map((v) => <KarticaVijesti key={v.id} vijest={v} />)}
          </div>
        ))}

      {meta && vijesti.length < meta.ukupno && (
        <div className="vijesti-jos">
          <button type="button" className="dugme dugme-obrubljeno" onClick={ucitajJos} disabled={ucitavaJos}>
            {ucitavaJos ? 'Učitava se…' : 'Prikaži još'}
          </button>
        </div>
      )}

      <div className="kartica vijesti-napomena">
        <p className="napomena-info">
          <Info size={16} strokeWidth={2} aria-hidden="true" />
          <span>{meta?.napomena ?? NAPOMENA_VIJESTI}</span>
        </p>
        {izvori.length > 0 && (
          <p className="izvor">
            Izvori (RSS):{' '}
            {izvori.map((iz, i) => (
              <span key={iz.naziv}>
                {i > 0 && ' · '}
                <a href={iz.sajt} target="_blank" rel="noopener noreferrer">{iz.naziv}</a>
              </span>
            ))}
            . Država se određuje automatski, po ključnim riječima u naslovu i opisu, pa oznaka nije uvijek tačna.
            {meta?.azurirano && <> Ažurirano {vrijemeAzuriranja(meta.azurirano)}.</>}
          </p>
        )}
      </div>
    </section>
  )
}
