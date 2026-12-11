import { brojClanica, formatirajBroj, intervalSata, jeUdio, kadaJe, KLASE, opisKlase, rasponKlase, ZONA_EU } from '../formati'
import { BOJE_AQI } from '../tekstovi'

// Kratki nazivi klasa za legendu na telefonu (puni opis je u title, za prelaz mišem)
const KRATKO = {
  mnogo_bolje: 'mnogo bolje (> 30 %)',
  bolje: 'bolje (10–30 %)',
  blizu: 'blizu prosjeka (± 10 %)',
  losije: 'lošije (10–30 %)',
  mnogo_losije: 'mnogo lošije (> 30 %)',
}

// Legenda za skalu bolje → lošije prema prosjeku EU (godišnji pokazatelji i struja u režimu „Sada").
// Dvije varijante, bira ih CSS: na telefonu (do 900 px) lista ispod mape kao do sada; na desktopu (E3) jedan red
// od pet kvadratića sa „bolje"/„lošije" na krajevima i „nema podatka" u istom redu, a pragovi su u title/aria-label.
// eu: prosjek EU za udio (%); tada legenda pokazuje stvarne raspone („bolje (27,5–32,5 %)") umjesto „10–30 %"
const NAZIVI_KLASA = { mnogo_bolje: 'mnogo bolje', bolje: 'bolje', blizu: 'blizu prosjeka', losije: 'lošije', mnogo_losije: 'mnogo lošije' }

function LegendaSkale({ pokazatelj, eu = null }) {
  const smjer = pokazatelj.vece_je_bolje ? 'veće je bolje' : 'manje je bolje'
  const udio = jeUdio(pokazatelj.jedinica) && eu !== null && eu !== undefined
  const kratko = (k) => (udio ? `${NAZIVI_KLASA[k]} (${rasponKlase(k, eu, pokazatelj.vece_je_bolje)})` : KRATKO[k])
  const opis = (k) => (udio ? `${NAZIVI_KLASA[k]}: ${rasponKlase(k, eu, pokazatelj.vece_je_bolje)} (EU ${formatirajBroj(eu, '%')})`
    : opisKlase(k, pokazatelj.vece_je_bolje))
  return (
    <div className="legenda-kartica legenda-skale" role="group" aria-label={`Legenda: ${pokazatelj.naziv}, prema prosjeku EU, ${smjer}`}>
      <div className="legenda-telefon">
        <p className="legenda-naslov">
          <strong>{pokazatelj.naziv}</strong>
          <span className="sporedno">naspram prosjeka EU · {smjer}</span>
        </p>
        <ul>
          {KLASE.map((k) => (
            <li key={k.kljuc} title={udio ? opis(k.kljuc) : k.naziv}>
              <span className="kvadrat" style={{ background: `var(${k.boja})` }} />
              {kratko(k.kljuc)}
            </li>
          ))}
          <li>
            <span className="kvadrat bez-podatka" />
            nema podatka
          </li>
        </ul>
      </div>
      <div className="legenda-desktop">
        <p className="legenda-naslov-red" title={smjer}>
          <strong>{pokazatelj.naziv}</strong> · prema prosjeku EU
        </p>
        <div className="skala-red">
          <div className="skala">
            <div className="skala-kvadrati">
              {KLASE.map((k) => (
                <span key={k.kljuc} className="kvadrat" role="img" aria-label={opis(k.kljuc)}
                  title={opis(k.kljuc)} style={{ background: `var(${k.boja})` }} />
              ))}
            </div>
            <div className="skala-krajevi" aria-hidden="true"><span>bolje</span><span>lošije</span></div>
          </div>
          <span className="skala-nema">
            <span className="kvadrat bez-podatka" aria-hidden="true" /> nema podatka
          </span>
        </div>
      </div>
    </div>
  )
}

// Legenda u donjem lijevom uglu mape (na telefonu ispod mape)
export default function Legenda({ podaci }) {
  return <LegendaSkale pokazatelj={podaci.pokazatelj} eu={podaci.prosjek_eu?.vrijednost ?? null} />
}

// Sitan red ispod mape (E2): vidljiv je prosjek EU sa godinom; godine država i izvor su u „Izvori ⓘ" (IzvoriMape)
export function OpisMape({ podaci }) {
  const { pokazatelj, prosjek_eu: eu } = podaci
  if (!eu) return <>Za svaku državu posljednja dostupna godina ({rasponGodina(podaci)}).</>
  return <>Prosjek EU (EU27): <strong>{formatirajBroj(eu.vrijednost, pokazatelj.jedinica)}</strong> ({eu.godina}.)</>
}

function rasponGodina({ vrijednosti }) {
  const godine = vrijednosti.map((v) => v.godina)
  const najstarija = Math.min(...godine)
  const najnovija = Math.max(...godine)
  return najstarija === najnovija ? `${najnovija}` : `${najstarija}–${najnovija}`
}

export function IzvoriMape({ podaci }) {
  const { pokazatelj } = podaci
  return (
    <>
      <p>Za svaku državu posljednja dostupna godina ({rasponGodina(podaci)}).</p>
      {pokazatelj.opis && <p>{pokazatelj.opis}</p>}
      <p>
        Boje: odstupanje od prosjeka EU (EU27) · {pokazatelj.vece_je_bolje ? 'veće je bolje' : 'manje je bolje'};
        blizu prosjeka ± 10 %, bolje/lošije 10–30 %, mnogo bolje/lošije više od 30 %.
      </p>
      <p>Izvor: {pokazatelj.izvor}.</p>
    </>
  )
}

// ---------- Režim „Sada" ----------

// Legenda za struju uživo (ista skala kao godišnje) ili za vazduh (kategorije evropskog indeksa: riječi ostaju,
// jer to nije skala bolje/lošije prema EU; na desktopu dvije kolone i bez podnaslova, „procjena modela" u naslovu)
export function LegendaSada({ podaci }) {
  const { pokazatelj, kategorije } = podaci
  if (pokazatelj.kod !== 'vazduh') {
    const eu = podaci.prosjek_eu
    return <LegendaSkale pokazatelj={pokazatelj} eu={eu ? (pokazatelj.kod === 'oie' ? eu.udio_oie : eu.intenzitet) : null} />
  }
  return (
    <div className="legenda-kartica legenda-kategorije" aria-label={`Legenda: ${pokazatelj.naziv}`}>
      <p className="legenda-naslov" title="evropski indeks kvaliteta vazduha (EEA) · procjena modela">
        <strong>{pokazatelj.naziv}<span className="legenda-dodatak"> · procjena modela</span></strong>
        <span className="sporedno legenda-podnaslov">evropski indeks (EEA) · procjena modela</span>
      </p>
      <ul>
        {kategorije.map((k) => (
          <li key={k.kategorija}>
            <span className="kruzic" style={{ background: `var(${BOJE_AQI[k.kategorija]})` }} />
            {k.naziv} ({formatirajBroj(k.aqi_od)}{k.aqi_do !== null ? `–${formatirajBroj(k.aqi_do)}` : '+'})
          </li>
        ))}
        <li>
          <span className="kruzic bez-podatka" />
          nema podatka
        </li>
      </ul>
    </div>
  )
}

// Sitan red ispod mape u režimu „Sada" (E2): vidljivi su prosjek EU sa satom i vrijeme ažuriranja
// (po srednjoevropskom vremenu); članice, metoda, izvori i vremenska zona su u „Izvori ⓘ" (IzvoriSada)
export function OpisSada({ podaci }) {
  const { pokazatelj, prosjek_eu: eu, azurirano } = podaci
  const vazduh = pokazatelj.kod === 'vazduh'
  const azur = vazduh ? azurirano.vazduh : azurirano.struja
  const prosjek = !vazduh && eu
  return (
    <>
      {prosjek && (
        <>
          Prosjek EU:{' '}
          <strong>{formatirajBroj(pokazatelj.kod === 'oie' ? eu.udio_oie : eu.intenzitet, pokazatelj.jedinica)}</strong>{' '}
          ({intervalSata(eu.vrijeme, ZONA_EU)})
        </>
      )}
      {azur && <>{prosjek ? ' · ažurirano' : 'Ažurirano'} {kadaJe(azur, ZONA_EU)}</>}
    </>
  )
}

export function IzvoriSada({ podaci }) {
  const { pokazatelj, prosjek_eu: eu } = podaci
  const vazduh = pokazatelj.kod === 'vazduh'
  return (
    <>
      {!vazduh && eu && (
        <p>
          Prosjek EU: {brojClanica(eu.broj_drzava)}, ponderisan proizvodnjom. Za svaku državu posljednji potpuni sat,
          poređen sa prosjekom EU iz istog sata (ako ga za taj sat nema, iz najbližeg). „Stariji podatak": posljednji
          sat završen prije više od 3 sata; takva država je obojena prema posljednjim potpunim podacima.
        </p>
      )}
      {vazduh && <p>Vrijednosti za tekući sat u glavnom gradu; procjena modela (CAMS, ~11 km), ne mjerenje stanice.</p>}
      <p>Izvor: {pokazatelj.izvor}.</p>
      <p>Vremena po srednjoevropskom vremenu.</p>
    </>
  )
}
