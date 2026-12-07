import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { MousePointerClick, Target } from 'lucide-react'
import { preuzmi } from '../api'
import { bojenjePokazatelja, bojenjePuta } from '../bojenjeMape'
import Pojava from '../komponente/Pojava'
import Mapa from '../komponente/Mapa'
import Legenda from '../komponente/Legenda'
import LegendaPuta from '../komponente/LegendaPuta'
import PanelDrzave from '../komponente/PanelDrzave'
import TabelaRanga from '../komponente/TabelaRanga'
import TabelaPuta from '../komponente/TabelaPuta'

// Poseban režim bojenja mape: status prema cilju OIE za 2030.
const PUT = 'put_do_2030'
const POKAZATELJ_PUTA = 'udio_oie_u_bruto_potrosnji'

export default function StranicaMapa() {
  const [pokazatelji, setPokazatelji] = useState([])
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
  const rezimPuta = izabraniPokazatelj === PUT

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
    if (izabraniPokazatelj === PUT) {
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
    ? [...pokazatelji.map((p) => ({ kod: p.kod, naziv: p.naziv })), { kod: PUT, naziv: 'Put do 2030', ikona: true }]
    : []

  return (
    <>
      <Pojava className="naslov-stranice">
        <div className="natpis">Interaktivna mapa</div>
        <h1>Gdje je tvoja država na putu ka zelenoj Evropi?</h1>
        <p className="podnaslov">
          {rezimPuta
            ? 'Boja pokazuje da li država stiže svoj cilj obnovljivih izvora za 2030. Klikni na državu za detalje.'
            : 'Boja pokazuje koliko je država bolja ili lošija od prosjeka EU. Klikni na državu za detalje.'}
        </p>
      </Pojava>

      <Pojava red={1} className="kontrole">
        <div className="segmenti" role="group" aria-label="Šta mapa prikazuje">
          {dugmad.length === 0 && !greska
            ? [0, 1, 2, 3].map((i) => <span key={i} className="skeleton skeleton-pilula" />)
            : dugmad.map((d) => (
              <button
                key={d.kod}
                type="button"
                className={d.kod === izabraniPokazatelj ? 'aktivno' : ''}
                aria-pressed={d.kod === izabraniPokazatelj}
                onClick={() => setIzabraniPokazatelj(d.kod)}
              >
                {d.ikona && <Target size={15} strokeWidth={2} aria-hidden="true" />}
                {d.naziv}
              </button>
            ))}
        </div>
      </Pojava>

      {greska && <p className="poruka poruka-greska" role="alert">{greska}</p>}
      {sporo && !podaciMape && !greska && (
        <p className="poruka" role="status">
          Server se pokreće, prvo učitavanje može trajati do jednog minuta…
        </p>
      )}

      <div className="mapa-raspored">
        <Pojava red={2} kao="section" className="kartica mapa-kartica" aria-label="Mapa Evrope">
          <Mapa
            granice={granice}
            bojenje={bojenje}
            izabranaDrzava={izabranaDrzava}
            naKlik={setIzabranaDrzava}
          />
          <div className="mapa-dno">
            {!ucitano && <LegendaSkeleton />}
            {ucitano && (rezimPuta ? <LegendaPuta podaci={podaciPuta} /> : <Legenda podaci={podaciMape} />)}
            {ucitano && (
              <div className="tabela-prekidac">
                <button type="button" className="dugme-link" onClick={() => setPrikaziTabelu(!prikaziTabelu)}>
                  {prikaziTabelu ? 'Sakrij tabelu' : 'Prikaži kao tabelu'}
                </button>
                {prikaziTabelu && (rezimPuta
                  ? <TabelaPuta podaci={podaciPuta} naKlik={setIzabranaDrzava} />
                  : <TabelaRanga podaci={podaciMape} naKlik={setIzabranaDrzava} />)}
              </div>
            )}
          </div>
        </Pojava>

        <Pojava red={3} kao="aside" className="panel-kolona">
          {izabranaDrzava ? (
            <PanelDrzave
              key={izabranaDrzava}
              iso3={izabranaDrzava}
              pokazatelj={rezimPuta ? POKAZATELJ_PUTA : izabraniPokazatelj}
              naZatvori={() => setIzabranaDrzava(null)}
            />
          ) : (
            <div className="kartica panel panel-prazan">
              <span className="prazan-ikona" aria-hidden="true"><MousePointerClick size={22} strokeWidth={2} /></span>
              <h2>Izaberi državu</h2>
              <p className="sporedno">
                Klikni na državu na mapi da vidiš njene brojke, poređenje sa prosjekom EU, put do cilja za 2030.
                i trend kroz godine.
              </p>
            </div>
          )}
        </Pojava>
      </div>
    </>
  )
}

function LegendaSkeleton() {
  return (
    <div className="legenda" aria-hidden="true">
      <span className="skeleton skeleton-red" style={{ width: '40%' }} />
      <span className="skeleton skeleton-red" style={{ width: '90%' }} />
      <span className="skeleton skeleton-red" style={{ width: '70%' }} />
    </div>
  )
}
