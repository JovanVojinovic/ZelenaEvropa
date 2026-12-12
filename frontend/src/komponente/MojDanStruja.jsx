// „Moj dan": sadržaj kartica „Struja sada" i „Kad uključiti" (G1: jedna kartica preko cijele širine, dvije kolone).
// Struja: lijevo intenzitet sada, najčistiji i najprljaviji sati, pločice, „Kako računamo?"; desno grafik po satu.
// Kad uključiti (ranije „Tvoja utičnica"): lijevo izbor uređaja i ušteda; desno četiri trake (sada, najzeleniji,
// najprljaviji, prosjek EU).
import { useMemo, useState } from 'react'
import { Leaf, Zap } from 'lucide-react'
import {
  danZa, datumISat, formatirajBroj, intervalSata, intervalSati, kadaJe, kadaSat, nazivDana, ocjenaPremaEu, satOznaka,
} from '../formati'
import { intenzitetSada, satEuZaPoredjenje } from '../mojDanKartice'
import { najcistijiPeriod } from '../najcistijiSati'
import GrafikDana, { LegendaProslosti } from './GrafikDana'
import Izvori from './Izvori'
import KakoRacunamo from './KakoRacunamo'
import { CipEu } from './OcjenaEu'
import { VelikaBrojka } from './Uzivo'

const JEDINICA = 'g CO₂/kWh'
// Boje podataka (D1): zeleno = čisti sati, crveno = najprljaviji, tamno sivo = ostali; tirkizna je samo za interfejs
const BOJA_ZELENI = '--podatak-bolje'
const BOJA_PRLJAVI = '--podatak-losije'
const BOJA_OSTALI = '--sati-ostali'
// Prošli sati „Danas": prigušeni; zelena i crvena samo za sate koji tek dolaze
const BOJA_PROSLI = '--sati-prosli'

// Jedan sat kao "15–16 h" (danas) ili "juče 23–24 h"
function satNaziv(iso, zona) {
  const kraj = new Date(new Date(iso).getTime() + 3600 * 1000).toISOString()
  const dan = nazivDana(iso, zona)
  return `${dan === 'danas' ? '' : `${dan} `}${intervalSati(iso, kraj, zona)}`
}

// Država bez struje uživo: postojeća napomena zašto nema podataka (iznad kartice Vazduh)
export function NapomenaBezStruje({ podaci }) {
  return (
    <div className="napomena-info napomena-bez-struje" role="note">
      <Zap size={16} strokeWidth={2} aria-hidden="true" />
      <span><strong>Struja: nema podataka</strong> – {podaci.struja.napomena}</span>
      <Izvori samoIkona naslovProzora="Struja: izvori i napomene" oznaka="Izvori i napomene o struji">
        <p>{podaci.struja.napomena} Vazduh za izabrani grad i dalje radi (ne zavisi od podataka o struji).</p>
        <p>Izvor podataka o struji za ostale države: {podaci.struja.izvor}.</p>
      </Izvori>
    </div>
  )
}

// Istaknuta kartica: sljedeći najčistiji period od sadašnjeg sata (period koji je prošao se ne prikazuje),
// za karticu „Sjutra" cijeli sjutrašnji dan; rečenica o najprljavijim satima je za isti dan
function NajcistijiSati({ struja, satiDana, prviDan, tekuci, zona }) {
  // „Sada" = tekući sat po vremenu servera (isto kao istaknuti stubić na grafiku)
  const sada = tekuci ? Date.parse(tekuci.vrijeme) : Date.now()
  const od = prviDan ? sada : Date.parse(satiDana[0].vrijeme)
  const r = najcistijiPeriod({ sati: struja.prognoza, sada, od, zona })

  if (r.vrsta === 'nema_procjene') {
    return <p className="istaknuto mali-tekst">Za naredne sate još nema procjene; podaci se osvježavaju jednom na sat.</p>
  }
  if (r.vrsta === 'bez_razlike') {
    const dan = r.dan.charAt(0).toUpperCase() + r.dan.slice(1)
    return <p className="istaknuto istaknuto-zeleno mali-tekst">{dan} nema velike razlike između sati.</p>
  }
  if (r.vrsta === 'prosli') {
    return (
      <p className="istaknuto mali-tekst">
        Najčistiji sati danas ({r.prosli}) su prošli.{' '}
        {r.imaKasnije ? 'Do kraja procjene nema izdvojenih čistijih sati.' : 'Za sjutra još nema procjene.'}
      </p>
    )
  }
  return (
    <div className="istaknuto istaknuto-zeleno najcistije">
      <Leaf size={20} strokeWidth={2} aria-hidden="true" className="najcistije-ikona" />
      <div>
        <div className="najcistije-naslov">
          Najčistija struja: <b className="tekst-bolje">{r.glavno}</b>
          {r.zatim.length > 0 && <span className="sporedno"> · zatim {r.zatim.join(', ')}</span>}
        </div>
        {r.recenica && <div className="sporedno">{r.recenica}</div>}
      </div>
    </div>
  )
}

// Kartica „Struja sada" (samo za državu sa strujom uživo; inače se prikazuje Vazduh sa NapomenaBezStruje)
export function PanelStruja({ podaci }) {
  const { struja, vremenska_zona: zona, azurirano } = podaci
  const dani = useMemo(() => [...new Set(struja.prognoza.map((s) => danZa(s.vrijeme, zona)))], [struja, zona])
  const [izabraniDan, setIzabraniDan] = useState(0)
  const dan = dani[Math.min(izabraniDan, dani.length - 1)]

  const sat = struja.sada
  const eu = struja.prosjek_eu
  // Udio OIE je iz posljednjeg izmjerenog sata, pa se poredi sa prosjekom EU iz tog istog sata
  const euOie = struja.prosjek_eu_izmjereni ?? eu
  const sadaVrijednost = intenzitetSada(struja)
  // Tekući sat (po vremenu servera): prvi sat procjene koji još nije prošao
  const tekuci = struja.prognoza.find((s) => !s.proslo)
  const satPrikaza = struja.stariji_podatak && tekuci ? tekuci.vrijeme : sat.vrijeme
  const kadaPrikaz = struja.stariji_podatak ? `sada, ${satNaziv(satPrikaza, zona)}` : satNaziv(satPrikaza, zona)
  const razlikaEu = eu ? ((sadaVrijednost - eu.intenzitet) / Math.abs(eu.intenzitet)) * 100 : null
  // Sat prosjeka EU uz procenat kad „sada" i prosjek EU nisu iz istog sata (npr. „sada" je procjena)
  const satEu = satEuZaPoredjenje(struja, zona)
  const satiDana = struja.prognoza.filter((s) => danZa(s.vrijeme, zona) === dan)
  const zaGrafik = satiDana.map((s) => ({
    vrijeme: s.vrijeme,
    vrijednost: s.intenzitet,
    boja: s.proslo ? BOJA_PROSLI : s.zeleni ? BOJA_ZELENI : s.prljavi ? BOJA_PRLJAVI : BOJA_OSTALI,
    proslo: s.proslo,
    tekuci: s === tekuci,
    dodatno: [
      s.proslo ? null : s.zeleni ? 'najčistiji sat' : s.prljavi ? 'najprljaviji sati' : null,
      s.izmjereno !== null ? `izmjereno: ${formatirajBroj(s.izmjereno, JEDINICA)}` : 'procjena',
    ].filter(Boolean).join(' · '),
  }))

  return (
    <div className="panel-md panel-md-struja">
      <div className="md-kolona">
        <div className="md-mjesto">
          <span className="sporedno">{podaci.drzava.naziv} · {kadaPrikaz}</span>
          {struja.stariji_podatak && <span className="oznaka-procjena">procjena</span>}
        </div>

        {/* Velika vrijednost i čip prema prosjeku EU (manje CO₂ je bolje) */}
        <div className="glavna-brojka">
          <div className="sporedno">Ugljenični intenzitet struje</div>
          <div className="sporedno md-objasnjenje">
            <span aria-hidden="true">•</span>
            <span>koliko grama CO₂ nastane za 1 kWh struje</span>
          </div>
          <div className="brojka-red">
            <VelikaBrojka key={`${podaci.drzava.iso3}-${sadaVrijednost}`} vrijednost={sadaVrijednost} jedinica={JEDINICA} />
          </div>
          <div className="md-cip-red">
            <CipEu razlikaPosto={razlikaEu} ocjena={eu ? ocjenaPremaEu(sadaVrijednost, eu.intenzitet, false) : null} satEu={satEu} />
            {/* Prosjek EU; kad nije iz istog sata, njegov sat je već u čipu („(EU 23–24 h)") */}
            {eu && (
              <span className="sporedno" title={`prosjek EU (${datumISat(eu.vrijeme, zona)}): ${formatirajBroj(eu.intenzitet, JEDINICA)}`}>
                EU: {formatirajBroj(eu.intenzitet, '', 0)}
              </span>
            )}
          </div>
        </div>

        {satiDana.length > 0 && (
          <NajcistijiSati struja={struja} satiDana={satiDana} prviDan={dan === dani[0]} tekuci={tekuci} zona={zona} />
        )}

        {/* Dvije male pločice: udio OIE (sa EU) i posljednji izmjereni sat */}
        <div className="podkartice">
          <div className="podkartica">
            <small>Obnovljivi izvori</small>
            <b>{formatirajBroj(sat.udio_oie, '%')}</b>
            {/* Udio OIE je izmjeren, ne procjena: uvijek stvarni datum i sat (ne „juče", koje posle ponoći nije tačno) */}
            <small>izmjereno {datumISat(sat.vrijeme, zona)}</small>
            {euOie && (
              <small title={`prosjek EU (${nazivDana(euOie.vrijeme, zona)} ${satNaziv(euOie.vrijeme, zona)}): ${formatirajBroj(euOie.udio_oie, '%')}`}>
                EU{euOie.isti_sat ? '' : ` (${satNaziv(euOie.vrijeme, zona)})`}: {formatirajBroj(euOie.udio_oie, '%')}
              </small>
            )}
          </div>
          <div className="podkartica">
            <small>Posljednji izmjereni sat</small>
            <b>{datumISat(sat.vrijeme, zona)}</b>
            {struja.stariji_podatak && <small>stariji podatak</small>}
          </div>
        </div>

        {/* Svi izvori, metode i ograničenja: ništa se ne briše, samo se otvara na klik */}
        <KakoRacunamo>
          <p>
            <b>Zašto procjena?</b>{' '}
            {struja.stariji_podatak
              ? <>Posljednji potpuni podaci su od {kadaJe(sat.vrijeme, zona)}. {struja.napomena_starijeg_podatka} Sate koji fale procjenjujemo. </>
              : <>Sati koji još nisu izmjereni su procjena. </>}
            {struja.pretpostavka}
          </p>
          <p>
            <b>Ugljenični intenzitet:</b> proizvodnja po izvorima × emisioni faktor izvora, podijeljeno ukupnom proizvodnjom.
            Najčistiji i najprljaviji sati se biraju iz satnih vrijednosti izabranog dana.
          </p>
          {eu && (
            <p>
              <b>Prosjek EU:</b> {formatirajBroj(eu.intenzitet, JEDINICA)}, OIE {formatirajBroj(eu.udio_oie, '%')}; {nazivDana(eu.vrijeme, zona)}{' '}
              {intervalSata(eu.vrijeme, zona)}, izmjereno ({eu.broj_drzava} od 27 članica sa podacima za taj sat, ponderisano proizvodnjom).
              {eu.isti_sat ? ' Isti sat kao vrijednost države.' : ' Za sat vrijednosti države prosjek EU još ne postoji, pa je uzet najbliži raspoloživi.'}
            </p>
          )}
          {euOie && euOie.vrijeme !== eu?.vrijeme && (
            <p>
              <b>Obnovljivi izvori naspram EU:</b> udio OIE je iz posljednjeg izmjerenog sata ({nazivDana(sat.vrijeme, zona)}{' '}
              {intervalSata(sat.vrijeme, zona)}), pa se poredi sa prosjekom EU iz {euOie.isti_sat ? 'istog sata' : `najbližeg raspoloživog sata (${nazivDana(euOie.vrijeme, zona)} ${intervalSata(euOie.vrijeme, zona)})`}: {formatirajBroj(euOie.udio_oie, '%')}.
            </p>
          )}
          <p>
            <b>Izvori:</b> {struja.izvor}.
            {(struja.preuzeto ?? azurirano.struja) && <> Preuzeto {kadaJe(struja.preuzeto ?? azurirano.struja, zona)} (lokalno vrijeme).</>}
          </p>
          <p><b>Ograničenja:</b> {struja.napomena}</p>
        </KakoRacunamo>
      </div>

      <section className="md-kolona grafik-blok md-grafik">
        <div className="grafik-blok-vrh">
          <h3>Po satu (lokalno vrijeme) · {JEDINICA}</h3>
          {dani.length > 1 && (
            <div className="segmenti segmenti-mali" role="group" aria-label="Dan">
              {dani.map((d, i) => (
                <button key={d} type="button" className={d === dan ? 'aktivno' : ''} aria-pressed={d === dan}
                  onClick={() => setIzabraniDan(i)}>
                  {i === 0 ? 'Danas' : 'Sjutra'}
                </button>
              ))}
            </div>
          )}
        </div>
        <GrafikDana key={dan} sati={zaGrafik} zona={zona} jedinica={JEDINICA} naziv="Intenzitet" osaY={{ beginAtZero: true }} />
        <div className="legenda-grafika">
          <span><span className="tacka-legende" style={{ '--boja': `var(${BOJA_ZELENI})` }} />najčistiji sati</span>
          <span><span className="tacka-legende" style={{ '--boja': `var(${BOJA_PRLJAVI})` }} />najprljaviji sati</span>
          <span><span className="tacka-legende" style={{ '--boja': `var(${BOJA_OSTALI})` }} />ostali</span>
          <LegendaProslosti bojaStubica={satiDana.some((s) => s.proslo) ? BOJA_PROSLI : null} />
        </div>
        {struja.napomena_sjutra && <p className="napomena-info mali-tekst">{struja.napomena_sjutra}</p>}
      </section>
    </div>
  )
}

// Traka za jedan red utičnice; širina u odnosu na najveću vrijednost
function RedUticnice({ naziv, grami, najvise, boja, oznaka }) {
  if (grami === null || grami === undefined) return null
  return (
    <li>
      <div className="miks-vrh">
        <span><b>{naziv}</b>{oznaka && <span className="sporedno"> · {oznaka}</span>}</span>
        <b>{formatirajBroj(grami, 'g')}</b>
      </div>
      <div className="miks-traka">
        <span style={{ width: `${Math.max(2, (grami / najvise) * 100)}%`, background: `var(${boja})` }} />
      </div>
    </li>
  )
}

// Kartica „Kad uključiti" (ranije „Tvoja utičnica")
export function PanelUticnica({ podaci }) {
  const { struja, vremenska_zona: zona } = podaci
  const [kod, setKod] = useState(null)
  const uredjaji = struja.uticnica
  const u = uredjaji.find((x) => x.kod === kod) ?? uredjaji[0]

  if (!u || u.co2_sada_g === null) {
    return (
      <div className="nema-podataka-blok">
        <div className="nema-podatka">nema podatka</div>
        <p className="sporedno">Bez podataka o struji za ovu državu ne može se izračunati CO₂ uređaja.</p>
      </div>
    )
  }

  const zeleni = struja.najzeleniji_sat
  const prljavi = struja.najprljaviji_sat
  const najvise = Math.max(...[u.co2_sada_g, u.co2_najzeleniji_g, u.co2_najprljaviji_g, u.co2_prosjek_eu_g].filter((x) => x != null))
  const sadaJeNajbolje = u.usteda_g !== null && u.usteda_g <= 0
  // Tekući sat (po vremenu servera): prvi sat procjene koji još nije prošao
  const tekuci = struja.prognoza.find((s) => !s.proslo)
  const tekuciKraj = tekuci && new Date(new Date(tekuci.vrijeme).getTime() + 3600 * 1000).toISOString()
  // Tekući sat je zeleni: čekanje ne donosi mnogo, ali razlika u toku dana postoji (ne pisati „nema razlike")
  const sadaJeZeleni = tekuci?.zeleni ?? false
  // Koliko je procenata manje CO₂ u najzelenijem satu (uz grame, da se vidi i veličina razlike)
  const ustedaPosto = u.usteda_g && u.co2_sada_g ? Math.round((u.usteda_g / u.co2_sada_g) * 100) : null

  return (
    <div className="panel-md panel-md-uticnica">
      {/* Uvodna rečenica: na desktopu na vrhu desne kolone (iznad traka, gdje ima mjesta, pa se panel ne
          produžava), na telefonu prva, iznad izbora uređaja */}
      <p className="md-uvod-uticnice">Isti uređaj, ista struja, manje CO₂: samo ga uključi u čistijem satu.</p>
      <div className="md-kolona">
        <span className="sporedno">Koliko CO₂ nastane za struju jednog uređaja</span>
        <label className="polje">
          <span>Uređaj</span>
          <select value={u.kod} onChange={(e) => setKod(e.target.value)}>
            {uredjaji.map((x) => <option key={x.kod} value={x.kod}>{x.naziv}</option>)}
          </select>
        </label>
        <p className="sporedno mali-tekst">{u.opis}: {formatirajBroj(u.potrosnja_kwh, 'kWh')}</p>

        <div className="istaknuto istaknuto-zeleno usteda usteda-velika">
          <span className="oznaka-procjena">procjena</span>
          <span className="usteda-tekst">
            {sadaJeNajbolje
              ? 'Sada je najčistiji sat do kraja dana: dobro vrijeme za uključivanje.'
              : sadaJeZeleni && struja.mala_razlika
                ? 'Sada je zeleni sat: dobro vrijeme za uključivanje. Kasnije struja nije bitno čistija (razlika manja od 10 %).'
                : struja.mala_razlika
                  ? struja.napomena_razlike
                  : <>Ako sačekaš {kadaSat(zeleni.vrijeme, zona).replace(/^u /, 'do ')}, uštedićeš <b className="tekst-bolje">{formatirajBroj(u.usteda_g, 'g')} CO₂</b>{ustedaPosto !== null && <> ({ustedaPosto} % manje)</>}.</>}
          </span>
        </div>
        {struja.objasnjenje_razlike && <p className="sporedno mali-tekst">{struja.objasnjenje_razlike}</p>}
        {struja.napomena_cijene && <p className="izvor">{struja.napomena_cijene}</p>}

        <KakoRacunamo>
          <p>
            <b>Formula:</b> CO₂ = potrošnja uređaja × ugljenični intenzitet struje u tom satu (iz kartice „Struja sada").
            Ušteda = CO₂ sada − CO₂ u najzelenijem satu (0 ako je sada najbolje).
          </p>
          <p>
            <b>Period:</b> isti kao kartica „Kad uključiti": ostatak današnjeg dana dok ima najčistijih sati, inače
            sjutrašnji dan. Najprljaviji sat je iz istog dana (i sati koji su prošli).
          </p>
          <p>
            <b>„Razlika je mala":</b> kad je najzeleniji sat manje od 10 % čistiji od sadašnjeg, ne savjetujemo čekanje,
            jer je to reda veličine greške naše procjene (medijana greške po državi oko 8 %).
          </p>
          {struja.objasnjenje_razlike && (
            <p>
              <b>Zašto su neki sati prljaviji:</b> iz izmjerene proizvodnje po izvorima (ENTSO-E) u istim satima u danu,
              zbir posljednjih 7 dana. Rečenica se prikazuje samo kad se udio glavnog izvora razlikuje bar 10 procentnih
              poena.
            </p>
          )}
          <p>
            <b>Potrošnja:</b> {u.izvor}
            {u.link && <> (<a href={u.link} target="_blank" rel="noreferrer">izvor</a>)</>}.
          </p>
        </KakoRacunamo>
      </div>

      <ul className="miks uticnica md-trake" key={u.kod}>
        <RedUticnice naziv="Sada" oznaka={struja.intenzitet_sada_je_procjena && tekuci ? `procjena za ${intervalSati(tekuci.vrijeme, tekuciKraj, zona)}` : null}
          grami={u.co2_sada_g} najvise={najvise} boja="--text-muted" />
        {zeleni && <RedUticnice naziv="Najzeleniji sat" oznaka={kadaSat(zeleni.vrijeme, zona)}
          grami={u.co2_najzeleniji_g} najvise={najvise} boja={BOJA_ZELENI} />}
        {prljavi && <RedUticnice naziv={`Najprljaviji sat ${nazivDana(prljavi.vrijeme, zona)}`} oznaka={satOznaka(prljavi.vrijeme, zona)}
          grami={u.co2_najprljaviji_g} najvise={najvise} boja={BOJA_PRLJAVI} />}
        <RedUticnice naziv="U prosjeku EU" oznaka={struja.prosjek_eu ? satNaziv(struja.prosjek_eu.vrijeme, zona) : null} grami={u.co2_prosjek_eu_g} najvise={najvise} boja="--serija-1" />
      </ul>
    </div>
  )
}
