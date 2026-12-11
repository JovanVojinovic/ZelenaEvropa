import { Line } from 'react-chartjs-2'
import {
  ChevronRight, CircleCheck, CircleHelp, Clock, ExternalLink, Minus, Target, TrendingDown, TrendingUp,
} from 'lucide-react'
import { formatirajBroj, formatirajPp } from '../formati'
import { linija, opcijeGrafika } from '../grafikStil'
import { STATUSI_PUTA, VRSTE_CILJA } from '../tekstovi'
import { cssBoja, useTema } from '../tema'
import Izvori, { LinkIzvora } from './Izvori'

const IKONE = {
  ispunila: CircleCheck, na_putu: TrendingUp, blizu_cilja: Target, kasni: Clock, nazaduje: TrendingDown,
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
    skupovi.splice(1, 0, linija('Procjena (dosadašnji tempo)', godine.map((g) => trend[g] ?? null), plava,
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
    return (
      <p>
        Cilj je već dostignut: udio je {formatirajBroj(put.posljednja_vrijednost, '%')} ({put.posljednja_godina}.),
        a cilj {formatirajBroj(put.cilj.vrijednost, '%')}.
      </p>
    )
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
      {put.procjena_cilj_godina < put.cilj.vrijednost
        && <> (cilj {formatirajBroj(put.cilj.vrijednost, '%')})</>}
      {put.godina_dostizanja
        ? <>, a cilj bi se dostigao oko <strong>{put.godina_dostizanja}.</strong></>
        : <>, a cilj se ovim tempom ne dostiže ni do 2100.</>}
    </p>
  )
}

// Za poređenje: prosjek EU27 naspram zajedničkog cilja EU (42,5 %), u jednoj kratkoj rečenici (pravni akt u „Izvori ⓘ")
function PoredjenjeEu({ eu }) {
  return (
    <p className="poredjenje-eu izvor">
      <strong>EU kao cjelina:</strong> {formatirajBroj(eu.posljednja_vrijednost, '%')} ({eu.posljednja_godina}.)
      naspram zajedničkog cilja {formatirajBroj(eu.cilj.vrijednost, '%')}, {STATUSI_PUTA[eu.status]?.naziv ?? 'nema podatka'}
      {eu.procjena_cilj_godina !== null && (
        <> (<span className="oznaka-procjena">procjena</span> {eu.cilj.godina}. oko {formatirajBroj(eu.procjena_cilj_godina, '%')})</>
      )}.
    </p>
  )
}

// Jedan red ispod brojke „Obnovljivi izvori": traka do cilja + oznaka statusa; klik prebacuje na „Put do 2030"
export function PutRed({ put, naKlik }) {
  if (!put) return <span className="skeleton skeleton-red" style={{ width: '100%' }} />
  const imaBrojke = put.cilj && put.posljednja_vrijednost !== null
  const napredak = imaBrojke ? Math.max(0, Math.min(100, (put.posljednja_vrijednost / put.cilj.vrijednost) * 100)) : 0
  return (
    <button type="button" className="put-red" onClick={naKlik} title="Detalji: Put do 2030">
      <span className="put-red-vrh">
        <span>Put do 2030{put.cilj ? <> · cilj <strong>{formatirajBroj(put.cilj.vrijednost, '%')}</strong></> : ''}</span>
        <span className="put-red-desno">
          <OznakaStatusa status={put.status} />
          <ChevronRight className="put-red-dalje" size={16} strokeWidth={2} aria-hidden="true" />
        </span>
      </span>
      {imaBrojke && <span className="napredak"><i style={{ width: `${napredak}%` }} /></span>}
    </button>
  )
}

// Greška ili učitavanje (zajedničko za Pregled i Trend u panelu)
function Stanje({ put, greska }) {
  if (greska) return <p className="poruka-greska">Podaci za „Put do 2030" trenutno nisu dostupni.</p>
  if (!put) return <span className="skeleton skeleton-grafik" aria-busy="true" />
  return null
}

// Kartica „Pregled" u režimu „Put do 2030": vrsta cilja, traka do cilja, preostalo i tempo, izvor cilja, EU
export function PutPregled({ put, greska }) {
  if (greska || !put) return <Stanje put={put} greska={greska} />

  const imaBrojke = put.cilj && put.posljednja_vrijednost !== null
  const napredak = imaBrojke ? Math.max(0, Math.min(100, (put.posljednja_vrijednost / put.cilj.vrijednost) * 100)) : 0
  const tempoDovoljan = put.stvarni_tempo !== null && put.potreban_tempo !== null && put.stvarni_tempo >= put.potreban_tempo

  return (
    <section className="put">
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
            <span>{put.razlika_pp > 0 ? <>do cilja još <strong>{formatirajPp(put.razlika_pp)}</strong></> : <strong>cilj ispunjen</strong>}</span>
            <span>cilj <strong>{formatirajBroj(put.cilj.vrijednost, '%')}</strong> {put.cilj.godina}.</span>
          </div>

          <div className="podkartice podkartice-tempo">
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
          {/* Osnova statusa u jednoj rečenici (backend): tempo, potreban tempo i procjena za 2030. */}
          {put.osnova && <p className="sporedno put-osnova"><span className="oznaka-procjena">procjena</span> {put.osnova}</p>}
        </>
      )}

      {/* Vrsta cilja ostaje vidljiva (važna informacija); objašnjenje i pravni akt su iza „Izvori ⓘ" (E2) */}
      {put.cilj && (
        <div className="red-izvori">
          <p className="izvor">
            Cilj: <strong>{VRSTE_CILJA[put.cilj.vrsta]?.naziv ?? put.cilj.vrsta}</strong>
          </p>
          <Izvori>
            {put.cilj.vrsta === 'nacionalni_doprinos_NECP' && (
              <p>
                Članice EU same određuju doprinose u nacionalnom energetsko-klimatskom planu (NECP), a obavezujući je
                samo zajednički cilj EU.
              </p>
            )}
            <p>
              Pravni akt: <LinkIzvora href={put.cilj.link}>
                {put.cilj.izvor} <ExternalLink size={12} strokeWidth={2} aria-hidden="true" />
              </LinkIzvora>
            </p>
            <p>Podaci o udjelu OIE: {put.pokazatelj.izvor}.</p>
            <p>„% godišnje" je koliko se sam udio mijenja za godinu (npr. sa 20 % na 21 % je 1 % godišnje).</p>
          </Izvori>
        </div>
      )}
    </section>
  )
}

// Kartica „Trend" u režimu „Put do 2030": procjena (označena kao procjena) i grafik prema cilju
export function PutTrend({ put, greska }) {
  if (greska || !put) return <Stanje put={put} greska={greska} />
  const imaBrojke = put.cilj && put.posljednja_vrijednost !== null
  if (!imaBrojke) {
    return <p className="sporedno">Za ovu državu nema dovoljno podataka za grafik prema cilju.</p>
  }
  return (
    <section className="put">
      <h3 className="naslov-sitni">Udio OIE prema cilju za {put.cilj.godina}.</h3>
      <Procjena put={put} />
      {put.tacke.length > 0 && <GrafikPuta put={put} />}
      {put.eu && <PoredjenjeEu eu={put.eu} />}
      {/* Pretpostavka procjene, izvor i pravni akt cilja EU na jedan klik (E2; procjena je iznad označena kao procjena) */}
      <div className="red-izvori">
        <Izvori>
          <p>{put.pretpostavka}</p>
          <p>Podaci: {put.pokazatelj.izvor}.</p>
          {put.eu && (
            <p>
              Zajednički cilj EU: <LinkIzvora href={put.eu.cilj.link}>
                {put.eu.cilj.izvor} <ExternalLink size={12} strokeWidth={2} aria-hidden="true" />
              </LinkIzvora>
            </p>
          )}
        </Izvori>
      </div>
    </section>
  )
}
