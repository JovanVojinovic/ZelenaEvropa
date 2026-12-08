import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Check, CircleHelp, ListChecks, Plus, X } from 'lucide-react'
import { preuzmi } from '../api'
import { useOdbrojavanje } from '../pokret'
import { decimaleZa, formatirajBroj, formatirajProcenat } from '../formati'
import { KRATKI_NAZIVI, POKAZATELJ_PUTA, PUT_DO_2030, STATUSI, STATUSI_PUTA } from '../tekstovi'
import GrafikTrenda from './GrafikTrenda'
import PutDo2030, { PutRed } from './PutDo2030'
import VremenskaMasina from './VremenskaMasina'
import { VijestiDrzave } from './Vijesti'

const NAJVISE_ZA_POREDJENJE = 2
// Kviz je odložen do kraja projekta: dugme „Kviz o ovoj državi" se ne prikazuje (kod ostaje)
const PRIKAZI_KVIZ = false

// "23,4 % ispod", uz ikonicu i riječ bolje/lošije (ne samo bojom)
function Poredjenje({ stavka }) {
  if (stavka.pokazatelj.zbirni || stavka.razlika_posto === null || !stavka.prosjek_eu) return null
  const iznos = formatirajProcenat(Math.abs(stavka.razlika_posto)).replace('+', '')
  const tekst = stavka.razlika_posto === 0 ? 'jednako prosjeku' : `${iznos} ${stavka.iznad_prosjeka ? 'iznad' : 'ispod'}`
  const bolje = stavka.bolje_od_prosjeka
  return (
    <span className={`ocjena ${bolje === true ? 'bolje' : bolje === false ? 'losije' : ''}`}>
      {tekst}
      {bolje !== null && (
        <span className="ocjena-oznaka">
          {bolje ? <Check size={14} strokeWidth={2.5} aria-hidden="true" /> : <X size={14} strokeWidth={2.5} aria-hidden="true" />}
          {bolje ? 'bolje' : 'lošije'}
        </span>
      )}
    </span>
  )
}

// Velika brojka za izabrani pokazatelj; broj "odbroji" do vrijednosti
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
        <>
          <div className="nema-podatka">nema podatka</div>
          {stavka.napomena && <p className="sporedno">{stavka.napomena}.</p>}
        </>
      ) : (
        <div className="velika-brojka">
          <span className="broj">{formatirajBroj(prikaz, '', decimale)}</span>
          <span className="jedinica">{stavka.pokazatelj.jedinica}</span>
        </div>
      )}
      {cilj !== null && (
        <div className="podkartice">
          <div className="podkartica">
            <small>vs. prosjek EU</small>
            {stavka.prosjek_eu ? <Poredjenje stavka={stavka} /> : <span className="sporedno">nema prosjeka EU</span>}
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

// Opis statusa prema EU: 1 rečenica, puni tekst na „više"
function OpisStatusa({ status }) {
  const [vise, setVise] = useState(false)
  if (!status) return null
  return (
    <p className="status-tekst">
      {vise ? status.tekst : status.kratko}{' '}
      <button type="button" className="dugme-link mali" onClick={() => setVise(!vise)} aria-expanded={vise}>
        {vise ? 'manje' : 'više'}
      </button>
    </p>
  )
}

// Mali red na dnu panela: ostali pokazatelji kao pilule sa vrijednošću i ✓/✗; klik mijenja izbor iznad mape
function OstaliPokazatelji({ pokazatelji, put, izabrani, naIzbor }) {
  const stavke = pokazatelji.filter((s) => s.pokazatelj.na_mapi && s.pokazatelj.kod !== izabrani)
  const putStatus = put ? STATUSI_PUTA[put.status] : null
  return (
    <section className="ostali-pokazatelji" aria-label="Ostali pokazatelji">
      <h3>Ostali pokazatelji</h3>
      <div className="pilule">
        {stavke.map((s) => (
          <button key={s.pokazatelj.kod} type="button" className="pilula" onClick={() => naIzbor(s.pokazatelj.kod)}
            title={s.pokazatelj.naziv}>
            <span>{KRATKI_NAZIVI[s.pokazatelj.kod] ?? s.pokazatelj.naziv}</span>
            <strong>{formatirajBroj(s.vrijednost, s.pokazatelj.jedinica)}</strong>
            {s.bolje_od_prosjeka === true && <Check className="tekst-bolje" size={14} strokeWidth={2.5} aria-label="bolje od prosjeka EU" />}
            {s.bolje_od_prosjeka === false && <X className="tekst-losije" size={14} strokeWidth={2.5} aria-label="lošije od prosjeka EU" />}
          </button>
        ))}
        {izabrani !== PUT_DO_2030 && (
          <button type="button" className="pilula" onClick={() => naIzbor(PUT_DO_2030)}>
            <span>{KRATKI_NAZIVI[PUT_DO_2030]}</span>
            <strong>{putStatus ? putStatus.naziv : '…'}</strong>
            {!putStatus && <CircleHelp size={14} aria-hidden="true" />}
          </button>
        )}
      </div>
    </section>
  )
}

function PanelSkeleton() {
  return (
    <div className="kartica panel" aria-busy="true" aria-label="Učitavam podatke o državi">
      <div className="panel-tijelo">
        <span className="skeleton skeleton-red" style={{ width: '30%' }} />
        <span className="skeleton skeleton-naslov" />
        <span className="skeleton skeleton-brojka" />
        <div className="podkartice">
          <span className="skeleton skeleton-blok" />
          <span className="skeleton skeleton-blok" />
        </div>
        <span className="skeleton skeleton-grafik" />
      </div>
    </div>
  )
}

// pokazatelj: kod izabran iznad mape ili PUT_DO_2030; naIzbor mijenja izbor iznad mape
export default function PanelDrzave({ iso3, pokazatelj, naIzbor, naZatvori }) {
  const [panel, setPanel] = useState(null)
  const [put, setPut] = useState(null)
  const [greskaPuta, setGreskaPuta] = useState(false)
  const [sveDrzave, setSveDrzave] = useState([])
  const [zaPoredjenje, setZaPoredjenje] = useState([])
  // Trend pamti i kod pokazatelja, da se pri promjeni izbora ne prikažu stare serije sa novom jedinicom
  const [trend, setTrend] = useState(null)
  const [greska, setGreska] = useState(null)
  const rezimPuta = pokazatelj === PUT_DO_2030

  useEffect(() => {
    preuzmi('/api/drzave').then(setSveDrzave).catch(() => {})
  }, [])

  // Panel se ponovo montira za svaku državu (key u roditelju), pa ne treba resetovati stanje
  useEffect(() => {
    preuzmi(`/api/drzave/${iso3}`).then(setPanel).catch(() => setGreska('Podaci o državi trenutno nisu dostupni.'))
    preuzmi(`/api/drzave/${iso3}/put-do-2030`).then(setPut).catch(() => setGreskaPuta(true))
  }, [iso3])

  // Grafik izabranog pokazatelja: država + države za poređenje + prosjek EU
  useEffect(() => {
    if (!pokazatelj || pokazatelj === PUT_DO_2030) return
    const kodovi = [iso3, ...zaPoredjenje]
    Promise.all([
      Promise.all(kodovi.map((k) => preuzmi(`/api/drzave/${k}/trend/${pokazatelj}`))),
      preuzmi(`/api/drzave/EU27/trend/${pokazatelj}`).catch(() => null),
    ])
      .then(([serije, eu]) => setTrend({ kod: pokazatelj, serije, eu }))
      .catch(() => setTrend({ kod: pokazatelj, serije: [], eu: null }))
  }, [iso3, zaPoredjenje, pokazatelj])

  if (greska) {
    return <div className="kartica panel"><div className="panel-tijelo"><p className="poruka poruka-greska" role="alert">{greska}</p></div></div>
  }
  if (!panel) return <PanelSkeleton />

  const { drzava, pokazatelji } = panel
  const status = STATUSI[drzava.status]
  const izabrani = pokazatelji.find((s) => s.pokazatelj.kod === pokazatelj)
  const ponuda = sveDrzave.filter((d) => d.iso3 !== iso3 && !zaPoredjenje.includes(d.iso3))
  const nazivDrzave = (k) => sveDrzave.find((d) => d.iso3 === k)?.naziv ?? k

  return (
    <div className="kartica panel panel-pojava">
      <div className="panel-vrh">
        <div>
          {status && <span className="oznaka oznaka-akcenat">{status.naziv}</span>}
          <h2 className="naziv-drzave">{drzava.naziv}</h2>
        </div>
        <button type="button" className="dugme-ikona" onClick={naZatvori} aria-label="Zatvori panel">
          <X size={18} strokeWidth={2} />
        </button>
      </div>

      {/* Ako sadržaj ne stane, skroluje se samo ovaj dio */}
      <div className="panel-tijelo">
        <OpisStatusa status={status} />

        {rezimPuta ? (
          <PutDo2030 put={put} greska={greskaPuta} />
        ) : izabrani && (
          <>
            <GlavnaBrojka key={`brojka-${izabrani.pokazatelj.kod}`} stavka={izabrani} />
            {pokazatelj === POKAZATELJ_PUTA && <PutRed put={put} naKlik={() => naIzbor(PUT_DO_2030)} />}

            <section className="podkartica-velika">
              <h3>Trend kroz godine</h3>
              {trend?.kod === pokazatelj
                ? <GrafikTrenda pokazatelj={izabrani.pokazatelj} serije={trend.serije} prosjekEu={trend.eu} />
                : <span className="skeleton skeleton-grafik" aria-hidden="true" />}
              <div className="poredjenje">
                {zaPoredjenje.map((k) => (
                  <button key={k} type="button" className="cip"
                    onClick={() => setZaPoredjenje(zaPoredjenje.filter((x) => x !== k))}
                    aria-label={`Ukloni ${nazivDrzave(k)} iz poređenja`}>
                    {nazivDrzave(k)}
                    <X size={14} strokeWidth={2} aria-hidden="true" />
                  </button>
                ))}
                {zaPoredjenje.length < NAJVISE_ZA_POREDJENJE && (
                  <label className="dodaj-poredjenje">
                    <Plus size={16} strokeWidth={2} aria-hidden="true" />
                    <select value="" aria-label="Dodaj državu za poređenje"
                      onChange={(e) => e.target.value && setZaPoredjenje([...zaPoredjenje, e.target.value])}>
                      <option value="">Dodaj državu za poređenje</option>
                      {ponuda.map((d) => <option key={d.iso3} value={d.iso3}>{d.naziv}</option>)}
                    </select>
                  </label>
                )}
              </div>
              <p className="izvor">Izvor: {izabrani.pokazatelj.izvor}. {izabrani.pokazatelj.opis}</p>
            </section>

            <VremenskaMasina key={`masina-${pokazatelj}`} iso3={iso3} pokazatelj={pokazatelj} />
          </>
        )}

        <OstaliPokazatelji pokazatelji={pokazatelji} put={put} izabrani={pokazatelj} naIzbor={naIzbor} />

        <VijestiDrzave iso3={drzava.iso3} />
      </div>

      {PRIKAZI_KVIZ && (
        <div className="panel-dno">
          <Link to={`/kviz?drzava=${drzava.iso3}`} className="dugme dugme-glavno">
            <ListChecks size={16} strokeWidth={2} aria-hidden="true" /> Kviz o ovoj državi
          </Link>
        </div>
      )}
    </div>
  )
}
