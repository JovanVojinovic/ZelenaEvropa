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

// „Struja sada": intenzitet i red „66 % iznad EU · lošije" (ista logika kao čip u kartici Struja)
export function sazetakStruje(struja) {
  if (!struja?.ima_podatke) return { vrijednost: null, tekst: 'nema podatka', ocjena: null }
  const v = intenzitetSada(struja)
  const eu = struja.prosjek_eu
  const razlika = eu && v !== null ? ((v - eu.intenzitet) / Math.abs(eu.intenzitet)) * 100 : null
  const ocjena = eu && v !== null ? ocjenaPremaEu(v, eu.intenzitet, false) : null
  // kad je „sada" procjena za tekući sat (stariji izmjereni podatak), kartica to kaže, da ne zvuči kao mjerenje
  const procjena = Boolean(struja.stariji_podatak && struja.intenzitet_sada_je_procjena)
  return { vrijednost: v, tekst: `${procjena ? 'procjena · ' : ''}${tekstPremaEu(razlika, ocjena)}`, ocjena, procjena }
}

// „Kad uključiti": sljedeći najčistiji period od tekućeg sata (isti izračun kao kartica „Najčistija struja").
// ton: 'bolje' (zeleni tekst) ili null (sivi tekst)
export function sazetakKadUkljuciti(struja, zona) {
  if (!struja?.ima_podatke) return { vrijednost: null, tekst: 'nema podatka', ton: null }
  const tekuci = struja.prognoza.find((s) => !s.proslo)
  const sada = tekuci ? Date.parse(tekuci.vrijeme) : Date.now()
  const r = najcistijiPeriod({ sati: struja.prognoza, sada, zona })
  if (r.vrsta === 'period') {
    return r.uToku
      ? { vrijednost: `do ${r.doSata} h`, tekst: 'najčistija struja je sada', ton: 'bolje' }
      : { vrijednost: r.period, tekst: `najčistija struja ${r.naziv}`, ton: 'bolje' }
  }
  if (r.vrsta === 'prosli') return { vrijednost: r.prosli, tekst: 'najčistiji sati danas su prošli', ton: null }
  if (r.vrsta === 'bez_razlike') return { vrijednost: 'bilo kad', tekst: `${r.dan} nema velike razlike između sati`, ton: null }
  return { vrijednost: '–', tekst: 'za naredne sate još nema procjene', ton: null }
}

// „Vazduh · grad": indeks, EEA kategorija i najbolji vazduh do kraja dana (od tekućeg sata; raniji sati se ne gledaju)
export function sazetakVazduha(vazduh, zona) {
  const s = vazduh?.sada
  if (!vazduh?.ima_podatke || !s || s.european_aqi === null) {
    return { vrijednost: null, kategorija: null, naziv: null, tekst: 'nema podatka' }
  }
  const n = vazduh.najbolji_danas
  return {
    vrijednost: Math.round(s.european_aqi),
    kategorija: s.kategorija,
    naziv: s.naziv_kategorije,
    tekst: !n ? 'za ostatak dana nema prognoze'
      : TEKST_OBUHVATA[obuhvatNajboljeg(n, s.vrijeme, zona)] ?? `najbolji vazduh do kraja dana ${intervalSati(n.od, n.do, zona)}`,
  }
}
