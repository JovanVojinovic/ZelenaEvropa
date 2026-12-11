import { formatirajBroj } from '../formati'
import { STATUSI_PUTA } from '../tekstovi'
import { LinkIzvora } from './Izvori'

// Mala legenda za režim „Put do 2030" u donjem lijevom uglu mape: status bojom i riječju, uz broj država.
// Riječi ostaju (kategorije nisu skala bolje/lošije); na desktopu dvije kolone i bez podnaslova (E3).
// Prag „blizu cilja / kasni" je u title kategorija i u „Izvori ⓘ" ispod mape.
export default function LegendaPuta({ podaci }) {
  const broj = {}
  podaci.drzave.forEach((d) => { broj[d.status] = (broj[d.status] ?? 0) + 1 })
  const g = formatirajBroj(podaci.granica_blizu_pp)
  // prag: koliko je procjena udjela za 2030. ispod cilja (npr. cilj 25 %, procjena 23 %: 2 ispod)
  const prag = {
    blizu_cilja: ` Procjena za 2030. najviše ${g} % ispod cilja (npr. cilj 25 %, procjena bar ${formatirajBroj(25 - podaci.granica_blizu_pp)} %).`,
    kasni: ` Procjena za 2030. više od ${g} % ispod cilja.`,
  }

  return (
    <div className="legenda-kartica legenda-kategorije" aria-label="Legenda: Put do 2030">
      <p className="legenda-naslov" title="udio OIE naspram cilja za 2030.">
        <strong>Put do 2030</strong>
        <span className="sporedno legenda-podnaslov">udio OIE naspram cilja za 2030.</span>
      </p>
      <ul>
        {Object.entries(STATUSI_PUTA).filter(([k]) => broj[k]).map(([k, s]) => (
          <li key={k} title={s.opis + (prag[k] ?? '')}>
            <span className={`kvadrat ${s.boja ? '' : 'bez-podatka'}`} style={s.boja ? { background: `var(${s.boja})` } : undefined} />
            {s.naziv} ({broj[k]})
          </li>
        ))}
      </ul>
    </div>
  )
}

// Sitan red ispod mape (E2): vidljivo je EU27 naspram cilja; kategorije, vrste ciljeva, pretpostavka i izvor
// su u „Izvori ⓘ" (IzvoriPuta)
export function OpisPuta({ podaci }) {
  const { eu } = podaci
  if (!eu) return null
  return (
    <>
      EU27: <strong>{formatirajBroj(eu.posljednja_vrijednost, '%')}</strong> ({eu.posljednja_godina}.) naspram cilja
      {' '}{formatirajBroj(eu.cilj.vrijednost, '%')} – {STATUSI_PUTA[eu.status]?.naziv}
    </>
  )
}

export function IzvoriPuta({ podaci }) {
  const g = formatirajBroj(podaci.granica_blizu_pp)
  return (
    <>
      <p>
        Blizu cilja: procjena udjela za 2030. najviše {g} % ispod cilja (npr. cilj 25 %, procjena bar{' '}
        {formatirajBroj(25 - podaci.granica_blizu_pp)} %); kasni: više od {g} % ispod cilja.
      </p>
      <p>Ciljevi: Energetska zajednica obavezujući; članice EU nacionalni doprinos iz NECP-a (indikativno).</p>
      <p>{podaci.pretpostavka}</p>
      <p>
        Izvor: {podaci.pokazatelj.izvor}; pravni akti u panelu države
        {podaci.eu && (
          <>; cilj EU: <LinkIzvora href={podaci.eu.cilj.link}>{podaci.eu.cilj.izvor}</LinkIzvora></>
        )}.
      </p>
    </>
  )
}
