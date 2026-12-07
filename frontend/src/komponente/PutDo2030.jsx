import { useEffect, useState } from 'react'
import { Line } from 'react-chartjs-2'
import { CircleCheck, CircleHelp, ExternalLink, Minus, TrendingDown, TrendingUp, Clock } from 'lucide-react'
import { preuzmi } from '../api'
import { formatirajBroj, formatirajPp } from '../formati'
import { linija, opcijeGrafika } from '../grafikStil'
import { STATUSI_PUTA } from '../tekstovi'
import { cssBoja, useTema } from '../tema'

const IKONE = {
  ispunila: CircleCheck, na_putu: TrendingUp, kasni: Clock, nazaduje: TrendingDown,
  nema_cilja: Minus, premalo_podataka: CircleHelp, nema_podatka: CircleHelp,
}

// Oznaka statusa: ikonica + riječ (ne samo boja)
export function OznakaStatusa({ status }) {
  const s = STATUSI_PUTA[status] ?? STATUSI_PUTA.nema_podatka
  const Ikona = IKONE[status] ?? CircleHelp
  return (
    <span className={`oznaka oznaka-${s.ton}`}>
      <Ikona size={14} strokeWidth={2} aria-hidden="true" />
      {s.naziv}
    </span>
  )
}

function GrafikPuta({ put }) {
  const tema = useTema()
  const pocetak = put.tacke[0]?.godina
  const godine = []
  for (let g = pocetak; g <= put.cilj.godina; g++) godine.push(g)
  const stvarne = Object.fromEntries(put.tacke.map((t) => [t.godina, t.vrijednost]))
  const trend = Object.fromEntries(put.trend.map((t) => [t.godina, t.vrijednost]))
  const plava = cssBoja('--serija-1')

  const skupovi = [
    linija('Udio OIE', godine.map((g) => stvarne[g] ?? null), plava),
    linija(`Cilj ${put.cilj.godina}.`, godine.map(() => put.cilj.vrijednost), cssBoja('--serija-2')),
  ]
  if (put.trend.length) {
    skupovi.splice(1, 0, linija('Trend (procjena)', godine.map((g) => trend[g] ?? null), plava,
      { borderWidth: 1.5, borderDash: [6, 4] }))
  }
  return (
    <div className="grafik grafik-mali" data-tema={tema}>
      <Line data={{ labels: godine, datasets: skupovi }}
        options={opcijeGrafika({ jedinica: '%', osaY: { suggestedMax: put.cilj.vrijednost + 4 } })} />
    </div>
  )
}

// Rečenica o procjeni (uvijek označena kao procjena)
function Procjena({ put }) {
  if (put.status === 'ispunila') {
    return <p>Cilj je već dostignut: udio je {formatirajPp(-put.razlika_pp)} iznad cilja.</p>
  }
  if (put.status === 'premalo_podataka') {
    return <p>Za procjenu tempa potrebno je bar 5 godina podataka; za ovu državu ih ima manje.</p>
  }
  if (put.status === 'nazaduje') {
    return (
      <p>
        <span className="oznaka-procjena">procjena</span> Udio od {put.godine_tempa[0]}. do {put.godine_tempa[1]}.
        opada; ovim tempom cilj se ne dostiže. Ako se tempo nastavi, {put.cilj.godina}. bi bio oko {formatirajBroj(put.procjena_cilj_godina, '%')}.
      </p>
    )
  }
  return (
    <p>
      <span className="oznaka-procjena">procjena</span> Ako se tempo nastavi, {put.cilj.godina}. udio bi bio
      oko <strong>{formatirajBroj(put.procjena_cilj_godina, '%')}</strong>
      {put.godina_dostizanja
        ? <>, a cilj bi se dostigao oko <strong>{put.godina_dostizanja}.</strong></>
        : <>, a cilj se ovim tempom ne dostiže ni do 2100.</>}
    </p>
  )
}

export default function PutDo2030({ iso3 }) {
  const [put, setPut] = useState(null)
  const [greska, setGreska] = useState(false)

  // Komponenta se ponovo montira za svaku državu (panel ima key), pa se podaci učitavaju jednom
  useEffect(() => {
    preuzmi(`/api/drzave/${iso3}/put-do-2030`).then(setPut).catch(() => setGreska(true))
  }, [iso3])

  if (greska) return <section className="podkartica-velika"><p className="poruka-greska">Podaci za „Put do 2030" trenutno nisu dostupni.</p></section>
  if (!put) return <section className="podkartica-velika" aria-busy="true"><span className="skeleton skeleton-grafik" /></section>

  const imaBrojke = put.cilj && put.posljednja_vrijednost !== null
  const napredak = imaBrojke ? Math.max(0, Math.min(100, (put.posljednja_vrijednost / put.cilj.vrijednost) * 100)) : 0
  const tempoDovoljan = put.stvarni_tempo !== null && put.potreban_tempo !== null && put.stvarni_tempo >= put.potreban_tempo

  return (
    <section className="podkartica-velika put">
      <div className="put-zaglavlje">
        <h3>Put do 2030</h3>
        <OznakaStatusa status={put.status} />
      </div>

      {put.status === 'nema_cilja' && (
        <p className="sporedno">
          {put.naziv} nema obavezujući cilj obnovljivih izvora u okviru EU ili Energetske zajednice
          {put.posljednja_vrijednost !== null && <> (udio OIE {formatirajBroj(put.posljednja_vrijednost, '%')}, {put.posljednja_godina}.)</>}.
        </p>
      )}
      {put.status === 'nema_podatka' && (
        <p className="sporedno">
          Cilj za 2030. je {formatirajBroj(put.cilj.vrijednost, '%')}, ali izvor ({put.pokazatelj.izvor}) nema
          podatak o udjelu OIE za ovu državu.
        </p>
      )}

      {imaBrojke && (
        <>
          <div className="napredak" role="img"
            aria-label={`Udio OIE ${formatirajBroj(put.posljednja_vrijednost, '%')} od cilja ${formatirajBroj(put.cilj.vrijednost, '%')}`}>
            <i style={{ width: `${napredak}%` }} />
          </div>
          <div className="napredak-oznake">
            <span><strong>{formatirajBroj(put.posljednja_vrijednost, '%')}</strong> {put.posljednja_godina}.</span>
            <span>cilj <strong>{formatirajBroj(put.cilj.vrijednost, '%')}</strong> {put.cilj.godina}.</span>
          </div>

          <div className="podkartice podkartice-3">
            <div className="podkartica">
              <small>preostalo</small>
              <b>{put.razlika_pp > 0 ? formatirajPp(put.razlika_pp) : 'cilj ispunjen'}</b>
            </div>
            <div className="podkartica">
              <small>potreban tempo</small>
              <b>{put.potreban_tempo !== null ? `${formatirajPp(put.potreban_tempo, true)}/god.` : '–'}</b>
            </div>
            <div className="podkartica">
              <small>stvarni tempo{put.godine_tempa ? ` ${put.godine_tempa[0]}–${put.godine_tempa[1]}` : ''}</small>
              <b className={put.stvarni_tempo === null || put.razlika_pp <= 0 ? '' : tempoDovoljan ? 'tekst-bolje' : 'tekst-losije'}>
                {put.stvarni_tempo !== null ? `${formatirajPp(put.stvarni_tempo, true)}/god.` : '–'}
              </b>
            </div>
          </div>

          <Procjena put={put} />
          {put.tacke.length > 0 && <GrafikPuta put={put} />}
        </>
      )}

      {put.cilj && (
        <p className="izvor">
          {put.cilj.vrsta === 'zajednicki_EU'
            ? 'Zajednički cilj EU (važi za EU kao cjelinu, ne posebno za svaku državu; ovdje služi kao mjerilo): '
            : 'Cilj države: '}
          <a href={put.cilj.link} target="_blank" rel="noreferrer">
            {put.cilj.izvor} <ExternalLink size={12} strokeWidth={2} aria-hidden="true" />
          </a>
          <br />
          {put.pretpostavka} Podaci: {put.pokazatelj.izvor}.
        </p>
      )}
    </section>
  )
}
