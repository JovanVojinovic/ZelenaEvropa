// „Moj dan" (G1): zaglavlje u jednom redu (grad i država, izbor mjesta, ⓘ), tri kartice-sažeci
// (Struja sada, Kad uključiti, Vazduh) i izabrana kartica preko cijele širine; ispod red sa vijestima.
import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Trash2 } from 'lucide-react'
import { preuzmi } from '../api'
import Izvori from '../komponente/Izvori'
import KarticeMojDan from '../komponente/KarticeMojDan'
import { NapomenaBezStruje, PanelStruja, PanelUticnica } from '../komponente/MojDanStruja'
import { PanelVazduh } from '../komponente/MojDanVazduh'
import Pojava from '../komponente/Pojava'
import { RedNovihVijesti } from '../komponente/Vijesti'
import {
  obrisiMojePodatke, PODRAZUMIJEVANO_MJESTO, procitajKarticuMojDan, procitajMjesto, sacuvajKarticuMojDan, sacuvajMjesto,
} from '../lib/lokalno'
import { idKartice, idSadrzaja, pocetnaKartica, prikaziKartice, prikazanaKartica } from '../mojDanKartice'

// Podaci uživo se na serveru osvježavaju jednom na sat; stranica ih ponovo učita svakih 10 minuta
const OSVJEZI_PRIKAZ_MS = 10 * 60 * 1000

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

// Izbor države i grada (desno u zaglavlju) i ⓘ sa napomenom o čuvanju podataka i brisanjem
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
        <span>Grad</span>
        <select value={izabrano.grad ?? ''} onChange={(e) => promijeni({ drzava: izabrano.drzava, grad: e.target.value })}>
          {gradovi.map((g) => (
            <option key={g.naziv} value={g.naziv}>{g.naziv}</option>
          ))}
        </select>
      </label>
      <Izvori samoIkona naslovProzora="Tvoji podaci" oznaka="O čuvanju podataka i brisanje" klasa="dugme-izvori-zaglavlje">
        <p>Država, grad i izabrana kartica pamte se samo u ovom pregledaču (bez naloga); ništa se ne čuva na serveru.</p>
        <button type="button" className="dugme dugme-obrubljeno dugme-obrisi" onClick={obrisi}>
          <Trash2 size={16} strokeWidth={2} aria-hidden="true" /> Obriši moje podatke
        </button>
        <p className="izbor-napomena" role="status">
          {obrisano ? 'Obrisano. Ovaj pregledač više ne pamti tvoju državu, grad, karticu ni temu.' : ''}
        </p>
      </Izvori>
    </div>
  )
}

function KosturPanela() {
  return (
    <div className="panel-md" aria-hidden="true">
      <div className="md-kolona">
        <div className="skeleton skeleton-naslov" />
        <div className="skeleton skeleton-brojka" />
        <div className="skeleton skeleton-blok" />
      </div>
      <div className="md-kolona">
        <div className="skeleton skeleton-grafik" />
      </div>
    </div>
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
  // Izabrana kartica: iz linka (?kartica=), inače sačuvana u pregledaču, inače „struja"
  const [parametri, setParametri] = useSearchParams()
  const [sacuvanaKartica, setSacuvanaKartica] = useState(procitajKarticuMojDan)
  const kartica = pocetnaKartica(parametri.get('kartica'), sacuvanaKartica)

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
    setSacuvanaKartica(null)
    setObrisano(true)
  }
  // Izbor kartice: u pregledač i u link (replace: bez novog koraka u istoriji za svaki klik)
  const izaberiKarticu = (id) => {
    sacuvajKarticuMojDan(id)
    setSacuvanaKartica(id)
    const novi = new URLSearchParams(parametri)
    novi.set('kartica', id)
    setParametri(novi, { replace: true })
  }

  const tekuci = odgovor?.kljuc === kljuc ? odgovor : null
  const podaci = tekuci?.podaci
  // Traka sa karticama: za države bez struje uživo (iz spiska država) ni dok se podaci učitavaju
  const drzavaIzListe = liste?.drzave.find((d) => d.iso3 === drzava)
  const imaStruju = prikaziKartice(drzavaIzListe, podaci)
  const prikazana = prikazanaKartica(kartica, imaStruju)
  const nazivDrzave = drzavaIzListe?.naziv

  const sadrzaj = !podaci ? <KosturPanela />
    : prikazana === 'struja' ? <PanelStruja key={`s-${podaci.drzava.iso3}`} podaci={podaci} />
      : prikazana === 'uticnica' ? <PanelUticnica key={`u-${podaci.drzava.iso3}`} podaci={podaci} />
        : <PanelVazduh key={`v-${podaci.grad.naziv}`} podaci={podaci} />

  return (
    <section className="stranica-moj-dan">
      <Pojava className="zaglavlje-moj-dan">
        <div>
          <div className="natpis">Moj dan</div>
          <h1>{grad && nazivDrzave ? `${grad}, ${nazivDrzave}` : 'Moj dan'}</h1>
        </div>
        {liste && izabrano && (
          <IzborMjesta liste={liste} izabrano={izabrano} promijeni={promijeni} obrisi={obrisi} obrisano={obrisano} />
        )}
      </Pojava>

      {sporo && !podaci && !greskaListe && !tekuci?.greska && (
        <p className="poruka" role="status">Server se pokreće, prvo učitavanje može trajati do jednog minuta…</p>
      )}
      {(greskaListe || (!podaci && tekuci?.greska)) && (
        <div className="kartica blok-greska" role="alert">Podaci trenutno nisu dostupni. Pokušaj ponovo za nekoliko minuta.</div>
      )}

      {!greskaListe && !(tekuci?.greska && !podaci) && (
        <>
          {imaStruju && <KarticeMojDan izabrana={prikazana} naIzbor={izaberiKarticu} podaci={podaci} grad={grad} />}
          {podaci && !imaStruju && <NapomenaBezStruje podaci={podaci} />}
          {/* Izabrana kartica preko cijele širine; za državu bez struje samo Vazduh, bez trake sa karticama */}
          <Pojava
            className="kartica okvir-md"
            role={imaStruju ? 'tabpanel' : 'region'}
            id={imaStruju ? idSadrzaja(prikazana) : undefined}
            aria-labelledby={imaStruju ? idKartice(prikazana) : undefined}
            aria-label={imaStruju ? undefined : `Vazduh${grad ? ` · ${grad}` : ''}`}
            tabIndex={imaStruju ? 0 : undefined}
          >
            {sadrzaj}
          </Pojava>
        </>
      )}

      {podaci && <RedNovihVijesti iso3={podaci.drzava.iso3} naziv={podaci.drzava.naziv} />}
    </section>
  )
}
