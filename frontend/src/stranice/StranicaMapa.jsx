import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { CalendarDays, MousePointerClick, Radio, Target } from 'lucide-react'
import { preuzmi } from '../api'
import { bezPokreta } from '../pokret'
import { bojenjePokazatelja, bojenjePuta, bojenjeSada, bojenjeVazduha } from '../bojenjeMape'
import { GODISNJE, KRATKI_NAZIVI, POKAZATELJI_SADA, PUT_DO_2030, SADA } from '../tekstovi'
import Pojava from '../komponente/Pojava'
import Mapa from '../komponente/Mapa'
import Legenda, { LegendaSada, OpisMape, OpisSada } from '../komponente/Legenda'
import LegendaPuta, { OpisPuta } from '../komponente/LegendaPuta'
import PanelDrzave from '../komponente/PanelDrzave'
import PanelSada from '../komponente/PanelSada'
import TabelaRanga from '../komponente/TabelaRanga'
import TabelaPuta from '../komponente/TabelaPuta'
import TabelaSada from '../komponente/TabelaSada'

// Podaci uživo se na otvorenoj stranici ponovo učitavaju svakih 10 minuta (backend osvježava jednom na sat)
const OSVJEZI_PRIKAZ_MS = 10 * 60 * 1000

export default function StranicaMapa() {
  const [pokazatelji, setPokazatelji] = useState([])
  // Jedini izbor na stranici: određuje i boje mape i sadržaj panela (pokazatelj ili „Put do 2030")
  const [izabraniPokazatelj, setIzabraniPokazatelj] = useState(null)
  const [podaciMape, setPodaciMape] = useState(null)
  const [podaciPuta, setPodaciPuta] = useState(null)
  const [nazivi, setNazivi] = useState({})
  const [granice, setGranice] = useState(null)
  // Izabrana država i režim su u adresi (/?drzava=MNE&rezim=sada), pa se link može podijeliti
  const [parametri, setParametri] = useSearchParams()
  const izabranaDrzava = parametri.get('drzava')
  const rezim = parametri.get('rezim') === SADA ? SADA : GODISNJE
  const postaviParametre = (izmjene) => {
    const novi = new URLSearchParams(parametri)
    for (const [k, v] of Object.entries(izmjene)) {
      if (v) novi.set(k, v)
      else novi.delete(k)
    }
    setParametri(novi)
  }
  const setIzabranaDrzava = (iso3) => postaviParametre({ drzava: iso3 })
  const setRezim = (r) => {
    setGreska(null)
    postaviParametre({ rezim: r === SADA ? SADA : null })
  }
  // Režim „Sada": udio OIE, intenzitet ili vazduh
  const [pokazateljSada, setPokazateljSada] = useState('intenzitet')
  const [podaciSada, setPodaciSada] = useState(null)
  const rezimSada = rezim === SADA
  const [prikaziTabelu, setPrikaziTabelu] = useState(false)
  const [greska, setGreska] = useState(null)
  const [sporo, setSporo] = useState(false)
  const rezimPuta = !rezimSada && izabraniPokazatelj === PUT_DO_2030
  // Telefon: dugme „Detalji" u kratkoj kartici na mapi skroluje do panela
  const doPanela = () => document.getElementById('panel-drzave')?.scrollIntoView({ behavior: bezPokreta() ? 'auto' : 'smooth', block: 'start' })

  // Ako server spava (besplatni hosting), prvo učitavanje traje duže: posle 4 s prikaži objašnjenje
  useEffect(() => {
    const tajmer = setTimeout(() => setSporo(true), 4000)
    return () => clearTimeout(tajmer)
  }, [])

  useEffect(() => {
    preuzmi('/api/pokazatelji')
      .then((lista) => {
        const zaMapu = lista.filter((p) => p.na_mapi)
        setPokazatelji(zaMapu)
        setIzabraniPokazatelj(zaMapu[0]?.kod ?? null)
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
    if (izabraniPokazatelj === PUT_DO_2030) {
      preuzmi('/api/put-do-2030')
        .then(setPodaciPuta)
        .catch(() => setGreska('Podaci za „Put do 2030" trenutno nisu dostupni.'))
      return
    }
    preuzmi(`/api/mapa/${izabraniPokazatelj}`)
      .then(setPodaciMape)
      .catch(() => setGreska('Podaci za mapu trenutno nisu dostupni.'))
  }, [izabraniPokazatelj])

  // Režim „Sada": podaci uživo za izabrani pokazatelj; na otvorenoj stranici se ponovo učitavaju
  useEffect(() => {
    if (!rezimSada) return
    const ucitaj = () => preuzmi(`/api/sada/mapa?pokazatelj=${pokazateljSada}`)
      .then(setPodaciSada)
      .catch(() => setGreska('Podaci uživo trenutno nisu dostupni. Pokušaj ponovo za koji minut.'))
    ucitaj()
    const tajmer = setInterval(ucitaj, OSVJEZI_PRIKAZ_MS)
    return () => clearInterval(tajmer)
  }, [rezimSada, pokazateljSada])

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
    ? [...pokazatelji.map((p) => ({ kod: p.kod, naziv: p.naziv })), { kod: PUT_DO_2030, naziv: 'Put do 2030', ikona: true }]
    : []
  const dugmad = rezimSada ? POKAZATELJI_SADA : dugmadGodisnje
  const izabranoDugme = rezimSada ? pokazateljSada : izabraniPokazatelj
  const izaberiDugme = rezimSada ? setPokazateljSada : setIzabraniPokazatelj

  return (
    <div className="stranica-mapa">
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
                  {KRATKI_NAZIVI[d.kod] ?? d.naziv}
                </button>
              ))}
          </div>
        </div>
      </Pojava>

      {greska && <p className="poruka poruka-greska" role="alert">{greska}</p>}
      {sporo && !ucitano && !greska && (
        <p className="poruka" role="status">Server se pokreće, prvo učitavanje može trajati do jednog minuta…</p>
      )}

      <div className="mapa-raspored">
        <Pojava red={1} kao="section" className="kartica mapa-kartica" aria-label="Mapa Evrope">
          <Mapa granice={granice} bojenje={bojenje} izabranaDrzava={izabranaDrzava} naKlik={setIzabranaDrzava}
            naDetalje={doPanela}>
            {ucitano && (rezimSada ? <LegendaSada podaci={podaciSada} />
              : rezimPuta ? <LegendaPuta podaci={podaciPuta} /> : <Legenda podaci={podaciMape} />)}
          </Mapa>
          <div className="mapa-opis">
            <p className="izvor">
              {ucitano && (rezimSada ? <OpisSada podaci={podaciSada} />
                : rezimPuta ? <OpisPuta podaci={podaciPuta} /> : <OpisMape podaci={podaciMape} />)}
            </p>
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
              naIzbor={setPokazateljSada}
              naZatvori={() => setIzabranaDrzava(null)}
            />
          ) : izabranaDrzava ? (
            <PanelDrzave
              key={izabranaDrzava}
              iso3={izabranaDrzava}
              pokazatelj={izabraniPokazatelj}
              naIzbor={setIzabraniPokazatelj}
              naZatvori={() => setIzabranaDrzava(null)}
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
                      + 'godine i Vremensku mašinu. Pokazatelj biraš iznad mape.'}
                </p>
              </div>
            </div>
          )}
        </Pojava>
      </div>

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
