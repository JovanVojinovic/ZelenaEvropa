// Poseban izbor iznad mape: status prema cilju OIE za 2030. (nije pokazatelj iz baze)
export const PUT_DO_2030 = 'put_do_2030'
export const POKAZATELJ_PUTA = 'udio_oie_u_bruto_potrosnji'

// Kratki nazivi za dugmad iznad mape i pilule u panelu (puni naziv ide u legendu i panel)
export const KRATKI_NAZIVI = {
  co2_po_stanovniku: 'CO₂ po stanovniku',
  udio_oie_u_bruto_potrosnji: 'Obnovljivi izvori',
  otpad_po_stanovniku: 'Otpad',
  izlozenost_pm25: 'Sitne čestice',
  [PUT_DO_2030]: 'Put do 2030',
}

// Naziv iznad velike brojke u panelu, kad treba duži od naziva iz baze (inače se koristi naziv iz baze)
export const NAZIVI_U_PANELU = {
  izlozenost_pm25: 'Sitne čestice u vazduhu (PM2.5)',
}

// Status države na „Putu do 2030": naziv, ton (bolje/lošije/neutralno, za boju oznake),
// boja na mapi (CSS promjenljiva; null = isprekidano kao „nema podatka") i kratko objašnjenje
export const STATUSI_PUTA = {
  ispunila: { naziv: 'ispunila cilj', ton: 'bolje', boja: '--mapa-k1', opis: 'Udio je već na cilju ili iznad njega.' },
  na_putu: { naziv: 'na putu', ton: 'bolje', boja: '--mapa-k2', opis: 'Ako se tempo nastavi, cilj se dostiže do 2030.' },
  blizu_cilja: { naziv: 'blizu cilja', ton: 'upozorenje', boja: '--mapa-blizu', opis: 'Ako se tempo nastavi, 2030. udio će biti malo ispod cilja.' },
  kasni: { naziv: 'kasni', ton: 'losije', boja: '--mapa-k4', opis: 'Udio raste, ali presporo: 2030. će biti daleko ispod cilja.' },
  nazaduje: { naziv: 'nazaduje', ton: 'losije', boja: '--mapa-k5', opis: 'Udio u posljednjih 10 godina opada.' },
  nema_cilja: { naziv: 'nema cilja', ton: 'neutralno', boja: '--mapa-k3', opis: 'Nema obavezujući cilj u okviru EU ili Energetske zajednice.' },
  premalo_podataka: { naziv: 'premalo podataka', ton: 'neutralno', boja: null, opis: 'Manje od 5 godina podataka, tempo se ne računa.' },
  nema_podatka: { naziv: 'nema podatka', ton: 'neutralno', boja: null, opis: 'Izvor nema podatak o udjelu OIE za ovu državu.' },
}

// Vrsta cilja za 2030: puni opis (panel, legenda) i kratki (tooltip, tabela)
export const VRSTE_CILJA = {
  pojedinacni: {
    naziv: 'obavezujući cilj (Energetska zajednica)',
    kratko: 'obavezujući',
  },
  nacionalni_doprinos_NECP: {
    naziv: 'nacionalni doprinos zajedničkom cilju EU od 42,5 % (indikativno)',
    kratko: 'doprinos, indikativno',
  },
  zajednicki_EU: {
    naziv: 'zajednički cilj EU (obavezujući za EU kao cjelinu)',
    kratko: 'zajednički cilj EU',
  },
}

// Kratki tekstovi o statusu države u odnosu na EU i obavezama prema Zelenoj agendi

export const STATUSI = {
  clanica_eu: {
    naziv: 'Članica EU',
    kratko: 'Obavezuju je Evropski zeleni dogovor i propisi EU o klimi i energiji.',
    tekst:
      'Obavezuju je Evropski zeleni dogovor i propisi EU, uključujući cilj klimatske neutralnosti ' +
      'do 2050. (Evropski zakon o klimi, Uredba (EU) 2021/1119) i zajednički cilj od 42,5 % ' +
      'obnovljivih izvora u potrošnji energije do 2030. (Direktiva (EU) 2023/2413).',
  },
  zapadni_balkan: {
    naziv: 'Zapadni Balkan',
    kratko: 'Kandidat ili potencijalni kandidat za EU, sa obavezujućim ciljem obnovljivih izvora za 2030. u okviru Energetske zajednice.',
    tekst:
      'Kandidat ili potencijalni kandidat za članstvo u EU. Potpisnica Sofijske deklaracije o ' +
      'Zelenoj agendi za Zapadni Balkan (2020.) i ugovorna strana Energetske zajednice, preko koje ' +
      'preuzima pravila EU o energiji i klimi i ima sopstveni cilj obnovljivih izvora za 2030.',
  },
  kandidat: {
    naziv: 'Kandidat za članstvo u EU',
    kratko: 'Kandidat za EU, sa obavezujućim ciljem obnovljivih izvora za 2030. u okviru Energetske zajednice.',
    tekst:
      'Ugovorna strana Energetske zajednice: postepeno preuzima pravila EU o energiji i klimi ' +
      'i ima sopstveni cilj obnovljivih izvora za 2030.',
  },
  van_eu: {
    naziv: 'Van EU',
    kratko: 'Nije članica EU i nema obavezujući cilj u okviru EU ili Energetske zajednice.',
    tekst:
      'Nije članica EU i nema obavezujući cilj u okviru EU ili Energetske zajednice; ima sopstvene ' +
      'nacionalne klimatske ciljeve. Norveška i Island kroz Evropski ekonomski prostor primjenjuju ' +
      'dio pravila EU o životnoj sredini.',
  },
}

// ---------- Režim „Sada" (podaci uživo) ----------
export const GODISNJE = 'godisnje'
export const SADA = 'sada'

// Pokazatelji u režimu „Sada" (kodovi kao u /api/sada/mapa?pokazatelj=)
export const POKAZATELJI_SADA = [
  { kod: 'oie', naziv: 'OIE u struji' },
  { kod: 'intenzitet', naziv: 'Intenzitet struje' },
  { kod: 'vazduh', naziv: 'Vazduh' },
]

// Kategorije evropskog indeksa kvaliteta vazduha (EEA); boje su u index.css (--aqi-1 … --aqi-6)
export const BOJE_AQI = {
  1: '--aqi-1', 2: '--aqi-2', 3: '--aqi-3', 4: '--aqi-4', 5: '--aqi-5', 6: '--aqi-6',
}
export const NAPOMENA_KASNJENJA_KRATKO = 'ENTSO-E za ovu državu objavljuje podatke sa zakašnjenjem.'
