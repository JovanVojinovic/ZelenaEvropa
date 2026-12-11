import { Line } from 'react-chartjs-2'
import { linija, opcijeGrafika, SERIJE } from '../grafikStil'
import { cssBoja, useTema } from '../tema'

// Trend kroz godine: izabrana država, do 2 države za poređenje i prosjek EU (neutralna isprekidana linija)
export default function GrafikTrenda({ pokazatelj, serije, prosjekEu }) {
  // Pri promjeni teme komponenta se ponovo prikaže i pročita nove boje
  const tema = useTema()

  const sveGodine = new Set()
  serije.forEach((s) => s.tacke.forEach((t) => sveGodine.add(t.godina)))
  prosjekEu?.tacke.forEach((t) => sveGodine.add(t.godina))
  const godine = [...sveGodine].sort((a, b) => a - b)

  const uSkup = (s) => {
    const mapa = Object.fromEntries(s.tacke.map((t) => [t.godina, t.vrijednost]))
    return godine.map((g) => mapa[g] ?? null)
  }

  const skupovi = serije.map((s, i) => linija(s.naziv, uSkup(s), cssBoja(SERIJE[i])))
  if (prosjekEu && prosjekEu.tacke.length > 0) {
    skupovi.push(linija('Prosjek EU (EU27)', uSkup(prosjekEu), cssBoja('--grafik-eu'), { borderDash: [6, 4] }))
  }

  if (godine.length === 0) return <p className="sporedno">Nema podataka za ovaj pokazatelj.</p>
  return (
    <div className="grafik grafik-trenda" data-tema={tema}>
      <Line data={{ labels: godine, datasets: skupovi }} options={opcijeGrafika({ jedinica: pokazatelj.jedinica })} />
    </div>
  )
}
