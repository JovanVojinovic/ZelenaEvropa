// Zajednička podešavanja Chart.js grafika: boje iz CSS promjenljivih (obje teme), font, osi, tooltip
import {
  CategoryScale, Chart as ChartJS, Legend, LinearScale, LineElement, PointElement, Tooltip,
} from 'chart.js'
import { bezPokreta } from './pokret'
import { formatirajBroj } from './formati'
import { cssBoja } from './tema'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend)
ChartJS.defaults.font.family = "'Inter', system-ui, sans-serif"

// Serije po fiksnom redosljedu (provjerene za daltoniste, posebno za svijetlu i tamnu temu). Boje su u index.css.
export const SERIJE = ['--serija-1', '--serija-2', '--serija-3']

// Linija serije: tanka, bez tačaka (tačka se pojavi na hover)
export function linija(label, data, boja, dodatno = {}) {
  return {
    label,
    data,
    borderColor: boja,
    backgroundColor: boja,
    borderWidth: 2,
    pointRadius: 0,
    pointHoverRadius: 5,
    pointHoverBorderColor: cssBoja('--surface'),
    pointHoverBorderWidth: 2,
    spanGaps: true,
    ...dodatno,
  }
}

// Opcije grafika; oznaka(k) može zamijeniti tekst u tooltipu za pojedinu tačku
// osaY: dodatna podešavanja y-ose (npr. suggestedMax da linija cilja ne bude na samoj ivici)
export function opcijeGrafika({ jedinica, oznaka, osaY = {} }) {
  const tekst = cssBoja('--text')
  const sporedno = cssBoja('--text-muted')
  const mreza = cssBoja('--grafik-mreza')
  return {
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
        filter: (k) => k.parsed.y !== null,
        callbacks: {
          label: (k) => oznaka?.(k) ?? `${k.dataset.label}: ${formatirajBroj(k.parsed.y, jedinica)}`,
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
        ...osaY,
        // naslov ose se spaja polje po polje: grafik može promijeniti samo tekst, a boja ostaje iz stila
        title: { display: true, text: jedinica, color: sporedno, ...osaY.title },
      },
    },
  }
}
