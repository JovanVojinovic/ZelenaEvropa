import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { MousePointerClick, Target } from 'lucide-react'
import { preuzmi } from '../api'
import { bojenjePokazatelja, bojenjePuta } from '../bojenjeMape'
import { KRATKI_NAZIVI, PUT_DO_2030 } from '../tekstovi'
import Pojava from '../komponente/Pojava'
import Mapa from '../komponente/Mapa'
import Legenda, { OpisMape } from '../komponente/Legenda'
import LegendaPuta, { OpisPuta } from '../komponente/LegendaPuta'
import PanelDrzave from '../komponente/PanelDrzave'
import TabelaRanga from '../komponente/TabelaRanga'
import TabelaPuta from '../komponente/TabelaPuta'

export default function StranicaMapa() {
  const [pokazatelji, setPokazatelji] = useState([])
  // Jedini izbor na stranici: određuje i boje mape i sadržaj panela (pokazatelj ili „Put do 2030")
  const [izabraniPokazatelj, setIzabraniPokazatelj] = useState(null)
  const [podaciMape, setPodaciMape] = useState(null)
  const [podaciPuta, setPodaciPuta] = useState(null)
  const [nazivi, setNazivi] = useState({})
  const [granice, setGranice] = useState(null)
  // Izabrana država je u adresi (/?drzava=MNE), pa se link može podijeliti
  const [parametri, setParametri] = useSearchParams()
  const izabranaDrzava = parametri.get('drzava')
  const setIzabranaDrzava = (iso3) => setParametri(iso3 ? { drzava: iso3 } : {})
  const [prikaziTabelu, setPrikaziTabelu] = useState(false)
  const [greska, setGreska] = useState(null)
  const [sporo, setSporo] = useState(false)
  const rezimPuta = izabraniPokazatelj === PUT_DO_2030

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

  // Podaci su spremni kad odgovaraju izabranom režimu (dok traje učitavanje novog, ne prikazuju se stari)
  const ucitano = rezimPuta ? Boolean(podaciPuta) : podaciMape?.pokazatelj.kod === izabraniPokazatelj
  const bojenje = useMemo(() => {
    if (!ucitano) return null
    return rezimPuta ? bojenjePuta(podaciPuta, nazivi) : bojenjePokazatelja(podaciMape, nazivi)
  }, [ucitano, rezimPuta, podaciPuta, podaciMape, nazivi])

  const dugmad = pokazatelji.length
    ? [...pokazatelji.map((p) => ({ kod: p.kod, naziv: p.naziv })), { kod: PUT_DO_2030, naziv: 'Put do 2030', ikona: true }]
    : []

  return (
    <div className="stranica-mapa">
      <Pojava className="zaglavlje-mape">
        <div className="naslov-mape">
          <div className="natpis">Interaktivna mapa</div>
          <h1>Gdje je tvoja država na putu ka zelenoj Evropi?</h1>
        </div>
        <div className="segmenti" role="group" aria-label="Šta mapa prikazuje">
          {dugmad.length === 0 && !greska
            ? [0, 1, 2, 3, 4].map((i) => <span key={i} className="skeleton skeleton-pilula" />)
            : dugmad.map((d) => (
              <button
                key={d.kod}
                type="button"
                className={d.kod === izabraniPokazatelj ? 'aktivno' : ''}
                aria-pressed={d.kod === izabraniPokazatelj}
                title={d.naziv}
                onClick={() => setIzabraniPokazatelj(d.kod)}
              >
                {d.ikona && <Target size={15} strokeWidth={2} aria-hidden="true" />}
                {KRATKI_NAZIVI[d.kod] ?? d.naziv}
              </button>
            ))}
        </div>
      </Pojava>

      {greska && <p className="poruka poruka-greska" role="alert">{greska}</p>}
      {sporo && !ucitano && !greska && (
        <p className="poruka" role="status">Server se pokreće, prvo učitavanje može trajati do jednog minuta…</p>
      )}

      <div className="mapa-raspored">
        <Pojava red={1} kao="section" className="kartica mapa-kartica" aria-label="Mapa Evrope">
          <Mapa granice={granice} bojenje={bojenje} izabranaDrzava={izabranaDrzava} naKlik={setIzabranaDrzava}>
            {ucitano && (rezimPuta ? <LegendaPuta podaci={podaciPuta} /> : <Legenda podaci={podaciMape} />)}
          </Mapa>
          <div className="mapa-opis">
            <p className="izvor">
              {ucitano && (rezimPuta ? <OpisPuta podaci={podaciPuta} /> : <OpisMape podaci={podaciMape} />)}
            </p>
            {ucitano && (
              <button type="button" className="dugme-link mali" onClick={() => setPrikaziTabelu(!prikaziTabelu)}
                aria-expanded={prikaziTabelu}>
                {prikaziTabelu ? 'Sakrij tabelu' : 'Prikaži kao tabelu'}
              </button>
            )}
          </div>
        </Pojava>

        <Pojava red={2} kao="aside" className="panel-kolona">
          {izabranaDrzava ? (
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
                  Klikni na državu na mapi da vidiš izabrani pokazatelj, poređenje sa prosjekom EU, trend kroz
                  godine i Vremensku mašinu. Pokazatelj biraš iznad mape.
                </p>
              </div>
            </div>
          )}
        </Pojava>
      </div>

      {ucitano && prikaziTabelu && (
        <section className="kartica tabela-kartica" aria-label="Tabela">
          {rezimPuta
            ? <TabelaPuta podaci={podaciPuta} naKlik={setIzabranaDrzava} />
            : <TabelaRanga podaci={podaciMape} naKlik={setIzabranaDrzava} />}
        </section>
      )}
    </div>
  )
}
