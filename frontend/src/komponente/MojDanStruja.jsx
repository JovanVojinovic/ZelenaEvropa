// „Moj dan": blok „Struja" (intenzitet sada, zeleni i najprljaviji sati, grafik po satu) i „Tvoja utičnica"
import { useMemo, useState } from 'react'
import { Leaf, Plug, Zap } from 'lucide-react'
import {
  danZa, formatirajBroj, intervalSata, intervalSati, kadaJe, kadaSat, nazivDana, ocjenaPremaEu, satOznaka,
} from '../formati'
import { najcistijiPeriod } from '../najcistijiSati'
import GrafikDana from './GrafikDana'
import KakoRacunamo from './KakoRacunamo'
import { CipEu } from './OcjenaEu'
import Pojava from './Pojava'
import { VelikaBrojka } from './Uzivo'

const JEDINICA = 'g CO₂/kWh'
// Boje podataka (D1): zeleno = čisti sati, crveno = najprljaviji, tamno sivo = ostali; tirkizna je samo za interfejs
const BOJA_ZELENI = '--podatak-bolje'
const BOJA_PRLJAVI = '--podatak-losije'
const BOJA_OSTALI = '--sati-ostali'

// Jedan sat kao "15–16 h" (danas) ili "juče 23–24 h"
function satNaziv(iso, zona) {
  const kraj = new Date(new Date(iso).getTime() + 3600 * 1000).toISOString()
  const dan = nazivDana(iso, zona)
  return `${dan === 'danas' ? '' : `${dan} `}${intervalSati(iso, kraj, zona)}`
}

function ZaglavljeBloka({ ikona: Ikona, naslov, mjesto, children }) {
  return (
    <div className="blok-zaglavlje">
      <span className="blok-ikona"><Ikona size={18} strokeWidth={2} aria-hidden="true" /></span>
      <div>
        <h2>{naslov}</h2>
        {mjesto && <div className="sporedno blok-mjesto">{mjesto}</div>}
      </div>
      {children}
    </div>
  )
}

function NemaStruje({ podaci }) {
  return (
    <div className="nema-podataka-blok">
      <div className="nema-podatka">nema podatka</div>
      <p>{podaci.struja.napomena}</p>
      <p className="sporedno">Blok „Vazduh" za izabrani grad i dalje radi.</p>
      <p className="izvor">Izvor: {podaci.struja.izvor}.</p>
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

export function BlokStruja({ podaci }) {
  const { struja, vremenska_zona: zona, azurirano } = podaci
  const dani = useMemo(() => [...new Set(struja.prognoza.map((s) => danZa(s.vrijeme, zona)))], [struja, zona])
  const [izabraniDan, setIzabraniDan] = useState(0)
  const dan = dani[Math.min(izabraniDan, dani.length - 1)]

  if (!struja.ima_podatke) {
    return (
      <Pojava className="kartica blok-moj-dan">
        <ZaglavljeBloka ikona={Zap} naslov="Struja" mjesto={podaci.drzava.naziv} />
        <NemaStruje podaci={podaci} />
      </Pojava>
    )
  }

  const sat = struja.sada
  const eu = struja.prosjek_eu
  // „Sada": izmjereni posljednji sat; ako država kasni, procjena za tekući sat
  const sadaVrijednost = struja.kasni ? struja.intenzitet_sada : sat.intenzitet
  // Tekući sat (po vremenu servera): prvi sat procjene koji još nije prošao
  const tekuci = struja.prognoza.find((s) => !s.proslo)
  const satPrikaza = struja.kasni && tekuci ? tekuci.vrijeme : sat.vrijeme
  const kadaPrikaz = struja.kasni ? `sada, ${satNaziv(satPrikaza, zona)}` : satNaziv(satPrikaza, zona)
  const razlikaEu = eu ? ((sadaVrijednost - eu.intenzitet) / Math.abs(eu.intenzitet)) * 100 : null
  const satiDana = struja.prognoza.filter((s) => danZa(s.vrijeme, zona) === dan)
  const zaGrafik = satiDana.map((s) => ({
    vrijeme: s.vrijeme,
    vrijednost: s.intenzitet,
    boja: s.zeleni ? BOJA_ZELENI : s.prljavi ? BOJA_PRLJAVI : BOJA_OSTALI,
    proslo: s.proslo,
    tekuci: s === tekuci,
    dodatno: [
      s.zeleni ? 'najčistiji sat' : s.prljavi ? 'najprljaviji sati' : null,
      s.izmjereno !== null ? `izmjereno: ${formatirajBroj(s.izmjereno, JEDINICA)}` : 'procjena',
    ].filter(Boolean).join(' · '),
  }))

  return (
    <Pojava className="kartica blok-moj-dan">
      <ZaglavljeBloka ikona={Zap} naslov="Struja" mjesto={`${podaci.drzava.naziv} · ${kadaPrikaz}`}>
        {struja.kasni && <span className="oznaka-procjena zaglavlje-desno">procjena</span>}
      </ZaglavljeBloka>

      {/* Velika vrijednost i čip prema prosjeku EU (manje CO₂ je bolje) */}
      <div className="glavna-brojka">
        <div className="sporedno">Ugljenični intenzitet struje</div>
        <div className="brojka-red">
          <VelikaBrojka key={`${podaci.drzava.iso3}-${sadaVrijednost}`} vrijednost={sadaVrijednost} jedinica={JEDINICA} />
          <div className="brojka-strana">
            <CipEu razlikaPosto={razlikaEu} ocjena={eu ? ocjenaPremaEu(sadaVrijednost, eu.intenzitet, false) : null} />
            {eu && <span className="sporedno">prosjek EU: {formatirajBroj(eu.intenzitet, JEDINICA)}</span>}
          </div>
        </div>
      </div>

      {satiDana.length > 0 && (
        <NajcistijiSati struja={struja} satiDana={satiDana} prviDan={dan === dani[0]} tekuci={tekuci} zona={zona} />
      )}

      <section className="grafik-blok">
        <div className="grafik-blok-vrh">
          <h3>Po satu (lokalno vrijeme)</h3>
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
          <span className="sporedno">blijeđe = sati koji su prošli</span>
        </div>
        {struja.napomena_sjutra && <p className="napomena-info mali-tekst">{struja.napomena_sjutra}</p>}
      </section>

      {/* Dvije male pločice: udio OIE (sa EU) i posljednji izmjereni sat */}
      <div className="podkartice">
        <div className="podkartica">
          <small>Obnovljivi izvori</small>
          <b>{formatirajBroj(sat.udio_oie, '%')}</b>
          {eu && <small>EU: {formatirajBroj(eu.udio_oie, '%')}</small>}
        </div>
        <div className="podkartica">
          <small>Posljednji izmjereni sat</small>
          <b>{nazivDana(sat.vrijeme, zona)} {intervalSati(sat.vrijeme, new Date(new Date(sat.vrijeme).getTime() + 3600 * 1000).toISOString(), zona)}</b>
          {struja.kasni && <small>ENTSO-E kasni</small>}
        </div>
      </div>

      {/* Svi izvori, metode i ograničenja: ništa se ne briše, samo se otvara na klik */}
      <KakoRacunamo>
        <p>
          <b>Zašto procjena?</b>{' '}
          {struja.kasni
            ? <>Posljednji potpuni podaci su od {kadaJe(sat.vrijeme, zona)}. {struja.napomena_kasnjenja} Sate koji fale procjenjujemo. </>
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
          </p>
        )}
        <p>
          <b>Izvori:</b> {struja.izvor}.
          {azurirano.struja && <> Preuzeto {kadaJe(azurirano.struja, zona)} (lokalno vrijeme).</>}
        </p>
        <p><b>Ograničenja:</b> {struja.napomena}</p>
      </KakoRacunamo>
    </Pojava>
  )
}

// Traka za jedan red utičnice; širina u odnosu na najveću vrijednost
function RedUticnice({ naziv, grami, najvise, boja, oznaka }) {
  if (grami === null || grami === undefined) return null
  return (
    <li>
      <div className="miks-vrh">
        <span>{naziv}{oznaka && <span className="sporedno"> · {oznaka}</span>}</span>
        <b>{formatirajBroj(grami, 'g')}</b>
      </div>
      <div className="miks-traka">
        <span style={{ width: `${Math.max(2, (grami / najvise) * 100)}%`, background: `var(${boja})` }} />
      </div>
    </li>
  )
}

export function BlokUticnica({ podaci }) {
  const { struja, vremenska_zona: zona } = podaci
  const [kod, setKod] = useState(null)
  const uredjaji = struja.uticnica
  const u = uredjaji.find((x) => x.kod === kod) ?? uredjaji[0]

  if (!struja.ima_podatke || !u || u.co2_sada_g === null) {
    return (
      <Pojava red={1} className="kartica blok-moj-dan">
        <ZaglavljeBloka ikona={Plug} naslov="Tvoja utičnica" />
        <div className="nema-podataka-blok">
          <div className="nema-podatka">nema podatka</div>
          <p className="sporedno">Bez podataka o struji za ovu državu ne može se izračunati CO₂ uređaja.</p>
        </div>
      </Pojava>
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

  return (
    <Pojava red={1} className="kartica blok-moj-dan">
      <ZaglavljeBloka ikona={Plug} naslov="Tvoja utičnica" mjesto="Koliko CO₂ nastane za struju jednog uređaja" />
      <label className="polje">
        <span>Uređaj</span>
        <select value={u.kod} onChange={(e) => setKod(e.target.value)}>
          {uredjaji.map((x) => <option key={x.kod} value={x.kod}>{x.naziv}</option>)}
        </select>
      </label>
      <p className="sporedno mali-tekst">{u.opis}: {formatirajBroj(u.potrosnja_kwh, 'kWh')}</p>

      <ul className="miks uticnica" key={u.kod}>
        <RedUticnice naziv="Sada" oznaka={struja.intenzitet_sada_je_procjena && tekuci ? `procjena za ${intervalSati(tekuci.vrijeme, tekuciKraj, zona)}` : null}
          grami={u.co2_sada_g} najvise={najvise} boja="--text-muted" />
        {zeleni && <RedUticnice naziv="Najzeleniji sat" oznaka={kadaSat(zeleni.vrijeme, zona)}
          grami={u.co2_najzeleniji_g} najvise={najvise} boja={BOJA_ZELENI} />}
        {prljavi && <RedUticnice naziv="Najprljaviji sat danas" oznaka={satOznaka(prljavi.vrijeme, zona)}
          grami={u.co2_najprljaviji_g} najvise={najvise} boja={BOJA_PRLJAVI} />}
        <RedUticnice naziv="U prosjeku EU" oznaka={struja.prosjek_eu ? satNaziv(struja.prosjek_eu.vrijeme, zona) : null} grami={u.co2_prosjek_eu_g} najvise={najvise} boja="--serija-1" />
      </ul>

      <div className="istaknuto istaknuto-zeleno usteda">
        <Leaf size={18} strokeWidth={2} aria-hidden="true" />
        <span>
          <span className="oznaka-procjena">procjena</span>
          {sadaJeNajbolje
            ? 'Sada je najčistiji sat do kraja procjene: dobro vrijeme za uključivanje.'
            : sadaJeZeleni && struja.mala_razlika
              ? 'Sada je zeleni sat: dobro vrijeme za uključivanje; čekanjem se ne bi mnogo uštedjelo.'
              : struja.mala_razlika
                ? struja.napomena_razlike
                : <>Ako sačekaš {kadaSat(zeleni.vrijeme, zona).replace(/^u /, 'do ')}, uštedićeš <b>{formatirajBroj(u.usteda_g, 'g')}</b> CO₂.</>}
        </span>
      </div>

      <KakoRacunamo>
        <p>
          <b>Formula:</b> CO₂ = potrošnja uređaja × ugljenični intenzitet struje u tom satu (iz bloka „Struja").
          Ušteda = CO₂ sada − CO₂ u najzelenijem satu do kraja procjene (0 ako je sada najbolje).
        </p>
        <p>
          <b>Potrošnja:</b> {u.izvor}
          {u.link && <> (<a href={u.link} target="_blank" rel="noreferrer">izvor</a>)</>}.
        </p>
      </KakoRacunamo>
    </Pojava>
  )
}
