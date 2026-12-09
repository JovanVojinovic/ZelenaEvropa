// Dugmad „Cijela Evropa" i „Zapadni Balkan": koja država ostaje izabrana
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { ZAPADNI_BALKAN_DRZAVE, izborPoslePogleda } from '../src/pogledMape.js'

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
