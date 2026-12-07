import { useEffect, useState } from 'react'
import { Check, Plus, X } from 'lucide-react'
import { preuzmi } from '../api'
import { useOdbrojavanje } from '../pokret'
import { decimaleZa, formatirajBroj, formatirajProcenat } from '../formati'
import { STATUSI } from '../tekstovi'
import GrafikTrenda from './GrafikTrenda'
import PutDo2030 from './PutDo2030'
import VremenskaMasina from './VremenskaMasina'

const NAJVISE_ZA_POREDJENJE = 2

// "23,4 % ispod prosjeka EU", uz ikonicu i riječ bolje/lošije (ne samo bojom)
function Poredjenje({ stavka, kratko = false }) {
  if (stavka.pokazatelj.zbirni || stavka.razlika_posto === null || !stavka.prosjek_eu) return null
  const iznos = formatirajProcenat(Math.abs(stavka.razlika_posto)).replace('+', '')
  const tekst = stavka.razlika_posto === 0
    ? 'jednako prosjeku EU'
    : `${iznos} ${stavka.iznad_prosjeka ? 'iznad' : 'ispod'}${kratko ? '' : ' prosjeka EU'}`
  const bolje = stavka.bolje_od_prosjeka
  return (
    <span className={`ocjena ${bolje === true ? 'bolje' : bolje === false ? 'losije' : ''}`}>
      {tekst}
      {bolje !== null && (
        <span className="ocjena-oznaka">
          {bolje
            ? <Check size={14} strokeWidth={2.5} aria-hidden="true" />
            : <X size={14} strokeWidth={2.5} aria-hidden="true" />}
          {bolje ? 'bolje' : 'lošije'}
        </span>
      )}
    </span>
  )
}

// Glavna brojka za pokazatelj izabran na mapi; broj "odbroji" do vrijednosti
function GlavnaBrojka({ stavka }) {
  const cilj = stavka.vrijednost
  const decimale = cilj === null ? 0 : decimaleZa(cilj)
  const prikaz = useOdbrojavanje(cilj)
  return (
    <div className="glavna-brojka">
      <div className="sporedno">
        {stavka.pokazatelj.naziv}{stavka.godina ? ` · ${stavka.godina}.` : ''}
      </div>
      {cilj === null ? (
        <div className="nema-podatka">nema podatka</div>
      ) : (
        <div className="velika-brojka">
          <span className="broj">{formatirajBroj(prikaz, '', decimale)}</span>
          <span className="jedinica">{stavka.pokazatelj.jedinica}</span>
        </div>
      )}
      {cilj !== null && !stavka.pokazatelj.zbirni && (
        <div className="podkartice">
          <div className="podkartica">
            <small>vs. prosjek EU</small>
            {stavka.prosjek_eu
              ? <Poredjenje stavka={stavka} kratko />
              : <span className="sporedno">nema prosjeka EU</span>}
          </div>
          <div className="podkartica">
            <small>rang među {stavka.broj_drzava} država</small>
            <b>{stavka.rang ? `${stavka.rang}.` : '–'}</b>
          </div>
        </div>
      )}
    </div>
  )
}

function PanelSkeleton() {
  return (
    <div className="kartica panel" aria-busy="true" aria-label="Učitavam podatke o državi">
      <span className="skeleton skeleton-red" style={{ width: '30%' }} />
      <span className="skeleton skeleton-naslov" />
      <span className="skeleton skeleton-red" style={{ width: '50%' }} />
      <span className="skeleton skeleton-brojka" />
      <div className="podkartice">
        <span className="skeleton skeleton-blok" />
        <span className="skeleton skeleton-blok" />
      </div>
      <span className="skeleton skeleton-grafik" />
    </div>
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
    preuzmi(`/api/drzave/${iso3}`).then(setPanel).catch(() => setGreska('Podaci o državi trenutno nisu dostupni.'))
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

  if (greska) {
    return (
      <div className="kartica panel">
        <p className="poruka poruka-greska" role="alert">{greska}</p>
      </div>
    )
  }
  if (!panel) return <PanelSkeleton />

  const { drzava, pokazatelji } = panel
  const status = STATUSI[drzava.status]
  const glavni = pokazatelji.filter((s) => s.pokazatelj.na_mapi)
  const ostali = pokazatelji.filter((s) => !s.pokazatelj.na_mapi)
  const izabrani = pokazatelji.find((s) => s.pokazatelj.kod === pokazatelj) ?? glavni[0]
  const metaGrafika = pokazatelji.find((s) => s.pokazatelj.kod === pokazateljGrafika)?.pokazatelj
  const ponuda = sveDrzave.filter((d) => d.iso3 !== iso3 && !zaPoredjenje.includes(d.iso3))

  const redPokazatelja = (s) => (
    <li key={s.pokazatelj.kod} className={`red-pokazatelja ${s === izabrani ? 'istaknut' : ''}`}>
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
    <div className="kartica panel panel-pojava">
      <div className="panel-zaglavlje">
        <div>
          {status && <span className="oznaka oznaka-akcenat">{status.naziv}</span>}
          <h2 className="naziv-drzave">{drzava.naziv}</h2>
        </div>
        <button type="button" className="dugme-ikona" onClick={naZatvori} aria-label="Zatvori panel">
          <X size={18} strokeWidth={2} />
        </button>
      </div>
      {status && <p className="status-tekst">{status.tekst}</p>}

      {/* ključevi sa prefiksom: brojka i Vremenska mašina su u istom roditelju i mogu imati isti pokazatelj */}
      {izabrani && <GlavnaBrojka key={`brojka-${izabrani.pokazatelj.kod}`} stavka={izabrani} />}

      <PutDo2030 iso3={iso3} />

      <section>
        <h3>Ključne brojke</h3>
        <ul className="lista-pokazatelja">{glavni.map(redPokazatelja)}</ul>
      </section>

      <section className="podkartica-velika">
        <div className="grafik-zaglavlje">
          <h3>Trend kroz godine</h3>
          <label className="polje">
            <span className="vidljivo-samo-citacu">Pokazatelj na grafiku</span>
            <select value={pokazateljGrafika ?? ''} onChange={(e) => setPokazateljGrafika(e.target.value)}>
              {pokazatelji.map((s) => (
                <option key={s.pokazatelj.kod} value={s.pokazatelj.kod}>{s.pokazatelj.naziv}</option>
              ))}
            </select>
          </label>
        </div>
        {metaGrafika && (
          <GrafikTrenda
            pokazatelj={metaGrafika}
            serije={serije}
            prosjekEu={metaGrafika.zbirni ? null : prosjekEu}
          />
        )}

        <div className="poredjenje">
          {zaPoredjenje.map((k) => (
            <button
              key={k}
              type="button"
              className="cip"
              onClick={() => setZaPoredjenje(zaPoredjenje.filter((x) => x !== k))}
              aria-label={`Ukloni ${sveDrzave.find((d) => d.iso3 === k)?.naziv ?? k} iz poređenja`}
            >
              {sveDrzave.find((d) => d.iso3 === k)?.naziv ?? k}
              <X size={14} strokeWidth={2} aria-hidden="true" />
            </button>
          ))}
          {zaPoredjenje.length < NAJVISE_ZA_POREDJENJE && (
            <label className="dodaj-poredjenje">
              <Plus size={16} strokeWidth={2} aria-hidden="true" />
              <select
                value=""
                onChange={(e) => e.target.value && setZaPoredjenje([...zaPoredjenje, e.target.value])}
                aria-label="Dodaj državu za poređenje"
              >
                <option value="">Dodaj državu za poređenje</option>
                {ponuda.map((d) => <option key={d.iso3} value={d.iso3}>{d.naziv}</option>)}
              </select>
            </label>
          )}
        </div>
        {metaGrafika && <p className="izvor">Izvor: {metaGrafika.izvor}. {metaGrafika.opis}</p>}
      </section>

      {pokazateljGrafika && (
        <VremenskaMasina key={`masina-${pokazateljGrafika}`} iso3={iso3} pokazatelj={pokazateljGrafika} />
      )}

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
