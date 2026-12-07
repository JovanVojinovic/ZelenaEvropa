import { useEffect, useState } from 'react'
import { preuzmi } from '../api'
import { formatirajBroj, formatirajProcenat } from '../formati'
import { STATUSI } from '../tekstovi'
import GrafikTrenda from './GrafikTrenda'

const NAJVISE_ZA_POREDJENJE = 2

function Poredjenje({ stavka }) {
  if (stavka.pokazatelj.zbirni || stavka.razlika_posto === null || !stavka.prosjek_eu) return null
  const iznos = formatirajProcenat(Math.abs(stavka.razlika_posto)).replace('+', '')
  const tekst = stavka.razlika_posto === 0
    ? 'jednako prosjeku EU'
    : `${iznos} ${stavka.iznad_prosjeka ? 'iznad' : 'ispod'} prosjeka EU`
  const ocjena = stavka.bolje_od_prosjeka === null ? '' : stavka.bolje_od_prosjeka ? 'bolje' : 'lošije'
  return (
    <span className={`ocjena ${ocjena === 'bolje' ? 'dobro' : ocjena === 'lošije' ? 'lose' : ''}`}>
      {tekst}
      {ocjena && <> · <strong>{ocjena === 'bolje' ? '✓ bolje' : '✗ lošije'}</strong></>}
    </span>
  )
}

export default function PanelDrzave({ iso3, pokazatelj, naZatvori }) {
  const [panel, setPanel] = useState(null)
  const [sveDrzave, setSveDrzave] = useState([])
  // null = grafik prati pokazatelj izabran na mapi; korisnik može izabrati drugi
  const [izborGrafika, setPokazateljGrafika] = useState(null)
  const pokazateljGrafika = izborGrafika ?? pokazatelj
  const [zaPoredjenje, setZaPoredjenje] = useState([])
  const [serije, setSerije] = useState([])
  const [prosjekEu, setProsjekEu] = useState(null)
  const [greska, setGreska] = useState(null)

  useEffect(() => {
    preuzmi('/api/drzave').then(setSveDrzave).catch(() => {})
  }, [])

  // Panel se ponovo montira za svaku državu (key u roditelju), pa ne treba resetovati stanje
  useEffect(() => {
    preuzmi(`/api/drzave/${iso3}`).then(setPanel).catch(() => setGreska('Podaci o državi nisu dostupni.'))
  }, [iso3])

  // Grafik: izabrana država + države za poređenje + prosjek EU (isti endpoint za sve)
  useEffect(() => {
    if (!pokazateljGrafika) return
    const kodovi = [iso3, ...zaPoredjenje]
    Promise.all(kodovi.map((k) => preuzmi(`/api/drzave/${k}/trend/${pokazateljGrafika}`)))
      .then(setSerije)
      .catch(() => setSerije([]))
    preuzmi(`/api/drzave/EU27/trend/${pokazateljGrafika}`).then(setProsjekEu).catch(() => setProsjekEu(null))
  }, [iso3, zaPoredjenje, pokazateljGrafika])

  if (greska) return <div className="panel"><p className="greska">{greska}</p></div>
  if (!panel) return <div className="panel"><p>Učitavam...</p></div>

  const { drzava, pokazatelji } = panel
  const status = STATUSI[drzava.status]
  const glavni = pokazatelji.filter((s) => s.pokazatelj.na_mapi)
  const ostali = pokazatelji.filter((s) => !s.pokazatelj.na_mapi)
  const metaGrafika = pokazatelji.find((s) => s.pokazatelj.kod === pokazateljGrafika)?.pokazatelj
  const ponuda = sveDrzave.filter((d) => d.iso3 !== iso3 && !zaPoredjenje.includes(d.iso3))

  const redPokazatelja = (s) => (
    <li key={s.pokazatelj.kod} className="red-pokazatelja">
      <div className="red-vrh">
        <span>{s.pokazatelj.naziv}</span>
        <strong>{formatirajBroj(s.vrijednost, s.pokazatelj.jedinica)}</strong>
      </div>
      <div className="red-dno">
        {s.godina && <span>{s.godina}</span>}
        <Poredjenje stavka={s} />
        {s.rang && <span>rang {s.rang} od {s.broj_drzava}</span>}
      </div>
    </li>
  )

  return (
    <div className="panel">
      <div className="panel-zaglavlje">
        <h2>{drzava.naziv}</h2>
        <button className="zatvori" onClick={naZatvori} aria-label="Zatvori panel">×</button>
      </div>

      {status && (
        <div className="status">
          <span className={`oznaka-statusa ${drzava.status}`}>{status.naziv}</span>
          <p>{status.tekst}</p>
        </div>
      )}

      <h3>Ključne brojke</h3>
      <ul className="lista-pokazatelja">{glavni.map(redPokazatelja)}</ul>

      <h3>Trend kroz godine</h3>
      <label className="polje">
        Pokazatelj:{' '}
        <select value={pokazateljGrafika ?? ''} onChange={(e) => setPokazateljGrafika(e.target.value)}>
          {pokazatelji.map((s) => (
            <option key={s.pokazatelj.kod} value={s.pokazatelj.kod}>{s.pokazatelj.naziv}</option>
          ))}
        </select>
      </label>
      {metaGrafika && (
        <GrafikTrenda
          pokazatelj={metaGrafika}
          serije={serije}
          prosjekEu={metaGrafika.zbirni ? null : prosjekEu}
        />
      )}

      <div className="poredjenje">
        {zaPoredjenje.map((k) => (
          <button key={k} className="cip" onClick={() => setZaPoredjenje(zaPoredjenje.filter((x) => x !== k))}>
            {sveDrzave.find((d) => d.iso3 === k)?.naziv ?? k} ×
          </button>
        ))}
        {zaPoredjenje.length < NAJVISE_ZA_POREDJENJE && (
          <select
            value=""
            onChange={(e) => e.target.value && setZaPoredjenje([...zaPoredjenje, e.target.value])}
            aria-label="Dodaj državu za poređenje"
          >
            <option value="">+ dodaj državu za poređenje</option>
            {ponuda.map((d) => <option key={d.iso3} value={d.iso3}>{d.naziv}</option>)}
          </select>
        )}
      </div>
      {metaGrafika && <p className="izvor">Izvor: {metaGrafika.izvor}. {metaGrafika.opis}</p>}

      <details className="ostali">
        <summary>Ostali pokazatelji</summary>
        <ul className="lista-pokazatelja">{ostali.map(redPokazatelja)}</ul>
        <p className="izvor">
          Prosjek EU je agregat EU27 iz istog izvora, za istu godinu kao vrijednost države
          (ili najbližu raniju). Rang: 1 = najbolja među državama sa podatkom.
        </p>
      </details>
    </div>
  )
}
