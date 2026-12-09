// Početna (D5): stari linkovi na mapu i priprema mape za animaciju
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { adresaMapeIzStare } from '../src/staraAdresa.js'
import { POSLJEDNJA, pripremiMapu, redosljedBojenja } from '../src/mapaPocetne.js'

test('stari link /?drzava=MNE&rezim=sada vodi na /mapa sa istim parametrima', () => {
  assert.equal(adresaMapeIzStare('?drzava=MNE&rezim=sada'), '/mapa?drzava=MNE&rezim=sada')
  assert.equal(adresaMapeIzStare('?drzava=MNE'), '/mapa?drzava=MNE')
  assert.equal(adresaMapeIzStare('?rezim=sada'), '/mapa?rezim=sada')
  // redosljed i ostali parametri ostaju tačno isti
  assert.equal(adresaMapeIzStare('?rezim=sada&drzava=SRB&x=1'), '/mapa?rezim=sada&drzava=SRB&x=1')
})

test('obična početna (bez parametara mape) se ne preusmjerava', () => {
  assert.equal(adresaMapeIzStare(''), null)
  assert.equal(adresaMapeIzStare('?'), null)
  assert.equal(adresaMapeIzStare('?utm_source=x'), null)
})

const geojson = JSON.parse(readFileSync(new URL('../public/granice_evrope.geojson', import.meta.url), 'utf8'))
const mapa = pripremiMapu(geojson)

test('mapa početne ima sve naše države (41), svaka sa putanjom', () => {
  assert.equal(mapa.drzave.length, 41)
  for (const d of mapa.drzave) assert.match(d.d, /^M[\d.]+ [\d.]+L/, d.iso3)
  assert.ok(mapa.visina > 300 && mapa.visina < 1200)
})

test('Crna Gora se boji posljednja, ostale od zapada ka istoku', () => {
  const redosljed = mapa.drzave.map((d) => d.iso3)
  assert.equal(redosljed.at(-1), POSLJEDNJA)
  assert.ok(redosljed.indexOf('ISL') < 3, 'Island je među prvima')
  assert.ok(redosljed.indexOf('PRT') < redosljed.indexOf('ESP'))
  assert.equal(redosljed.indexOf('GEO'), 39, 'Gruzija je posljednja prije Crne Gore')
  assert.ok(redosljed.indexOf('TUR') > redosljed.indexOf('CYP') && redosljed.indexOf('TUR') < redosljed.indexOf('GEO'))
  const xs = mapa.drzave.slice(0, -1).map((d) => d.centar[0])
  assert.deepEqual(xs, [...xs].sort((a, b) => a - b))
})

test('udaljena ostrva (Svalbard, Kanari, Azori) nisu na mapi: sve je u viewBox-u', () => {
  for (const d of mapa.drzave) {
    for (const [, x, y] of d.d.matchAll(/([\d.]+) ([\d.]+)/g)) {
      assert.ok(Number(x) >= 0 && Number(x) <= mapa.sirina + 0.1 && Number(y) >= 0 && Number(y) <= mapa.visina + 0.1, d.iso3)
    }
  }
  // Norveška bez Svalbarda i Jan Majena: lijevi kraj Norveške je kopno (~5° istočno), a ne Jan Majen (~8° zapadno)
  const nor = mapa.drzave.find((d) => d.iso3 === 'NOR')
  const xNorveske = [...nor.d.matchAll(/([\d.]+) ([\d.]+)/g)].map((m) => Number(m[1]))
  const isl = mapa.drzave.find((d) => d.iso3 === 'ISL')
  assert.ok(Math.min(...xNorveske) > isl.okvir.x + isl.okvir.w, 'Norveška počinje istočno od Islanda')
})

test('redosljed bojenja ne zavisi od ulaznog redosljeda', () => {
  const d = [{ iso3: 'MNE', centar: [10, 0] }, { iso3: 'GEO', centar: [90, 0] }, { iso3: 'PRT', centar: [1, 0] }]
  assert.deepEqual(redosljedBojenja(d).map((x) => x.iso3), ['PRT', 'GEO', 'MNE'])
})
