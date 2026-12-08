import { Line } from 'react-chartjs-2'
import { formatirajBroj, kratkaOznakaDana, oznakaDana, satMinut, satUDanu } from '../formati'
import { linija, opcijeGrafika, SERIJE } from '../grafikStil'
import { cssBoja, useTema } from '../tema'

const SAT_MS = 3600 * 1000

// Vrijednosti po satu (npr. posljednjih 7 dana) po lokalnom vremenu države.
// tacke: [{ vrijeme (UTC, ISO), vrijednost }] rastuće; sat koji nedostaje ostaje prazan (linija ga premosti).
export default function GrafikSata({ tacke, zona, jedinica, naziv, boja = SERIJE[0] }) {
  const tema = useTema()
  if (tacke.length === 0) return <p className="sporedno">Nema podataka za posljednjih 7 dana.</p>

  // Neprekidan niz sati od prvog do posljednjeg
  const poSatu = new Map(tacke.map((t) => [new Date(t.vrijeme).getTime(), t.vrijednost]))
  const prvi = new Date(tacke[0].vrijeme).getTime()
  const posljednji = new Date(tacke[tacke.length - 1].vrijeme).getTime()
  const sati = []
  for (let t = prvi; t <= posljednji; t += SAT_MS) sati.push(t)

  const oznake = sati.map((t) => `${oznakaDana(t, zona)} ${satMinut(t, zona)}`)
  const pocetakDana = sati.map((t) => satUDanu(t, zona) === 0)
  const podaci = sati.map((t) => poSatu.get(t) ?? null)

  const opcije = opcijeGrafika({ jedinica })
  // Na osi samo ponoć svakog dana ("pon 8."); u tooltipu puno vrijeme ("pon 8. 12. 14:00")
  // (podjele ose samo u ponoć; na uskom ekranu Chart.js sam preskače oznake koje se ne stanu)
  opcije.scales.x.afterBuildTicks = (osa) => {
    osa.ticks = osa.ticks.filter((t) => pocetakDana[t.value])
  }
  opcije.scales.x.ticks = {
    ...opcije.scales.x.ticks,
    autoSkip: true,
    autoSkipPadding: 8,
    maxRotation: 0,
    callback: (v) => kratkaOznakaDana(sati[v], zona),
  }
  opcije.plugins.legend.display = false
  opcije.plugins.tooltip.callbacks.label = (k) => `${naziv}: ${formatirajBroj(k.parsed.y, jedinica)}`

  return (
    <div className="grafik grafik-sata" data-tema={tema}>
      <Line
        data={{ labels: oznake, datasets: [linija(naziv, podaci, cssBoja(boja), { borderWidth: 1.75 })] }}
        options={opcije}
      />
    </div>
  )
}
