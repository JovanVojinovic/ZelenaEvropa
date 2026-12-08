import { useEffect, useRef, useState } from 'react'
import { Check, Clock, Radio, X } from 'lucide-react'
import { preuzmi } from '../api'
import { useOdbrojavanje } from '../pokret'
import {
  decimaleZa, formatirajBroj, formatirajProcenat, intervalSata, kadaJe, nazivDana, prednostNadEu,
} from '../formati'
import { BOJE_AQI, POKAZATELJI_SADA } from '../tekstovi'
import GrafikSata from './GrafikSata'

const JEDINICE = { oie: '%', intenzitet: 'g CO₂/kWh', vazduh: 'EAQI' }
const NAZIVI = {
  oie: 'Udio OIE u struji',
  intenzitet: 'Ugljenični intenzitet struje',
  vazduh: 'Kvalitet vazduha (evropski indeks)',
}

// "23 % niže od prosjeka EU", uz ikonicu i riječ bolje/lošije (ne samo bojom)
function PoredjenjeSaEu({ vrijednost, eu, veceJeBolje }) {
  const prednost = prednostNadEu(vrijednost, eu, veceJeBolje)
  if (prednost === null) return <span className="sporedno">nema prosjeka EU</span>
  const iznad = vrijednost > eu
  const iznos = formatirajProcenat(Math.abs(((vrijednost - eu) / eu) * 100)).replace('+', '')
  const bolje = Math.abs(prednost) < 0.5 ? null : prednost > 0
  return (
    <span className={`ocjena ${bolje === true ? 'bolje' : bolje === false ? 'losije' : ''}`}>
      {bolje === null ? 'jednako prosjeku' : `${iznos} ${iznad ? 'iznad' : 'ispod'}`}
      {bolje !== null && (
        <span className="ocjena-oznaka">
          {bolje ? <Check size={14} strokeWidth={2.5} aria-hidden="true" /> : <X size={14} strokeWidth={2.5} aria-hidden="true" />}
          {bolje ? 'bolje' : 'lošije'}
        </span>
      )}
    </span>
  )
}

function VelikaBrojka({ vrijednost, jedinica, decimale = null }) {
  const prikaz = useOdbrojavanje(vrijednost)
  return (
    <div className="velika-brojka">
      <span className="broj">{formatirajBroj(prikaz, '', decimale ?? decimaleZa(vrijednost))}</span>
      <span className="jedinica">{jedinica}</span>
    </div>
  )
}

// Država kasni: informacija (ne greška), sa vremenom posljednjih potpunih podataka po lokalnom vremenu
function Kasnjenje({ vrijeme, zona, napomena }) {
  return (
    <p className="napomena-info">
      <Clock size={15} strokeWidth={2} aria-hidden="true" />
      <span>Posljednji potpuni podaci: <strong>{kadaJe(vrijeme, zona)}</strong>. {napomena}</span>
    </p>
  )
}

// Proizvodnja po izvorima u posljednjem satu: trake sa udjelom; obnovljivi označeni i tekstom
function MiksIzvora({ izvori }) {
  const ukljuceni = izvori.filter((i) => i.ukljucen && i.mw > 0)
  const izuzeti = izvori.filter((i) => !i.ukljucen && Math.abs(i.mw) > 0)
  return (
    <section className="podkartica-velika">
      <h3>Proizvodnja po izvorima</h3>
      <ul className="miks">
        {ukljuceni.map((i) => (
          <li key={i.izvor}>
            <div className="miks-vrh">
              <span>
                {i.naziv}
                {i.obnovljiv && <span className="oznaka-oie">OIE</span>}
              </span>
              <span className="sporedno">{formatirajBroj(i.mw, 'MW')} · <strong>{formatirajBroj(i.udio, '%')}</strong></span>
            </div>
            <div className="miks-traka">
              <span className={i.obnovljiv ? 'obnovljiv' : ''} style={{ width: `${Math.max(i.udio, 0.5)}%` }} />
            </div>
          </li>
        ))}
      </ul>
      {izuzeti.length > 0 && (
        <p className="izvor">
          Ne ulazi u račun (da struja ne bi bila brojana dvaput):{' '}
          {izuzeti.map((i) => `${i.naziv} ${formatirajBroj(i.mw, 'MW')}`).join(', ')}.
        </p>
      )}
    </section>
  )
}

function Struja({ podaci, pokazatelj }) {
  const { struja, vremenska_zona: zona, azurirano } = podaci
  const jedinica = JEDINICE[pokazatelj]
  if (!struja.ima_podatke) {
    return (
      <div className="nema-podataka-blok">
        <div className="nema-podatka">nema podatka</div>
        <p className="sporedno">{struja.napomena}</p>
        <p className="izvor">Izvor: {struja.izvor}.</p>
      </div>
    )
  }
  const sat = struja.posljednji_sat
  const kljuc = pokazatelj === 'oie' ? 'udio_oie' : 'intenzitet'
  const veceJeBolje = pokazatelj === 'oie'
  const eu = struja.prosjek_eu
  const drugi = pokazatelj === 'oie'
    ? { naziv: 'Ugljenični intenzitet', vrijednost: formatirajBroj(sat.intenzitet, 'g CO₂/kWh') }
    : { naziv: 'Udio OIE', vrijednost: formatirajBroj(sat.udio_oie, '%') }
  return (
    <>
      <div className="glavna-brojka">
        <div className="sporedno">
          {NAZIVI[pokazatelj]} · {nazivDana(sat.vrijeme, zona)} {intervalSata(sat.vrijeme, zona)} (lokalno vrijeme)
        </div>
        <VelikaBrojka key={`${pokazatelj}-${sat.vrijeme}`} vrijednost={sat[kljuc]} jedinica={jedinica} />
        {struja.kasni && <Kasnjenje vrijeme={sat.vrijeme} zona={zona} napomena={struja.napomena_kasnjenja} />}
        <div className="podkartice">
          <div className="podkartica">
            <small>vs. prosjek EU{eu ? ` (${formatirajBroj(eu[kljuc], jedinica)})` : ''}</small>
            {eu ? <PoredjenjeSaEu vrijednost={sat[kljuc]} eu={eu[kljuc]} veceJeBolje={veceJeBolje} />
              : <span className="sporedno">nema prosjeka EU</span>}
          </div>
          <div className="podkartica">
            <small>{drugi.naziv}</small>
            <b>{drugi.vrijednost}</b>
          </div>
        </div>
      </div>

      <MiksIzvora izvori={struja.po_izvorima} />

      <section className="podkartica-velika">
        <h3>Posljednjih 7 dana, po satu</h3>
        <GrafikSata
          key={pokazatelj}
          tacke={struja.serija.map((s) => ({ vrijeme: s.vrijeme, vrijednost: s[kljuc] }))}
          zona={zona} jedinica={jedinica} naziv={NAZIVI[pokazatelj]}
        />
        <p className="izvor">
          Izvor: {struja.izvor}.
          {azurirano.struja && <> Preuzeto {kadaJe(azurirano.struja, zona)} (lokalno vrijeme).</>}
        </p>
        <p className="izvor">{struja.napomena}</p>
      </section>
    </>
  )
}

function Vazduh({ podaci }) {
  const { vazduh, vremenska_zona: zona, azurirano } = podaci
  const sada = vazduh.sada
  if (!vazduh.ima_podatke || !sada || sada.european_aqi === null) {
    return (
      <div className="nema-podataka-blok">
        <div className="nema-podatka">nema podatka</div>
        <p className="sporedno">Za {vazduh.grad || 'glavni grad'} trenutno nema podataka o vazduhu.</p>
      </div>
    )
  }
  return (
    <>
      <div className="glavna-brojka">
        <div className="sporedno">
          {NAZIVI.vazduh} · {vazduh.grad} · {nazivDana(sada.vrijeme, zona)} {intervalSata(sada.vrijeme, zona)}
        </div>
        <div className="vazduh-red">
          <VelikaBrojka key={sada.vrijeme} vrijednost={Math.round(sada.european_aqi)} jedinica="" decimale={0} />
          <span className="oznaka oznaka-aqi" style={{ '--boja-aqi': `var(${BOJE_AQI[sada.kategorija]})` }}>
            <span className="kruzic" aria-hidden="true" />
            {sada.naziv_kategorije}
          </span>
        </div>
        <p className="izvor"><span className="oznaka-procjena">procjena</span>{vazduh.napomena}</p>
        <div className="podkartice">
          <div className="podkartica">
            <small>PM2.5</small>
            <b>{formatirajBroj(sada.pm2_5, 'µg/m³')}</b>
          </div>
          <div className="podkartica">
            <small>PM10</small>
            <b>{formatirajBroj(sada.pm10, 'µg/m³')}</b>
          </div>
        </div>
      </div>

      <section className="podkartica-velika">
        <h3>Posljednjih 7 dana, po satu</h3>
        <GrafikSata
          tacke={vazduh.serija.filter((s) => s.european_aqi !== null).map((s) => ({ vrijeme: s.vrijeme, vrijednost: s.european_aqi }))}
          zona={zona} jedinica="EAQI" naziv="Evropski indeks kvaliteta vazduha" boja="--serija-2"
        />
        <p className="izvor">
          Izvor: {vazduh.izvor}.
          {azurirano.vazduh && <> Preuzeto {kadaJe(azurirano.vazduh, zona)} (lokalno vrijeme).</>}
        </p>
      </section>
    </>
  )
}

// Pilule na dnu: ostali pokazatelji „Sada" sa vrijednošću; klik mijenja izbor iznad mape
function OstaliSada({ podaci, izabrani, naIzbor }) {
  const sat = podaci.struja.posljednji_sat
  const aqi = podaci.vazduh.sada
  const vrijednosti = {
    oie: sat ? formatirajBroj(sat.udio_oie, '%') : 'nema podatka',
    intenzitet: sat ? formatirajBroj(sat.intenzitet, 'g CO₂/kWh') : 'nema podatka',
    vazduh: aqi?.naziv_kategorije ?? 'nema podatka',
  }
  return (
    <section className="ostali-pokazatelji" aria-label="Ostali pokazatelji uživo">
      <h3>Ostalo uživo</h3>
      <div className="pilule">
        {POKAZATELJI_SADA.filter((p) => p.kod !== izabrani).map((p) => (
          <button key={p.kod} type="button" className="pilula" onClick={() => naIzbor(p.kod)}>
            <span>{p.naziv}</span>
            <strong>{vrijednosti[p.kod]}</strong>
          </button>
        ))}
      </div>
    </section>
  )
}

function PanelSkeleton() {
  return (
    <div className="kartica panel" aria-busy="true" aria-label="Učitavam podatke uživo">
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

// Panel države u režimu „Sada": pokazatelj je 'oie', 'intenzitet' ili 'vazduh'
export default function PanelSada({ iso3, pokazatelj, naIzbor, naZatvori }) {
  const [podaci, setPodaci] = useState(null)
  const [greska, setGreska] = useState(null)
  const tijelo = useRef(null)

  // Pri promjeni pokazatelja sadržaj panela počinje od vrha
  useEffect(() => {
    if (tijelo.current) tijelo.current.scrollTop = 0
  }, [pokazatelj])

  // Panel se ponovo montira za svaku državu (key u roditelju)
  useEffect(() => {
    preuzmi(`/api/sada/drzava/${iso3}`)
      .then(setPodaci)
      .catch(() => setGreska('Podaci uživo trenutno nisu dostupni. Pokušaj ponovo za koji minut.'))
  }, [iso3])

  if (greska) {
    return <div className="kartica panel"><div className="panel-tijelo"><p className="poruka poruka-greska" role="alert">{greska}</p></div></div>
  }
  if (!podaci) return <PanelSkeleton />

  return (
    <div className="kartica panel panel-pojava">
      <div className="panel-vrh">
        <div>
          <span className="oznaka oznaka-akcenat">
            <Radio size={13} strokeWidth={2.25} aria-hidden="true" /> Uživo
          </span>
          <h2 className="naziv-drzave">{podaci.naziv}</h2>
        </div>
        <button type="button" className="dugme-ikona" onClick={naZatvori} aria-label="Zatvori panel">
          <X size={18} strokeWidth={2} />
        </button>
      </div>
      <div className="panel-tijelo" ref={tijelo}>
        {pokazatelj === 'vazduh' ? <Vazduh podaci={podaci} /> : <Struja podaci={podaci} pokazatelj={pokazatelj} />}
        <OstaliSada podaci={podaci} izabrani={pokazatelj} naIzbor={naIzbor} />
      </div>
    </div>
  )
}
