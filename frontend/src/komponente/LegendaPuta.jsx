import { formatirajBroj } from '../formati'
import { STATUSI_PUTA } from '../tekstovi'

// Legenda za režim mape „Put do 2030": svaki status bojom i tekstom, uz broj država
export default function LegendaPuta({ podaci }) {
  const broj = {}
  podaci.drzave.forEach((d) => { broj[d.status] = (broj[d.status] ?? 0) + 1 })

  return (
    <div className="legenda">
      <p className="legenda-naslov">
        <strong>Put do 2030</strong>
        <span className="sporedno"> · udio OIE u bruto finalnoj potrošnji energije naspram cilja za 2030.</span>
      </p>
      <ul>
        {Object.entries(STATUSI_PUTA).filter(([k]) => broj[k]).map(([k, s]) => (
          <li key={k} title={s.opis}>
            <span className={`kvadrat ${s.boja ? '' : 'bez-podatka'}`} style={s.boja ? { background: `var(${s.boja})` } : undefined} />
            {s.naziv} ({broj[k]})
          </li>
        ))}
      </ul>
      <p className="izvor">
        „Blizu cilja": procjena za 2030. je najviše {formatirajBroj(podaci.granica_blizu_pp)} p.p. ispod cilja;
        „kasni": više od {formatirajBroj(podaci.granica_blizu_pp)} p.p. ispod cilja.
        <br />
        {podaci.pretpostavka}
        <br />
        Ciljevi: Zapadni Balkan, Ukrajina, Moldavija i Gruzija imaju obavezujući cilj u okviru Energetske zajednice
        (Odluka Ministarskog savjeta 2022/02/MC-EnC). Članice EU imaju nacionalni doprinos zajedničkom cilju EU od
        42,5 % iz konačnih NECP planova (indikativno; COM(2025) 274 final, Aneks, Tabela 3).
        {podaci.eu && (
          <>
            {' '}Za poređenje, EU kao cjelina: prosjek EU27 {formatirajBroj(podaci.eu.posljednja_vrijednost, '%')}
            {' '}({podaci.eu.posljednja_godina}.) naspram zajedničkog cilja {formatirajBroj(podaci.eu.cilj.vrijednost, '%')}
            {' '}(Direktiva (EU) 2023/2413) – {STATUSI_PUTA[podaci.eu.status]?.naziv}.
          </>
        )}
        <br />
        Izvor podataka: {podaci.pokazatelj.izvor}.
      </p>
    </div>
  )
}
