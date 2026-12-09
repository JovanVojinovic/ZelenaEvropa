// Bojenje mape: razlozi bez podatka u tooltipu i kratka kartica na telefonu (D2)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { bojenjePokazatelja, karticaPremaEu } from '../src/bojenjeMape.js'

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
  assert.equal(drzave.MDA.kartica.opis, 'nema podatka')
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
