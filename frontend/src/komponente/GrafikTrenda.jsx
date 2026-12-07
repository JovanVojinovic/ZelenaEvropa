import {
  CategoryScale, Chart as ChartJS, Legend, LinearScale, LineElement, PointElement, Tooltip,
} from 'chart.js'
import { Line } from 'react-chartjs-2'
import { bezPokreta } from '../pokret'
import { formatirajBroj } from '../formati'
import { cssBoja, useTema } from '../tema'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend)
ChartJS.defaults.font.family = "'Inter', system-ui, sans-serif"

// Serije po fiksnom redosljedu (provjerene za daltoniste, posebno za svijetlu i tamnu temu);
// prosjek EU je neutralna isprekidana linija. Boje su u index.css.
const SERIJE = ['--serija-1', '--serija-2', '--serija-3']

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

  const tekst = cssBoja('--text')
  const sporedno = cssBoja('--text-muted')
  const mreza = cssBoja('--grafik-mreza')
  const povrsina = cssBoja('--surface')

  const skupovi = serije.map((s, i) => {
    const boja = cssBoja(SERIJE[i])
    return {
      label: s.naziv,
      data: uSkup(s),
      borderColor: boja,
      backgroundColor: boja,
      borderWidth: 2,
      pointRadius: 0,
      pointHoverRadius: 5,
      pointHoverBorderColor: povrsina,
      pointHoverBorderWidth: 2,
      spanGaps: true,
    }
  })
  if (prosjekEu && prosjekEu.tacke.length > 0) {
    const boja = cssBoja('--grafik-eu')
    skupovi.push({
      label: 'Prosjek EU (EU27)',
      data: uSkup(prosjekEu),
      borderColor: boja,
      backgroundColor: boja,
      borderWidth: 2,
      borderDash: [6, 4],
      pointRadius: 0,
      pointHoverRadius: 5,
      pointHoverBorderColor: povrsina,
      pointHoverBorderWidth: 2,
      spanGaps: true,
    })
  }

  const opcije = {
    responsive: true,
    maintainAspectRatio: false,
    animation: bezPokreta() ? false : { duration: 400, easing: 'easeOutCubic' },
    interaction: { mode: 'index', intersect: false },
    plugins: {
      legend: {
        position: 'bottom',
        labels: { boxWidth: 16, boxHeight: 2, color: tekst, padding: 14 },
      },
      tooltip: {
        backgroundColor: cssBoja('--tooltip-bg'),
        titleColor: cssBoja('--tooltip-tekst'),
        bodyColor: cssBoja('--tooltip-tekst'),
        padding: 10,
        cornerRadius: 10,
        boxPadding: 4,
        callbacks: {
          label: (k) => `${k.dataset.label}: ${formatirajBroj(k.parsed.y, pokazatelj.jedinica)}`,
        },
      },
    },
    scales: {
      x: {
        grid: { display: false },
        border: { color: mreza },
        ticks: { color: sporedno, maxTicksLimit: 8 },
      },
      y: {
        grid: { color: mreza },
        border: { display: false },
        ticks: { color: sporedno, callback: (v) => formatirajBroj(v) },
        title: { display: true, text: pokazatelj.jedinica, color: sporedno },
      },
    },
  }

  if (godine.length === 0) return <p className="sporedno">Nema podataka za ovaj pokazatelj.</p>
  return (
    <div className="grafik" data-tema={tema}>
      <Line data={{ labels: godine, datasets: skupovi }} options={opcije} />
    </div>
  )
}
