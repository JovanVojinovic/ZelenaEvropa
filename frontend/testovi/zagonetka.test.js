// Zagonetka: zapis igre, statistika, tekst za dijeljenje, pretraga država i adrese „Traži na sajtu →"
import { test } from 'node:test'
import assert from 'node:assert/strict'
import {
  adresaTraga, brojDanasnje, formatirajOdbrojavanje, ispravnaIgra, ispravnaIstorija, novaIgra, poslePokusaja,
  posleStanja, predlozi, statistika, strelicaZa, tacanNaziv, tekstZaDijeljenje, upisiUIstoriju, zahtjevIgre,
  brojListica, grupaTraga, kratkiTrag, DNEVNA, VJEZBA, zapisZaPrikaz, prikaziOdbrojavanje, smijeTrazitiNoviDan,
  istiDanNaServeru,
} from '../src/zagonetka.js'
import { adresaMapeIzStare } from '../src/staraAdresa.js'

const DRZAVE = [
  { iso3: 'MNE', naziv: 'Crna Gora' }, { iso3: 'SRB', naziv: 'Srbija' }, { iso3: 'HRV', naziv: 'Hrvatska' },
  { iso3: 'BIH', naziv: 'Bosna i Hercegovina' }, { iso3: 'DEU', naziv: 'Njemačka' }, { iso3: 'ESP', naziv: 'Španija' },
  { iso3: 'SVK', naziv: 'Slovačka' }, { iso3: 'SVN', naziv: 'Slovenija' }, { iso3: 'GBR', naziv: 'Ujedinjeno Kraljevstvo' },
]

const stanje = (izmjene = {}) => ({
  broj: 3, tragovi: [{ kljuc: 'eu:co2:bolje', redni: 1 }], listici: 6, kraj: false, pogodjeno: false, rjesenje: null, ...izmjene,
})

test('broj današnje zagonetke po Podgorici (1 = 11. 12. 2026.)', () => {
  assert.equal(brojDanasnje(new Date('2026-12-11T10:00:00Z')), 1)
  // 23:30 UTC 11. 12. je već 12. 12. u Podgorici (UTC+1)
  assert.equal(brojDanasnje(new Date('2026-12-11T23:30:00Z')), 2)
  assert.equal(brojDanasnje(new Date('2027-01-10T12:00:00Z')), 31)
})

test('zahtjev nosi otkrivene tragove, pogrešne pokušaje i pomoć, a pogođenu tek kad je pogođena', () => {
  let z = posleStanja(novaIgra({ ref: 'MNE' }), stanje())
  assert.deepEqual(z.otkriveni, ['eu:co2:bolje'])
  assert.equal(z.broj, 3)
  z = poslePokusaja(z, { pokusaj: 'SRB', naziv: 'Srbija', tacno: false, km: 1650, smjer: 'zapad', smjer_stepeni: 270,
    stanje: stanje({ listici: 5, tragovi: [{ kljuc: 'eu:co2:bolje' }, { kljuc: 'rang:co2:1-10' }] }) })
  assert.deepEqual(zahtjevIgre({ ...z, pomoci: 1 }), {
    broj: 3, vjezba: null, ref: 'MNE', otkriveni: ['eu:co2:bolje', 'rang:co2:1-10'], pogresni: ['SRB'], pomoci: 1, pogodjena: null,
  })
  z = poslePokusaja(z, { pokusaj: 'PRT', naziv: 'Portugalija', tacno: true, km: null, smjer: null, smjer_stepeni: null,
    stanje: stanje({ listici: 5, kraj: true, pogodjeno: true }) })
  assert.equal(zahtjevIgre(z).pogodjena, 'PRT')
  // vježba: broj se ne šalje
  assert.equal(zahtjevIgre(novaIgra({ vjezba: '0123456789abcdef' })).broj, null)
})

test('neispravan zapis iz localStorage se odbacuje', () => {
  assert.ok(ispravnaIgra({ ...novaIgra({}), broj: 4 }))
  assert.ok(ispravnaIgra(novaIgra({ vjezba: '0123456789abcdef' })))
  assert.ok(!ispravnaIgra(null))
  assert.ok(!ispravnaIgra({ ...novaIgra({}), broj: 0 }))
  assert.ok(!ispravnaIgra(novaIgra({ vjezba: 'nije-token' })))
  assert.ok(!ispravnaIgra({ ...novaIgra({}), broj: 4, pomoci: 9 }))
  assert.ok(!ispravnaIgra({ ...novaIgra({}), broj: 4, otkriveni: [1, 2] }))
  assert.ok(!ispravnaIgra({ ...novaIgra({}), broj: 4, pokusaji: [{ iso3: 'srb', tacno: false }] }))
  assert.deepEqual(ispravnaIstorija({ 3: { listici: 4, pogodjeno: true, iso3: 'PRT' }, x: {}, 5: { listici: 9 } }),
    { 3: { listici: 4, pogodjeno: true, iso3: 'PRT' } })
})

test('istorija: računa se prvi završetak dnevne igre, vježba se ne upisuje', () => {
  const kraj = stanje({ kraj: true, pogodjeno: true, listici: 4, rjesenje: { iso3: 'PRT' } })
  let ist = upisiUIstoriju({}, kraj)
  assert.deepEqual(ist, { 3: { listici: 4, pogodjeno: true, iso3: 'PRT' } })
  ist = upisiUIstoriju(ist, { ...kraj, listici: 6 })
  assert.equal(ist[3].listici, 4)
  assert.deepEqual(upisiUIstoriju({}, { ...kraj, broj: null }), {})
  assert.deepEqual(upisiUIstoriju({}, stanje()), {})
})

test('statistika: niz, najduži niz, procenat, raspodjela i kolekcija', () => {
  const ist = {
    1: { listici: 6, pogodjeno: true, iso3: 'PRT' },
    2: { listici: 3, pogodjeno: true, iso3: 'DNK' },
    3: { listici: 0, pogodjeno: false, iso3: 'MLT' },
    5: { listici: 4, pogodjeno: true, iso3: 'MNE' },
    6: { listici: 4, pogodjeno: true, iso3: 'PRT' },
  }
  const s = statistika(ist, 7) // današnja (7) još nije odigrana: niz se ne prekida
  assert.equal(s.odigrano, 5)
  assert.equal(s.procenat, 80)
  assert.equal(s.niz, 2)
  assert.equal(s.najduziNiz, 2)
  assert.equal(s.nepogodjeno, 1)
  assert.deepEqual(s.raspodjela.map((r) => [r.listici, r.broj]), [[6, 1], [5, 0], [4, 2], [3, 1], [2, 0], [1, 0]])
  assert.deepEqual(s.kolekcija.sort(), ['DNK', 'MNE', 'PRT'])
  assert.equal(statistika(ist, 8).niz, 0) // propušten dan prekida niz
  assert.equal(statistika({}, 1).procenat, 0)
})

test('tekst za dijeljenje: bez imena države i bez obojenih kvadrata', () => {
  const z = {
    vjezba: null, pomoci: 1,
    pokusaji: [
      { iso3: 'SRB', naziv: 'Srbija', tacno: false, km: 1650.4, smjer_stepeni: 268 },
      { iso3: 'FRA', naziv: 'Francuska', tacno: false, km: 520, smjer_stepeni: 225 },
      { iso3: 'PRT', naziv: 'Portugalija', tacno: true },
    ],
    stanje: stanje({ broj: 12, listici: 3, kraj: true, pogodjeno: true }),
  }
  const tekst = tekstZaDijeljenje(z, 'https://primjer.org/zagonetka')
  assert.equal(tekst, [
    'Zelena Evropa · Pogodi državu #12', '🍃 3/6', '⬅️ 1.650 km', '↙️ 520 km', '🎯', 'Pomoć: 1×', 'https://primjer.org/zagonetka',
  ].join('\n'))
  for (const naziv of ['Srbija', 'Francuska', 'Portugalija', 'SRB', 'PRT']) assert.ok(!tekst.includes(naziv))
  assert.ok(!/[🟩🟥🟨⬛⬜]/u.test(tekst))
})

test('strelice za 8 smjerova', () => {
  assert.deepEqual([0, 45, 90, 135, 180, 225, 270, 315, 359, 22].map(strelicaZa),
    ['⬆️', '↗️', '➡️', '↘️', '⬇️', '↙️', '⬅️', '↖️', '⬆️', '⬆️'])
})

test('pretraga: bez kvačica i velikih slova, bez već pogađanih, početak riječi prvo', () => {
  assert.deepEqual(predlozi(DRZAVE, 'sl').map((d) => d.iso3), ['SVK', 'SVN'])
  assert.deepEqual(predlozi(DRZAVE, 'spa').map((d) => d.iso3), ['ESP'])
  assert.deepEqual(predlozi(DRZAVE, 'njemacka').map((d) => d.iso3), ['DEU'])
  assert.deepEqual(predlozi(DRZAVE, 'gora').map((d) => d.iso3), ['MNE']) // riječ u nazivu
  assert.deepEqual(predlozi(DRZAVE, 'kraljevstvo').map((d) => d.iso3), ['GBR'])
  assert.deepEqual(predlozi(DRZAVE, 'ija', []).map((d) => d.iso3), ['SVN', 'SRB', 'ESP']) // samo „sadrži", po abecedi (Š posle S)
  assert.deepEqual(predlozi(DRZAVE, 'sl', ['SVK']).map((d) => d.iso3), ['SVN'])
  assert.deepEqual(predlozi(DRZAVE, '  '), [])
  assert.equal(tacanNaziv(DRZAVE, 'crna gora')?.iso3, 'MNE')
  assert.equal(tacanNaziv(DRZAVE, 'Crna Gora', ['MNE']), null)
})

test('„Traži na sajtu →": adresa mape sa pokazateljem, karticom i tabelom', () => {
  assert.equal(adresaTraga({ rezim: 'godisnje', pokazatelj: 'otpad_po_stanovniku', tabela: true }),
    '/mapa?pokazatelj=otpad_po_stanovniku&tabela=1')
  assert.equal(adresaTraga({ rezim: 'godisnje', pokazatelj: 'co2_po_stanovniku', drzava: 'ITA', kartica: 'vremeplov' }),
    '/mapa?pokazatelj=co2_po_stanovniku&drzava=ITA&kartica=vremeplov')
  assert.equal(adresaTraga({ rezim: 'sada', pokazatelj: 'intenzitet' }), '/mapa?rezim=sada&pokazatelj=intenzitet')
  assert.equal(adresaTraga({ rezim: 'sada', pokazatelj: 'intenzitet', drzava: 'DEU', poredi: 'DEU' }),
    '/mapa?rezim=sada&pokazatelj=intenzitet&drzava=DEU&poredi=DEU')
  // link iz igre u toku nosi vrstu igre (kartica na mapi); bez igre (ili nepoznata vrijednost) ne
  assert.equal(adresaTraga({ drzava: 'ITA' }, 'dnevna'), '/mapa?drzava=ITA&zagonetka=dnevna')
  assert.equal(adresaTraga({ rezim: 'sada' }, 'vjezba'), '/mapa?rezim=sada&zagonetka=vjezba')
  assert.equal(adresaTraga({ drzava: 'ITA' }, 'nesto'), '/mapa?drzava=ITA')
  assert.equal(adresaTraga({ drzava: 'ITA' }), '/mapa?drzava=ITA')
  assert.equal(adresaTraga({ rezim: 'godisnje', pokazatelj: 'put_do_2030' }), '/mapa?pokazatelj=put_do_2030')
  assert.equal(adresaTraga({ rezim: 'godisnje', drzava: 'PRT', kartica: 'pregled' }), '/mapa?drzava=PRT')
  assert.equal(adresaTraga({ rezim: 'godisnje' }), '/mapa')
})

test('stari linkovi na početnoj sa novim parametrima mape se preusmjeravaju na /mapa', () => {
  assert.equal(adresaMapeIzStare('?drzava=MNE&rezim=sada'), '/mapa?drzava=MNE&rezim=sada')
  assert.equal(adresaMapeIzStare('?pokazatelj=otpad_po_stanovniku&tabela=1'), '/mapa?pokazatelj=otpad_po_stanovniku&tabela=1')
  assert.equal(adresaMapeIzStare(''), null)
})

test('odbrojavanje', () => {
  assert.equal(formatirajOdbrojavanje(3_723_000), '01:02:03')
  assert.equal(formatirajOdbrojavanje(-5), '00:00:00')
})

test('kartica na mapi: grupa ikonice po vrsti traga, broj listića, kratki trag', () => {
  assert.equal(grupaTraga('eu'), 'mapa')
  assert.equal(grupaTraga('put'), 'mapa')
  assert.equal(grupaTraga('rang'), 'tabela')
  assert.equal(grupaTraga('poredi'), 'mapa')  // provjerava se na mapi (oblačić) ili u tabeli
  for (const v of ['vremeplov', 'trend', 'uzor']) assert.equal(grupaTraga(v), 'panel')
  assert.equal(grupaTraga('status'), 'opste')
  assert.equal(grupaTraga('uzivo_mapa'), 'uzivo')
  assert.equal(grupaTraga('uzivo_izvori'), 'uzivo')
  assert.equal(grupaTraga('susjed'), 'susjed')
  assert.equal(grupaTraga('nepoznata'), 'opste')
  assert.equal(brojListica(1), '1 listić')
  assert.equal(brojListica(3), '3 listića')
  assert.equal(brojListica(0), '0 listića')
  assert.equal(kratkiTrag({ tekst: 'Dugo', kratko: 'Kratko' }), 'Kratko')
  assert.equal(kratkiTrag({ tekst: 'Dugo' }), 'Dugo')
})

// ---------- Kraj dana: bez petlje ponovnog učitavanja (greška 12. 12. 2026) ----------

test('sačuvana jučerašnja igra posle ponoći: ne prikazuje se, nema odbrojavanja, igra se današnja', () => {
  // Igra br. 1 (11. 12.) završena; sljedeća zagonetka je bila u ponoć po Podgorici (11. 12. 23:00 UTC)
  const juce = { ...novaIgra({}), broj: 1, stanje: stanje({ broj: 1, kraj: true, sljedeca: '2026-12-11T23:00:00Z' }) }
  const sada = new Date('2026-12-12T00:30:00Z') // 01:30 u Podgorici
  const danas = brojDanasnje(sada)
  assert.equal(danas, 2)

  // 1) Pri otvaranju se jučerašnja igra ne prikazuje, pa nema ni odbrojavanja sa prošlim vremenom (ranije: reload u krug)
  const prikazano = zapisZaPrikaz(juce, DNEVNA, danas)
  assert.equal(prikazano, null)
  assert.equal(prikaziOdbrojavanje(DNEVNA, prikazano, false), false)

  // 2) Server šalje današnju zagonetku (br. 2) i sljedeću ponoć: odbrojavanje ide unaprijed, nema kraja ni novog zahtjeva
  const odgovor = stanje({ broj: 2, sljedeca: '2026-12-12T23:00:00Z' })
  assert.equal(istiDanNaServeru(juce, odgovor), false)
  const danasnja = posleStanja(novaIgra({}), odgovor)
  assert.equal(danasnja.broj, 2)
  assert.equal(prikaziOdbrojavanje(DNEVNA, danasnja, true), true)
  assert.ok(new Date(danasnja.stanje.sljedeca).getTime() - sada.getTime() > 0)
})

test('sačuvana današnja igra se prikazuje odmah, ali odbrojavanje tek posle potvrde servera', () => {
  const z = { ...novaIgra({}), broj: 2, stanje: stanje({ broj: 2, sljedeca: '2026-12-12T23:00:00Z' }) }
  assert.equal(zapisZaPrikaz(z, DNEVNA, 2), z)
  assert.equal(prikaziOdbrojavanje(DNEVNA, z, false), false)
  assert.equal(prikaziOdbrojavanje(DNEVNA, z, true), true)
  assert.equal(prikaziOdbrojavanje(VJEZBA, z, true), false)
  assert.equal(zapisZaPrikaz(null, DNEVNA, 2), null)
})

test('Vježbaj se uvijek nastavlja, bez obzira na dan', () => {
  const v = { ...novaIgra({ vjezba: '0123456789abcdef' }), stanje: stanje({ broj: null }) }
  assert.equal(zapisZaPrikaz(v, VJEZBA, 5), v)
})

test('kraj odbrojavanja: novo stanje se traži najviše jednom za isto vrijeme (nema petlje)', () => {
  const cilj = '2026-12-11T23:00:00Z'
  let trazeno = null
  let zahtjeva = 0
  // Odbrojavanje javlja kraj više puta (npr. sat pregledača žuri, server vrati isto vrijeme)
  for (let i = 0; i < 5; i += 1) {
    if (smijeTrazitiNoviDan(cilj, trazeno)) {
      trazeno = cilj
      zahtjeva += 1
    }
  }
  assert.equal(zahtjeva, 1)
  assert.equal(smijeTrazitiNoviDan('2026-12-12T23:00:00Z', trazeno), true) // sljedeći dan opet smije
  assert.equal(smijeTrazitiNoviDan(null, null), false)
})

test('server i dalje šalje istu zagonetku: igra se nastavlja (sat pregledača žuri)', () => {
  const z = { ...novaIgra({}), broj: 2, stanje: stanje({ broj: 2 }) }
  assert.equal(istiDanNaServeru(z, { broj: 2 }), true)
  assert.equal(istiDanNaServeru(z, { broj: 3 }), false)
  assert.equal(istiDanNaServeru(z, { broj: null }), false)
})
