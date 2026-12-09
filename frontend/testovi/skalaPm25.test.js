// Skala sitnih čestica (PM2.5) u panelu: kraj skale, preklapanje brojeva, tačka nikad na kraju
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { geometrijaSkale, krajSkale } from '../src/skalaPm25.js'

test('kraj skale je 25, a produži se kad je vrijednost blizu kraja ili preko njega', () => {
  assert.equal(krajSkale(18.5, 11.0), 25)
  assert.equal(krajSkale(23), 25)
  assert.equal(krajSkale(23.1), 30)
  assert.equal(krajSkale(26.4, 11.0), 30) // Turska
  assert.equal(krajSkale(28.5), 35)
  assert.equal(krajSkale(null, undefined), 25)
})

test('Crna Gora (18,5, EU 11,0): svi brojevi vidljivi, položaji srazmjerni', () => {
  const g = geometrijaSkale({ sirina: 375, vrijednost: 18.5, prosjekEu: 11.0, tekstVrijednosti: '18,5' })
  assert.equal(g.kraj, 25)
  assert.equal(g.xSzo, 75)
  assert.equal(g.xEu2030, 150)
  assert.equal(g.xProsjekaEu, 165)
  assert.equal(g.ispuna, 277.5)
  assert.deepEqual(g.oznake.map((o) => o.vidljiva), [true, true, true])
})

test('broj države preblizu „5" ili „10" sakriva taj broj', () => {
  const blizu5 = geometrijaSkale({ sirina: 372, vrijednost: 5.4, prosjekEu: 11, tekstVrijednosti: '5,4' })
  assert.deepEqual(blizu5.oznake.map((o) => o.vidljiva), [true, false, true])
  const blizu10 = geometrijaSkale({ sirina: 335, vrijednost: 10.6, prosjekEu: 11, tekstVrijednosti: '10,6' })
  assert.deepEqual(blizu10.oznake.map((o) => o.vidljiva), [true, true, false])
})

test('Turska (26,4): skala do 30, tačka i broj ne izlaze van SVG-a', () => {
  const g = geometrijaSkale({ sirina: 335, vrijednost: 26.4, prosjekEu: 11, tekstVrijednosti: '26,4' })
  assert.equal(g.kraj, 30)
  assert.ok(g.tacka < 335 - 9)
  assert.ok(g.tekstVrijednosti.x + 14 < 335)
})

test('bez prosjeka EU nema isprekidane linije', () => {
  const g = geometrijaSkale({ sirina: 300, vrijednost: 8, prosjekEu: null, tekstVrijednosti: '8' })
  assert.equal(g.xProsjekaEu, null)
})
