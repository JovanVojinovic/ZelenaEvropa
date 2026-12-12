// Zagonetka u toku (dnevna ili „Vježbaj") na stranici sa mapom.
// Računar: kompaktna kartica gore lijevo preko mape (svi tragovi u kratkoj verziji, klik na red otvara cijelu
// rečenicu i „Traži na sajtu →"); skuplja se u pilulu. Telefon (do 768 px): donji list koji se izvlači.
// Stanje igre čuva useIgra (localStorage), pa se napredak ne gubi između stranica.
import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ChevronDown, ChevronUp, ChevronsUpDown, Globe, HelpCircle, Lock, Map as MapaIkona, MapPin, PanelRight, Table2, X, Zap,
} from 'lucide-react'
import { bezPokreta } from '../pokret'
import { useDrzaveZagonetke, useIgra } from '../useIgra'
import {
  NAJVISE_LISTICA, OPIS_GRUPE, VJEZBA, adresaTraga, brojListica, formatirajKm, grupaTraga, kratkiTrag,
} from '../zagonetka.js'
import PoljePogadjanja from './PoljePogadjanja'
import { Listici, Odgovara, Strelica } from './DijeloviZagonetke'

// Posle pogotka mapa leti do države i slavi; „Pogođeno!" se pojavi dok listovi još padaju (let 0,6 s + ~0,5 s)
const TRAJANJE_SLAVLJA_MS = 1100

const IKONE_GRUPA = { mapa: MapaIkona, tabela: Table2, panel: PanelRight, opste: Globe, uzivo: Zap, susjed: MapPin }

function IkonaVrste({ vrsta, velicina = 14 }) {
  const grupa = grupaTraga(vrsta)
  const Ikona = IKONE_GRUPA[grupa]
  return <Ikona size={velicina} strokeWidth={2} aria-hidden="true" className="zk-ikona" />
}

const tekstZakljucanog = (redni) => (redni === NAJVISE_LISTICA ? 'susjed – posljednji trag' : 'posle promašaja ili Pomoći')

// Zajedničko za karticu i donji list: igra, pogađanje, slavlje posle pogotka
function useZagonetkaNaMapi(vrsta, naPogodak) {
  const igra = useIgra(vrsta, { samoSacuvana: true })
  const drzave = useDrzaveZagonetke()
  const [posljednji, setPosljednji] = useState(null)
  const [slavi, setSlavi] = useState(false)
  const naPokusaj = async (iso3) => {
    const odgovor = await igra.pogadjaj(iso3)
    setPosljednji(odgovor)
    if (odgovor?.tacno) {
      naPogodak?.(iso3)
      if (!bezPokreta()) {
        setSlavi(true)
        setTimeout(() => setSlavi(false), TRAJANJE_SLAVLJA_MS)
      }
    }
    return odgovor
  }
  return { ...igra, drzave, posljednji, slavi, naPokusaj }
}

// Kraj igre: kartica ostaje dok se ne zatvori ili dok se na mapi ne izabere nešto drugo (tada nestaje)
function Kraj({ s, vrsta, naZatvori }) {
  const nazad = vrsta === VJEZBA ? '/zagonetka?rezim=vjezba' : '/zagonetka'
  return (
    <p className="zk-kraj">
      <b>{s.pogodjeno ? 'Pogođeno!' : 'Igra je završena.'}</b>{' '}
      <Link to={nazad}>Pogledaj rješenje i šta si naučio →</Link>{' '}
      <button type="button" className="dugme-link mali" onClick={naZatvori}>Zatvori</button>
    </p>
  )
}

function DugmeZatvori({ naZatvori }) {
  return (
    <button type="button" className="dugme-ikona zk-zatvori" onClick={naZatvori}
      aria-label="Zatvori zagonetku na mapi (igra ostaje sačuvana na stranici Zagonetka)"
      title="Zatvori (igra ostaje sačuvana)">
      <X size={16} strokeWidth={2} />
    </button>
  )
}

function Status({ posljednji }) {
  return (
    <p className="vidljivo-samo-citacu" role="status" aria-live="polite">
      {posljednji ? (posljednji.tacno ? `Tačno: ${posljednji.naziv}.` : `Nije ${posljednji.naziv}. Novi trag je otkriven.`) : ''}
    </p>
  )
}

function DugmePomoci({ s, zauzeto, pomoc }) {
  return (
    <button type="button" className="dugme dugme-obrubljeno zk-pomoc" onClick={pomoc}
      disabled={zauzeto || !s.pomoc_dozvoljena}
      title={s.pomoc_dozvoljena ? 'Otkriva sljedeći trag bez pogađanja (−1 listić)' : 'Pomoć nije moguća sa jednim listićem ili kad su svi tragovi otkriveni'}>
      <HelpCircle size={14} strokeWidth={2} aria-hidden="true" /> Pomoć
    </button>
  )
}

// Pogrešni pokušaji: strelica ka traženoj državi i udaljenost
function Pokusaji({ pokusaji }) {
  const pogresni = pokusaji.filter((p) => !p.tacno)
  if (!pogresni.length) return null
  return (
    <ul className="zk-pokusaji" aria-label="Pogrešni pokušaji">
      {pogresni.map((p) => (
        <li key={p.iso3} title={`Nije ${p.naziv}: tražena je ${formatirajKm(p.km ?? 0)} na ${p.smjer}`}>
          <Strelica stepeni={p.smjer_stepeni ?? 0} velicina={11} />
          <span className="vidljivo-samo-citacu">Nije</span> {p.naziv} {formatirajKm(p.km ?? 0)}
          <span className="vidljivo-samo-citacu">, na {p.smjer}</span>
        </li>
      ))}
    </ul>
  )
}

// ---------- Računar: kartica gore lijevo preko mape ----------

export function KarticaZagonetke({ vrsta, skupljena, naSkupi, naPogodak, naZatvori }) {
  const igra = useZagonetkaNaMapi(vrsta, naPogodak)
  const [otvoren, setOtvoren] = useState(null) // redni broj otvorenog traga (najviše jedan)
  const s = igra.zapis?.stanje
  if (!s) return null
  const kraj = s.kraj && !igra.slavi
  const najnoviji = s.tragovi.length

  if (skupljena) {
    return (
      <button type="button" className="zk-pilula" onClick={() => naSkupi(false)} aria-expanded="false"
        aria-label={`Otvori zagonetku: trag ${najnoviji} od ${NAJVISE_LISTICA}, ${brojListica(s.listici)}`}>
        <ChevronsUpDown size={14} strokeWidth={2} aria-hidden="true" />
        {vrsta === VJEZBA ? 'Vježba' : 'Zagonetka'} · trag {najnoviji}/{NAJVISE_LISTICA} · {brojListica(s.listici)}
      </button>
    )
  }

  const zakljucani = Array.from({ length: NAJVISE_LISTICA - s.tragovi.length }, (_, i) => s.tragovi.length + i + 1)
  return (
    <section className="zk-kartica" aria-label="Zagonetka u toku">
      <div className="zk-vrh">
        <h2 className="zk-naslov">{vrsta === VJEZBA ? 'Vježba' : 'Zagonetka'}</h2>
        <button type="button" className="dugme-ikona zk-skupi" onClick={() => naSkupi(true)} aria-expanded="true"
          aria-label="Skupi zagonetku" title="Skupi zagonetku">
          <ChevronDown size={16} strokeWidth={2} />
        </button>
        <DugmeZatvori naZatvori={naZatvori} />
      </div>
      {/* „Odgovara X od 41" je uz listiće, a ne u zaglavlju: tamo je gurao dugme X van kartice */}
      <div className="zk-stanje">
        <Listici broj={s.listici} najvise={s.najvise_listica} velicina={18} />
        {!s.kraj && <Odgovara broj={s.odgovara} ukupno={s.ukupno_drzava} />}
      </div>

      <ol className={`zk-tragovi${otvoren ? ' ima-otvoren' : ''}`}>
        {s.tragovi.map((t) => {
          const jeOtvoren = otvoren === t.redni
          return (
            <li key={t.redni} className={`zk-red${t.redni === najnoviji ? ' najnoviji' : ''}${jeOtvoren ? ' otvoren' : ''}`}>
              <button type="button" className="zk-trag" aria-expanded={jeOtvoren}
                onClick={() => setOtvoren(jeOtvoren ? null : t.redni)}>
                <span className="zk-broj" aria-hidden="true">{t.redni}</span>
                <IkonaVrste vrsta={t.vrsta} />
                <span className="vidljivo-samo-citacu">Trag {t.redni} ({OPIS_GRUPE[grupaTraga(t.vrsta)]}): </span>
                <span className="zk-kratko">{kratkiTrag(t)}</span>
              </button>
              {jeOtvoren && (
                <div className="zk-detalj">
                  <p>{t.tekst}</p>
                  {t.zamjenjuje && (
                    <p className="sporedno">Raniji trag uživo više ne važi (struja se promijenila), pa ga zamjenjuje ovaj.</p>
                  )}
                  <Link className="dugme-link mali" to={adresaTraga(t.link, vrsta)}>Traži na sajtu →</Link>
                </div>
              )}
            </li>
          )
        })}
        {!s.kraj && zakljucani.map((r) => (
          <li key={r} className="zk-red zakljucan">
            <span className="zk-trag">
              <span className="zk-broj" aria-hidden="true">{r}</span>
              <Lock size={14} strokeWidth={2} aria-hidden="true" className="zk-ikona" />
              <span className="vidljivo-samo-citacu">Trag {r} je zaključan: </span>
              <span className="zk-kratko">{tekstZakljucanog(r)}</span>
            </span>
          </li>
        ))}
      </ol>

      <Pokusaji pokusaji={igra.zapis.pokusaji} />
      {kraj ? <Kraj s={s} vrsta={vrsta} naZatvori={naZatvori} /> : (
        <PoljePogadjanja drzave={igra.drzave} pogadjane={igra.zapis.pokusaji.map((p) => p.iso3)}
          naPokusaj={igra.naPokusaj} onemoguceno={igra.zauzeto || igra.slavi} kompaktno>
          <DugmePomoci s={s} zauzeto={igra.zauzeto || igra.slavi} pomoc={igra.pomoc} />
        </PoljePogadjanja>
      )}
      <Status posljednji={igra.posljednji} />
      {igra.greska && <p className="poruka poruka-greska" role="alert">{igra.greska}</p>}
    </section>
  )
}

// ---------- Telefon: donji list koji se izvlači ----------

const PRAG_POVLACENJA = 40 // px: toliko povlačenja gore/dolje izvlači ili skuplja list

// Tri stanja: tanka traka (samo „Zagonetka · trag 3/6 · 4 listića", da se vidi skoro cijela mapa), skupljen
// (posljednji trag i pogađanje) i izvučen (svi tragovi). Povlačenje ručke gore/dolje ide stanje po stanje.
export function ListZagonetke({ vrsta, naPogodak, naZatvori }) {
  const igra = useZagonetkaNaMapi(vrsta, naPogodak)
  const [izvucen, setIzvucen] = useState(false)
  const [tanka, setTanka] = useState(false)
  const [povlacenje, setPovlacenje] = useState(0)
  const pocetak = useRef(null)
  const vuceno = useRef(false) // posle povlačenja ručke klik se ne računa
  const list = useRef(null)
  const s = igra.zapis?.stanje

  // Visina skupljenog lista: stranica dobija toliko prostora na dnu, da list ne prekrije kraj sadržaja
  useEffect(() => {
    const el = list.current
    if (!el || izvucen) return
    const postavi = () => document.documentElement.style.setProperty('--visina-lista-zagonetke', `${el.offsetHeight}px`)
    postavi()
    const ro = new ResizeObserver(postavi)
    ro.observe(el)
    return () => ro.disconnect()
  }, [izvucen, tanka, s])
  useEffect(() => () => document.documentElement.style.removeProperty('--visina-lista-zagonetke'), [])

  // Izvučen list zauzme ~70 % ekrana: stranica se pomjeri tako da mapa bude odmah ispod gornje trake,
  // pa ostaje vidljiva i upotrebljiva iznad lista
  useEffect(() => {
    if (!izvucen) return
    const mapa = document.querySelector('.mapa-kartica')
    if (!mapa) return
    const traka = parseFloat(getComputedStyle(mapa).getPropertyValue('--visina-trake')) || 64
    const vrh = mapa.getBoundingClientRect().top + window.scrollY - traka - 8
    window.scrollTo({ top: Math.max(0, vrh), behavior: bezPokreta() ? 'auto' : 'smooth' })
  }, [izvucen])

  // Dodir na mapu skuplja izvučen list
  useEffect(() => {
    if (!izvucen) return
    const naDodir = (e) => {
      if (e.target.closest?.('.mapa-povrsina')) setIzvucen(false)
    }
    document.addEventListener('pointerdown', naDodir)
    return () => document.removeEventListener('pointerdown', naDodir)
  }, [izvucen])

  if (!s) return null
  const kraj = s.kraj && !igra.slavi
  const trag = s.tragovi[s.tragovi.length - 1]
  const zakljucani = Array.from({ length: NAJVISE_LISTICA - s.tragovi.length }, (_, i) => s.tragovi.length + i + 1)

  const naPocetakPovlacenja = (e) => {
    pocetak.current = e.clientY
    e.currentTarget.setPointerCapture?.(e.pointerId)
  }
  const naPovlacenje = (e) => {
    if (pocetak.current === null) return
    setPovlacenje(e.clientY - pocetak.current)
  }
  const naKrajPovlacenja = () => {
    if (pocetak.current === null) return
    if (povlacenje < -PRAG_POVLACENJA) {
      if (tanka) setTanka(false)
      else setIzvucen(true)
    } else if (povlacenje > PRAG_POVLACENJA) {
      if (izvucen) setIzvucen(false)
      else setTanka(true)
    }
    vuceno.current = Math.abs(povlacenje) > 6
    pocetak.current = null
    setPovlacenje(0)
  }
  const naPokusaj = async (iso3) => {
    const odgovor = await igra.naPokusaj(iso3)
    if (odgovor?.tacno) setIzvucen(false) // pogodak: mapa leti do države, list se skupi da se vidi
  }

  const rucka = (
    <button type="button" className="lz-rucka"
      onClick={() => {
        if (!vuceno.current) {
          if (tanka) setTanka(false)
          else setIzvucen(!izvucen)
        }
        vuceno.current = false
      }}
      onPointerDown={naPocetakPovlacenja} onPointerMove={naPovlacenje} onPointerUp={naKrajPovlacenja}
      onPointerCancel={naKrajPovlacenja} aria-expanded={izvucen}
      aria-label={tanka ? 'Prikaži zagonetku' : izvucen ? 'Skupi tragove' : 'Izvuci sve tragove'}>
      <span aria-hidden="true" />
    </button>
  )
  const stil = povlacenje ? { '--povlacenje': `${povlacenje}px` } : undefined

  if (tanka) {
    return (
      <section ref={list} className="lz-list tanka" aria-label="Zagonetka u toku" style={stil}>
        {rucka}
        <div className="lz-traka">
          <button type="button" className="lz-traka-dugme" onClick={() => setTanka(false)} aria-expanded="false">
            <ChevronUp size={16} strokeWidth={2} aria-hidden="true" />
            {vrsta === VJEZBA ? 'Vježba' : 'Zagonetka'} · {kraj ? (s.pogodjeno ? 'pogođeno' : 'završena')
              : `trag ${s.tragovi.length}/${NAJVISE_LISTICA} · ${brojListica(s.listici)}`}
          </button>
          <DugmeZatvori naZatvori={naZatvori} />
        </div>
      </section>
    )
  }

  const polje = kraj ? <Kraj s={s} vrsta={vrsta} naZatvori={naZatvori} /> : (
    <PoljePogadjanja drzave={igra.drzave} pogadjane={igra.zapis.pokusaji.map((p) => p.iso3)}
      naPokusaj={naPokusaj} onemoguceno={igra.zauzeto || igra.slavi} kompaktno>
      {izvucen && <DugmePomoci s={s} zauzeto={igra.zauzeto || igra.slavi} pomoc={igra.pomoc} />}
    </PoljePogadjanja>
  )

  return (
    <section ref={list} className={`lz-list${izvucen ? ' izvucen' : ''}`} aria-label="Zagonetka u toku" style={stil}>
      {rucka}
      <div className="lz-vrh">
        <Listici broj={s.listici} najvise={s.najvise_listica} />
        {!s.kraj && <Odgovara broj={s.odgovara} ukupno={s.ukupno_drzava} kratko />}
        {!izvucen && (
          <button type="button" className="dugme-ikona zk-zatvori lz-spusti" onClick={() => setTanka(true)}
            aria-label="Spusti zagonetku u tanku traku" title="Spusti u traku">
            <ChevronDown size={16} strokeWidth={2} />
          </button>
        )}
        <DugmeZatvori naZatvori={naZatvori} />
      </div>

      {izvucen ? (
        <div className="lz-sadrzaj">
          <ol className="lz-tragovi">
            {s.tragovi.map((t) => (
              <li key={t.redni} className={`lz-trag${t.redni === s.tragovi.length ? ' najnoviji' : ''}`}>
                <span className="zk-broj" aria-hidden="true">{t.redni}</span>
                <span className="lz-trag-tijelo">
                  <span className="vidljivo-samo-citacu">Trag {t.redni}: </span>
                  <span>{t.tekst}</span>
                  <span className="lz-meta">
                    <IkonaVrste vrsta={t.vrsta} velicina={12} /> {OPIS_GRUPE[grupaTraga(t.vrsta)]} · odgovara {t.odgovara} ·{' '}
                    <Link to={adresaTraga(t.link, vrsta)} onClick={() => setIzvucen(false)}>Traži →</Link>
                  </span>
                </span>
              </li>
            ))}
            {!s.kraj && zakljucani.map((r) => (
              <li key={r} className="lz-trag zakljucan">
                <span className="zk-broj" aria-hidden="true"><Lock size={11} strokeWidth={2} /></span>
                <span className="lz-trag-tijelo">
                  <span>{r === NAJVISE_LISTICA ? 'Posljednji trag: susjed' : 'Sljedeći trag'}</span>
                  <span className="lz-meta">{r === NAJVISE_LISTICA ? 'otkriva se posljednji' : 'posle promašaja ili uz Pomoć'}</span>
                </span>
              </li>
            ))}
          </ol>
          <Pokusaji pokusaji={igra.zapis.pokusaji} />
        </div>
      ) : (
        !kraj && trag && <p className="lz-posljednji"><b>Trag {trag.redni}:</b> {trag.tekst}</p>
      )}

      {polje}
      {!izvucen && !kraj && (
        <button type="button" className="dugme dugme-obrubljeno lz-svi" onClick={() => setIzvucen(true)}>
          Svi tragovi ({s.tragovi.length}) i pokušaji
        </button>
      )}
      <Status posljednji={igra.posljednji} />
      {igra.greska && <p className="poruka poruka-greska" role="alert">{igra.greska}</p>}
    </section>
  )
}
