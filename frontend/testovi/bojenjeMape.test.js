// Bojenje mape: razlozi bez podatka u tooltipu i kratka kartica na telefonu (D2)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { bojenjePokazatelja, bojenjePuta, karticaPremaEu } from '../src/bojenjeMape.js'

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
  assert.match(drzave.MNE.kartica.opis, /20 % iznad prosjeka EU · bolje/)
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
