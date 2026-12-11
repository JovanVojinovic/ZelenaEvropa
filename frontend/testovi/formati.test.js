// Testovi pravila za poređenje sa prosjekom EU (pokretanje: npm test, ugrađeni `node --test`, bez biblioteka)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { PRAG_BLIZU_EU, klasaZa, ocjenaPremaEu, odDrzava, opisKlase } from '../src/formati.js'

test('prag „blizu prosjeka" je 10 % (isto kao PRAG_BLIZU_EU_POSTO u backendu)', () => {
  assert.equal(PRAG_BLIZU_EU, 10)
})

test('4,7 % iznad prosjeka je „blizu", ne „lošije"', () => {
  assert.equal(ocjenaPremaEu(104.7, 100, false), 'blizu')
  assert.equal(ocjenaPremaEu(95.3, 100, true), 'blizu')
})

test('granica 10 % je još „blizu", preko nje bolje/lošije', () => {
  assert.equal(ocjenaPremaEu(110, 100, false), 'blizu')
  assert.equal(ocjenaPremaEu(110.1, 100, false), 'losije')
  assert.equal(ocjenaPremaEu(89.9, 100, false), 'bolje')
  assert.equal(ocjenaPremaEu(130, 100, true), 'bolje')
})

test('bez prosjeka EU nema ocjene', () => {
  assert.equal(ocjenaPremaEu(5, null, true), null)
  assert.equal(ocjenaPremaEu(5, 0, true), null)
})

test('panel i mapa se slažu: „blizu" je uvijek siva klasa mape', () => {
  for (let v = 50; v <= 150; v += 0.5) {
    for (const veceJeBolje of [true, false]) {
      const ocjena = ocjenaPremaEu(v, 100, veceJeBolje)
      const klasa = klasaZa(v, 100, veceJeBolje).kljuc
      const ocekivano = ocjena === 'blizu' ? 'blizu' : ocjena === 'bolje' ? /bolje/ : /losije/
      if (typeof ocekivano === 'string') assert.equal(klasa, ocekivano, `v=${v}`)
      else assert.match(klasa, ocekivano, `v=${v}`)
    }
  }
})

test('opis klase u legendi: smjer „ispod/iznad" zavisi od toga da li je veće bolje', () => {
  assert.equal(opisKlase('bolje', false), 'bolje: 10–30 % ispod prosjeka EU')
  assert.equal(opisKlase('bolje', true), 'bolje: 10–30 % iznad prosjeka EU')
  assert.equal(opisKlase('mnogo_losije', false), 'mnogo lošije: više od 30 % iznad prosjeka EU')
  assert.equal(opisKlase('blizu', true), 'blizu prosjeka EU: ± 10 %')
})

test('„od N države/država": broj na 1 (osim 11) traži jedninu', () => {
  assert.equal(odDrzava(41), 'od 41 države')
  assert.equal(odDrzava(21), 'od 21 države')
  assert.equal(odDrzava(1), 'od 1 države')
  assert.equal(odDrzava(11), 'od 11 država')
  assert.equal(odDrzava(40), 'od 40 država')
  assert.equal(odDrzava(37), 'od 37 država')
})
