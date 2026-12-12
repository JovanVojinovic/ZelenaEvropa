// Zagonetka „Pogodi državu" (korak 7): dnevna (ista za sve, broj i dan po Podgorici) i „Vježbaj" (nasumična država).
// Tragove i broj država koje odgovaraju računa backend; rješenje stiže tek na kraju igre.
import { useCallback, useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { CalendarDays, Copy, Dices, Flag, HelpCircle, RotateCcw, Trash2 } from 'lucide-react'
import { obrisiMojePodatke, procitajZagonetku } from '../lib/lokalno'
import { useDrzaveZagonetke, useIgra } from '../useIgra'
import {
  DNEVNA, NAJVISE_LISTICA, VJEZBA, adresaTraga, brojDanasnje, brojListica, prikaziOdbrojavanje, statistika, tekstZaDijeljenje,
} from '../zagonetka.js'
import Pojava from '../komponente/Pojava'
import PoljePogadjanja from '../komponente/PoljePogadjanja'
import { MapaKolekcije, MapaRjesenja } from '../komponente/MapeZagonetke'
import { Listici, Odbrojavanje, Odgovara, Pokusaj, Trag, ZakljucaniTragovi } from '../komponente/DijeloviZagonetke'

function Podijeli({ zapis }) {
  const [poruka, setPoruka] = useState(null)
  const kopiraj = async () => {
    const tekst = tekstZaDijeljenje(zapis, `${window.location.origin}/zagonetka`)
    try {
      await navigator.clipboard.writeText(tekst)
      setPoruka('Kopirano. Zalijepi rezultat gdje želiš.')
    } catch {
      setPoruka('Kopiranje nije uspjelo u ovom pregledaču.')
    }
  }
  return (
    <div className="podijeli">
      <button type="button" className="dugme dugme-obrubljeno" onClick={kopiraj}>
        <Copy size={16} strokeWidth={2} aria-hidden="true" /> Podijeli
      </button>
      <span className="sporedno" role="status">{poruka}</span>
    </div>
  )
}

function Kraj({ zapis, vrsta, novaVjezba, zauzeto, odbrojavanje, noviDan }) {
  const s = zapis.stanje
  const r = s.rjesenje
  return (
    <section className="kartica kraj-zagonetke" aria-labelledby="naslov-kraja">
      <div className="kraj-vrh">
        <div>
          <div className="natpis">{s.pogodjeno ? 'Pogođeno' : 'Kraj igre'}</div>
          <h2 id="naslov-kraja">
            {s.pogodjeno
              ? <>Bravo! Tražena država je {r.naziv}.</>
              : <>Tražena država je bila {r.naziv}.</>}
          </h2>
          <p className="sporedno">
            Rezultat: {s.listici} od {NAJVISE_LISTICA} listića
            {s.pogodjeno ? ` (${zapis.pokusaji.length}. pokušaj${zapis.pomoci ? `, pomoć ${zapis.pomoci}×` : ''}).` : '.'}
          </p>
          <div className="kraj-dugmad">
            <Link className="dugme dugme-glavno" to={adresaTraga({ drzava: r.iso3 })}>Otvori panel države →</Link>
            <Podijeli zapis={zapis} />
            {vrsta === VJEZBA && (
              <button type="button" className="dugme dugme-obrubljeno" onClick={novaVjezba} disabled={zauzeto}>
                <Dices size={16} strokeWidth={2} aria-hidden="true" /> Nova država
              </button>
            )}
          </div>
          {odbrojavanje && <p className="sporedno"><Odbrojavanje do={s.sljedeca} naKraj={noviDan} /></p>}
        </div>
        <MapaRjesenja iso3={r.iso3} naziv={r.naziv} />
      </div>
      <h3>Danas si naučio</h3>
      <ol className="nauceno">
        {r.nauceno.map((n) => (
          <li key={n.redni}>
            <p>{n.tekst}</p>
            <p className="nauceno-detalj"><b>{r.naziv}:</b> {n.detalj}</p>
            <Link className="dugme-link mali" to={adresaTraga(n.link)}>Pogledaj u panelu →</Link>
          </li>
        ))}
      </ol>
    </section>
  )
}

function Igra({ vrsta, drzave, naKraj }) {
  const { zapis, zauzeto, greska, potvrdjeno, pogadjaj, pomoc, novaVjezba, noviDan } = useIgra(vrsta)
  const [posljednji, setPosljednji] = useState(null)
  const s = zapis?.stanje
  const kraj = Boolean(s?.kraj)
  useEffect(() => {
    if (kraj) naKraj?.()
  }, [kraj, naKraj])
  if (!s) {
    return (
      <div className="kartica igra" aria-busy={!greska}>
        {greska ? <p className="poruka poruka-greska" role="alert">{greska}</p> : (
          <>
            <span className="skeleton skeleton-red" />
            <span className="skeleton skeleton-red" />
            <span className="skeleton skeleton-red kratko" />
          </>
        )}
      </div>
    )
  }
  const pogadjane = zapis.pokusaji.map((p) => p.iso3)
  // Odbrojavanje tek kad server potvrdi današnje stanje; na kraju se stanje traži ponovo (noviDan), bez reload()
  const odbrojavanje = prikaziOdbrojavanje(vrsta, zapis, potvrdjeno)
  const naPokusaj = async (iso3) => setPosljednji(await pogadjaj(iso3))

  return (
    <>
      {s.kraj && (
        <Kraj zapis={zapis} vrsta={vrsta} novaVjezba={novaVjezba} zauzeto={zauzeto} odbrojavanje={odbrojavanje} noviDan={noviDan} />
      )}
      <section className="kartica igra" aria-label={s.kraj ? 'Tok igre' : 'Igra'}>
        <div className="igra-vrh">
          <Listici broj={s.listici} najvise={s.najvise_listica} />
          {!s.kraj && <Odgovara broj={s.odgovara} ukupno={s.ukupno_drzava} />}
          {odbrojavanje && !s.kraj && <Odbrojavanje do={s.sljedeca} naKraj={noviDan} />}
        </div>
        <ol className="tragovi">
          {s.tragovi.map((t) => <Trag key={t.redni} trag={t} ukupno={s.najvise_listica} igra={s.kraj ? null : vrsta} />)}
          {!s.kraj && <ZakljucaniTragovi od={s.tragovi.length + 1} do={NAJVISE_LISTICA} />}
        </ol>

        {!s.kraj && (
          <div className="igra-unos">
            <PoljePogadjanja drzave={drzave} pogadjane={pogadjane} naPokusaj={naPokusaj} onemoguceno={zauzeto} />
            <button type="button" className="dugme dugme-obrubljeno" onClick={pomoc}
              disabled={zauzeto || !s.pomoc_dozvoljena}
              title={s.pomoc_dozvoljena ? 'Otkriva sljedeći trag bez pogađanja' : 'Pomoć nije moguća sa jednim listićem ili kad su svi tragovi otkriveni'}>
              <HelpCircle size={16} strokeWidth={2} aria-hidden="true" /> Pomoć (−1 listić)
            </button>
          </div>
        )}
        {!s.kraj && (
          <p className="sporedno igra-napomena">
            Pogrešan pokušaj ili pomoć troši jedan listić i otkriva sljedeći trag. Istraživanje mape i tabela ne košta ništa.
          </p>
        )}
        <p className="vidljivo-samo-citacu" role="status" aria-live="polite">
          {posljednji ? (posljednji.tacno ? `Tačno: ${posljednji.naziv}.` : `Nije ${posljednji.naziv}. Novi trag je otkriven.`) : ''}
        </p>
        {greska && <p className="poruka poruka-greska" role="alert">{greska}</p>}

        {zapis.pokusaji.length > 0 && (
          <>
            <h3 className="igra-podnaslov">Tvoji pokušaji</h3>
            <ul className="pokusaji">
              {zapis.pokusaji.map((p) => <Pokusaj key={p.iso3} p={p} />)}
            </ul>
          </>
        )}
      </section>
    </>
  )
}

function Statistika({ osvjezi }) {
  const [obrisano, setObrisano] = useState(false)
  const { istorija } = procitajZagonetku()
  const st = statistika(istorija, brojDanasnje())
  const najvise = Math.max(1, ...st.raspodjela.map((r) => r.broj), st.nepogodjeno)
  const obrisi = () => {
    obrisiMojePodatke()
    setObrisano(true)
    osvjezi()
  }
  return (
    <section className="kartica statistika-zagonetke" aria-labelledby="naslov-statistike">
      <h2 id="naslov-statistike">Tvoja statistika</h2>
      <p className="sporedno">Samo dnevne zagonetke; „Vježbaj" se ne računa. Čuva se samo u ovom pregledaču.</p>
      <dl className="statistika-brojke">
        <div><dt>Odigrano</dt><dd>{st.odigrano}</dd></div>
        <div><dt>Pogođeno</dt><dd>{st.procenat} %</dd></div>
        <div><dt>Niz</dt><dd>{st.niz}</dd></div>
        <div><dt>Najduži niz</dt><dd>{st.najduziNiz}</dd></div>
      </dl>
      <div className="statistika-raspored">
        <div>
          <h3>Preostali listići</h3>
          <ul className="raspodjela">
            {[...st.raspodjela, { listici: 'nije', broj: st.nepogodjeno }].map((r) => (
              <li key={r.listici}>
                <span className="raspodjela-oznaka">{r.listici === 'nije' ? 'Nije pogođeno' : brojListica(r.listici)}</span>
                <span className="raspodjela-traka" style={{ '--udio': r.broj / najvise }} />
                <span className="raspodjela-broj">{r.broj}</span>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h3>Kolekcija: {st.kolekcija.length} od 41</h3>
          <MapaKolekcije pogodjene={st.kolekcija} />
          <p className="sporedno legenda-kolekcije"><span className="kvadrat pogodjena" aria-hidden="true" /> pogođene države</p>
        </div>
      </div>
      <div className="statistika-dno">
        <button type="button" className="dugme dugme-obrubljeno dugme-obrisi" onClick={obrisi}>
          <Trash2 size={16} strokeWidth={2} aria-hidden="true" /> Obriši moje podatke
        </button>
        <span className="sporedno" role="status">
          {obrisano ? 'Obrisano: statistika, igre, izabrana država i tema.' : 'Briše sve što aplikacija čuva u ovom pregledaču.'}
        </span>
      </div>
    </section>
  )
}

export default function StranicaZagonetka() {
  const [parametri, setParametri] = useSearchParams()
  const vrsta = parametri.get('rezim') === VJEZBA ? VJEZBA : DNEVNA
  const drzave = useDrzaveZagonetke()
  const [verzija, setVerzija] = useState(0) // posle brisanja podataka igra počinje iz početka
  const [verzijaStatistike, setVerzijaStatistike] = useState(0) // statistika se ponovo čita kad se igra završi
  const naKraj = useCallback(() => setVerzijaStatistike((v) => v + 1), [])
  const izaberi = (v) => setParametri(v === VJEZBA ? { rezim: VJEZBA } : {}, { replace: true })

  return (
    <div className="stranica-zagonetka">
      <Pojava className="naslov-stranice naslov-zagonetke">
        <div>
          <div className="natpis">Zagonetka</div>
          <h1>Pogodi državu</h1>
          <p className="podnaslov">
            Šest tragova iz podataka sa mape, od najšireg do najužeg. Svaki se može provjeriti na sajtu.
          </p>
        </div>
        <div className="segmenti" role="group" aria-label="Dnevna zagonetka ili vježba">
          <button type="button" className={vrsta === DNEVNA ? 'aktivno' : ''} aria-pressed={vrsta === DNEVNA}
            onClick={() => izaberi(DNEVNA)}>
            <CalendarDays size={15} strokeWidth={2} aria-hidden="true" /> Dnevna
          </button>
          <button type="button" className={vrsta === VJEZBA ? 'aktivno' : ''} aria-pressed={vrsta === VJEZBA}
            onClick={() => izaberi(VJEZBA)}>
            <RotateCcw size={15} strokeWidth={2} aria-hidden="true" /> Vježbaj
          </button>
        </div>
      </Pojava>
      {vrsta === VJEZBA && (
        <p className="poruka">
          <Flag size={15} strokeWidth={2} aria-hidden="true" /> Vježba: nasumična država, ista pravila, bez ograničenja.
          Ne utiče na niz, statistiku ni kolekciju.
        </p>
      )}
      <Igra key={`${vrsta}-${verzija}`} vrsta={vrsta} drzave={drzave} naKraj={naKraj} />
      {vrsta === DNEVNA && <Statistika key={`${verzija}-${verzijaStatistike}`} osvjezi={() => setVerzija((v) => v + 1)} />}
    </div>
  )
}
