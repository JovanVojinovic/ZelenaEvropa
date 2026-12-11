// Kartica „Najčistija struja" sa pomjerenim satom: period koji je prošao se ne prikazuje (Europe/Podgorica, CET = UTC+1)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { intervaliSati, najcistijiPeriod } from '../src/najcistijiSati.js'

const ZONA = 'Europe/Podgorica'
// Lokalni sat `h` dana `d` (9. ili 10. 12. 2026) u ms; u decembru je lokalno = UTC + 1 h
const sat = (d, h) => Date.UTC(2026, 11, d, h - 1)

// Dan: najprljaviji 00–06 h (460), najčistiji 15–21 h (200), ostali 300 → odnos 2,3
function dan(d, { zeleni = [15, 21], prljavi = [0, 6] } = {}) {
  return Array.from({ length: 24 }, (_, h) => {
    const z = h >= zeleni[0] && h < zeleni[1]
    const p = h >= prljavi[0] && h < prljavi[1]
    return { vrijeme: new Date(sat(d, h)).toISOString(), intenzitet: z ? 200 : p ? 460 : 300, zeleni: z, prljavi: p }
  })
}
const dvaDana = [...dan(9), ...dan(10, { zeleni: [13, 17], prljavi: [6, 9] })]

test('u 14 h: najčistiji period danas tek dolazi', () => {
  const r = najcistijiPeriod({ sati: dvaDana, sada: sat(9, 14), zona: ZONA })
  assert.equal(r.vrsta, 'period')
  assert.equal(r.glavno, 'danas 15–21 h')
  assert.equal(r.uToku, false)
  assert.equal(r.recenica, 'Procjena: u najprljavijim satima ranije danas (00–06 h) bilo je oko 2,3 puta više CO₂ po kWh.')
})

test('u 17 h: period je u toku → „sada, do 21 h"', () => {
  const r = najcistijiPeriod({ sati: dvaDana, sada: sat(9, 17), zona: ZONA })
  assert.equal(r.glavno, 'sada, do 21 h')
  assert.equal(r.uToku, true)
})

test('u 22 h: današnji period je prošao → sljedeći je sjutra, i rečenica je za sjutra', () => {
  const r = najcistijiPeriod({ sati: dvaDana, sada: sat(9, 22), zona: ZONA })
  assert.equal(r.glavno, 'sjutra 13–17 h')
  assert.equal(r.recenica, 'Procjena: u najprljavijim satima (sjutra 06–09 h) nastaje oko 2,3 puta više CO₂ po kWh.')
})

test('u 22 h bez podataka za sjutra: piše da su najčistiji sati prošli', () => {
  const r = najcistijiPeriod({ sati: dan(9), sada: sat(9, 22), zona: ZONA })
  assert.deepEqual(r, { vrsta: 'prosli', prosli: '15–21 h', imaKasnije: false })
})

test('u 3 h: najprljaviji sati su u toku → „sada, do 06 h"', () => {
  const r = najcistijiPeriod({ sati: dvaDana, sada: sat(9, 3), zona: ZONA })
  assert.equal(r.glavno, 'danas 15–21 h')
  assert.equal(r.recenica, 'Procjena: u najprljavijim satima (sada, do 06 h) nastaje oko 2,3 puta više CO₂ po kWh.')
})

test('kartica „Sjutra": cijeli sjutrašnji dan, bez obzira na sadašnji sat', () => {
  const r = najcistijiPeriod({ sati: dvaDana, sada: sat(9, 10), od: sat(10, 0), zona: ZONA })
  assert.equal(r.glavno, 'sjutra 13–17 h')
})

test('više najčistijih perioda istog dana: prvi naredni, pa „zatim" ostali', () => {
  const sati = dan(9).map((s, h) => ({ ...s, zeleni: (h >= 10 && h < 12) || (h >= 20 && h < 22), intenzitet: (h >= 10 && h < 12) || (h >= 20 && h < 22) ? 200 : s.intenzitet }))
  const r = najcistijiPeriod({ sati, sada: sat(9, 11), zona: ZONA })
  assert.equal(r.glavno, 'sada, do 12 h')
  assert.deepEqual(r.zatim, ['20–22 h'])
})

test('interval se dijeli u ponoć (backend spaja 22–02 h u jedan)', () => {
  const sati = [...dan(9, { zeleni: [22, 24] }), ...dan(10, { zeleni: [0, 2] })]
  const intervali = intervaliSati(sati, 'zeleni', ZONA)
  assert.equal(intervali.length, 2)
  assert.equal(najcistijiPeriod({ sati, sada: sat(9, 23), zona: ZONA }).glavno, 'sada, do 24 h')
})

test('dan bez izdvojenih najčistijih sati', () => {
  const ravno = dan(9).map((s) => ({ ...s, zeleni: false, prljavi: false, intenzitet: 300 }))
  assert.deepEqual(najcistijiPeriod({ sati: ravno, sada: sat(9, 10), zona: ZONA }), { vrsta: 'bez_razlike', dan: 'danas' })
})

test('svi sati u podacima su prošli (npr. posle ponoći, a nova procjena nije stigla)', () => {
  assert.deepEqual(najcistijiPeriod({ sati: dan(9), sada: sat(10, 1), zona: ZONA }), { vrsta: 'nema_procjene' })
})
