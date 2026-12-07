import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { preuzmi } from '../api'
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
      .catch(() => setGreska('Podaci za mapu nisu dostupni.'))
  }, [izabraniPokazatelj])

  // Podaci su spremni kad odgovaraju izabranom pokazatelju (dok traje učitavanje novog, ne prikazuju se stari)
  const ucitano = podaciMape?.pokazatelj.kod === izabraniPokazatelj

  return (
    <div className="mapa-raspored">
      <section className="mapa-kolona">
        <div className="kontrole" role="group" aria-label="Pokazatelj na mapi">
          {pokazatelji.map((p) => (
            <button
              key={p.kod}
              className={p.kod === izabraniPokazatelj ? 'dugme aktivno' : 'dugme'}
              onClick={() => setIzabraniPokazatelj(p.kod)}
            >
              {p.naziv}
            </button>
          ))}
        </div>

        {greska && <p className="greska">{greska}</p>}
        {sporo && !podaciMape && !greska && (
          <p className="napomena">Server se pokreće, prvo učitavanje može trajati do jednog minuta...</p>
        )}

        <Mapa
          granice={granice}
          podaci={ucitano ? podaciMape : null}
          izabranaDrzava={izabranaDrzava}
          naKlik={setIzabranaDrzava}
        />
        {ucitano && <Legenda podaci={podaciMape} />}

        {ucitano && (
          <div className="tabela-prekidac">
            <button className="dugme-link" onClick={() => setPrikaziTabelu(!prikaziTabelu)}>
              {prikaziTabelu ? 'Sakrij tabelu' : 'Prikaži kao tabelu'}
            </button>
            {prikaziTabelu && <TabelaRanga podaci={podaciMape} naKlik={setIzabranaDrzava} />}
          </div>
        )}
      </section>

      <aside className="panel-kolona">
        {izabranaDrzava ? (
          <PanelDrzave
            key={izabranaDrzava}
            iso3={izabranaDrzava}
            pokazatelj={izabraniPokazatelj}
            naZatvori={() => setIzabranaDrzava(null)}
          />
        ) : (
          <div className="panel prazan">
            <h2>Izaberi državu</h2>
            <p>Klikni na državu na mapi da vidiš njene brojke, poređenje sa prosjekom EU i trend kroz godine.</p>
          </div>
        )}
      </aside>
    </div>
  )
}
