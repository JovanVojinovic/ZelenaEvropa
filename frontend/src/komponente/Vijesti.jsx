// Prikaz vijesti: naslov, izvor, datum, kratak opis iz RSS-a, jezik, link ka originalu i slika za pregled
// linka koju objavljuje izvor (učitava se direktno sa sajta izvora, ne kopira se; uz nju „Foto: izvor").
// Bez punog teksta: cijela vijest je na sajtu izvora.
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, ExternalLink, Newspaper } from 'lucide-react'
import { preuzmi } from '../api'
import { brojNovihVijesti, datumVijesti, LOKAL } from '../lib/vijesti'

const JEZICI = {
  en: { kratko: 'EN', naziv: 'na engleskom' },
  sr: { kratko: 'SR', naziv: 'na srpskom' },
  cnr: { kratko: 'CG', naziv: 'na crnogorskom' },
}

function punoVrijeme(iso) {
  return new Date(iso).toLocaleString(LOKAL, { dateStyle: 'long', timeStyle: 'short' })
}

export function OznakaJezika({ jezik }) {
  const j = JEZICI[jezik] ?? { kratko: jezik.toUpperCase(), naziv: jezik }
  return (
    <span className="oznaka oznaka-jezik" title={`Vijest je ${j.naziv}`}>
      <span aria-hidden="true">{j.kratko}</span>
      <span className="vidljivo-samo-citacu">Jezik: {j.naziv}</span>
    </span>
  )
}

function LinkVijesti({ vijest, children, className }) {
  return (
    <a href={vijest.link} target="_blank" rel="noopener noreferrer" className={className}>
      {children}
    </a>
  )
}

// Slika za pregled linka: fiksna razmjera okvira (stranica se ne pomjera dok se slika učitava), učitava se tek
// kad se približi ekranu, bez slanja adrese naše stranice sajtu izvora (no-referrer). Ako se ne učita
// (sajt je obrisao ili blokira), cijeli okvir se sakrije i kartica izgleda kao kartica bez slike.
// alt="" jer je naslov vijesti odmah ispod; slika je i link ka članku, ali van redosljeda tastature
// (link sa naslovom je dovoljan za tastaturu i čitač ekrana).
function SlikaVijesti({ vijest }) {
  const [pala, setPala] = useState(false)
  if (!vijest.slika_url || pala) return null
  return (
    <figure className="vijest-slika">
      <a href={vijest.link} target="_blank" rel="noopener noreferrer" tabIndex={-1} aria-hidden="true">
        <img src={vijest.slika_url} alt="" loading="lazy" decoding="async" referrerPolicy="no-referrer"
          onError={() => setPala(true)} />
      </a>
      <figcaption>Foto: {vijest.izvor}</figcaption>
    </figure>
  )
}

// Kartica na stranici „Vijesti"; `nazivi` (iso3 -> naziv) se daje kad treba prikazati države
export function KarticaVijesti({ vijest, nazivi }) {
  const drzave = nazivi ? vijest.drzave.map((k) => nazivi[k] ?? k).join(', ') : ''
  return (
    <article className="kartica vijest-kartica">
      <SlikaVijesti key={vijest.slika_url} vijest={vijest} />
      <div className="vijest-meta">
        <span>
          <b>{vijest.izvor}</b>
          {drzave && <> · {drzave}</>}
        </span>
        <time dateTime={vijest.objavljeno} title={punoVrijeme(vijest.objavljeno)}>{datumVijesti(vijest.objavljeno)}</time>
      </div>
      <h3 className="vijest-naslov">
        <LinkVijesti vijest={vijest}>{vijest.naslov}</LinkVijesti>
      </h3>
      {vijest.opis && <p className="vijest-opis">{vijest.opis}</p>}
      <div className="vijest-dno">
        <OznakaJezika jezik={vijest.jezik} />
        <LinkVijesti vijest={vijest} className="vijest-link">
          Pročitaj na sajtu izvora <ExternalLink size={14} strokeWidth={2} aria-hidden="true" />
          <span className="vidljivo-samo-citacu"> (otvara se u novoj kartici)</span>
        </LinkVijesti>
      </div>
    </article>
  )
}

// Kratak red (panel države): naslov sa linkom, izvor, datum i jezik
export function RedVijesti({ vijest }) {
  return (
    <li className="red-vijesti-panel">
      <LinkVijesti vijest={vijest}>{vijest.naslov}</LinkVijesti>
      <span className="red-vijesti-meta">
        {vijest.izvor} · <time dateTime={vijest.objavljeno} title={punoVrijeme(vijest.objavljeno)}>{datumVijesti(vijest.objavljeno)}</time>
        {' · '}<OznakaJezika jezik={vijest.jezik} />
      </span>
    </li>
  )
}

// Panel države: posljednje 3 vijesti + „Sve vijesti →" (stranica filtrirana na tu državu)
export function VijestiDrzave({ iso3 }) {
  const [odgovor, setOdgovor] = useState(null)

  useEffect(() => {
    let aktivno = true
    preuzmi(`/api/vijesti?drzava=${iso3}&limit=3`)
      .then((d) => aktivno && setOdgovor({ iso3, vijesti: d.vijesti, greska: false }))
      .catch(() => aktivno && setOdgovor({ iso3, vijesti: [], greska: true }))
    return () => {
      aktivno = false
    }
  }, [iso3])

  const tekuci = odgovor?.iso3 === iso3 ? odgovor : null
  return (
    <section className="vijesti-panel" aria-label="Vijesti o državi">
      <div className="vijesti-panel-vrh">
        <h3>Vijesti</h3>
        <Link to={`/vijesti?drzava=${iso3}`} className="vijesti-sve">
          Sve vijesti <ArrowRight size={14} strokeWidth={2} aria-hidden="true" />
        </Link>
      </div>
      {!tekuci && (
        <div aria-hidden="true">
          <span className="skeleton skeleton-red" />
          <span className="skeleton skeleton-red" style={{ width: '70%' }} />
        </div>
      )}
      {tekuci?.greska && <p className="mali-tekst sporedno">Vijesti trenutno nisu dostupne.</p>}
      {tekuci && !tekuci.greska && tekuci.vijesti.length === 0 && (
        <p className="mali-tekst sporedno">Nema vijesti o ovoj državi u posljednjih 60 dana.</p>
      )}
      {tekuci && tekuci.vijesti.length > 0 && (
        <ul className="lista-vijesti-panel">
          {tekuci.vijesti.map((v) => <RedVijesti key={v.id} vijest={v} />)}
        </ul>
      )}
    </section>
  )
}

// „Moj dan": red „[Država]: N novih vijesti u posljednjih 7 dana →" (posljednjih 7 dana), vodi na stranicu filtriranu na državu
export function RedNovihVijesti({ iso3, naziv }) {
  const [odgovor, setOdgovor] = useState(null)

  useEffect(() => {
    let aktivno = true
    preuzmi(`/api/vijesti?drzava=${iso3}&limit=1`)
      .then((d) => aktivno && setOdgovor({ iso3, broj: d.novih_7_dana }))
      .catch(() => aktivno && setOdgovor({ iso3, broj: null }))
    return () => {
      aktivno = false
    }
  }, [iso3])

  const broj = odgovor?.iso3 === iso3 ? odgovor.broj : undefined
  if (broj === undefined || broj === null) return null // dok se učitava ili ako vijesti nisu dostupne, red se ne prikazuje
  return (
    <Link to={`/vijesti?drzava=${iso3}`} className="kartica red-vijesti">
      <Newspaper size={18} strokeWidth={2} aria-hidden="true" />
      <span>
        {naziv}: {broj > 0 ? brojNovihVijesti(broj) : 'nema novih vijesti'}
        <span className="red-vijesti-dodatak"> u posljednjih 7 dana</span>
      </span>
      <ArrowRight size={18} strokeWidth={2} aria-hidden="true" />
    </Link>
  )
}
