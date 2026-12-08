import { Bar } from 'react-chartjs-2'
import { BarElement, Chart as ChartJS } from 'chart.js'
import { formatirajBroj, intervalSata, satUDanu } from '../formati'
import { opcijeGrafika } from '../grafikStil'
import { cssBoja, useTema } from '../tema'

ChartJS.register(BarElement)

// "#0f766e" -> "rgba(15, 118, 110, 0.4)"; druge zapise boje vraća kakvi jesu
function saProzirnoscu(boja, alfa) {
  const m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(boja)
  if (!m) return boja
  const [r, g, b] = m.slice(1).map((x) => parseInt(x, 16))
  return `rgba(${r}, ${g}, ${b}, ${alfa})`
}

// Stubići po satu za jedan lokalni dan (struja ili vazduh).
// sati: [{ vrijeme (UTC, ISO), vrijednost, boja (ime CSS promjenljive), proslo, tekuci, dodatno (red u tooltipu) }]
// `proslo` i `tekuci` dolaze iz podataka (vrijeme servera), da prikaz ne zavisi od sata na uređaju.
// Prošli sati su blijeđi; tekući sat ima ivicu.
export default function GrafikDana({ sati, zona, jedinica, naziv, osaY = {} }) {
  const tema = useTema()
  const boja = (s) => {
    const b = cssBoja(s.boja)
    return s.proslo ? saProzirnoscu(b, 0.4) : b
  }

  const opcije = opcijeGrafika({ jedinica, osaY })
  opcije.plugins.legend.display = false
  opcije.scales.x.ticks = {
    ...opcije.scales.x.ticks,
    autoSkip: false,
    maxRotation: 0,
    // oznaka svaka 3 sata ("0", "3", … "21")
    callback: (_, i) => {
      const h = satUDanu(sati[i].vrijeme, zona)
      return h % 3 === 0 ? String(h) : null
    },
  }
  opcije.plugins.tooltip.callbacks.title = (k) => intervalSata(sati[k[0].dataIndex].vrijeme, zona)
  opcije.plugins.tooltip.callbacks.label = (k) => `${naziv}: ${formatirajBroj(k.parsed.y, jedinica)}`
  opcije.plugins.tooltip.callbacks.afterLabel = (k) => sati[k.dataIndex].dodatno ?? ''

  return (
    <div className="grafik grafik-dana" data-tema={tema}>
      <Bar
        data={{
          labels: sati.map((s) => s.vrijeme),
          datasets: [{
            label: naziv,
            data: sati.map((s) => s.vrijednost),
            backgroundColor: sati.map(boja),
            borderColor: sati.map((s) => (s.tekuci ? cssBoja('--text') : 'transparent')),
            borderWidth: sati.map((s) => (s.tekuci ? 2 : 0)),
            borderRadius: 3,
            categoryPercentage: 0.9,
            barPercentage: 0.9,
          }],
        }}
        options={opcije}
        aria-label={`${naziv} po satu`}
        role="img"
      />
    </div>
  )
}
