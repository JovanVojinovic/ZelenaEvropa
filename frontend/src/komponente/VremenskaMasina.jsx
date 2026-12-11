import { useEffect, useState } from 'react'
import { Line } from 'react-chartjs-2'
import { History } from 'lucide-react'
import { preuzmi } from '../api'
import { formatirajBroj } from '../formati'
import { linija, opcijeGrafika } from '../grafikStil'
import { cssBoja, useTema } from '../tema'
import Izvori from './Izvori'

// Grafik: izabrana država i uzorna država pomjerena u vremenu, tako da se poklope u tački današnje vrijednosti
function GrafikMasine({ vm }) {
  const tema = useTema()
  const u = vm.uzor
  const pomak = vm.godina - u.godina_nivoa
  const vlastite = Object.fromEntries(vm.tacke.map((t) => [t.godina, t.vrijednost]))
  const pomjerene = Object.fromEntries(u.tacke.map((t) => [t.godina + pomak, t.vrijednost]))
  // Od početka podataka izabrane države do godine koja odgovara "godina_kasnije" uzora
  const od = Math.min(vm.tacke[0].godina, u.godina_nivoa + pomak - 10)
  const doGodine = u.godina_kasnije + pomak
  const godine = []
  for (let g = od; g <= doGodine; g++) godine.push(g)

  const nazivUzora = `${u.naziv} (pomjereno ${pomak} god.)`
  const skupovi = [
    linija(vm.naziv, godine.map((g) => vlastite[g] ?? null), cssBoja('--serija-1')),
    linija(nazivUzora, godine.map((g) => pomjerene[g] ?? null), cssBoja('--serija-2')),
  ]
  // U tooltipu uzora prava godina, ne pomjerena
  const oznaka = (k) => k.datasetIndex === 1
    ? `${u.naziv} ${Number(k.label) - pomak}.: ${formatirajBroj(k.parsed.y, vm.pokazatelj.jedinica)}`
    : null
  return (
    <div className="grafik grafik-mali" data-tema={tema}>
      <Line data={{ labels: godine, datasets: skupovi }}
        options={opcijeGrafika({ jedinica: vm.pokazatelj.jedinica, oznaka })} />
    </div>
  )
}

function Recenica({ vm }) {
  const j = vm.pokazatelj.jedinica
  if (vm.status === 'nadjena') {
    const u = vm.uzor
    return (
      <p>
        {vm.naziv} danas ({vm.godina}.) ima <b>{formatirajBroj(vm.vrijednost, j)}</b>.{' '}
        {/* Na nivou (do 3 % razlike) ili „prešla" uz vrijednost prije i posle prelaska, da brojevi ne zbunjuju */}
        {u.na_nivou || u.godina_prije == null ? (
          <>Na tom nivou je država <b>{u.naziv}</b> bila <b>{u.godina_nivoa}.</b> godine ({formatirajBroj(u.vrijednost_nivoa, j)}).</>
        ) : (
          <>
            Država <b>{u.naziv}</b> je taj nivo prešla <b>{u.godina_nivoa}.</b> godine: sa{' '}
            {formatirajBroj(u.vrijednost_prije, j)} ({u.godina_prije}.) na {formatirajBroj(u.vrijednost_nivoa, j)}.
          </>
        )}{' '}
        Za {u.godina_kasnije - u.godina_nivoa} godina, do {u.godina_kasnije}., stigla je do{' '}
        <b>{formatirajBroj(u.vrijednost_kasnije, j)}</b>.
      </p>
    )
  }
  if (vm.status === 'najbolja') {
    return <p>Po ovom pokazatelju {vm.naziv} je danas ispred svih ostalih država, pa nema uzora za poređenje.</p>
  }
  if (vm.status === 'nema_uzora') {
    return (
      <p>
        Nijedna država nije od 2000. prešla nivo od {formatirajBroj(vm.vrijednost, j)} tako da posle toga postoji bar
        5 godina podataka.
      </p>
    )
  }
  if (vm.status === 'zbirni') {
    return <p>Vremeplov radi za pokazatelje po stanovniku i udjele, ne za zbirne veličine.</p>
  }
  return <p>Za ovu državu nema podatka o ovom pokazatelju.</p>
}

// pokazatelj: kod pokazatelja (prati grafik trenda u panelu); komponenta se ponovo montira za novi (key)
export default function VremenskaMasina({ iso3, pokazatelj }) {
  const [vm, setVm] = useState(null)
  const [greska, setGreska] = useState(false)

  useEffect(() => {
    preuzmi(`/api/drzave/${iso3}/vremenska-masina/${pokazatelj}`).then(setVm).catch(() => setGreska(true))
  }, [iso3, pokazatelj])

  return (
    <section className="vremenska-masina">
      <div className="istaknuto">
        <div className="istaknuto-naslov">
          <History size={18} strokeWidth={2} aria-hidden="true" /> Vremeplov
        </div>
        {greska && <p>Podaci trenutno nisu dostupni.</p>}
        {!vm && !greska && <span className="skeleton skeleton-red skeleton-na-tamnom" style={{ width: '80%' }} />}
        {vm && (
          <>
            <div className="istaknuto-pokazatelj">{vm.pokazatelj.naziv}</div>
            <Recenica vm={vm} />
          </>
        )}
      </div>
      {vm?.status === 'nadjena' && (
        <>
          <GrafikMasine vm={vm} />
          {vm.ostali.length > 0 && (
            <p className="sporedno mali-tekst">
              Na tom nivou bile su i države: {vm.ostali.map((o) => `${o.naziv} (${o.godina_nivoa}.)`).join(', ')}.
            </p>
          )}
        </>
      )}
      {/* Napomena i izvor na jedan klik (E1): na ekranu ostaju rečenica o uzoru, grafik i ostale države */}
      {vm && (
        <div className="red-izvori">
          <Izvori>
            {vm.status === 'nadjena' && (
              <p>
                Ilustracija, ne predviđanje: druga država je imala drugačije uslove. Uzor je država koja je od nivoa
                današnje vrijednosti najviše napredovala u narednih 5–10 godina. Pokazatelj se bira iznad mape.
              </p>
            )}
            <p>Izvor: {vm.pokazatelj.izvor}.</p>
          </Izvori>
        </div>
      )}
    </section>
  )
}
