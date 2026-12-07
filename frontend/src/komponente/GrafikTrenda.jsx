import {
  CategoryScale, Chart as ChartJS, Legend, LinearScale, LineElement, PointElement, Tooltip,
} from 'chart.js'
import { Line } from 'react-chartjs-2'
import { formatirajBroj } from '../formati'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend)

// Boje serija po fiksnom redosljedu (provjerene za daltoniste); prosjek EU je neutralna isprekidana linija
const BOJE_DRZAVA = ['#2a78d6', '#eb6834', '#1baf7a']
const BOJA_EU = '#52514e'

export default function GrafikTrenda({ pokazatelj, serije, prosjekEu }) {
  const sveGodine = new Set()
  serije.forEach((s) => s.tacke.forEach((t) => sveGodine.add(t.godina)))
  prosjekEu?.tacke.forEach((t) => sveGodine.add(t.godina))
  const godine = [...sveGodine].sort((a, b) => a - b)

  const uSkup = (s) => {
    const mapa = Object.fromEntries(s.tacke.map((t) => [t.godina, t.vrijednost]))
    return godine.map((g) => mapa[g] ?? null)
  }

  const skupovi = serije.map((s, i) => ({
    label: s.naziv,
    data: uSkup(s),
    borderColor: BOJE_DRZAVA[i],
    backgroundColor: BOJE_DRZAVA[i],
    borderWidth: 2,
    pointRadius: 0,
    pointHoverRadius: 5,
    spanGaps: true,
  }))
  if (prosjekEu && prosjekEu.tacke.length > 0) {
    skupovi.push({
      label: 'Prosjek EU (EU27)',
      data: uSkup(prosjekEu),
      borderColor: BOJA_EU,
      backgroundColor: BOJA_EU,
      borderWidth: 2,
      borderDash: [6, 4],
      pointRadius: 0,
      pointHoverRadius: 5,
      spanGaps: true,
    })
  }

  const opcije = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: 'index', intersect: false },
    plugins: {
      legend: { position: 'bottom', labels: { boxWidth: 16, boxHeight: 2, color: '#1f2a24' } },
      tooltip: {
        callbacks: {
          label: (k) => `${k.dataset.label}: ${formatirajBroj(k.parsed.y, pokazatelj.jedinica)}`,
        },
      },
    },
    scales: {
      x: { grid: { display: false }, ticks: { color: '#52514e', maxTicksLimit: 8 } },
      y: {
        grid: { color: '#ecebe7' },
        ticks: { color: '#52514e' },
        title: { display: true, text: pokazatelj.jedinica, color: '#52514e' },
      },
    },
  }

  if (godine.length === 0) return <p className="napomena">Nema podataka za ovaj pokazatelj.</p>
  return (
    <div className="grafik">
      <Line data={{ labels: godine, datasets: skupovi }} options={opcije} />
    </div>
  )
}
