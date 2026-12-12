// Moj dan (G1): izbor kartice (link, pregledač, podrazumijevano), država bez struje i tekstovi kartica-sažetaka
import { test, beforeEach } from 'node:test'
import assert from 'node:assert/strict'
import {
  pocetnaKartica, prikaziKartice, prikazanaKartica, sazetakKadUkljuciti, sazetakStruje, sazetakVazduha, satEuZaPoredjenje,
  prozorRitma, tekstStarosti, trenutniVazduh, izborGrafikaVazduha,
} from '../src/mojDanKartice.js'
import { obuhvatNajboljeg } from '../src/formati.js'

// localStorage u Node-u ne postoji: jednostavna zamjena u memoriji (lokalno.js koristi globalni localStorage)
const skladiste = new Map()
globalThis.localStorage = {
  getItem: (k) => (skladiste.has(k) ? skladiste.get(k) : null),
  setItem: (k, v) => skladiste.set(k, String(v)),
  removeItem: (k) => skladiste.delete(k),
}
const lokalno = await import('../src/lib/lokalno.js')
beforeEach(() => skladiste.clear())

const ZONA = 'Europe/Podgorica'
const sat = (d, h) => new Date(Date.UTC(2026, 11, d, h - 1)).toISOString() // lokalno = UTC + 1 h u decembru

test('kartica iz linka ima prednost, pa sačuvana, pa „struja"', () => {
  assert.equal(pocetnaKartica('vazduh', 'uticnica'), 'vazduh')
  assert.equal(pocetnaKartica(null, 'uticnica'), 'uticnica')
  assert.equal(pocetnaKartica(null, null), 'struja')
  assert.equal(pocetnaKartica('nepoznata', null), 'struja')
  assert.equal(pocetnaKartica('nepoznata', 'vazduh'), 'vazduh')
})

test('država bez struje uživo uvijek prikazuje Vazduh (i za ?kartica=struja)', () => {
  assert.equal(prikazanaKartica('struja', false), 'vazduh')
  assert.equal(prikazanaKartica('uticnica', false), 'vazduh')
  assert.equal(prikazanaKartica('uticnica', true), 'uticnica')
})

test('Island: traka sa karticama se ne prikazuje ni dok se podaci učitavaju (bez bljeska „…")', () => {
  const island = { iso3: 'ISL', ima_struju_uzivo: false }
  const crnaGora = { iso3: 'MNE', ima_struju_uzivo: true }
  // učitavanje: podaci o struji još nisu stigli
  assert.equal(prikaziKartice(island, null), false)
  assert.equal(prikazanaKartica('struja', prikaziKartice(island, null)), 'vazduh')
  // država sa strujom: traka odmah, sa „…"
  assert.equal(prikaziKartice(crnaGora, null), true)
  // spisak država još nije stigao: ne zna se, traka se ne prikazuje
  assert.equal(prikaziKartice(undefined, null), false)
  // kad podaci stignu, odlučuju oni (i kad država inače ima struju, a podaci trenutno ne stignu)
  assert.equal(prikaziKartice(island, { struja: { ima_podatke: false } }), false)
  assert.equal(prikaziKartice(crnaGora, { struja: { ima_podatke: false } }), false)
  assert.equal(prikaziKartice(crnaGora, { struja: { ima_podatke: true } }), true)
})

test('stari backend bez polja ima_struju_uzivo: traka se prikazuje sa „…" i odlučuju podaci o struji', () => {
  // dok Render osvježava backend, novi frontend može dobiti državu bez tog polja
  const islandBezPolja = { iso3: 'ISL', naziv: 'Island', status: 'van_eu' }
  assert.equal(prikaziKartice(islandBezPolja, null), true)
  assert.equal(prikaziKartice(islandBezPolja, { struja: { ima_podatke: false } }), false)
  assert.equal(prikaziKartice({ iso3: 'MNE' }, { struja: { ima_podatke: true } }), true)
})

test('izabrana kartica se pamti u pregledaču (ze_v1), uz mjesto, i briše sa „Obriši moje podatke"', () => {
  assert.equal(lokalno.procitajKarticuMojDan(), null)
  lokalno.sacuvajMjesto({ drzava: 'ISL', grad: 'Rejkjavik' })
  assert.equal(lokalno.sacuvajKarticuMojDan('vazduh'), true)
  assert.equal(lokalno.procitajKarticuMojDan(), 'vazduh')
  assert.deepEqual(lokalno.procitajMjesto(), { drzava: 'ISL', grad: 'Rejkjavik' })
  assert.deepEqual(JSON.parse(skladiste.get('ze_v1')), { drzava: 'ISL', grad: 'Rejkjavik', kartica_moj_dan: 'vazduh' })
  assert.equal(lokalno.sacuvajKarticuMojDan('<script>'), false)
  lokalno.obrisiMojePodatke()
  assert.equal(lokalno.procitajKarticuMojDan(), null)
})

test('„Struja sada": kad je podatak stariji, uzima se procjena za tekući sat; tekst kao čip, uz sat prosjeka EU', () => {
  // Prosjek EU iz 11. 12. 23–24 h (lokalno), a „sada" je procjena za 12. 12. 01–02 h
  const struja = {
    ima_podatke: true, stariji_podatak: true, intenzitet_sada: 454.5, intenzitet_sada_je_procjena: true, sada: { intenzitet: 400 },
    prosjek_eu: { intenzitet: 257.6, vrijeme: sat(11, 23), isti_sat: false }, prognoza: [],
  }
  const s = sazetakStruje(struja, 'Europe/Podgorica')
  assert.equal(s.vrijednost, 454.5)
  assert.equal(s.ocjena, 'losije')
  assert.equal(s.tekst, 'procjena · 76,4 % iznad EU (EU 23–24 h) · lošije')
  assert.ok(s.procjena)
  assert.equal(sazetakStruje({ ima_podatke: false }).tekst, 'nema podatka')
})

test('sat prosjeka EU uz procenat: samo kad nije isti sat (procjena ili prosjek iz drugog sata)', () => {
  const zona = 'Europe/Podgorica'
  const eu = { intenzitet: 250, vrijeme: sat(11, 14), isti_sat: true }
  // izmjereni sat i prosjek EU iz istog sata: bez sata u tekstu
  const svjeze = { ima_podatke: true, stariji_podatak: false, sada: { intenzitet: 250 }, prosjek_eu: eu, prognoza: [] }
  assert.equal(satEuZaPoredjenje(svjeze, zona), null)
  assert.equal(sazetakStruje(svjeze, zona).tekst, 'jednako prosjeku EU · blizu prosjeka')
  // prosjek EU još ne postoji za sat vrijednosti: uz procenat piše njegov sat
  assert.equal(satEuZaPoredjenje({ ...svjeze, prosjek_eu: { ...eu, isti_sat: false } }, zona), '14–15 h')
  // procjena za tekući sat: uvijek sat prosjeka EU
  const procjena = { ...svjeze, stariji_podatak: true, intenzitet_sada: 300, intenzitet_sada_je_procjena: true }
  assert.equal(satEuZaPoredjenje(procjena, zona), '14–15 h')
  assert.equal(satEuZaPoredjenje({ ...svjeze, prosjek_eu: null }, zona), null)
})

// Dan 10. 12.: zeleni 15–21 h, ostali sati obični; prošli sati do 14 h
function prognoza(sadaSat) {
  return Array.from({ length: 24 }, (_, h) => ({
    vrijeme: sat(10, h), intenzitet: h >= 15 && h < 21 ? 200 : 300,
    zeleni: h >= 15 && h < 21, prljavi: false, proslo: h < sadaSat,
  }))
}

test('„Kad uključiti": period koji dolazi, period u toku i prošli period', () => {
  const dolazi = sazetakKadUkljuciti({ ima_podatke: true, prognoza: prognoza(14) }, ZONA)
  assert.equal(dolazi.vrijednost, '15–21 h')
  assert.match(dolazi.tekst, /^najčistija struja /)
  assert.equal(dolazi.ton, 'bolje')
  const uToku = sazetakKadUkljuciti({ ima_podatke: true, prognoza: prognoza(17) }, ZONA)
  assert.deepEqual(uToku, { vrijednost: 'do 21 h', tekst: 'najčistija struja je sada', ton: 'bolje' })
  const prosao = sazetakKadUkljuciti({ ima_podatke: true, prognoza: prognoza(22) }, ZONA)
  assert.equal(prosao.ton, null)
  assert.equal(sazetakKadUkljuciti({ ima_podatke: false }, ZONA).vrijednost, null)
})

test('„Kad uključiti": razlika manja od 10 % → „bilo kad" (isti zaključak kao utičnica)', () => {
  const mala = sazetakKadUkljuciti({ ima_podatke: true, prognoza: prognoza(14), mala_razlika: true }, ZONA)
  assert.deepEqual(mala, { vrijednost: 'bilo kad', tekst: 'razlika među satima je mala', ton: null })
  // period u toku ostaje „sada", i kad je razlika mala
  const uToku = sazetakKadUkljuciti({ ima_podatke: true, prognoza: prognoza(17), mala_razlika: true }, ZONA)
  assert.equal(uToku.tekst, 'najčistija struja je sada')
})

test('„Vazduh": indeks, kategorija i najbolji vazduh do kraja dana', () => {
  const v = sazetakVazduha({
    ima_podatke: true,
    sada: { european_aqi: 55.6, kategorija: 3, naziv_kategorije: 'Umjeren' },
    najbolji_danas: { od: sat(10, 11), do: sat(10, 16) },
  }, ZONA)
  assert.deepEqual(v, { vrijednost: 56, kategorija: 3, naziv: 'Umjeren', tekst: 'najbolji vazduh do kraja dana 11–16 h' })
  assert.equal(sazetakVazduha({ ima_podatke: false }, ZONA).tekst, 'nema podatka')
})

test('„Vazduh": najbolji period preko cijelog (ostatka) dana → „sličan cijeli dan" / „sličan do kraja dana"', () => {
  const v = (sada, od, doKraja) => sazetakVazduha({
    ima_podatke: true,
    sada: { vrijeme: sada, european_aqi: 29, kategorija: 2, naziv_kategorije: 'Prihvatljiv' },
    najbolji_danas: { od, do: doKraja, najnizi_aqi: 29 },
  }, ZONA).tekst
  // ponoć do ponoći po lokalnom vremenu (sat(10, 0) = 10. 12. u 00 h)
  assert.equal(v(sat(10, 0), sat(10, 0), sat(11, 0)), 'sličan cijeli dan')
  assert.equal(obuhvatNajboljeg({ od: sat(10, 0), do: sat(11, 0) }, sat(10, 0), ZONA), 'cijeli_dan')
  // od tekućeg sata (15 h) do ponoći: sličan do kraja dana
  assert.equal(v(sat(10, 15), sat(10, 15), sat(11, 0)), 'sličan do kraja dana')
  // pravi periodi u toku dana ostaju sa satima
  assert.equal(v(sat(10, 9), sat(10, 15), sat(11, 0)), 'najbolji vazduh do kraja dana 15–24 h')
  assert.equal(v(sat(10, 0), sat(10, 0), sat(10, 9)), 'najbolji vazduh do kraja dana 00–09 h')
  assert.equal(obuhvatNajboljeg(null, sat(10, 0), ZONA), null)
})

// Mjerenje stanice (Crna Gora, WAQI): backend šalje `stanica` samo kad je mjerenje svježe (najviše 4 h)
const MODEL = { vrijeme: sat(11, 16), european_aqi: 44, kategorija: 3, naziv_kategorije: 'Umjeren', pm2_5: 21 }
const STANICA = { vrijeme: sat(11, 14), european_aqi: 177.2, kategorija: 6, naziv_kategorije: 'Izuzetno loš', pm2_5: 333, starost_h: 2.5 }

test('„Vazduh": svježe mjerenje stanice ima prednost nad modelom', () => {
  const v = { ima_podatke: true, sada: MODEL, stanica: STANICA, najbolji_danas: { od: sat(11, 13), do: sat(11, 16) } }
  assert.deepEqual(trenutniVazduh(v), { izvor: 'stanica', aqi: 177.2, kategorija: 6, naziv: 'Izuzetno loš', pm2_5: 333 })
  assert.deepEqual(sazetakVazduha(v, ZONA),
    { vrijednost: 177, kategorija: 6, naziv: 'Izuzetno loš', tekst: 'stanica · najbolji vazduh do kraja dana 13–16 h' })
})

test('„Vazduh": bez svježeg mjerenja (stanica = null) prikazuje se model', () => {
  const v = { ima_podatke: true, sada: MODEL, stanica: null, ima_stanicu: true, najbolji_danas: null }
  assert.equal(trenutniVazduh(v).izvor, 'model')
  assert.equal(sazetakVazduha(v, ZONA).vrijednost, 44)
  assert.equal(sazetakVazduha(v, ZONA).tekst, 'za ostatak dana nema prognoze')
})

test('„Vazduh": stanica bez modela i stari backend bez polja `stanica`', () => {
  assert.equal(trenutniVazduh({ ima_podatke: true, sada: null, stanica: STANICA }).izvor, 'stanica')
  assert.equal(trenutniVazduh({ ima_podatke: true, sada: MODEL }).izvor, 'model')
  assert.equal(trenutniVazduh({ ima_podatke: false, sada: null }), null)
})

test('starost mjerenja: „prije manje od 1 h", „prije 3 h"', () => {
  assert.equal(tekstStarosti(0.4), 'prije manje od 1 h')
  assert.equal(tekstStarosti(2.6), 'prije 3 h')
  assert.equal(tekstStarosti(4), 'prije 4 h')
  assert.equal(tekstStarosti(null), '')
})

test('ritam sa stanice: najbolji i najgori prozor, i noću; ljeti bez velike razlike', () => {
  const zima = { sezona: 'zima', najbolji_od: 13, najbolji_do: 16, najgori_od: 21, najgori_do: 24, mala_razlika: false }
  assert.deepEqual(prozorRitma(zima), { kada: 'zimi', bezRazlike: false, najbolji: '13–16 h', najgori: '21–24 h' })
  assert.equal(prozorRitma({ ...zima, najbolji_od: 4, najbolji_do: 7 }).najbolji, '04–07 h')
  assert.deepEqual(prozorRitma({ ...zima, sezona: 'ljeto', mala_razlika: true }), { kada: 'ljeti', bezRazlike: true })
  assert.equal(prozorRitma(null), null)
})

test('„Vazduh": grad sa ritmom prikazuje ritam, ne prozor iz modela (i kad nema velike razlike)', () => {
  const ritam = { sezona: 'zima', najbolji_od: 14, najbolji_do: 17, najgori_od: 21, najgori_do: 24, mala_razlika: false }
  const v = { ima_podatke: true, sada: MODEL, stanica: STANICA, ritam, najbolji_danas: { od: sat(11, 22), do: sat(12, 0) } }
  assert.equal(sazetakVazduha(v, ZONA).tekst, 'stanica · zimi obično najbolji 14–17 h')
  assert.equal(sazetakVazduha({ ...v, ritam: { ...ritam, sezona: 'ljeto', mala_razlika: true } }, ZONA).tekst,
    'stanica · ljeti bez velike razlike među satima')
  // stanica bez svježeg mjerenja: broj iz modela, ali i dalje ritam umjesto prozora iz modela
  assert.equal(sazetakVazduha({ ...v, stanica: null }, ZONA).tekst, 'zimi obično najbolji 14–17 h')
})

test('grafik vazduha: prekidač samo kad postoje ritam i model, podrazumijevano uobičajen dan', () => {
  assert.deepEqual(izborGrafikaVazduha(true, true, null), { prikaz: 'ritam', prekidac: true })
  assert.deepEqual(izborGrafikaVazduha(true, true, 'model'), { prikaz: 'model', prekidac: true })
  // grad bez stanice (ili prelazni mjesec): model, bez prekidača, i kad je ranije izabran model
  assert.deepEqual(izborGrafikaVazduha(false, true, 'model'), { prikaz: 'model', prekidac: false })
  // ritam bez prognoze modela za danas: samo ritam
  assert.deepEqual(izborGrafikaVazduha(true, false, 'model'), { prikaz: 'ritam', prekidac: false })
})
