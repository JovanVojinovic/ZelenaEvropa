// Koji zagađivač određuje evropski indeks vazduha (E20): rečenica samo kad to nije PM2.5
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { tekstGlavnogZagadjivaca } from '../src/tekstovi.js'

test('rečenica o zagađivaču samo kad indeks ne određuje PM2.5', () => {
  assert.equal(tekstGlavnogZagadjivaca('no2'), 'Indeks sada određuje azot-dioksid (NO₂), ne PM2.5.')
  assert.equal(tekstGlavnogZagadjivaca('o3'), 'Indeks sada određuje ozon (O₃), ne PM2.5.')
  assert.equal(tekstGlavnogZagadjivaca('pm2_5'), null)
  assert.equal(tekstGlavnogZagadjivaca(null), null)
  assert.equal(tekstGlavnogZagadjivaca('nesto'), null)
})
