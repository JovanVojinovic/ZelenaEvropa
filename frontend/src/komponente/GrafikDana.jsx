import { Bar } from 'react-chartjs-2'
import { BarElement, Chart as ChartJS } from 'chart.js'
import { formatirajBroj, intervalSata, satUDanu } from '../formati'
import { opcijeGrafika } from '../grafikStil'
import { cssBoja, useTema } from '../tema'

ChartJS.register(BarElement)

// Prošlost se ne označava bojom stubića (svi su u punoj boji, jer su izblijeđene nijanse za daltoniste
// najteže razlikovati), nego blagom sjenkom iza prošlih sati i okomitom linijom „sada" između prošlog i tekućeg sata.
// Podešavanja (granica, boje) idu kroz options.plugins.sadaLinija, pa se mijenjaju sa podacima i temom.
const SADA_LINIJA = {
  id: 'sadaLinija',
  beforeDatasetsDraw(chart, _args, o) {
    const n = chart.data.labels.length
    if (!o || o.granica === null || o.granica === undefined || n === 0) return
    const { ctx, chartArea: a, scales: { x } } = chart
    const xGranice = o.granica >= n ? a.right
      : o.granica === 0 ? a.left
        : (x.getPixelForValue(o.granica - 1) + x.getPixelForValue(o.granica)) / 2
    ctx.save()
    if (xGranice > a.left) {
      ctx.fillStyle = o.sjenka
      ctx.fillRect(a.left, a.top, xGranice - a.left, a.bottom - a.top)
    }
    if (o.granica > 0 && o.granica < n) {
      ctx.strokeStyle = o.linija
      ctx.lineWidth = 1.5
      ctx.beginPath()
      ctx.moveTo(xGranice, a.top - 2)
      ctx.lineTo(xGranice, a.bottom)
      ctx.stroke()
      // Natpis iznad grafika (ne preko stubića); u desnoj polovini ide lijevo od linije
      const desno = xGranice < (a.left + a.right) / 2
      ctx.fillStyle = o.tekst
      ctx.font = "600 11px 'Inter', system-ui, sans-serif"
      ctx.textBaseline = 'bottom'
      ctx.textAlign = desno ? 'left' : 'right'
      ctx.fillText('sada', xGranice + (desno ? 4 : -4), a.top - 1)
    }
    ctx.restore()
  },
}

export default function GrafikDana({ sati, zona, jedinica, naziv, osaY = {} }) {
  const tema = useTema()
  // Indeks prvog sata koji nije prošao (tekući); ako su svi prošli, iza posljednjeg
  const prviNeprosli = sati.findIndex((s) => !s.proslo)
  const granica = prviNeprosli === -1 ? sati.length : prviNeprosli

  const opcije = opcijeGrafika({ jedinica, osaY })
  opcije.plugins.legend.display = false
  opcije.plugins.sadaLinija = {
    granica, sjenka: cssBoja('--grafik-proslo'), linija: cssBoja('--grafik-sada'), tekst: cssBoja('--text-muted'),
  }
  // Mjesto za natpis „sada" iznad grafika
  opcije.layout = { ...(opcije.layout ?? {}), padding: { ...(opcije.layout?.padding ?? {}), top: 16 } }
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
  opcije.plugins.tooltip.callbacks.afterLabel = (k) => {
    const s = sati[k.dataIndex]
    return [s.dodatno, s.proslo ? 'sat je prošao' : null].filter(Boolean).join(' · ')
  }

  return (
    <div className="grafik grafik-dana" data-tema={tema}>
      <Bar
        data={{
          labels: sati.map((s) => s.vrijeme),
          datasets: [{
            label: naziv,
            data: sati.map((s) => s.vrijednost),
            backgroundColor: sati.map((s) => cssBoja(s.boja)),
            borderColor: sati.map((s) => (s.tekuci ? cssBoja('--text') : 'transparent')),
            borderWidth: sati.map((s) => (s.tekuci ? 2 : 0)),
            borderRadius: 3,
            categoryPercentage: 0.9,
            barPercentage: 0.9,
          }],
        }}
        options={opcije}
        plugins={[SADA_LINIJA]}
        aria-label={`${naziv} po satu`}
        role="img"
      />
    </div>
  )
}

// Dio legende: kako se na grafiku po satu razlikuju prošli sati (sjenka) i sadašnji trenutak (linija „sada").
// bojaStubica: grafik na kojem su i stubići prošlih sati prigušeni (struja); tada kvadratić ima tu boju.
export function LegendaProslosti({ bojaStubica = null }) {
  return (
    <>
      <span>
        <span className="legenda-proslo" aria-hidden="true"
          style={bojaStubica ? { background: `var(${bojaStubica})` } : undefined} />prošli sati
      </span>
      <span><span className="legenda-sada" aria-hidden="true" />sada (tekući sat uokviren)</span>
    </>
  )
}
