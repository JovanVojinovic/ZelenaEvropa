// „Moj dan": sadržaj kartice „Vazduh" za izabrani grad (G1: tri kolone preko cijele širine).
// Lijevo evropski indeks (EEA), kategorija, PM2.5 i PM10; sredina savjeti i najbolji vazduh do kraja dana; desno grafik po satu.
import { Sun, Users } from 'lucide-react'
import { danZa, formatirajBroj, intervalSata, intervalSati, obuhvatNajboljeg, kadaJe, nazivDana } from '../formati'
import { BOJE_AQI, tekstGlavnogZagadjivaca } from '../tekstovi'
import GrafikDana, { LegendaProslosti } from './GrafikDana'
import KakoRacunamo from './KakoRacunamo'
import { VelikaBrojka } from './Uzivo'

const JEDINICA_PM = 'µg/m³'

export function OznakaKategorije({ kategorija, naziv }) {
  return (
    <span className="oznaka oznaka-aqi" style={{ '--boja-aqi': `var(${BOJE_AQI[kategorija]})` }}>
      <span className="kruzic" aria-hidden="true" /> {naziv}
    </span>
  )
}

export function PanelVazduh({ podaci }) {
  const { vazduh, vremenska_zona: zona, azurirano, grad } = podaci
  const sada = vazduh.sada

  if (!vazduh.ima_podatke || !sada || sada.european_aqi === null) {
    return (
      <div className="nema-podataka-blok">
        <div className="nema-podatka">nema podatka</div>
        <p className="sporedno">Podaci o vazduhu za grad {grad.naziv} trenutno nisu dostupni.</p>
        <p className="izvor">Izvor: {vazduh.izvor}.</p>
      </div>
    )
  }

  // Današnji sati po lokalnom vremenu; prošli i tekući sat po vremenu iz podataka (ne po satu uređaja)
  const danas = danZa(sada.vrijeme, zona)
  const najbolji = vazduh.najbolji_danas
  // Najbolji period pokriva cijeli (ostatak) dana: vazduh je sličan svaki sat, pa se nijedan sat ne ističe
  const obuhvat = obuhvatNajboljeg(najbolji, sada.vrijeme, zona)
  const uNajboljem = (t) => najbolji && !obuhvat && t >= najbolji.od && t < najbolji.do
  const sati = vazduh.prognoza
    .filter((s) => danZa(s.vrijeme, zona) === danas && s.european_aqi !== null)
    .map((s) => ({
      vrijeme: s.vrijeme,
      vrijednost: Math.round(s.european_aqi),
      boja: BOJE_AQI[s.kategorija],
      proslo: s.vrijeme < sada.vrijeme,
      tekuci: s.vrijeme === sada.vrijeme,
      dodatno: [s.naziv_kategorije, `PM2.5: ${formatirajBroj(s.pm2_5, JEDINICA_PM)}`,
        uNajboljem(s.vrijeme) ? 'najbolji vazduh do kraja dana' : null].filter(Boolean).join(' · '),
    }))
  const savjet = vazduh.savjet
  // Link ka EEA tabeli preporuka, iz teksta izvora u bazi (data/aqi_savjeti.csv)
  const linkEea = savjet?.izvor.match(/https?:\/\/[^\s)]+/)?.[0]

  return (
    <div className="panel-md panel-md-vazduh">
      <div className="md-kolona">
        <div className="glavna-brojka">
          <div className="sporedno">Evropski indeks kvaliteta vazduha · {nazivDana(sada.vrijeme, zona)} {intervalSata(sada.vrijeme, zona)}</div>
          <div className="vazduh-red">
            <VelikaBrojka key={`${grad.naziv}-${sada.vrijeme}`} vrijednost={Math.round(sada.european_aqi)} jedinica="" decimale={0} />
            <OznakaKategorije kategorija={sada.kategorija} naziv={sada.naziv_kategorije} />
          </div>
        </div>
        <p className="izvor"><span className="oznaka-procjena">procjena</span>modela (CAMS, ~11 km), ne mjerenje stanice</p>
        {tekstGlavnogZagadjivaca(sada.glavni_zagadjivac) && (
          <p className="sporedno mali-tekst">{tekstGlavnogZagadjivaca(sada.glavni_zagadjivac)}</p>
        )}
        <div className="podkartice">
          <div className="podkartica">
            <small>Sitne čestice PM2.5</small>
            <b>{formatirajBroj(sada.pm2_5, JEDINICA_PM)}</b>
          </div>
          <div className="podkartica">
            <small>PM10</small>
            <b>{formatirajBroj(sada.pm10, JEDINICA_PM)}</b>
          </div>
        </div>

        {/* Izvori i metode: ništa se ne briše, samo se otvara na klik */}
        <KakoRacunamo>
          <p><b>Zašto procjena?</b> {vazduh.napomena}</p>
          <p>
            <b>Indeks i savjet:</b> evropski indeks kvaliteta vazduha (EEA) iz modela, po satu. Indeks je najveći od
            podindeksa pet zagađivača (PM2.5, PM10, NO₂, ozon, SO₂), pa ga ponekad određuje gas, a ne čestice; „najbolji vazduh do kraja dana" je najduži niz
            uzastopnih preostalih sati danas čiji je indeks u prognozi najniži (do 5 iznad najnižeg).
          </p>
          <p>
            <b>Izvor:</b> {vazduh.izvor}.
            {azurirano.vazduh && <> Preuzeto {kadaJe(azurirano.vazduh, zona)} (lokalno vrijeme).</>}
          </p>
        </KakoRacunamo>
      </div>

      <div className="md-kolona">
        {savjet && (
          <>
            <div className="savjet-red savjet-kutija">
              <Users size={16} strokeWidth={2} aria-hidden="true" />
              <div><b>Opšta populacija:</b> {savjet.opsta_populacija}</div>
            </div>
            <div className="savjet-red savjet-kutija">
              <Users size={16} strokeWidth={2} aria-hidden="true" />
              <div>
                <b>Osjetljive grupe:</b> {savjet.osjetljive_grupe}
                <div className="sporedno mali-tekst">Osjetljive grupe (po EEA): {savjet.osjetljive_grupe_su}.</div>
              </div>
            </div>
          </>
        )}
        <div className="istaknuto istaknuto-zeleno usteda">
          <Sun size={18} strokeWidth={2} aria-hidden="true" className="najcistije-ikona" />
          <span>
            {najbolji && obuhvat
              ? <>Vazduh je {obuhvat === 'cijeli_dan' ? 'danas ' : ''}<b className="tekst-bolje">{obuhvat === 'cijeli_dan' ? 'sličan cijeli dan' : 'sličan do kraja dana'}</b> (indeks oko {formatirajBroj(Math.round(najbolji.najnizi_aqi))}).</>
              : najbolji
              ? <>Najbolji vazduh do kraja dana: <b className="tekst-bolje">{intervalSati(najbolji.od, najbolji.do, zona)}</b> (indeks oko {formatirajBroj(Math.round(najbolji.najnizi_aqi))}).</>
              : 'Za ostatak dana nema prognoze.'}
          </span>
        </div>
        {savjet && (
          <p className="izvor">
            {savjet.napomena}
            {linkEea && <> (<a href={linkEea} target="_blank" rel="noreferrer">EEA</a>)</>}
          </p>
        )}
      </div>

      {sati.length > 0 && (
        <section className="md-kolona grafik-blok md-grafik">
          <h3>Indeks po satu, danas (lokalno vrijeme)</h3>
          <GrafikDana sati={sati} zona={zona} jedinica="EAQI" naziv="Indeks" osaY={{ beginAtZero: true, title: { display: false } }} />
          <div className="legenda-grafika">
            {podaci.kategorije.map((k) => (
              <span key={k.kategorija}>
                <span className="tacka-legende" style={{ '--boja': `var(${BOJE_AQI[k.kategorija]})` }} />{k.naziv}
              </span>
            ))}
            <LegendaProslosti />
          </div>
        </section>
      )}
    </div>
  )
}
