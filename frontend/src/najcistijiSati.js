// Kartica „Najčistija struja" u „Moj dan": sljedeći najčistiji period od sadašnjeg sata (ne period koji je prošao)
// i rečenica o najprljavijim satima istog dana. Bez Reacta, da se može testirati sa bilo kojim „sada".
import { danZa, opisOdnosa, satUDanu } from './formati.js'

const SAT_MS = 3600 * 1000
const iso = (ms) => new Date(ms).toISOString()
const dvaMjesta = (h) => String(h).padStart(2, '0')
const prosjek = (niz) => niz.reduce((a, b) => a + b, 0) / niz.length

// Uzastopni sati sa oznakom ('zeleni' ili 'prljavi') u intervale {od, do, dan}; interval se dijeli u ponoć,
// jer su najčistiji i najprljaviji sati izabrani po danu (backend ih spaja i preko ponoći)
export function intervaliSati(sati, oznaka, zona) {
  const intervali = []
  const poVremenu = [...sati].sort((a, b) => Date.parse(a.vrijeme) - Date.parse(b.vrijeme))
  for (const s of poVremenu) {
    if (!s[oznaka]) continue
    const t = Date.parse(s.vrijeme)
    const dan = danZa(s.vrijeme, zona)
    const posljednji = intervali.at(-1)
    if (posljednji && posljednji.do === t && posljednji.dan === dan) posljednji.do = t + SAT_MS
    else intervali.push({ od: t, do: t + SAT_MS, dan })
  }
  return intervali
}

// "danas", "sjutra" ili "10. 12." u odnosu na `sada` (ne na sat uređaja)
function nazivDanaOd(dan, sada, zona) {
  if (dan === danZa(iso(sada), zona)) return 'danas'
  if (dan === danZa(iso(sada + 24 * SAT_MS), zona)) return 'sjutra'
  const [, mjesec, d] = dan.split('-')
  return `${Number(d)}. ${Number(mjesec)}.`
}

const kraj = (i, zona) => dvaMjesta(satUDanu(iso(i.do), zona) || 24)
const odDo = (i, zona) => `${dvaMjesta(satUDanu(iso(i.od), zona))}–${kraj(i, zona)} h`
// Interval u toku: "sada, do 21 h"; inače "15–21 h"
const opisIntervala = (i, sada, zona) => (i.od <= sada && sada < i.do ? `sada, do ${kraj(i, zona)} h` : odDo(i, zona))

/**
 * sati: prognoza ({vrijeme, intenzitet, zeleni, prljavi}); sada: početak tekućeg sata (ms);
 * od: odakle se traži (za „Danas" = sada, za „Sjutra" = početak sjutrašnjeg dana).
 * Vraća:
 *  - {vrsta: 'period', glavno, zatim[], uToku, recenica, naziv, period, doSata} – sljedeći najčistiji period i ostali
 *    tog dana; naziv = „danas"/„sjutra"/datum, period = „15–21 h", doSata = „21" (za karticu-sažetak u Moj dan);
 *  - {vrsta: 'prosli', prosli, imaKasnije} – najčistiji sati danas su prošli, a kasnije nema čistijih;
 *  - {vrsta: 'bez_razlike', dan} – nema izdvojenih najčistijih sati;
 *  - {vrsta: 'nema_procjene'} – svi sati u podacima su prošli.
 */
export function najcistijiPeriod({ sati, sada, od = sada, zona }) {
  const zeleni = intervaliSati(sati, 'zeleni', zona)
  const naredni = zeleni.filter((i) => i.do > od)
  if (naredni.length === 0) {
    // Svi sati u podacima su prošli (nova procjena još nije stigla): ne tvrditi ništa o razlici među satima
    if (!sati.some((s) => Date.parse(s.vrijeme) + SAT_MS > od)) return { vrsta: 'nema_procjene' }
    const danas = danZa(iso(sada), zona)
    const prosli = zeleni.filter((i) => i.dan === danas && i.do <= od)
    const imaKasnije = sati.some((s) => danZa(s.vrijeme, zona) > danas)
    if (prosli.length > 0 && od <= sada) {
      return { vrsta: 'prosli', prosli: prosli.map((i) => odDo(i, zona)).join(', '), imaKasnije }
    }
    return { vrsta: 'bez_razlike', dan: nazivDanaOd(danZa(iso(od), zona), sada, zona) }
  }

  const dan = naredni[0].dan
  const naziv = nazivDanaOd(dan, sada, zona)
  const ovogDana = naredni.filter((i) => i.dan === dan)
  const prvi = ovogDana[0]
  const uToku = prvi.od <= sada && sada < prvi.do
  const glavno = uToku ? opisIntervala(prvi, sada, zona) : `${naziv} ${odDo(prvi, zona)}`
  const zatim = ovogDana.slice(1).map((i) => odDo(i, zona))
  return {
    vrsta: 'period', glavno, zatim, uToku, recenica: recenicaPrljavih({ sati, dan, naziv, sada, od, zona }),
    naziv, period: odDo(prvi, zona), doSata: kraj(prvi, zona),
  }
}

// Najprljaviji sati istog dana kao najčistiji period: oni koji tek dolaze (ili traju), a ako su svi prošli, ti prošli.
// Odnos = prosjek intenziteta u najprljavijim satima tog dana / prosjek u najčistijim satima tog dana.
// Sati su procjena (i prošli: usklađena procjena, ne mjerenje), pa rečenica počinje sa „Procjena:".
function recenicaPrljavih({ sati, dan, naziv, sada, od, zona }) {
  const satiDana = sati.filter((s) => danZa(s.vrijeme, zona) === dan)
  const prljaviSati = satiDana.filter((s) => s.prljavi)
  const zeleniSati = satiDana.filter((s) => s.zeleni)
  if (!prljaviSati.length || !zeleniSati.length) return null
  const opis = opisOdnosa(prosjek(prljaviSati.map((s) => s.intenzitet)) / prosjek(zeleniSati.map((s) => s.intenzitet)))
  if (!opis) return null
  const intervali = intervaliSati(satiDana, 'prljavi', zona)
  const naredni = intervali.filter((i) => i.do > od)
  if (naredni.length) {
    const prefiks = naziv === 'danas' ? '' : `${naziv} `
    return `Procjena: u najprljavijim satima (${prefiks}${naredni.map((i) => opisIntervala(i, sada, zona)).join(', ')}) nastaje ${opis} CO₂ po kWh.`
  }
  return `Procjena: u najprljavijim satima ranije ${naziv} (${intervali.map((i) => odDo(i, zona)).join(', ')}) bilo je ${opis} CO₂ po kWh.`
}
