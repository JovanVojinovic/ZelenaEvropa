// Tačan status prema EU u panelu države (kandidat / potencijalni kandidat; Turska nije u Energetskoj zajednici)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { statusDrzave } from '../src/tekstovi.js'

test('Zapadni Balkan: kandidat, a Kosovo potencijalni kandidat; nigdje „ili"', () => {
  for (const iso3 of ['MNE', 'SRB', 'ALB', 'MKD', 'BIH']) {
    const s = statusDrzave(iso3, 'zapadni_balkan')
    assert.match(s.kratko, /^Kandidat za članstvo u EU/)
    assert.doesNotMatch(s.tekst + s.kratko, /ili potencijalni/)
  }
  const kosovo = statusDrzave('XKX', 'zapadni_balkan')
  assert.match(kosovo.kratko, /^Potencijalni kandidat/)
  assert.match(kosovo.tekst, /^Potencijalni kandidat za članstvo u EU\./)
})

test('Turska: kandidat, ali nije ugovorna strana Energetske zajednice', () => {
  const s = statusDrzave('TUR', 'kandidat')
  assert.match(s.tekst, /posmatrača/)
  assert.doesNotMatch(s.kratko, /sa obavezujućim ciljem/)
  assert.match(statusDrzave('UKR', 'kandidat').tekst, /^Ugovorna strana Energetske zajednice/)
})

test('članica EU i država van EU ostaju kao ranije', () => {
  assert.equal(statusDrzave('DEU', 'clanica_eu').naziv, 'Članica EU')
  assert.equal(statusDrzave('NOR', 'van_eu').naziv, 'Van EU')
  assert.equal(statusDrzave('XXX', 'nepoznato'), null)
})
