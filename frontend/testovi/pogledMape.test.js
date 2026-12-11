// Dugmad „Cijela Evropa" i „Zapadni Balkan": koja država ostaje izabrana
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { RAZMAK_KARTICE_ZAGONETKE, ZAPADNI_BALKAN_DRZAVE, izborPoslePogleda, pomakZaKarticu, pokrivenoListom } from '../src/pogledMape.js'

test('„Cijela Evropa" poništava izbor, za bilo koju državu', () => {
  for (const iso3 of ['MNE', 'DEU', 'SRB', 'ISL']) assert.equal(izborPoslePogleda('evropa', iso3), null)
})

test('„Zapadni Balkan" zadržava državu iz regiona', () => {
  assert.deepEqual(ZAPADNI_BALKAN_DRZAVE, ['ALB', 'BIH', 'MNE', 'MKD', 'SRB', 'XKX'])
  for (const iso3 of ZAPADNI_BALKAN_DRZAVE) assert.equal(izborPoslePogleda('balkan', iso3), iso3)
})

test('„Zapadni Balkan" poništava državu van regiona (i susjede kao HRV, GRC)', () => {
  for (const iso3 of ['DEU', 'HRV', 'GRC', 'BGR', 'SVN']) assert.equal(izborPoslePogleda('balkan', iso3), null)
})

test('bez izabrane države ništa se ne bira', () => {
  assert.equal(izborPoslePogleda('evropa', null), null)
  assert.equal(izborPoslePogleda('balkan', null), null)
})

test('kartica zagonetke: mapa se pomjeri samo koliko treba (Cijela Evropa na 1536×864: 120 px)', () => {
  assert.equal(RAZMAK_KARTICE_ZAGONETKE, 320)
  assert.equal(pomakZaKarticu(200), 120) // lijevo od Islanda ~200 px slobodno
  assert.equal(pomakZaKarticu(320), 0)
  assert.equal(pomakZaKarticu(500), 0)
  // Evropa odsječena s lijeva (korisnik zumirao): ono što je bilo uz lijevu ivicu ide desno od kartice
  assert.equal(pomakZaKarticu(-400), 320)
  assert.equal(pomakZaKarticu(0), 320)
})

test('dio mape ispod donjeg lista zagonetke (telefon)', () => {
  const mapa = { top: 260, bottom: 730, height: 470 }
  assert.equal(pokrivenoListom(mapa, { top: 590 }), 140) // skupljen list pokriva donjih 140 px
  assert.equal(pokrivenoListom(mapa, { top: 760 }), 0) // list (tanka traka) ispod mape
  assert.equal(pokrivenoListom(mapa, { top: 200 }), 282) // izvučen: najviše 60 % visine mape
  assert.equal(pokrivenoListom(mapa, null), 0) // nema lista
})
