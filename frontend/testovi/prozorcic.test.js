// Položaj prozorčića „Izvori ⓘ": ne smije izaći van ekrana (posebno na 375 px)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { polozajProzorcica } from '../src/prozorcic.js'

test('na telefonu (375 px) prozorčić je pune širine, uz margine, ispod dugmeta', () => {
  const p = polozajProzorcica({ top: 300, bottom: 332, left: 200 }, 200, { sirina: 375, visina: 700 })
  assert.equal(p.left, 8)
  assert.equal(p.sirina, 359)
  assert.equal(p.gore, false)
  assert.equal(p.top, 338)
})

test('na desktopu počinje od lijeve ivice dugmeta, a uz desnu ivicu ekrana se pomjeri ulijevo', () => {
  const ekran = { sirina: 1536, visina: 864 }
  assert.equal(polozajProzorcica({ top: 100, bottom: 130, left: 400 }, 200, ekran).left, 400)
  const desno = polozajProzorcica({ top: 100, bottom: 130, left: 1400 }, 200, ekran)
  assert.equal(desno.sirina, 340)
  assert.equal(desno.left, 1536 - 8 - 340)
})

test('kad ispod nema mjesta, otvara se iznad dugmeta i ne prelazi gornju ivicu', () => {
  const p = polozajProzorcica({ top: 700, bottom: 730, left: 100 }, 300, { sirina: 1536, visina: 800 })
  assert.equal(p.gore, true)
  assert.equal(p.top, 700 - 6 - 300)
  const visok = polozajProzorcica({ top: 400, bottom: 430, left: 100 }, 900, { sirina: 1536, visina: 500 })
  assert.equal(visok.gore, true)
  assert.ok(visok.top >= 8)
  assert.equal(visok.maxVisina, 400 - 6 - 8)
})
