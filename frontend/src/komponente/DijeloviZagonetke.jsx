// Dijelovi zagonetke koje koriste stranica /zagonetka i traka na mapi.
// Tačno / netačno se nikad ne pokazuje samo bojom (i nikad zeleno/crveno): uvijek ikonica i riječ.
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowUp, CircleCheck, CircleX, Leaf, Lock, Radio } from 'lucide-react'
import { NAJVISE_LISTICA, adresaTraga, formatirajKm, formatirajOdbrojavanje } from '../zagonetka.js'

// Uvijek 6 listova (i u traci na mapi; tamo manji). Pun list: ispunjen; izgubljen: prazan obris, nagnut i
// malo spušten („uvenuo"). Razlika je u obliku i ispuni, ne u boji (nikad zeleno → crveno).
// Animacija venuća samo za list izgubljen dok je komponenta na ekranu; listovi izgubljeni ranije (učitavanje
// stranice) odmah su obrisi. Uz prefers-reduced-motion bez animacije (App.css).
export function Listici({ broj, najvise = NAJVISE_LISTICA, mali = false, velicina: zadata = null }) {
  const [pocetno] = useState(broj) // koliko je listova bilo kad se komponenta pojavila
  const opis = `${broj} od ${najvise} listića`
  const velicina = zadata ?? (mali ? 15 : 20)
  return (
    <span className={`listici${mali ? ' mali' : ''}`} role="img" aria-label={opis} title={opis}>
      {Array.from({ length: najvise }, (_, i) => {
        const stanje = i < broj ? 'pun' : i < pocetno ? 'potrosen vene' : 'potrosen'
        return <Leaf key={i} size={velicina} strokeWidth={2} aria-hidden="true" className={`listic ${stanje}`} />
      })}
    </span>
  )
}

// kratko: samo „9 od 41" (donji list na telefonu, da stane u jedan red); riječ ostaje za čitač ekrana
export function Odgovara({ broj, ukupno, kratko = false }) {
  return (
    <span className="odgovara" title="Koliko država odgovara svim dosadašnjim tragovima (bez već pogađanih)">
      <span className={kratko ? 'vidljivo-samo-citacu' : undefined}>Odgovara </span><b>{broj}</b> od {ukupno}
    </span>
  )
}

// igra: vrsta igre u toku (link vodi na mapu sa karticom zagonetke); null kad je igra završena
export function Trag({ trag, ukupno = NAJVISE_LISTICA, otvoren = true, igra = null }) {
  return (
    <li className="trag">
      <span className="trag-broj" aria-hidden="true">{trag.redni}</span>
      <div className="trag-tijelo">
        <span className="vidljivo-samo-citacu">Trag {trag.redni} od {ukupno}: </span>
        <p>{trag.tekst}</p>
        {trag.zamjenjuje && (
          <p className="trag-napomena">
            Raniji trag uživo više ne važi (struja se promijenila u posljednja 24 sata), pa ga zamjenjuje ovaj.
          </p>
        )}
        {otvoren && (
          <div className="trag-dno">
            {trag.uzivo && <span className="oznaka"><Radio size={12} strokeWidth={2} aria-hidden="true" /> uživo</span>}
            <Link className="dugme-link mali" to={adresaTraga(trag.link, igra)}>Traži na sajtu →</Link>
          </div>
        )}
      </div>
    </li>
  )
}
// Zaključani tragovi: na računaru svaki u svom redu; na telefonu (do 640 px) jedan tanak red, da polje za odgovor
// bude bliže vrhu (CSS prikazuje jedno ili drugo)
export function ZakljucaniTragovi({ od, do: doRednog }) {
  if (doRednog < od) return null
  const broj = doRednog - od + 1
  const naziv = broj === 1 ? `Trag ${od}` : `Tragovi ${od}–${doRednog}`
  return (
    <>
      {Array.from({ length: broj }, (_, i) => <ZakljucanTrag key={od + i} redni={od + i} />)}
      <li className="trag zakljucan zakljucani-kratko">
        <Lock size={13} strokeWidth={2} aria-hidden="true" />
        <span>{naziv}: posle pokušaja ili pomoći</span>
      </li>
    </>
  )
}

export function ZakljucanTrag({ redni }) {
  return (
    <li className="trag zakljucan">
      <span className="trag-broj" aria-hidden="true"><Lock size={13} strokeWidth={2} /></span>
      <div className="trag-tijelo"><p>Trag {redni}: otkriva se posle pokušaja ili pomoći.</p></div>
    </li>
  )
}

// Strelica od pogođene ka traženoj državi (0° = sjever)
export function Strelica({ stepeni, velicina = 16 }) {
  return (
    <ArrowUp size={velicina} strokeWidth={2.25} aria-hidden="true" className="strelica-smjera"
      style={{ transform: `rotate(${Math.round(stepeni)}deg)` }} />
  )
}

export function Pokusaj({ p }) {
  if (p.tacno) {
    return (
      <li className="pokusaj tacno">
        <CircleCheck size={18} strokeWidth={2} aria-hidden="true" />
        <span><b>Tačno:</b> {p.naziv}</span>
      </li>
    )
  }
  return (
    <li className="pokusaj">
      <CircleX size={18} strokeWidth={2} aria-hidden="true" />
      <span><b>Nije</b> {p.naziv}</span>
      <span className="pokusaj-smjer">
        <Strelica stepeni={p.smjer_stepeni ?? 0} />
        {formatirajKm(p.km ?? 0)} · tražena je na {p.smjer}
      </span>
    </li>
  )
}

// Odbrojavanje do sljedeće dnevne zagonetke (ponoć u Podgorici, vrijeme šalje server)
export function Odbrojavanje({ do: doIso, naKraj }) {
  const cilj = new Date(doIso).getTime()
  const [sada, setSada] = useState(() => Date.now())
  useEffect(() => {
    const t = setInterval(() => setSada(Date.now()), 1000)
    return () => clearInterval(t)
  }, [])
  const ostalo = cilj - sada
  useEffect(() => {
    if (ostalo <= 0) naKraj?.()
  }, [ostalo <= 0]) // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <span className="odbrojavanje">
      Sljedeća zagonetka za <b className="brojka">{formatirajOdbrojavanje(ostalo)}</b>
    </span>
  )
}
