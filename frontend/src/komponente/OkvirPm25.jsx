// Okvir „Sitne čestice" u zaglavlju panela (F1), samo za pokazatelj PM2.5: skala od 0 do 25 µg/m³ sa orijentirima
// (5 SZO, 10 EU od 2030, prosjek EU) i tačkom države, tri reda objašnjenja i ⓘ sa izvorima.
// Rečenica „Sitna prašina i čađ …" je u prozorčiću ⓘ: sa njom u okviru kartica Pregled na 1536×864 nije stala
// bez skrolovanja (izmjereno: 20 px viška, a kod država sa dugim nazivom 42 px).
// Geometriju skale računa src/skalaPm25.js; ovdje se samo mjeri širina i crta SVG.
import { useLayoutEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { decimaleZa, formatirajBroj } from '../formati'
import { geometrijaSkale, GRANICA_EU_2030, ZDRAV_VAZDUH_SZO } from '../skalaPm25'
import Izvori, { LinkIzvora } from './Izvori'

export const KOD_PM25 = 'izlozenost_pm25'

// Šifra indikatora World Bank iz opisa izvora u bazi, npr. „World Bank, World Development Indicators (EN.ATM.PM25.MC.M3)"
function adresaIndikatora(izvor) {
  const kod = izvor?.match(/\(([A-Z0-9.]+)\)/)?.[1]
  return kod ? `https://data.worldbank.org/indicator/${kod}` : null
}

// Širina omotača u px; prati promjenu veličine (panel, telefon)
function useSirina() {
  const ref = useRef(null)
  const [sirina, setSirina] = useState(0)
  useLayoutEffect(() => {
    const el = ref.current
    if (!el) return
    setSirina(el.clientWidth)
    const posmatrac = new ResizeObserver(() => setSirina(el.clientWidth))
    posmatrac.observe(el)
    return () => posmatrac.disconnect()
  }, [])
  return [ref, sirina]
}

// Mala isprekidana crtica (kao linija prosjeka EU na skali), za red objašnjenja
function CrticaEu() {
  return (
    <svg className="crtica-eu" width="10" height="12" viewBox="0 0 10 12" aria-hidden="true">
      <line x1="5" y1="0" x2="5" y2="12" />
    </svg>
  )
}

// stavka: pokazatelj iz /api/drzave/{iso3} (vrijednost, ocjena, prosjek_eu); nazivDrzave za aria-label
export default function OkvirPm25({ stavka, nazivDrzave }) {
  const [omotac, sirina] = useSirina()
  const { vrijednost, ocjena } = stavka
  const prosjekEu = stavka.prosjek_eu?.vrijednost ?? null
  const tekstVrijednosti = formatirajBroj(vrijednost, '', decimaleZa(vrijednost))
  const tekstEu = prosjekEu === null ? null : formatirajBroj(prosjekEu, '', 1)
  const g = geometrijaSkale({ sirina, vrijednost, prosjekEu, tekstVrijednosti })
  const ton = ocjena ?? 'blizu'
  const adresa = adresaIndikatora(stavka.pokazatelj.izvor)

  const opis = `Skala od 0 do ${g.kraj} µg/m³: zdrav vazduh do ${ZDRAV_VAZDUH_SZO}, `
    + `dozvoljeno u EU od 2030. do ${GRANICA_EU_2030}`
    + `${tekstEu ? `, prosjek EU ${tekstEu}` : ''}, ${nazivDrzave} ${tekstVrijednosti}`

  return (
    <div className="okvir-pm25">
      <div ref={omotac} className="skala-pm25">
        {sirina > 0 && (
          <svg role="img" aria-label={opis} width={sirina} height="34" viewBox={`0 0 ${sirina} 34`}>
            <rect className="skala-traka" x="0" y="9" width={sirina} height="6" rx="3" />
            <rect className="skala-ispuna" x="0" y="9" width={g.ispuna} height="6" rx="3" />
            <line className="skala-crtica" x1={g.xSzo} y1="4" x2={g.xSzo} y2="20" />
            <line className="skala-crtica" x1={g.xEu2030} y1="4" x2={g.xEu2030} y2="20" />
            {g.xProsjekaEu !== null && (
              <line className="skala-eu" x1={g.xProsjekaEu} y1="2" x2={g.xProsjekaEu} y2="22" />
            )}
            <circle className={`skala-tacka ${ton}`} cx={g.tacka} cy="12" r="7" />
            {g.oznake.filter((o) => o.vidljiva).map((o) => (
              <text key={o.tekst} className={o.sitno ? 'skala-broj sitno' : 'skala-broj'} x={o.x} y="33"
                textAnchor={o.sidro}>{o.tekst}</text>
            ))}
            <text className={`skala-broj vrijednost ${ton}`} x={g.tekstVrijednosti.x} y="33" textAnchor="middle">
              {tekstVrijednosti}
            </text>
          </svg>
        )}
      </div>

      <div className="okvir-pm25-red">
        <ul className="skala-objasnjenje">
          <li><b>{ZDRAV_VAZDUH_SZO}</b> – zdrav vazduh (Svjetska zdravstvena organizacija)</li>
          <li><b>{GRANICA_EU_2030}</b> – najviše dozvoljeno u EU od 2030.</li>
          {tekstEu && (
            <li className="sa-crticom">
              <CrticaEu />
              <span><b>{tekstEu}</b> – prosjek EU{stavka.prosjek_eu.godina ? ` (${stavka.prosjek_eu.godina}.)` : ''}</span>
            </li>
          )}
        </ul>
        <Izvori samoIkona>
          <p>Sitna prašina i čađ u vazduhu koji udišemo. Najviše dolazi od grijanja na drva i ugalj i od saobraćaja.</p>
          <p>
            Podatak:{' '}
            {adresa
              ? <LinkIzvora href={adresa}>World Bank – PM2.5, prosječna godišnja izloženost ↗</LinkIzvora>
              : 'World Bank – PM2.5, prosječna godišnja izloženost'}
            . Prosjek za cijelu državu, ponderisan brojem stanovnika; procjena modela, ne mjerenje jedne stanice.
          </p>
          <p>
            Orijentiri: Svjetska zdravstvena organizacija (SZO) preporučuje najviše 5 µg/m³ godišnje (smjernice iz 2021);
            u EU je od 2030. dozvoljeno najviše 10 µg/m³ (Direktiva (EU) 2024/2881; do tada 25). EU granica se mjeri
            na stanicama, pa je poređenje okvirno.
          </p>
          <p>
            Procenat u odnosu na EU računa se iz nezaokruženih vrijednosti, pa se može malo razlikovati od računa sa
            zaokruženim brojevima.
          </p>
          <p className="izvori-dno">
            Ovo je godišnji prosjek. Vazduh danas u tvom gradu: <Link to="/moj-dan">Moj dan →</Link>
          </p>
        </Izvori>
      </div>
    </div>
  )
}
