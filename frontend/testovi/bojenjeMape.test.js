// Bojenje mape: razlozi bez podatka u tooltipu i kratka kartica na telefonu (D2)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { bojenjePokazatelja, bojenjePuta, bojenjeSada, karticaPremaEu } from '../src/bojenjeMape.js'

const PODACI = {
  pokazatelj: { kod: 'oie', naziv: 'Obnovljivi izvori', jedinica: '%', vece_je_bolje: true },
  prosjek_eu: { vrijednost: 25, godina: 2023 },
  vrijednosti: [
    { iso3: 'MNE', naziv: 'Crna Gora', vrijednost: 30, godina: 2023, rang: 1 },
    { iso3: 'SRB', naziv: 'Srbija', vrijednost: 26, godina: 2023, rang: 2 },
  ],
  razlozi_bez_podatka: [{ iso3: 'GBR', naziv: 'Ujedinjeno Kraljevstvo', razlog: 'Eurostat ne objavljuje podatke za UK od 2020.' }],
}
const NAZIVI = { MNE: 'Crna Gora', SRB: 'Srbija', GBR: 'Ujedinjeno Kraljevstvo', MDA: 'Moldavija' }

test('država bez podatka ima šrafuru (boja null) i razlog u tooltipu', () => {
  const { drzave } = bojenjePokazatelja(PODACI, NAZIVI)
  assert.equal(drzave.GBR.boja, null)
  assert.match(drzave.GBR.tooltip, /od 2020/)
  // država bez razloga u odgovoru: samo „nema podatka"
  assert.equal(drzave.MDA.boja, null)
  assert.match(drzave.MDA.tooltip, /nema podatka/)
  assert.equal(drzave.MDA.kartica.vrijednost, 'nema podatka')
})

test('kartica bez podatka: „nema podatka" i razlog, nikad 0 % ni NaN', () => {
  const { drzave } = bojenjePokazatelja(PODACI, NAZIVI)
  assert.deepEqual(drzave.GBR.kartica, {
    naziv: 'Ujedinjeno Kraljevstvo', vrijednost: 'nema podatka', opis: 'Eurostat ne objavljuje podatke za UK od 2020.',
  })
  assert.doesNotMatch(JSON.stringify(drzave.GBR.kartica), /NaN|undefined|0 %/)
})

test('kartica: razlika prema EU sa pragom ±10 %', () => {
  const { drzave } = bojenjePokazatelja(PODACI, NAZIVI)
  assert.equal(drzave.MNE.kartica.ocjena, 'bolje') // 20 % iznad, veće je bolje
  // udio: obje vrijednosti, ne „20 % iznad prosjeka EU" (procenat od procenta)
  assert.equal(drzave.MNE.kartica.opis, 'EU 25 % · bolje')
  assert.equal(drzave.SRB.kartica.ocjena, 'blizu') // 4 % iznad
})

test('kartica: manje je bolje i bez prosjeka EU', () => {
  assert.equal(karticaPremaEu('X', 150, 'g', 100, false).ocjena, 'losije')
  assert.equal(karticaPremaEu('X', 10, 'g', null, false).opis, 'nema prosjeka EU')
})

test('kartica: granica praga ±10 % je „blizu", kao u panelu', () => {
  assert.equal(karticaPremaEu('X', 27.5, '%', 25, true).ocjena, 'blizu') // tačno 10 %
  assert.equal(karticaPremaEu('X', 27.6, '%', 25, true).ocjena, 'bolje')
  assert.equal(karticaPremaEu('X', 22.5, '%', 25, true).ocjena, 'blizu')
  assert.equal(karticaPremaEu('X', 22.4, '%', 25, true).ocjena, 'losije')
})

test('kartica u režimu „Put do 2030": status prema cilju, ne razlika prema EU', () => {
  const put = { drzave: [
    { iso3: 'MNE', naziv: 'Crna Gora', status: 'kasni', posljednja_vrijednost: 30, posljednja_godina: 2023, cilj: 50, vrsta_cilja: null },
    { iso3: 'GBR', naziv: 'Ujedinjeno Kraljevstvo', status: 'nema_podatka', posljednja_vrijednost: null, posljednja_godina: null, cilj: null, vrsta_cilja: null },
  ] }
  const { drzave } = bojenjePuta(put, NAZIVI)
  assert.equal(drzave.MNE.kartica.opis, 'kasni · cilj 50 %')
  assert.equal(drzave.MNE.kartica.ocjena, 'losije')
  assert.doesNotMatch(drzave.MNE.kartica.opis, /prosjeka EU/)
  assert.equal(drzave.GBR.kartica.vrijednost, 'nema podatka')
  assert.match(drzave.GBR.kartica.opis, /Izvor nema podatak/)
})

test('režim „Sada": država se poredi sa prosjekom EU iz svog sata, ne sa najnovijim', () => {
  const sada = {
    pokazatelj: { kod: 'intenzitet', naziv: 'Intenzitet', jedinica: 'g CO₂/kWh', vece_je_bolje: false },
    prosjek_eu: { vrijeme: '2026-12-11T11:00:00Z', intenzitet: 100, udio_oie: 50, isti_sat: true },
    vrijednosti: [
      // Njemačka 300 g u svom satu, kad je prosjek EU bio 300: blizu prosjeka (sa najnovijim 100 bi bila „lošije")
      { iso3: 'DEU', naziv: 'Njemačka', vrijednost: 300, vrijeme: '2026-12-11T02:00:00Z', vremenska_zona: 'Europe/Berlin',
        stariji_podatak: false, prosjek_eu: { vrijeme: '2026-12-11T02:00:00Z', intenzitet: 300, udio_oie: 30, isti_sat: true } },
      { iso3: 'SRB', naziv: 'Srbija', vrijednost: 100, vrijeme: '2026-12-11T12:00:00Z', vremenska_zona: 'Europe/Belgrade',
        stariji_podatak: false, prosjek_eu: { vrijeme: '2026-12-11T11:00:00Z', intenzitet: 100, udio_oie: 50, isti_sat: false } },
    ],
    razlozi_bez_podatka: [],
  }
  const { drzave } = bojenjeSada(sada, { DEU: 'Njemačka', SRB: 'Srbija' })
  assert.equal(drzave.DEU.kartica.ocjena, 'blizu')
  assert.doesNotMatch(drzave.DEU.tooltip, /poređeno sa prosjekom/)
  // Srbija: za njen sat prosjeka nema, tooltip kaže iz kog je sata uzet
  assert.match(drzave.SRB.tooltip, /poređeno sa prosjekom iz .*12:00–13:00/)
})

test('režim „Sada": stariji podatak se tako i zove, bez riječi „kasni"', () => {
  const sada = {
    pokazatelj: { kod: 'oie', naziv: 'OIE', jedinica: '%', vece_je_bolje: true },
    prosjek_eu: null,
    vrijednosti: [{ iso3: 'MNE', naziv: 'Crna Gora', vrijednost: 40, vrijeme: '2026-12-09T22:00:00Z',
      vremenska_zona: 'Europe/Podgorica', stariji_podatak: true, prosjek_eu: null }],
    razlozi_bez_podatka: [],
  }
  const { drzave } = bojenjeSada(sada, { MNE: 'Crna Gora' })
  assert.match(drzave.MNE.tooltip, /stariji podatak, posljednji potpuni sat: 9\. 12\. u 23:00/)
  assert.doesNotMatch(drzave.MNE.tooltip, /kasni/)
})

test('režim „Sada": napomena o starijem podatku dolazi sa backenda, sa stvarnim izvorom (npr. NESO)', () => {
  const sada = {
    pokazatelj: { kod: 'oie', naziv: 'OIE', jedinica: '%', vece_je_bolje: true },
    prosjek_eu: null,
    vrijednosti: [{ iso3: 'GBR', naziv: 'Ujedinjeno Kraljevstvo', vrijednost: 40, vrijeme: '2026-12-11T02:00:00Z',
      vremenska_zona: 'Europe/London', stariji_podatak: true, prosjek_eu: null,
      napomena_starijeg_podatka: 'Novije podatke za Veliku Britaniju NESO još nije objavio ili ih još nismo preuzeli.' }],
    razlozi_bez_podatka: [],
  }
  const { drzave } = bojenjeSada(sada, { GBR: 'Ujedinjeno Kraljevstvo' })
  assert.match(drzave.GBR.tooltip, /NESO/)
  assert.doesNotMatch(drzave.GBR.tooltip, /ENTSO-E/)
})

test('režim „Sada": sva vremena na mapi po istoj zoni (UK nije sat iza, Grčka nije sat ispred)', () => {
  const sat = '2026-12-11T12:00:00Z'
  const vr = (iso3, zona, eu) => ({ iso3, naziv: iso3, vrijednost: 200, vrijeme: sat, vremenska_zona: zona,
    stariji_podatak: false, prosjek_eu: eu })
  const sada = {
    pokazatelj: { kod: 'intenzitet', naziv: 'Intenzitet', jedinica: 'g CO₂/kWh', vece_je_bolje: false },
    prosjek_eu: { vrijeme: '2026-12-11T11:00:00Z', intenzitet: 212, udio_oie: 50, isti_sat: true },
    vrijednosti: [
      vr('DEU', 'Europe/Berlin', { vrijeme: sat, intenzitet: 210, udio_oie: 50, isti_sat: true }),
      // UK (NESO) objavljuje brže: za njegov sat prosjek EU još ne postoji, uzima se 11:00 UTC
      vr('GBR', 'Europe/London', { vrijeme: '2026-12-11T11:00:00Z', intenzitet: 212, udio_oie: 50, isti_sat: false }),
      vr('GRC', 'Europe/Athens', { vrijeme: sat, intenzitet: 210, udio_oie: 50, isti_sat: true }),
    ],
    razlozi_bez_podatka: [],
  }
  const { drzave } = bojenjeSada(sada, {})
  for (const iso3 of ['DEU', 'GBR', 'GRC']) {
    assert.match(drzave[iso3].tooltip, /13:00–14:00 \(srednjoevropsko vrijeme\)/, iso3)
  }
  // prosjek EU iz istog sata kao u legendi (12:00–13:00 po srednjoevropskom), ne „11:00–12:00" po londonskom
  assert.match(drzave.GBR.tooltip, /poređeno sa prosjekom iz .*12:00–13:00/)
})
