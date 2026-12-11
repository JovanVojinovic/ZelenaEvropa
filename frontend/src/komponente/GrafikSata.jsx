import { Line } from 'react-chartjs-2'
import { formatirajBroj, kratkaOznakaDana, oznakaDana, satMinut, satUDanu } from '../formati'
import { linija, opcijeGrafika, SERIJE } from '../grafikStil'
import { cssBoja, useTema } from '../tema'

const SAT_MS = 3600 * 1000

// Vrijednosti po satu (npr. posljednjih 7 dana) po lokalnom vremenu države.
// tacke: [{ vrijeme (UTC, ISO), vrijednost }] rastuće; sat koji nedostaje ostaje prazan (linija ga premosti).
// poredjenje (nije obavezno): { naziv, tacke } druga linija u istim satima (isprekidana), npr. Njemačka ili
// prosjek EU kad se provjerava trag zagonetke uživo
export default function GrafikSata({ tacke, zona, jedinica, naziv, boja = SERIJE[0], poredjenje = null }) {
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
  const drugiPoSatu = poredjenje ? new Map(poredjenje.tacke.map((t) => [new Date(t.vrijeme).getTime(), t.vrijednost])) : null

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
  // Legenda samo kad su dvije linije
  opcije.plugins.legend.display = Boolean(drugiPoSatu)
  opcije.plugins.tooltip.callbacks.label = (k) => `${k.dataset.label}: ${formatirajBroj(k.parsed.y, jedinica)}`
  const linije = [linija(naziv, podaci, cssBoja(boja), { borderWidth: 1.75 })]
  if (drugiPoSatu) {
    linije.push(linija(poredjenje.naziv, sati.map((t) => drugiPoSatu.get(t) ?? null), cssBoja(SERIJE[1]),
      { borderWidth: 1.75, borderDash: [5, 4] }))
  }

  return (
    <div className={`grafik grafik-sata${drugiPoSatu ? ' sa-legendom' : ''}`} data-tema={tema}>
      <Line data={{ labels: oznake, datasets: linije }} options={opcije} />
    </div>
  )
}
