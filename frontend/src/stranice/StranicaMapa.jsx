import { useEffect, useMemo, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { CalendarDays, MousePointerClick, Radio, Target } from 'lucide-react'
import { preuzmi } from '../api'
import { bezPokreta } from '../pokret'
import { useKasnjenje } from '../kasnjenje'
import { bojenjePokazatelja, bojenjePuta, bojenjeSada, bojenjeVazduha } from '../bojenjeMape'
import { GODISNJE, KRATKI_NAZIVI, POKAZATELJI_SADA, PUT_DO_2030, SADA } from '../tekstovi'
import Pojava from '../komponente/Pojava'
import Mapa from '../komponente/Mapa'
import Legenda, { IzvoriMape, IzvoriSada, LegendaSada, OpisMape, OpisSada } from '../komponente/Legenda'
import LegendaPuta, { IzvoriPuta, OpisPuta } from '../komponente/LegendaPuta'
import Izvori from '../komponente/Izvori'
import PanelDrzave from '../komponente/PanelDrzave'
import PanelSada from '../komponente/PanelSada'
import TabelaRanga from '../komponente/TabelaRanga'
import TabelaPuta from '../komponente/TabelaPuta'
import TabelaSada from '../komponente/TabelaSada'
import { KarticaZagonetke, ListZagonetke } from '../komponente/ZagonetkaNaMapi'
import { igraUToku } from '../useIgra'
import { procitajSkupljenuZagonetku, sacuvajSkupljenuZagonetku } from '../lib/lokalno'
import { RAZMAK_KARTICE_ZAGONETKE } from '../pogledMape'

// Podaci uživo („Sada") važe u kešu najviše 5 minuta: stariji se ne prikazuju nego se traže ponovo, a izabrani
// pokazatelj se na otvorenoj stranici ponovo učitava svakih 5 minuta (backend osvježava jednom na sat).
// Godišnji podaci ostaju u kešu do osvježavanja stranice.
const ROK_SADA_MS = 5 * 60 * 1000
const svjeze = (unos) => Boolean(unos) && Date.now() - unos.preuzeto < ROK_SADA_MS
// Kartice panela koje se mogu otvoriti iz adrese (?kartica=trend), npr. iz zagonetke („Traži na sajtu →")
const KARTICE_IZ_ADRESE = ['pregled', 'trend', 'vremeplov', 'vijesti']
const KODOVI_SADA = POKAZATELJI_SADA.map((p) => p.kod)
// Telefon: zagonetka je donji list umjesto kartice preko mape
const UPIT_TELEFONA = '(max-width: 768px)'

function useTelefon() {
  const [telefon, setTelefon] = useState(() => Boolean(window.matchMedia?.(UPIT_TELEFONA).matches))
  useEffect(() => {
    const m = window.matchMedia?.(UPIT_TELEFONA)
    if (!m) return
    const naPromjenu = () => setTelefon(m.matches)
    m.addEventListener('change', naPromjenu)
    return () => m.removeEventListener('change', naPromjenu)
  }, [])
  return telefon
}

export default function StranicaMapa() {
  const [pokazatelji, setPokazatelji] = useState([])
  // Odgovori se čuvaju po pokazatelju (keš za ovu posjetu), pa je povratak na viđeni pokazatelj trenutan
  const [kesMape, setKesMape] = useState({})
  const [podaciPuta, setPodaciPuta] = useState(null)
  const [nazivi, setNazivi] = useState({})
  const [granice, setGranice] = useState(null)
  // Izabrana država i režim su u adresi (/mapa?drzava=MNE&rezim=sada), pa se link može podijeliti.
  // Uz njih (korak 7) i pokazatelj, kartica panela i tabela: /mapa?pokazatelj=otpad_po_stanovniku&kartica=trend&tabela=1.
  // Stari linkovi bez tih parametara rade kao ranije (prvi pokazatelj, Pregled, bez tabele).
  const [parametri, setParametri] = useSearchParams()
  const izabranaDrzava = parametri.get('drzava')
  const rezim = parametri.get('rezim') === SADA ? SADA : GODISNJE
  const pokazateljIzAdrese = parametri.get('pokazatelj')
  const rezimSada = rezim === SADA
  // Jedini izbor na stranici: određuje i boje mape i sadržaj panela (pokazatelj ili „Put do 2030").
  // Čita se iz adrese; nepoznata vrijednost ili stari link bez nje → prvi pokazatelj (Sada: intenzitet).
  const izabraniPokazatelj = !rezimSada && (pokazateljIzAdrese === PUT_DO_2030 || pokazatelji.some((p) => p.kod === pokazateljIzAdrese))
    ? pokazateljIzAdrese
    : (pokazatelji[0]?.kod ?? null)
  // Režim „Sada": udio OIE, intenzitet ili vazduh
  const pokazateljSada = rezimSada && KODOVI_SADA.includes(pokazateljIzAdrese) ? pokazateljIzAdrese : 'intenzitet'
  const podaciMape = kesMape[izabraniPokazatelj] ?? null
  // Kartica u panelu države (Pregled / Trend / Vremeplov / Vijesti) ostaje ista kad se klikne druga država
  const karticaPanela = KARTICE_IZ_ADRESE.includes(parametri.get('kartica')) ? parametri.get('kartica') : 'pregled'
  const prikaziTabelu = parametri.get('tabela') === '1'
  // Režim „Sada": linija za poređenje na grafiku 7 dana (?poredi=DEU ili EU), iz traga zagonetke uživo
  const poredi = /^([A-Z]{3}|EU)$/.test(parametri.get('poredi') ?? '') ? parametri.get('poredi') : null
  const postaviParametre = (izmjene, opcije) => {
    const novi = new URLSearchParams(parametri)
    for (const [k, v] of Object.entries(izmjene)) {
      if (v) novi.set(k, v)
      else novi.delete(k)
    }
    setParametri(novi, opcije)
  }
  const setIzabranaDrzava = (iso3) => postaviParametre({ drzava: iso3 })
  // Svaki režim pamti svoj izbor pokazatelja dok je stranica otvorena (povratak na Godišnje vraća isti pokazatelj)
  const zapamceno = useRef({ [GODISNJE]: null, [SADA]: null })
  const setRezim = (r) => {
    setGreska(null)
    zapamceno.current[rezim] = rezimSada ? pokazateljSada : izabraniPokazatelj
    postaviParametre({ rezim: r === SADA ? SADA : null, pokazatelj: zapamceno.current[r] })
  }
  // Izbor korisnika ide u adresu bez novog unosa u istoriji, pa osvježavanje i podijeljeni link čuvaju isto
  const izaberiPokazatelj = (kod) => postaviParametre({ pokazatelj: kod }, { replace: true })
  const setKarticaPanela = (k) => postaviParametre({ kartica: k === 'pregled' ? null : k }, { replace: true })
  const setPrikaziTabelu = (da) => postaviParametre({ tabela: da ? '1' : null }, { replace: true })
  // { pokazatelj: { podaci, preuzeto (ms) } }
  const [kesSada, setKesSada] = useState({})
  const podaciSada = svjeze(kesSada[pokazateljSada]) ? kesSada[pokazateljSada].podaci : null
  const [greska, setGreska] = useState(null)
  // Pogodak iz trake zagonetke: mapa leti do države i slavi (Mapa.jsx); država se ne bira (boje ostaju iste)
  const [proslava, setProslava] = useState(null)
  const naPogodak = (iso3) => setProslava({ iso3, id: Date.now() })
  // Zagonetka u toku (dnevna ili „Vježbaj"): na računaru kartica gore lijevo preko mape (može se skupiti u pilulu,
  // stanje se pamti), na telefonu donji list. Dok je kartica otvorena, mapa ne računa prostor ispod nje.
  // Kartica postoji SAMO kad se na mapu dođe iz igre („Traži na sajtu →" dodaje ?zagonetka=dnevna|vjezba) i ta
  // igra je u toku. Parametar ostaje dok se kreće po mapi (pokazatelj, tabela, Sada, druge države), pa kartica
  // ostaje. Mapa iz menija, sa početne ili direktnim linkom nema karticu, iako je igra u toku (čuva se na
  // /zagonetka). Provjera se ponavlja pri svakoj promjeni adrese: posle kraja igre kartica pokaže rezultat i
  // nestaje pri sljedećem izboru na mapi, ili odmah na „Zatvori".
  const zagonetkaIzAdrese = parametri.get('zagonetka')
  const igraIzAdrese = () => (zagonetkaIzAdrese && igraUToku() === zagonetkaIzAdrese ? zagonetkaIzAdrese : null)
  const [vrstaIgre, setVrstaIgre] = useState(igraIzAdrese)
  const adresa = parametri.toString()
  useEffect(() => {
    setVrstaIgre(igraIzAdrese())
  }, [adresa]) // namjerno samo pri promjeni adrese (stanje igre je u localStorage)
  const zatvoriZagonetku = () => {
    setVrstaIgre(null)
    postaviParametre({ zagonetka: null }, { replace: true })
  }
  const [skupljena, setSkupljena] = useState(procitajSkupljenuZagonetku)
  const naSkupi = (da) => {
    setSkupljena(da)
    sacuvajSkupljenuZagonetku(da)
  }
  const telefon = useTelefon()
  const lijeviRazmak = vrstaIgre && !telefon && !skupljena ? RAZMAK_KARTICE_ZAGONETKE : 0
  const rezimPuta = !rezimSada && izabraniPokazatelj === PUT_DO_2030
  // Telefon: dugme „Detalji" u kratkoj kartici na mapi skroluje do panela
  const doPanela = () => document.getElementById('panel-drzave')?.scrollIntoView({ behavior: bezPokreta() ? 'auto' : 'smooth', block: 'start' })

  useEffect(() => {
    preuzmi('/api/pokazatelji')
      .then((lista) => {
        setPokazatelji(lista.filter((p) => p.na_mapi))
      })
      .catch(() => setGreska('Podaci trenutno nisu dostupni. Pokušaj ponovo za koji minut.'))
    preuzmi('/api/drzave')
      .then((lista) => setNazivi(Object.fromEntries(lista.map((d) => [d.iso3, d.naziv]))))
      .catch(() => {})
    fetch('/granice_evrope.geojson')
      .then((o) => o.json())
      .then(setGranice)
      .catch(() => setGreska('Granice država nisu učitane.'))
  }, [])

  useEffect(() => {
    if (!izabraniPokazatelj) return
    // Godišnji podaci se ne mijenjaju tokom posjete: već preuzet pokazatelj se ne traži ponovo
    if (izabraniPokazatelj === PUT_DO_2030) {
      if (podaciPuta) return
      setGreska(null)
      preuzmi('/api/put-do-2030')
        .then(setPodaciPuta)
        .catch(() => setGreska('Podaci za „Put do 2030" trenutno nisu dostupni.'))
      return
    }
    if (kesMape[izabraniPokazatelj]) return
    setGreska(null)
    preuzmi(`/api/mapa/${izabraniPokazatelj}`)
      .then((podaci) => setKesMape((k) => ({ ...k, [podaci.pokazatelj.kod]: podaci })))
      .catch(() => setGreska('Podaci za mapu trenutno nisu dostupni.'))
  }, [izabraniPokazatelj]) // keš se namjerno čita samo pri izboru pokazatelja

  // Režim „Sada": podaci uživo za izabrani pokazatelj; na otvorenoj stranici se ponovo učitavaju
  useEffect(() => {
    if (!rezimSada) return
    const ucitaj = () => preuzmi(`/api/sada/mapa?pokazatelj=${pokazateljSada}`)
      .then((podaci) => setKesSada((k) => ({ ...k, [pokazateljSada]: { podaci, preuzeto: Date.now() } })))
      .catch(() => setGreska('Podaci uživo trenutno nisu dostupni. Pokušaj ponovo za koji minut.'))
    let tajmer
    const zakazi = (ms) => {
      tajmer = setTimeout(() => {
        ucitaj()
        zakazi(ROK_SADA_MS)
      }, ms)
    }
    // Svjež unos iz keša se prikaže odmah, bez zahtjeva; novi se traži kad mu istekne rok
    const unos = kesSada[pokazateljSada]
    if (svjeze(unos)) {
      zakazi(ROK_SADA_MS - (Date.now() - unos.preuzeto))
    } else {
      ucitaj()
      zakazi(ROK_SADA_MS)
    }
    return () => clearTimeout(tajmer)
  }, [rezimSada, pokazateljSada]) // keš se namjerno čita samo pri promjeni režima ili pokazatelja

  // Podaci su spremni kad odgovaraju izabranom režimu (dok traje učitavanje novog, ne prikazuju se stari)
  const ucitano = rezimSada
    ? podaciSada?.pokazatelj.kod === pokazateljSada
    : rezimPuta ? Boolean(podaciPuta) : podaciMape?.pokazatelj.kod === izabraniPokazatelj
  const bojenje = useMemo(() => {
    if (!ucitano) return null
    if (rezimSada) return pokazateljSada === 'vazduh' ? bojenjeVazduha(podaciSada, nazivi) : bojenjeSada(podaciSada, nazivi)
    return rezimPuta ? bojenjePuta(podaciPuta, nazivi) : bojenjePokazatelja(podaciMape, nazivi)
  }, [ucitano, rezimSada, pokazateljSada, podaciSada, rezimPuta, podaciPuta, podaciMape, nazivi])

  const dugmadGodisnje = pokazatelji.length
    ? [...pokazatelji.map((p) => ({ kod: p.kod, naziv: p.naziv })), { kod: PUT_DO_2030, naziv: 'Put do 2030.', ikona: true }]
    : []
  const dugmad = rezimSada ? POKAZATELJI_SADA : dugmadGodisnje
  const izabranoDugme = rezimSada ? pokazateljSada : izabraniPokazatelj
  const izaberiDugme = izaberiPokazatelj

  // „Server se pokreće" samo ako se na podatke čeka duže (server stvarno spava), ne pri svakoj promjeni
  const sporo = useKasnjenje(!greska && (!ucitano || !granice), 4000)

  return (
    <div className={`stranica-mapa${vrstaIgre && telefon ? ' sa-listom-zagonetke' : ''}`}>
      <Pojava className="zaglavlje-mape">
        <div className="naslov-mape">
          <div className="natpis">{rezimSada ? 'Interaktivna mapa · uživo' : 'Interaktivna mapa'}</div>
          <h1>{rezimSada ? 'Koliko su čisti struja i vazduh u Evropi sada?' : 'Gdje je tvoja država na putu ka zelenoj Evropi?'}</h1>
        </div>
        <div className="izbori-mape">
          <div className="segmenti" role="group" aria-label="Godišnji podaci ili podaci uživo">
            <button type="button" className={!rezimSada ? 'aktivno' : ''} aria-pressed={!rezimSada}
              onClick={() => setRezim(GODISNJE)}>
              <CalendarDays size={15} strokeWidth={2} aria-hidden="true" /> Godišnje
            </button>
            <button type="button" className={rezimSada ? 'aktivno' : ''} aria-pressed={rezimSada}
              onClick={() => setRezim(SADA)}>
              <Radio size={15} strokeWidth={2} aria-hidden="true" /> Sada
            </button>
          </div>
          {/* na telefonu jedan red koji se pomjera prstom (App.css, .segmenti-pokazatelji) */}
          <div className="segmenti segmenti-pokazatelji" role="group" aria-label="Šta mapa prikazuje">
            {dugmad.length === 0 && !greska
              ? [0, 1, 2, 3, 4].map((i) => <span key={i} className="skeleton skeleton-pilula" />)
              : dugmad.map((d) => (
                <button
                  key={d.kod}
                  type="button"
                  className={d.kod === izabranoDugme ? 'aktivno' : ''}
                  aria-pressed={d.kod === izabranoDugme}
                  title={d.naziv}
                  onClick={() => izaberiDugme(d.kod)}
                >
                  {d.ikona && <Target size={15} strokeWidth={2} aria-hidden="true" />}
                  {d.kod === PUT_DO_2030 ? d.naziv : (KRATKI_NAZIVI[d.kod] ?? d.naziv)}
                </button>
              ))}
          </div>
        </div>
      </Pojava>

      {greska && <p className="poruka poruka-greska" role="alert">{greska}</p>}
      {sporo && (
        <p className="poruka" role="status">Server se pokreće, prvo učitavanje može trajati do jednog minuta…</p>
      )}

      <div className="mapa-raspored">
        <Pojava red={1} kao="section" className="kartica mapa-kartica" aria-label="Mapa Evrope">
          <Mapa granice={granice} bojenje={bojenje} izabranaDrzava={izabranaDrzava} naKlik={setIzabranaDrzava}
            naDetalje={doPanela} greska={Boolean(greska)} proslava={proslava} lijeviRazmak={lijeviRazmak}
            donjiList={Boolean(vrstaIgre && telefon)}
            preko={vrstaIgre && !telefon && (
              <KarticaZagonetke vrsta={vrstaIgre} skupljena={skupljena} naSkupi={naSkupi} naPogodak={naPogodak}
                naZatvori={zatvoriZagonetku} />
            )}>
            {ucitano && (rezimSada ? <LegendaSada podaci={podaciSada} />
              : rezimPuta ? <LegendaPuta podaci={podaciPuta} /> : <Legenda podaci={podaciMape} />)}
          </Mapa>
          {/* Vidljiv je kratak red (prosjek EU i vrijeme), ostalo je iza „Izvori ⓘ" (E2) */}
          <div className="mapa-opis">
            <p className="izvor">
              {ucitano && (rezimSada ? <OpisSada podaci={podaciSada} />
                : rezimPuta ? <OpisPuta podaci={podaciPuta} /> : <OpisMape podaci={podaciMape} />)}
            </p>
            {ucitano && (
              <Izvori>
                {rezimSada ? <IzvoriSada podaci={podaciSada} />
                  : rezimPuta ? <IzvoriPuta podaci={podaciPuta} /> : <IzvoriMape podaci={podaciMape} />}
              </Izvori>
            )}
            {ucitano && (
              <button type="button" className="dugme-link mali" onClick={() => setPrikaziTabelu(!prikaziTabelu)}
                aria-expanded={prikaziTabelu}>
                {prikaziTabelu ? 'Sakrij tabelu' : 'Prikaži kao tabelu'}
              </button>
            )}
          </div>
        </Pojava>

        <Pojava red={2} kao="aside" className="panel-kolona" id="panel-drzave">
          {izabranaDrzava && rezimSada ? (
            <PanelSada
              key={izabranaDrzava}
              iso3={izabranaDrzava}
              pokazatelj={pokazateljSada}
              naIzbor={izaberiPokazatelj}
              naZatvori={() => setIzabranaDrzava(null)}
              poredi={poredi}
              naUkloniPoredjenje={() => postaviParametre({ poredi: null }, { replace: true })}
            />
          ) : izabranaDrzava ? (
            <PanelDrzave
              key={izabranaDrzava}
              iso3={izabranaDrzava}
              pokazatelj={izabraniPokazatelj}
              naIzbor={izaberiPokazatelj}
              naZatvori={() => setIzabranaDrzava(null)}
              kartica={karticaPanela}
              naKarticu={setKarticaPanela}
            />
          ) : (
            <div className="kartica panel panel-prazan">
              <div className="panel-tijelo">
                <span className="prazan-ikona" aria-hidden="true"><MousePointerClick size={22} strokeWidth={2} /></span>
                <h2>Izaberi državu</h2>
                <p className="sporedno">
                  {rezimSada
                    ? 'Klikni na državu ili kružić na mapi da vidiš struju u posljednjem satu, proizvodnju po izvorima, '
                      + 'vazduh u glavnom gradu i posljednjih 7 dana. Pokazatelj biraš iznad mape.'
                    : 'Klikni na državu na mapi da vidiš izabrani pokazatelj, poređenje sa prosjekom EU, trend kroz '
                      + 'godine i Vremeplov. Pokazatelj biraš iznad mape.'}
                </p>
              </div>
            </div>
          )}
        </Pojava>
      </div>

      {/* Telefon: zagonetka u toku kao donji list (na računaru je kartica u mapi, gore) */}
      {vrstaIgre && telefon && <ListZagonetke vrsta={vrstaIgre} naPogodak={naPogodak} naZatvori={zatvoriZagonetku} />}

      {ucitano && prikaziTabelu && (
        <section className="kartica tabela-kartica" aria-label="Tabela">
          {rezimSada
            ? <TabelaSada podaci={podaciSada} naKlik={setIzabranaDrzava} />
            : rezimPuta
              ? <TabelaPuta podaci={podaciPuta} naKlik={setIzabranaDrzava} />
              : <TabelaRanga podaci={podaciMape} naKlik={setIzabranaDrzava} />}
        </section>
      )}

    </div>
  )
}
