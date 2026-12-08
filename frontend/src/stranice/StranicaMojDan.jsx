import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, MapPin, Newspaper, Trash2 } from 'lucide-react'
import { preuzmi } from '../api'
import { BlokStruja, BlokUticnica } from '../komponente/MojDanStruja'
import { BlokVazduh } from '../komponente/MojDanVazduh'
import Pojava from '../komponente/Pojava'
import { obrisiMojePodatke, PODRAZUMIJEVANO_MJESTO, procitajMjesto, sacuvajMjesto } from '../lib/lokalno'

// Podaci uživo se na serveru osvježavaju jednom na sat; stranica ih ponovo učita svakih 10 minuta
const OSVJEZI_PRIKAZ_MS = 10 * 60 * 1000
// Red „Nove vijesti za [državu] →" se prikazuje tek kad budu gotove vijesti (korak 6)
const VIJESTI_SPREMNE = false

const poAzbuci = (a, b) => a.naziv.localeCompare(b.naziv, 'sr-Latn')

// Izabrano mjesto uskladi sa listama sa servera: nepoznata država → podrazumijevana,
// grad koji nije na listi te države → glavni grad
function uskladi(mjesto, liste) {
  if (!liste) return null
  const drzava = liste.drzave.some((d) => d.iso3 === mjesto.drzava) ? mjesto.drzava : PODRAZUMIJEVANO_MJESTO.drzava
  const gradovi = liste.gradovi.filter((g) => g.iso3 === drzava)
  const grad = gradovi.find((g) => g.naziv === mjesto.grad) ?? gradovi.find((g) => g.glavni_grad) ?? gradovi[0]
  return { drzava, grad: grad?.naziv ?? null }
}

function IzborMjesta({ liste, izabrano, promijeni, obrisi, obrisano }) {
  const drzave = useMemo(() => {
    const saGradom = new Set(liste.gradovi.map((g) => g.iso3))
    return liste.drzave.filter((d) => saGradom.has(d.iso3)).sort(poAzbuci)
  }, [liste])
  const gradovi = liste.gradovi.filter((g) => g.iso3 === izabrano.drzava)

  const izaberiDrzavu = (iso3) => {
    const glavni = liste.gradovi.find((g) => g.iso3 === iso3 && g.glavni_grad)
    promijeni({ drzava: iso3, grad: glavni?.naziv ?? null })
  }

  return (
    <Pojava className="kartica izbor-mjesta">
      <div className="izbor-polja">
        <label className="polje">
          <span>Država</span>
          <select value={izabrano.drzava} onChange={(e) => izaberiDrzavu(e.target.value)}>
            {drzave.map((d) => (
              <option key={d.iso3} value={d.iso3}>{d.naziv}</option>
            ))}
          </select>
        </label>
        <label className="polje">
          <span>Grad (za vazduh)</span>
          <select value={izabrano.grad ?? ''} onChange={(e) => promijeni({ drzava: izabrano.drzava, grad: e.target.value })}>
            {gradovi.map((g) => (
              <option key={g.naziv} value={g.naziv}>{g.naziv}</option>
            ))}
          </select>
        </label>
        <button type="button" className="dugme dugme-obrubljeno dugme-obrisi" onClick={obrisi}>
          <Trash2 size={16} strokeWidth={2} aria-hidden="true" /> Obriši moje podatke
        </button>
      </div>
      <p className="izbor-napomena" role="status">
        {obrisano
          ? 'Obrisano. Ovaj pregledač više ne pamti tvoju državu, grad ni temu.'
          : 'Država, grad i tema pamte se samo u ovom pregledaču (bez naloga); ništa se ne čuva na serveru.'}
      </p>
    </Pojava>
  )
}

function KosturBloka({ red }) {
  return (
    <Pojava red={red} className="kartica blok-moj-dan" aria-hidden="true">
      <div className="skeleton skeleton-naslov" />
      <div className="skeleton skeleton-brojka" />
      <div className="skeleton skeleton-blok" />
      <div className="skeleton skeleton-red" />
    </Pojava>
  )
}

export default function StranicaMojDan() {
  const [mjesto, setMjesto] = useState(procitajMjesto)
  const [obrisano, setObrisano] = useState(false)
  const [liste, setListe] = useState(null)
  const [greskaListe, setGreskaListe] = useState(false)
  // Odgovor se pamti sa ključem (država|grad), pa se „učitava" izvodi iz toga, bez dodatnog stanja
  const [odgovor, setOdgovor] = useState(null)
  const [osvjezavanje, setOsvjezavanje] = useState(0)
  const [sporo, setSporo] = useState(false)

  // Ako server spava (besplatni hosting), prvo učitavanje traje duže: posle 4 s prikaži objašnjenje (kao na mapi)
  useEffect(() => {
    const tajmer = setTimeout(() => setSporo(true), 4000)
    return () => clearTimeout(tajmer)
  }, [])

  useEffect(() => {
    let aktivno = true
    Promise.all([preuzmi('/api/drzave'), preuzmi('/api/gradovi')])
      .then(([drzave, gradovi]) => aktivno && setListe({ drzave, gradovi }))
      .catch(() => aktivno && setGreskaListe(true))
    return () => {
      aktivno = false
    }
  }, [])

  const izabrano = useMemo(() => uskladi(mjesto, liste), [mjesto, liste])
  const drzava = izabrano?.drzava
  const grad = izabrano?.grad
  const kljuc = drzava ? `${drzava}|${grad ?? ''}` : null

  useEffect(() => {
    if (!kljuc) return
    let aktivno = true
    const upit = new URLSearchParams({ drzava })
    if (grad) upit.set('grad', grad)
    preuzmi(`/api/moj-dan?${upit}`)
      .then((podaci) => aktivno && setOdgovor({ kljuc, podaci, greska: null }))
      .catch((e) => aktivno && setOdgovor((s) => ({ kljuc, podaci: s?.kljuc === kljuc ? s.podaci : null, greska: e.message })))
    return () => {
      aktivno = false
    }
  }, [kljuc, drzava, grad, osvjezavanje])

  useEffect(() => {
    const id = setInterval(() => setOsvjezavanje((n) => n + 1), OSVJEZI_PRIKAZ_MS)
    return () => clearInterval(id)
  }, [])

  const promijeni = (novo) => {
    sacuvajMjesto(novo)
    setMjesto(novo)
    setObrisano(false)
  }
  const obrisi = () => {
    obrisiMojePodatke()
    setMjesto({ ...PODRAZUMIJEVANO_MJESTO })
    setObrisano(true)
  }

  const tekuci = odgovor?.kljuc === kljuc ? odgovor : null
  const podaci = tekuci?.podaci

  return (
    <section className="stranica-moj-dan">
      <Pojava className="naslov-stranice">
        <div className="natpis">Moj dan</div>
        <h1>Struja i vazduh u tvom gradu</h1>
        <p className="podnaslov">
          Koliko je struja sada čista, kada je najbolje uključiti veš-mašinu i kakav je vazduh danas.
        </p>
      </Pojava>

      {sporo && !podaci && !greskaListe && !tekuci?.greska && (
        <p className="poruka" role="status">Server se pokreće, prvo učitavanje može trajati do jednog minuta…</p>
      )}
      {greskaListe && (
        <div className="kartica blok-greska" role="alert">Podaci trenutno nisu dostupni. Pokušaj ponovo za nekoliko minuta.</div>
      )}
      {liste && izabrano && (
        <IzborMjesta liste={liste} izabrano={izabrano} promijeni={promijeni} obrisi={obrisi} obrisano={obrisano} />
      )}

      {podaci && (
        <p className="mjesto-naslov">
          <MapPin size={16} strokeWidth={2} aria-hidden="true" /> {podaci.grad.naziv}, {podaci.drzava.naziv}
        </p>
      )}

      <div className="moj-dan-mreza">
        {podaci && (
          <>
            <BlokStruja key={`s-${podaci.drzava.iso3}`} podaci={podaci} />
            <BlokUticnica key={`u-${podaci.drzava.iso3}`} podaci={podaci} />
            <BlokVazduh key={`v-${podaci.grad.naziv}`} podaci={podaci} />
          </>
        )}
        {!podaci && !tekuci?.greska && [0, 1, 2].map((r) => <KosturBloka key={r} red={r} />)}
        {podaci && VIJESTI_SPREMNE && (
          <Link to={`/vijesti?drzava=${podaci.drzava.iso3}`} className="kartica red-vijesti">
            <Newspaper size={18} strokeWidth={2} aria-hidden="true" />
            <span>Nove vijesti za {podaci.drzava.naziv}</span>
            <ArrowRight size={18} strokeWidth={2} aria-hidden="true" />
          </Link>
        )}
        {!podaci && tekuci?.greska && (
          <div className="kartica blok-greska" role="alert">Podaci trenutno nisu dostupni. Pokušaj ponovo za nekoliko minuta.</div>
        )}
      </div>
    </section>
  )
}
