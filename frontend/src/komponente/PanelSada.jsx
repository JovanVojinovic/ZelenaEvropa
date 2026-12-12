import { useEffect, useRef, useState } from 'react'
import { Clock, Radio, X } from 'lucide-react'
import { preuzmi } from '../api'
import { OZNAKA_ZONE_MAPE, ZONA_MAPE, formatirajBroj, intervalSata, kadaJe, nazivDana } from '../formati'
import { BOJE_AQI, POKAZATELJI_SADA, tekstGlavnogZagadjivaca } from '../tekstovi'
import GrafikSata from './GrafikSata'
import Izvori from './Izvori'
import { PoredjenjeSaEu, StarijiPodatak, VelikaBrojka } from './Uzivo'

const JEDINICE = { oie: '%', intenzitet: 'g CO₂/kWh', vazduh: 'EAQI' }
const NAZIVI = {
  oie: 'Udio OIE u struji',
  intenzitet: 'Ugljenični intenzitet struje',
  vazduh: 'Kvalitet vazduha (evropski indeks)',
}

// Proizvodnja po izvorima u posljednjem satu: trake sa udjelom; obnovljivi označeni i tekstom
function MiksIzvora({ izvori }) {
  // NESO (Velika Britanija) daje samo udjele, bez MW: tada je mw null
  const ukljuceni = izvori.filter((i) => i.ukljucen && (i.mw ?? i.udio) > 0)
  const izuzeti = izvori.filter((i) => !i.ukljucen && Math.abs(i.mw ?? 0) > 0)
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
              <span className="sporedno">
                {i.mw !== null && <>{formatirajBroj(i.mw, 'MW')} · </>}<strong>{formatirajBroj(i.udio, '%')}</strong>
              </span>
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

// Linija za poređenje na grafiku 7 dana (iz adrese ?poredi=DEU ili ?poredi=EU, npr. iz traga zagonetke uživo)
function usePoredjenje(poredi, iso3) {
  const [linija, setLinija] = useState(null)
  useEffect(() => {
    setLinija(null)
    if (!poredi || poredi === iso3) return
    const zahtjev = poredi === 'EU'
      ? preuzmi('/api/sada/eu').then((d) => ({ kod: 'EU', naziv: 'Prosjek EU', serija: d.serija }))
      : preuzmi(`/api/sada/drzava/${poredi}`).then((d) => ({ kod: poredi, naziv: d.naziv, serija: d.struja.serija }))
    let aktivno = true
    zahtjev.then((l) => aktivno && setLinija(l)).catch(() => {})
    return () => { aktivno = false }
  }, [poredi, iso3])
  return linija
}

function Struja({ podaci, pokazatelj, poredjenje, naUkloniPoredjenje }) {
  const { struja, azurirano } = podaci
  const zona = ZONA_MAPE
  const jedinica = JEDINICE[pokazatelj]
  if (!struja.ima_podatke) {
    return (
      <div className="nema-podataka-blok">
        <div className="nema-podatka">nema podatka</div>
        <p className="sporedno">{struja.napomena}</p>
        <div className="red-izvori">
          <Izvori><p>Izvor: {struja.izvor}.</p></Izvori>
        </div>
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
          {NAZIVI[pokazatelj]} · {nazivDana(sat.vrijeme, zona)} {intervalSata(sat.vrijeme, zona)} ({OZNAKA_ZONE_MAPE})
        </div>
        <VelikaBrojka key={`${pokazatelj}-${sat.vrijeme}`} vrijednost={sat[kljuc]} jedinica={jedinica} />
        {struja.stariji_podatak && <StarijiPodatak vrijeme={sat.vrijeme} zona={zona} napomena={struja.napomena_starijeg_podatka} />}
        <div className="podkartice">
          <div className="podkartica">
            <small>vs. prosjek EU{eu ? ` (${formatirajBroj(eu[kljuc], jedinica)}${eu.isti_sat ? ', isti sat' : ''})` : ''}</small>
            {eu ? <PoredjenjeSaEu vrijednost={sat[kljuc]} eu={eu[kljuc]} veceJeBolje={veceJeBolje} udio={jedinica === '%'} />
              : <span className="sporedno">nema prosjeka EU</span>}
            {/* Prosjek je iz istog sata; ako za taj sat ne postoji, piše iz kog je */}
            {eu && !eu.isti_sat && (
              <small>prosjek iz {nazivDana(eu.vrijeme, zona)} {intervalSata(eu.vrijeme, zona)}, za taj sat ga još nema</small>
            )}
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
        {poredjenje && (
          <p className="sporedno mali-tekst poredjenje-grafika">
            Isprekidana linija: {poredjenje.naziv}, za poređenje (npr. trag zagonetke „u svakom od posljednja 24 sata").{' '}
            <button type="button" className="dugme-link mali" onClick={naUkloniPoredjenje}>Ukloni liniju</button>
          </p>
        )}
        <GrafikSata
          key={`${pokazatelj}-${poredjenje?.kod ?? ''}`}
          tacke={struja.serija.map((s) => ({ vrijeme: s.vrijeme, vrijednost: s[kljuc] }))}
          zona={zona} jedinica={jedinica} naziv={poredjenje ? podaci.naziv : NAZIVI[pokazatelj]}
          poredjenje={poredjenje && {
            naziv: poredjenje.naziv,
            tacke: poredjenje.serija.map((s) => ({ vrijeme: s.vrijeme, vrijednost: s[kljuc] })),
          }}
        />
        {/* Vrijeme preuzimanja ostaje vidljivo; izvor i ograničenja računa su iza „Izvori ⓘ" (E2) */}
        <div className="red-izvori">
          {/* Kad je preuzet podatak ove države (stariji backend: posljednje osvježavanje uopšte) */}
          {(struja.preuzeto ?? azurirano.struja) && (
            <p className="izvor">Preuzeto {kadaJe(struja.preuzeto ?? azurirano.struja, zona)} ({OZNAKA_ZONE_MAPE})</p>
          )}
          <Izvori>
            <p>Izvor: {struja.izvor}.</p>
            <p>{struja.napomena}</p>
          </Izvori>
        </div>
      </section>
    </>
  )
}

function Vazduh({ podaci }) {
  const { vazduh, azurirano } = podaci
  const zona = ZONA_MAPE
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
          {NAZIVI.vazduh} · {vazduh.grad} · {nazivDana(sada.vrijeme, zona)} {intervalSata(sada.vrijeme, zona)} ({OZNAKA_ZONE_MAPE})
        </div>
        <div className="vazduh-red">
          <VelikaBrojka key={sada.vrijeme} vrijednost={Math.round(sada.european_aqi)} jedinica="" decimale={0} />
          <span className="oznaka oznaka-aqi" style={{ '--boja-aqi': `var(${BOJE_AQI[sada.kategorija]})` }}>
            <span className="kruzic" aria-hidden="true" />
            {sada.naziv_kategorije}
          </span>
        </div>
        <p className="izvor"><span className="oznaka-procjena">procjena</span>{vazduh.napomena}</p>
        {tekstGlavnogZagadjivaca(sada.glavni_zagadjivac) && (
          <p className="sporedno mali-tekst">{tekstGlavnogZagadjivaca(sada.glavni_zagadjivac)}</p>
        )}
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
        <div className="red-izvori">
          {azurirano.vazduh && <p className="izvor">Preuzeto {kadaJe(azurirano.vazduh, zona)} ({OZNAKA_ZONE_MAPE})</p>}
          <Izvori><p>Izvor: {vazduh.izvor}.</p></Izvori>
        </div>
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
export default function PanelSada({ iso3, pokazatelj, naIzbor, naZatvori, poredi = null, naUkloniPoredjenje }) {
  const [podaci, setPodaci] = useState(null)
  const poredjenje = usePoredjenje(poredi, iso3)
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
      {/* Isto zaglavlje kao panel države (D3): naziv i oznaka u redu, zatvaranje desno */}
      <div className="panel-vrh">
        <div className="panel-zaglavlje">
          <div className="naziv-red">
            <h2 className="naziv-drzave">{podaci.naziv}</h2>
            {/* Struja starija od 24 h (npr. Crna Gora): ne piše „Uživo", nego „Stariji podatak" (vrijeme je u napomeni) */}
            {pokazatelj !== 'vazduh' && podaci.struja.stariji_od_dana ? (
              <span className="oznaka" title="Posljednji potpuni podaci o struji stariji su od 24 sata">
                <Clock size={13} strokeWidth={2.25} aria-hidden="true" /> Stariji podatak
              </span>
            ) : (
              <span className="oznaka oznaka-akcenat">
                <Radio size={13} strokeWidth={2.25} aria-hidden="true" /> Uživo
              </span>
            )}
          </div>
          <button type="button" className="dugme-ikona" onClick={naZatvori} aria-label="Zatvori panel">
            <X size={18} strokeWidth={2} />
          </button>
        </div>
      </div>
      <div className="panel-tijelo" ref={tijelo}>
        {pokazatelj === 'vazduh' ? <Vazduh podaci={podaci} />
          : <Struja podaci={podaci} pokazatelj={pokazatelj} poredjenje={poredjenje} naUkloniPoredjenje={naUkloniPoredjenje} />}
        <OstaliSada podaci={podaci} izabrani={pokazatelj} naIzbor={naIzbor} />
      </div>
    </div>
  )
}
