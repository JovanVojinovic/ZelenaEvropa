import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { MousePointerClick } from 'lucide-react'
import { preuzmi } from '../api'
import Pojava from '../komponente/Pojava'
import Mapa from '../komponente/Mapa'
import Legenda from '../komponente/Legenda'
import PanelDrzave from '../komponente/PanelDrzave'
import TabelaRanga from '../komponente/TabelaRanga'

export default function StranicaMapa() {
  const [pokazatelji, setPokazatelji] = useState([])
  const [izabraniPokazatelj, setIzabraniPokazatelj] = useState(null)
  const [podaciMape, setPodaciMape] = useState(null)
  const [granice, setGranice] = useState(null)
  // Izabrana država je u adresi (/?drzava=MNE), pa se link može podijeliti
  const [parametri, setParametri] = useSearchParams()
  const izabranaDrzava = parametri.get('drzava')
  const setIzabranaDrzava = (iso3) => setParametri(iso3 ? { drzava: iso3 } : {})
  const [prikaziTabelu, setPrikaziTabelu] = useState(false)
  const [greska, setGreska] = useState(null)
  const [sporo, setSporo] = useState(false)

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
    fetch('/granice_evrope.geojson')
      .then((o) => o.json())
      .then(setGranice)
      .catch(() => setGreska('Granice država nisu učitane.'))
  }, [])

  useEffect(() => {
    if (!izabraniPokazatelj) return
    preuzmi(`/api/mapa/${izabraniPokazatelj}`)
      .then(setPodaciMape)
      .catch(() => setGreska('Podaci za mapu trenutno nisu dostupni.'))
  }, [izabraniPokazatelj])

  // Podaci su spremni kad odgovaraju izabranom pokazatelju (dok traje učitavanje novog, ne prikazuju se stari)
  const ucitano = podaciMape?.pokazatelj.kod === izabraniPokazatelj

  return (
    <>
      <Pojava className="naslov-stranice">
        <div className="natpis">Interaktivna mapa</div>
        <h1>Gdje je tvoja država na putu ka zelenoj Evropi?</h1>
        <p className="podnaslov">
          Boja pokazuje koliko je država bolja ili lošija od prosjeka EU. Klikni na državu za detalje.
        </p>
      </Pojava>

      <Pojava red={1} className="kontrole">
        <div className="segmenti" role="group" aria-label="Pokazatelj na mapi">
          {pokazatelji.length === 0 && !greska
            ? [0, 1, 2, 3].map((i) => <span key={i} className="skeleton skeleton-pilula" />)
            : pokazatelji.map((p) => (
              <button
                key={p.kod}
                type="button"
                className={p.kod === izabraniPokazatelj ? 'aktivno' : ''}
                aria-pressed={p.kod === izabraniPokazatelj}
                onClick={() => setIzabraniPokazatelj(p.kod)}
              >
                {p.naziv}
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
            podaci={ucitano ? podaciMape : null}
            izabranaDrzava={izabranaDrzava}
            naKlik={setIzabranaDrzava}
          />
          <div className="mapa-dno">
            {ucitano ? <Legenda podaci={podaciMape} /> : <LegendaSkeleton />}
            {ucitano && (
              <div className="tabela-prekidac">
                <button type="button" className="dugme-link" onClick={() => setPrikaziTabelu(!prikaziTabelu)}>
                  {prikaziTabelu ? 'Sakrij tabelu' : 'Prikaži kao tabelu'}
                </button>
                {prikaziTabelu && <TabelaRanga podaci={podaciMape} naKlik={setIzabranaDrzava} />}
              </div>
            )}
          </div>
        </Pojava>

        <Pojava red={3} kao="aside" className="panel-kolona">
          {izabranaDrzava ? (
            <PanelDrzave
              key={izabranaDrzava}
              iso3={izabranaDrzava}
              pokazatelj={izabraniPokazatelj}
              naZatvori={() => setIzabranaDrzava(null)}
            />
          ) : (
            <div className="kartica panel panel-prazan">
              <span className="prazan-ikona" aria-hidden="true"><MousePointerClick size={22} strokeWidth={2} /></span>
              <h2>Izaberi državu</h2>
              <p className="sporedno">
                Klikni na državu na mapi da vidiš njene brojke, poređenje sa prosjekom EU i trend kroz godine.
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
