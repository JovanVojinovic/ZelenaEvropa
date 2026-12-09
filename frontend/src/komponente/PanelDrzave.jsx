import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Check, Equal, ListChecks, Plus, X } from 'lucide-react'
import { preuzmi } from '../api'
import { useOdbrojavanje } from '../pokret'
import { decimaleZa, formatirajBroj } from '../formati'
import { KRATKI_NAZIVI, NAZIVI_U_PANELU, POKAZATELJ_PUTA, PUT_DO_2030, STATUSI, STATUSI_PUTA } from '../tekstovi'
import GrafikTrenda from './GrafikTrenda'
import { CipEu } from './OcjenaEu'
import { ListaKartica, SadrzajKartice } from './Kartice'
import { OznakaStatusa, PutPregled, PutRed, PutTrend } from './PutDo2030'
import VremenskaMasina from './VremenskaMasina'
import Izvori from './Izvori'
import OkvirPm25, { KOD_PM25 } from './OkvirPm25'
import { VijestiDrzave } from './Vijesti'

const NAJVISE_ZA_POREDJENJE = 2
// Kviz je odložen do kraja projekta: dugme „Kviz o ovoj državi" se ne prikazuje (kod ostaje)
const PRIKAZI_KVIZ = false

// Glavna vrijednost u vrhu panela (uvijek vidljiva): naziv pokazatelja, velika brojka, čip prema EU i rang
function VrhPokazatelja({ stavka }) {
  const cilj = stavka.vrijednost
  const decimale = cilj === null ? 0 : decimaleZa(cilj)
  const prikaz = useOdbrojavanje(cilj)
  const poredjenjeSaEu = !stavka.pokazatelj.zbirni && stavka.prosjek_eu
  return (
    <div className="glavna-brojka">
      <div className="sporedno">
        {NAZIVI_U_PANELU[stavka.pokazatelj.kod] ?? stavka.pokazatelj.naziv}{stavka.godina ? ` · ${stavka.godina}.` : ''}
      </div>
      {cilj === null ? (
        <>
          <div className="nema-podatka">nema podatka</div>
          {stavka.napomena && <p className="sporedno mali-tekst">{stavka.napomena}.</p>}
        </>
      ) : (
        // Brojka lijevo, čip i rang desno od nje (kompaktan vrh, da kartice imaju više mjesta)
        <div className="brojka-red">
          <div className="velika-brojka">
            <span className="broj">{formatirajBroj(prikaz, '', decimale)}</span>
            <span className="jedinica">{stavka.pokazatelj.jedinica}</span>
          </div>
          <div className="brojka-strana">
            {poredjenjeSaEu
              ? <CipEu razlikaPosto={stavka.razlika_posto} ocjena={stavka.ocjena} />
              : !stavka.pokazatelj.zbirni && <span className="cip-eu">nema prosjeka EU</span>}
            {stavka.rang && <span className="sporedno">rang {stavka.rang}. od {stavka.broj_drzava} država</span>}
          </div>
        </div>
      )}
    </div>
  )
}

// Vrh panela u režimu „Put do 2030": udio OIE, oznaka statusa i cilj
function VrhPuta({ put, greska }) {
  const vrijednost = put?.posljednja_vrijednost ?? null
  const prikaz = useOdbrojavanje(vrijednost)
  if (greska) return <p className="poruka-greska">Podaci za „Put do 2030" trenutno nisu dostupni.</p>
  if (!put) return <span className="skeleton skeleton-brojka" aria-hidden="true" />
  return (
    <div className="glavna-brojka">
      <div className="sporedno">
        Udio OIE u bruto finalnoj potrošnji{put.posljednja_godina ? ` · ${put.posljednja_godina}.` : ''}
      </div>
      <div className="brojka-red">
        {vrijednost === null
          ? <div className="nema-podatka">nema podatka</div>
          : (
            <div className="velika-brojka">
              <span className="broj">{formatirajBroj(prikaz, '', 1)}</span>
              <span className="jedinica">%</span>
            </div>
          )}
        <div className="brojka-strana">
          <OznakaStatusa status={put.status} />
          {put.cilj && <span className="sporedno">cilj {formatirajBroj(put.cilj.vrijednost, '%')} do {put.cilj.godina}.</span>}
        </div>
      </div>
    </div>
  )
}

// Opis statusa države prema EU: 1 rečenica, puni tekst na „više"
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

const OCJENE = {
  bolje: { ikona: Check, tekst: 'bolje od EU', klasa: 'tekst-bolje' },
  blizu: { ikona: Equal, tekst: 'blizu prosjeka EU', klasa: 'sporedno' },
  losije: { ikona: X, tekst: 'lošije od EU', klasa: 'tekst-losije' },
}

// Kartica „Pregled": ostali pokazatelji kao mreža 2×2 (vrijednost i ocjena prema EU); klik mijenja izbor iznad mape
function OstaliPokazatelji({ pokazatelji, put, izabrani, naIzbor }) {
  const stavke = pokazatelji.filter((s) => s.pokazatelj.na_mapi && s.pokazatelj.kod !== izabrani)
  const putStatus = put ? STATUSI_PUTA[put.status] : null
  return (
    <section aria-labelledby="ostali-pokazatelji-naslov">
      <h3 id="ostali-pokazatelji-naslov" className="naslov-sitni">Ostali pokazatelji naspram prosjeka EU</h3>
      <div className="mreza-pokazatelja">
        {stavke.map((s) => {
          const o = OCJENE[s.ocjena]
          return (
            <button key={s.pokazatelj.kod} type="button" className="celija-pokazatelja"
              onClick={() => naIzbor(s.pokazatelj.kod)} title={s.pokazatelj.naziv}>
              <small>{KRATKI_NAZIVI[s.pokazatelj.kod] ?? s.pokazatelj.naziv}</small>
              <strong>{s.vrijednost === null ? 'nema podatka' : formatirajBroj(s.vrijednost, s.pokazatelj.jedinica)}</strong>
              {o && s.vrijednost !== null && (
                <span className={o.klasa}><o.ikona size={13} strokeWidth={2.5} aria-hidden="true" /> {o.tekst}</span>
              )}
            </button>
          )
        })}
        {izabrani !== PUT_DO_2030 && (
          <button type="button" className="celija-pokazatelja" onClick={() => naIzbor(PUT_DO_2030)}>
            <small>{KRATKI_NAZIVI[PUT_DO_2030]}</small>
            <strong>{putStatus ? putStatus.naziv : '…'}</strong>
            {put?.cilj && <span className="sporedno">cilj OIE {formatirajBroj(put.cilj.vrijednost, '%')}</span>}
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

const KARTICE = [
  { id: 'pregled', naziv: 'Pregled' },
  { id: 'trend', naziv: 'Trend' },
  { id: 'vremeplov', naziv: 'Vremeplov' },
  { id: 'vijesti', naziv: 'Vijesti' },
]

// pokazatelj: kod izabran iznad mape ili PUT_DO_2030; naIzbor mijenja izbor iznad mape.
// kartica / naKarticu: izabrana kartica (čuva je stranica, pa ostaje ista i kad se klikne druga država)
export default function PanelDrzave({ iso3, pokazatelj, naIzbor, naZatvori, kartica = 'pregled', naKarticu }) {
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

  // Grafik izabranog pokazatelja (samo kad je otvorena kartica „Trend"): država + poređenje + prosjek EU
  const trendOtvoren = kartica === 'trend'
  useEffect(() => {
    if (!trendOtvoren || !pokazatelj || pokazatelj === PUT_DO_2030) return
    const kodovi = [iso3, ...zaPoredjenje]
    Promise.all([
      Promise.all(kodovi.map((k) => preuzmi(`/api/drzave/${k}/trend/${pokazatelj}`))),
      preuzmi(`/api/drzave/EU27/trend/${pokazatelj}`).catch(() => null),
    ])
      .then(([serije, eu]) => setTrend({ kod: pokazatelj, kodovi: kodovi.join(), serije, eu }))
      .catch(() => setTrend({ kod: pokazatelj, kodovi: kodovi.join(), serije: [], eu: null }))
  }, [iso3, zaPoredjenje, pokazatelj, trendOtvoren])

  if (greska) {
    return <div className="kartica panel"><div className="panel-tijelo"><p className="poruka poruka-greska" role="alert">{greska}</p></div></div>
  }
  if (!panel) return <PanelSkeleton />

  const { drzava, pokazatelji } = panel
  const status = STATUSI[drzava.status]
  const izabrani = pokazatelji.find((s) => s.pokazatelj.kod === pokazatelj)
  const ponuda = sveDrzave.filter((d) => d.iso3 !== iso3 && !zaPoredjenje.includes(d.iso3))
  const nazivDrzave = (k) => sveDrzave.find((d) => d.iso3 === k)?.naziv ?? k
  // Vremeplov u režimu puta prati udio OIE (pokazatelj na kojem se računa put)
  const pokazateljMasine = rezimPuta ? POKAZATELJ_PUTA : pokazatelj
  const trendSpreman = trend?.kod === pokazatelj && trend.kodovi === [iso3, ...zaPoredjenje].join()
  const izaberiKarticu = naKarticu ?? (() => {})

  return (
    <div className="kartica panel panel-pojava">
      {/* Vrh: uvijek vidljiv (oznaka, naziv, zatvaranje, glavna vrijednost, čip prema EU, rang) */}
      <div className="panel-vrh">
        <div className="panel-zaglavlje">
          {/* Naziv i oznaka grupe u istom redu (oznaka prelazi u novi red ako je naziv dug) */}
          <div className="naziv-red">
            <h2 className="naziv-drzave">{drzava.naziv}</h2>
            {status && <span className="oznaka oznaka-akcenat">{status.naziv}</span>}
          </div>
          <button type="button" className="dugme-ikona" onClick={naZatvori} aria-label="Zatvori panel">
            <X size={18} strokeWidth={2} />
          </button>
        </div>
        {rezimPuta
          ? <VrhPuta put={put} greska={greskaPuta} />
          : izabrani && <VrhPokazatelja key={`brojka-${izabrani.pokazatelj.kod}`} stavka={izabrani} />}
        {/* Sitne čestice (F1): šta je to i skala sa orijentirima, odmah ispod brojke (samo kad država ima podatak) */}
        {!rezimPuta && izabrani?.pokazatelj.kod === KOD_PM25 && izabrani.vrijednost !== null && (
          <OkvirPm25 stavka={izabrani} nazivDrzave={drzava.naziv} />
        )}
      </div>

      <ListaKartica kartice={KARTICE} izabrana={kartica} naIzbor={izaberiKarticu} prefiks="panel"
        oznaka={`Detalji: ${drzava.naziv}`} />

      {/* Sadržaj kartice; skroluje se samo ako baš ne stane u visinu panela */}
      <div className="panel-tijelo">
        {kartica === 'pregled' && (
          <SadrzajKartice id="pregled" prefiks="panel">
            {/* U režimu puta opis grupe se ne ponavlja: vrsta cilja (u Pregledu puta) kaže isto */}
            {!rezimPuta && <OpisStatusa status={status} />}
            {rezimPuta
              ? <PutPregled put={put} greska={greskaPuta} />
              : pokazatelj === POKAZATELJ_PUTA && <PutRed put={put} naKlik={() => naIzbor(PUT_DO_2030)} />}
            <OstaliPokazatelji pokazatelji={pokazatelji} put={put} izabrani={pokazatelj} naIzbor={naIzbor} />
          </SadrzajKartice>
        )}

        {kartica === 'trend' && (
          <SadrzajKartice id="trend" prefiks="panel">
            {rezimPuta ? <PutTrend put={put} greska={greskaPuta} /> : izabrani && (
              <section>
                <h3 className="naslov-sitni">{izabrani.pokazatelj.naziv} kroz godine, {izabrani.pokazatelj.jedinica}</h3>
                {trendSpreman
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
                {/* Definicija pokazatelja i izvor na jedan klik (E2) */}
                <div className="red-izvori">
                  <Izvori>
                    <p>{izabrani.pokazatelj.opis}</p>
                    <p>Izvor: {izabrani.pokazatelj.izvor}.</p>
                  </Izvori>
                </div>
              </section>
            )}
          </SadrzajKartice>
        )}

        {kartica === 'vremeplov' && (
          <SadrzajKartice id="vremeplov" prefiks="panel">
            {pokazateljMasine && (
              <VremenskaMasina key={`masina-${pokazateljMasine}`} iso3={iso3} pokazatelj={pokazateljMasine} />
            )}
          </SadrzajKartice>
        )}

        {kartica === 'vijesti' && (
          <SadrzajKartice id="vijesti" prefiks="panel">
            <VijestiDrzave iso3={drzava.iso3} />
          </SadrzajKartice>
        )}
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
