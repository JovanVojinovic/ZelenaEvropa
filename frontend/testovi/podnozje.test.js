import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

// Podnožje mora navesti svaki RSS izvor iz data/rss_izvori.csv (naziv prije zagrade ili skraćenica u zagradi)
test('podnožje navodi sve izvore vijesti', () => {
  const csv = readFileSync(new URL('../../data/rss_izvori.csv', import.meta.url), 'utf-8')
  const jsx = readFileSync(new URL('../src/komponente/Podnozje.jsx', import.meta.url), 'utf-8')
  const nazivi = csv.trim().split('\n').slice(1).map((red) => red.split(',')[0])
  assert.ok(nazivi.length >= 8)
  for (const naziv of nazivi) {
    const [prije, zagrada] = naziv.split(' (')
    const skracenica = zagrada?.replace(')', '')
    assert.ok(jsx.includes(prije) || (skracenica && jsx.includes(`'${skracenica}'`)), naziv)
  }
})
