import { formatirajBroj, intervalSata, kadaJe, KLASE, ZONA_EU } from '../formati'
import { BOJE_AQI } from '../tekstovi'

// Kratki nazivi klasa za malu legendu na mapi (puni opis je u title, za prelaz mišem)
const KRATKO = {
  mnogo_bolje: 'mnogo bolje (> 30 %)',
  bolje: 'bolje (10–30 %)',
  blizu: 'blizu prosjeka (± 10 %)',
  losije: 'lošije (10–30 %)',
  mnogo_losije: 'mnogo lošije (> 30 %)',
}

// Mala legenda u donjem lijevom uglu mape
export default function Legenda({ podaci }) {
  const { pokazatelj } = podaci
  return (
    <div className="legenda-kartica" aria-label={`Legenda: ${pokazatelj.naziv}`}>
      <p className="legenda-naslov">
        <strong>{pokazatelj.naziv}</strong>
        <span className="sporedno">
          naspram prosjeka EU · {pokazatelj.vece_je_bolje ? 'veće je bolje' : 'manje je bolje'}
        </span>
      </p>
      <ul>
        {KLASE.map((k) => (
          <li key={k.kljuc} title={k.naziv}>
            <span className="kvadrat" style={{ background: `var(${k.boja})` }} />
            {KRATKO[k.kljuc]}
          </li>
        ))}
        <li>
          <span className="kvadrat bez-podatka" />
          nema podatka
        </li>
      </ul>
    </div>
  )
}

// Sitan red ispod mape (E2): vidljiv je prosjek EU sa godinom; godine država i izvor su u „Izvori ⓘ" (IzvoriMape)
export function OpisMape({ podaci }) {
  const { pokazatelj, prosjek_eu: eu } = podaci
  if (!eu) return <>Za svaku državu posljednja dostupna godina ({rasponGodina(podaci)}).</>
  return <>Prosjek EU (EU27): <strong>{formatirajBroj(eu.vrijednost, pokazatelj.jedinica)}</strong> ({eu.godina})</>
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
      <p>
        Boje: odstupanje od prosjeka EU (EU27) · {pokazatelj.vece_je_bolje ? 'veće je bolje' : 'manje je bolje'};
        blizu prosjeka ± 10 %, bolje/lošije 10–30 %, mnogo bolje/lošije više od 30 %.
      </p>
      <p>Izvor: {pokazatelj.izvor}.</p>
    </>
  )
}

// ---------- Režim „Sada" ----------

// Legenda za struju uživo (ista skala kao godišnje) ili za vazduh (kategorije evropskog indeksa)
export function LegendaSada({ podaci }) {
  const { pokazatelj, kategorije } = podaci
  if (pokazatelj.kod === 'vazduh') {
    return (
      <div className="legenda-kartica" aria-label={`Legenda: ${pokazatelj.naziv}`}>
        <p className="legenda-naslov">
          <strong>{pokazatelj.naziv}</strong>
          <span className="sporedno">evropski indeks (EEA) · procjena modela</span>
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
  return (
    <div className="legenda-kartica" aria-label={`Legenda: ${pokazatelj.naziv}`}>
      <p className="legenda-naslov">
        <strong>{pokazatelj.naziv}</strong>
        <span className="sporedno">
          naspram prosjeka EU · {pokazatelj.vece_je_bolje ? 'veće je bolje' : 'manje je bolje'}
        </span>
      </p>
      <ul>
        {KLASE.map((k) => (
          <li key={k.kljuc} title={k.naziv}>
            <span className="kvadrat" style={{ background: `var(${k.boja})` }} />
            {KRATKO[k.kljuc]}
          </li>
        ))}
        <li>
          <span className="kvadrat bez-podatka" />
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
          Prosjek EU: {eu.broj_drzava} članica, ponderisan proizvodnjom. Za svaku državu posljednji potpuni sat;
          države koje kasne obojene su prema posljednjim potpunim podacima.
        </p>
      )}
      {vazduh && <p>Vrijednosti za tekući sat u glavnom gradu; procjena modela (CAMS, ~11 km), ne mjerenje stanice.</p>}
      <p>Izvor: {pokazatelj.izvor}.</p>
      <p>Vremena po srednjoevropskom vremenu.</p>
    </>
  )
}
