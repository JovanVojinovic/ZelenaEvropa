// „Moj dan" (G1): tri kartice-sažeci (Struja sada, Kad uključiti, Vazduh) i izbor kartice.
// Čiste funkcije (bez Reacta), da se mogu testirati.
import { intervalSati, obuhvatNajboljeg, TEKST_OBUHVATA, ocjenaPremaEu, tekstPremaEu } from './formati.js'
import { najcistijiPeriod } from './najcistijiSati.js'

// Redosljed kartica na stranici; ključ ide i u link (?kartica=) i u localStorage
export const KARTICE_MOJ_DAN = ['struja', 'uticnica', 'vazduh']
export const PODRAZUMIJEVANA_KARTICA = 'struja'

// id-jevi za aria-controls / aria-labelledby (kartica ↔ sadržaj)
export const idKartice = (id) => `moj-dan-kartica-${id}`
export const idSadrzaja = (id) => `moj-dan-sadrzaj-${id}`

// Koja je kartica izabrana: prvo iz linka, pa sačuvana u pregledaču, pa podrazumijevana. Nepoznata vrijednost se preskače.
export function pocetnaKartica(izLinka, sacuvana) {
  return [izLinka, sacuvana].find((k) => KARTICE_MOJ_DAN.includes(k)) ?? PODRAZUMIJEVANA_KARTICA
}

// Da li se prikazuje traka sa karticama (Struja sada, Kad uključiti, Vazduh).
// drzava: stavka iz /api/drzave (ima_struju_uzivo) ili undefined dok spisak ne stigne; podaci: /api/moj-dan ili null.
// - kad podaci stignu, odlučuju oni (država inače ima struju, a podaci trenutno ne stignu → bez trake, kao do sada);
// - dok se podaci učitavaju, odlučuje spisak država: za Island, Tursku, Maltu i Ukrajinu traka se ne prikazuje
//   ni nakratko (bez bljeska „…"); za ostale se prikazuje sa „…";
// - dok ni spisak država nije stigao, ne zna se, pa se traka ne prikazuje.
export function prikaziKartice(drzava, podaci) {
  if (podaci) return podaci.struja.ima_podatke
  if (!drzava) return false
  return drzava.ima_struju_uzivo !== false
}

// Država bez struje uživo (Island, Turska, Malta, Ukrajina): prikazuje se samo Vazduh, bez trake sa karticama
export function prikazanaKartica(kartica, imaStruju) {
  return imaStruju ? kartica : 'vazduh'
}

// „Sada" za strujni dio: izmjereni posljednji sat, a ako je podatak stariji (sat završen prije više od 3 h),
// procjena za tekući sat (kao u kartici Struja)
export function intenzitetSada(struja) {
  return struja.stariji_podatak ? struja.intenzitet_sada : struja.sada?.intenzitet ?? null
}

// Sat prosjeka EU uz poređenje („23–24 h"), kad vrijednost i prosjek EU nisu iz istog sata: „sada" je procjena za
// tekući sat (stariji izmjereni podatak), a prosjek EU je posljednji izmjereni sat. Inače null (isti sat).
export function satEuZaPoredjenje(struja, zona) {
  const eu = struja?.prosjek_eu
  if (!eu?.vrijeme) return null
  const procjena = Boolean(struja.stariji_podatak && struja.intenzitet_sada_je_procjena)
  if (!procjena && eu.isti_sat !== false) return null
  return intervalSati(eu.vrijeme, new Date(Date.parse(eu.vrijeme) + 3600 * 1000).toISOString(), zona)
}

// „Struja sada": intenzitet i red „66 % iznad EU · lošije" (ista logika kao čip u kartici Struja);
// uz procjenu i sat prosjeka EU: „procjena · 91,1 % iznad EU (EU 23–24 h) · lošije"
export function sazetakStruje(struja, zona) {
  if (!struja?.ima_podatke) return { vrijednost: null, tekst: 'nema podatka', ocjena: null }
  const v = intenzitetSada(struja)
  const eu = struja.prosjek_eu
  const razlika = eu && v !== null ? ((v - eu.intenzitet) / Math.abs(eu.intenzitet)) * 100 : null
  const ocjena = eu && v !== null ? ocjenaPremaEu(v, eu.intenzitet, false) : null
  // kad je „sada" procjena za tekući sat (stariji izmjereni podatak), kartica to kaže, da ne zvuči kao mjerenje
  const procjena = Boolean(struja.stariji_podatak && struja.intenzitet_sada_je_procjena)
  const tekst = tekstPremaEu(razlika, ocjena, satEuZaPoredjenje(struja, zona))
  return { vrijednost: v, tekst: `${procjena ? 'procjena · ' : ''}${tekst}`, ocjena, procjena }
}

// „Kad uključiti": sljedeći najčistiji period od tekućeg sata (isti izračun kao kartica „Najčistija struja").
// Utičnica gleda isti dan (backend: dan_perioda). Kad je najčistiji sat manje od 10 % čistiji od sada
// (struja.mala_razlika), čekanje se ne savjetuje: „bilo kad". ton: 'bolje' (zeleni tekst) ili null (sivi tekst)
export function sazetakKadUkljuciti(struja, zona) {
  if (!struja?.ima_podatke) return { vrijednost: null, tekst: 'nema podatka', ton: null }
  const tekuci = struja.prognoza.find((s) => !s.proslo)
  const sada = tekuci ? Date.parse(tekuci.vrijeme) : Date.now()
  const r = najcistijiPeriod({ sati: struja.prognoza, sada, zona })
  if (r.vrsta === 'period') {
    if (r.uToku) return { vrijednost: `do ${r.doSata} h`, tekst: 'najčistija struja je sada', ton: 'bolje' }
    if (struja.mala_razlika) return { vrijednost: 'bilo kad', tekst: 'razlika među satima je mala', ton: null }
    return { vrijednost: r.period, tekst: `najčistija struja ${r.naziv}`, ton: 'bolje' }
  }
  if (r.vrsta === 'prosli') return { vrijednost: r.prosli, tekst: 'najčistiji sati danas su prošli', ton: null }
  if (r.vrsta === 'bez_razlike') return { vrijednost: 'bilo kad', tekst: `${r.dan} nema velike razlike između sati`, ton: null }
  return { vrijednost: '–', tekst: 'za naredne sate još nema procjene', ton: null }
}

// Starost mjerenja stanice: „prije manje od 1 h", „prije 3 h"
export function tekstStarosti(sati) {
  if (sati === null || sati === undefined) return ''
  return sati < 1 ? 'prije manje od 1 h' : `prije ${Math.round(sati)} h`
}

// Trenutno stanje vazduha koje se prikazuje: svježe mjerenje stanice (najviše 4 h staro, odlučuje backend), inače
// model za tekući sat. null ako nema ni jednog ni drugog.
export function trenutniVazduh(vazduh) {
  const st = vazduh?.stanica
  if (st) {
    return { izvor: 'stanica', aqi: st.european_aqi, kategorija: st.kategorija, naziv: st.naziv_kategorije, pm2_5: st.pm2_5 }
  }
  const s = vazduh?.sada
  if (!vazduh?.ima_podatke || !s || s.european_aqi === null) return null
  return { izvor: 'model', aqi: s.european_aqi, kategorija: s.kategorija, naziv: s.naziv_kategorije, pm2_5: s.pm2_5 }
}

// „Vazduh · grad": indeks, EEA kategorija i najbolji vazduh do kraja dana (od tekućeg sata; raniji sati se ne gledaju).
// Kad je prikazano mjerenje stanice, tekst počinje sa „stanica · ". Grad sa stanicom i ritmom za tekuću sezonu:
// umjesto prozora iz modela piše uobičajeni ritam („zimi obično najbolji 14–17 h").
export function sazetakVazduha(vazduh, zona) {
  const t = trenutniVazduh(vazduh)
  if (!t) return { vrijednost: null, kategorija: null, naziv: null, tekst: 'nema podatka' }
  const n = vazduh.najbolji_danas
  const sadaIso = vazduh.sada?.vrijeme ?? null
  const r = prozorRitma(vazduh.ritam)
  const najbolji = r ? (r.bezRazlike ? `${r.kada} bez velike razlike među satima` : `${r.kada} obično najbolji ${r.najbolji}`)
    : !n ? 'za ostatak dana nema prognoze'
    : TEKST_OBUHVATA[obuhvatNajboljeg(n, sadaIso, zona)] ?? `najbolji vazduh do kraja dana ${intervalSati(n.od, n.do, zona)}`
  return {
    vrijednost: Math.round(t.aqi),
    kategorija: t.kategorija,
    naziv: t.naziv,
    tekst: t.izvor === 'stanica' ? `stanica · ${najbolji}` : najbolji,
  }
}

// Uobičajeni dnevni ritam sa stanice (medijana PM2.5 po satu, tekuća sezona): najbolji i najgori prozor od 3 sata.
// Sati su lokalni (0–24), npr. „14–17 h"; najbolji prozor može biti i noću. null ako ritma nema (grad bez
// stanice ili prelazni mjesec); bezRazlike kad se sati malo razlikuju (tada se ne vraća na model).
const dvaMjesta = (h) => String(h).padStart(2, '0')
export function prozorRitma(ritam) {
  if (!ritam) return null
  const kada = ritam.sezona === 'zima' ? 'zimi' : 'ljeti'
  if (ritam.mala_razlika || ritam.najbolji_od === null) return { kada, bezRazlike: true }
  return {
    kada, bezRazlike: false,
    najbolji: `${dvaMjesta(ritam.najbolji_od)}–${dvaMjesta(ritam.najbolji_do)} h`,
    najgori: `${dvaMjesta(ritam.najgori_od)}–${dvaMjesta(ritam.najgori_do)} h`,
  }
}

// Grafik vazduha u „Moj dan": koji podaci se prikazuju i da li ima prekidača „Uobičajen dan | Prognoza modela".
// Prekidač samo kad postoje oba (grad sa stanicom i ritmom + prognoza modela za danas); podrazumijevano uobičajen
// dan. Bez ritma (grad bez stanice, prelazni mjesec) grafik je model, bez prekidača.
export const PRIKAZ_RITMA = 'ritam'
export const PRIKAZ_MODELA = 'model'
export function izborGrafikaVazduha(imaRitam, imaModel, izabrano) {
  if (!imaRitam) return { prikaz: PRIKAZ_MODELA, prekidac: false }
  if (!imaModel) return { prikaz: PRIKAZ_RITMA, prekidac: false }
  return { prikaz: izabrano === PRIKAZ_MODELA ? PRIKAZ_MODELA : PRIKAZ_RITMA, prekidac: true }
}
