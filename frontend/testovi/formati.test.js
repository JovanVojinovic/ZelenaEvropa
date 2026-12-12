// Testovi pravila za poređenje sa prosjekom EU (pokretanje: npm test, ugrađeni `node --test`, bez biblioteka)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { datumISat, tekstPremaEu } from '../src/formati.js'
import { PRAG_BLIZU_EU, decimaleZaKolonu, formatirajPp, rasponKlase, tekstPremaEuUdio, formatirajBroj, godinaTxt, klasaZa, ocjenaPremaEu, odDrzava, opisKlase } from '../src/formati.js'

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

test('kolona tabele ima isti broj decimala za sve redove', () => {
  const d = decimaleZaKolonu([3.1, 3.18, 15.2, 4.4, null])
  assert.equal(d, 2)  // medijana 4,4
  assert.equal(formatirajBroj(3.1, '', d), '3,10')
  assert.equal(decimaleZaKolonu([20.5, 45.1, 80.2]), 1)
  assert.equal(decimaleZaKolonu([450, 600, 380]), 0)
  assert.equal(decimaleZaKolonu([]), 0)
  assert.equal(godinaTxt(2025), '2025.')
})

test('udio: legenda sa stvarnim rasponima i poređenje kao dvije vrijednosti, bez „p.p."', () => {
  assert.equal(rasponKlase('bolje', 25, true), '27,5–32,5 %')
  assert.equal(rasponKlase('mnogo_bolje', 25, true), 'više od 32,5 %')
  assert.equal(rasponKlase('blizu', 25, true), '22,5–27,5 %')
  assert.equal(rasponKlase('mnogo_losije', 25, true), 'manje od 17,5 %')
  assert.equal(tekstPremaEuUdio(26.2, 'bolje'), 'EU 26,2 % · bolje')
  assert.doesNotMatch(formatirajPp(1.5, true), /p\.p\./)
  assert.equal(formatirajPp(1.5, true), '+1,5 %')
})

test('broj članica sa ispravnim padežom', async () => {
  const { brojClanica } = await import('../src/formati.js')
  assert.equal(brojClanica(24), '24 članice')
  assert.equal(brojClanica(22), '22 članice')
  assert.equal(brojClanica(25), '25 članica')
  assert.equal(brojClanica(21), '21 članica')
  assert.equal(brojClanica(13), '13 članica')
  assert.equal(brojClanica(27), '27 članica')
})

test('izmjereni sat sa stvarnim datumom, bez „juče": „10. 12. · 23–24 h"', () => {
  // 10. 12. 22:00 UTC = 23:00 u Podgorici; i posle ponoći (12. 12.) oznaka ostaje ista
  // tvrdi razmaci i spajač (da se ne prelama usred datuma ili sata) se za poređenje pretvaraju u obične
  const obicno = (t) => t.replaceAll('\u00a0', ' ').replaceAll('\u2060', '')
  assert.equal(obicno(datumISat('2026-12-10T22:00:00Z', 'Europe/Podgorica')), '10. 12. · 23–24 h')
  assert.equal(obicno(datumISat('2026-12-11T13:00:00Z', 'Europe/Podgorica')), '11. 12. · 14–15 h')
  // jedino mjesto za prelom je razmak iza „·"
  assert.equal(datumISat('2026-12-10T22:00:00Z', 'Europe/Podgorica').split(' ').length, 2)
})

test('poređenje sa EU uz sat prosjeka EU kad nije isti sat', () => {
  assert.equal(tekstPremaEu(91.1, 'losije', '23–24 h'), '91,1 % iznad EU (EU 23–24 h) · lošije')
  assert.equal(tekstPremaEu(-12, 'bolje'), '12 % ispod EU · bolje')
  assert.equal(tekstPremaEu(null, null, '23–24 h'), 'nema prosjeka EU')
})

