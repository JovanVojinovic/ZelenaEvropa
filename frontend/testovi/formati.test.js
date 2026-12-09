// Testovi pravila za poređenje sa prosjekom EU (pokretanje: npm test, ugrađeni `node --test`, bez biblioteka)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { PRAG_BLIZU_EU, klasaZa, ocjenaPremaEu, recenicaNajprljavijih } from '../src/formati.js'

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

test('rečenica o najprljavijim satima: odnos kao „puta više", „duplo" ili procenat', () => {
  assert.equal(recenicaNajprljavijih('00–06 h', 2.21), 'U najprljavijim satima (00–06 h) nastaje oko 2,2 puta više CO₂ po kWh.')
  assert.equal(recenicaNajprljavijih('18–22 h', 2), 'U najprljavijim satima (18–22 h) nastaje oko duplo više CO₂ po kWh.')
  assert.equal(recenicaNajprljavijih('18–22 h', 1.35), 'U najprljavijim satima (18–22 h) nastaje 35 % više CO₂ po kWh.')
})

test('rečenica o najprljavijim satima izostaje kad nema razlike ili sati', () => {
  assert.equal(recenicaNajprljavijih('00–06 h', 1), null)
  assert.equal(recenicaNajprljavijih('', 2.5), null)
  assert.equal(recenicaNajprljavijih('00–06 h', NaN), null)
})
