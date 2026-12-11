// „Moj dan" > Vazduh, grad sa stanicom: linija = uobičajen dan (medijana PM2.5 po satu iz ritma, tekuća sezona),
// tačke = današnja mjerenja stanice do sada. Oba kao evropski indeks iz PM2.5. Model se ovdje ne prikazuje
// (njegova procjena je u „Kako računamo?"). Linija i tačke se razlikuju oblikom i natpisom u legendi, ne samo bojom.
import { Line } from 'react-chartjs-2'
import { formatirajBroj, satUDanu } from '../formati'
import { opcijeGrafika } from '../grafikStil'
import { cssBoja, useTema } from '../tema'
import { SADA_LINIJA } from './GrafikDana'

export const BOJA_RITMA = '--serija-1'
export const BOJA_MJERENJA = '--vazduh-mjerenje'
const JEDINICA_PM = 'µg/m³'
const SATI = Array.from({ length: 24 }, (_, h) => h)
const dvaMjesta = (h) => String(h).padStart(2, '0')

// ritam: vazduh.ritam ili null; mjerenja: vazduh.mjerenja_danas; sadaSat: tekući lokalni sat (0–23); kada: „zimi"/„ljeti"
export default function GrafikRitma({ ritam, mjerenja, sadaSat, kada, zona }) {
  const tema = useTema()
  const poSatu = new Map((ritam?.sati ?? []).map((s) => [s.sat, s]))
  const uobicajeno = SATI.map((h) => (poSatu.has(h) ? Math.round(poSatu.get(h).european_aqi) : null))
  const danas = SATI.map(() => null)
  const pmDanas = SATI.map(() => null)
  for (const m of mjerenja) {
    const h = satUDanu(m.vrijeme, zona)
    danas[h] = Math.round(m.european_aqi)
    pmDanas[h] = m.pm2_5
  }

  const opcije = opcijeGrafika({ jedinica: '', osaY: { beginAtZero: true, title: { display: false } } })
  opcije.plugins.legend.display = false
  opcije.plugins.sadaLinija = {
    granica: sadaSat, sjenka: cssBoja('--grafik-proslo'), linija: cssBoja('--grafik-sada'), tekst: cssBoja('--text-muted'),
  }
  opcije.layout = { padding: { top: 16 } }
  opcije.scales.x.ticks = {
    ...opcije.scales.x.ticks, autoSkip: false, maxRotation: 0, callback: (_, i) => (i % 3 === 0 ? String(i) : null),
  }
  opcije.plugins.tooltip.callbacks.title = (k) => `${dvaMjesta(k[0].dataIndex)}–${dvaMjesta(k[0].dataIndex + 1)} h`
  opcije.plugins.tooltip.callbacks.label = (k) => {
    const i = k.dataIndex
    return k.datasetIndex === 0
      ? `Uobičajeno ${kada}: ${k.parsed.y} (PM2.5 ${formatirajBroj(poSatu.get(i)?.medijana_pm2_5, JEDINICA_PM)})`
      : `Danas, mjerenje: ${k.parsed.y} (PM2.5 ${formatirajBroj(pmDanas[i], JEDINICA_PM)})`
  }

  return (
    <div className="grafik grafik-dana" data-tema={tema}>
      <Line
        data={{
          labels: SATI,
          datasets: [
            {
              label: `Uobičajeno ${kada}`,
              data: uobicajeno,
              borderColor: cssBoja(BOJA_RITMA),
              backgroundColor: cssBoja(BOJA_RITMA),
              borderWidth: 2.5,
              pointRadius: 0,
              pointHoverRadius: 4,
              tension: 0.3,
              spanGaps: true,
            },
            {
              label: 'Danas, mjerenje',
              data: danas,
              showLine: false,
              pointStyle: 'circle',
              pointRadius: 4.5,
              pointHoverRadius: 6,
              backgroundColor: cssBoja(BOJA_MJERENJA),
              borderColor: cssBoja('--surface'),
              borderWidth: 1.5,
            },
          ],
        }}
        options={opcije}
        plugins={[SADA_LINIJA]}
        aria-label={`Evropski indeks po satu: uobičajen dan ${kada} i današnja mjerenja stanice`}
        role="img"
      />
    </div>
  )
}

// Legenda: linija (uobičajen dan) i krug (današnje mjerenje), uz prošle sate i liniju „sada"
export function LegendaRitma({ imaRitam, kada }) {
  return (
    <div className="legenda-grafika">
      {imaRitam && (
        <span>
          <span className="legenda-linija" style={{ '--boja': `var(${BOJA_RITMA})` }} aria-hidden="true" />
          uobičajen dan {kada} (linija)
        </span>
      )}
      <span>
        <span className="legenda-krug" style={{ '--boja': `var(${BOJA_MJERENJA})` }} aria-hidden="true" />
        danas, mjerenja stanice (tačke)
      </span>
      <span><span className="legenda-proslo" aria-hidden="true" />prošli sati</span>
      <span><span className="legenda-sada" aria-hidden="true" />sada</span>
    </div>
  )
}
