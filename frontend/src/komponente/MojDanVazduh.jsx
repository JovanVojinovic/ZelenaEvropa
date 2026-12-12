// „Moj dan": sadržaj kartice „Vazduh" za izabrani grad (G1: tri kolone preko cijele širine).
// Lijevo evropski indeks (EEA), kategorija, PM2.5 i PM10; sredina savjeti i najbolji vazduh do kraja dana; desno grafik po satu.
// Gradovi sa uparenom stanicom (Crna Gora): ako je mjerenje svježe (najviše 4 h), lijevo se prikazuje mjerenje stanice
// (jedan broj za „sada"; procjena modela je u „Kako računamo?"). Zeleni okvir i kartica prikazuju uobičajeni ritam iz
// mjerenja (tekuća sezona), a grafik desno – isti stubičasti grafik kao za model – stubiće uobičajenog dana (današnje
// mjerenje za sat je u oblačiću). Prekidač iznad grafika („Uobičajen dan | Prognoza modela") mijenja samo grafik;
// izbor se ne pamti (uvijek kreće od uobičajenog dana, i pri promjeni grada). Ostali gradovi i prelazni mjeseci bez
// ritma: najbolji vazduh i grafik iz modela, bez prekidača.
import { useState } from 'react'
import { Clock, Sun, Users } from 'lucide-react'
import { danZa, formatirajBroj, intervalSata, intervalSati, obuhvatNajboljeg, kadaJe, nazivDana } from '../formati'
import { izborGrafikaVazduha, PRIKAZ_MODELA, PRIKAZ_RITMA, prozorRitma, tekstStarosti } from '../mojDanKartice'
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

// Smjer i krajevi skale ispod natpisa „Evropski indeks" (granice iz data/aqi_savjeti.csv, EEA; gornje granice nema)
function ObjasnjenjeIndeksa() {
  return (
    <div className="sporedno md-objasnjenje">
      <span aria-hidden="true">•</span>
      <span>što niže, to bolje: do 20 je dobar vazduh, preko 100 izuzetno loš</span>
    </div>
  )
}

export function PanelVazduh({ podaci }) {
  const { vazduh, vremenska_zona: zona, azurirano, grad } = podaci
  const sada = vazduh.sada
  const st = vazduh.stanica
  const imaModel = Boolean(vazduh.ima_podatke && sada && sada.european_aqi !== null)
  // Izabrani prikaz grafika važi samo za grad u kojem je izabran (drugi grad opet kreće od uobičajenog dana)
  const [izborGrafika, setIzborGrafika] = useState({ grad: null, prikaz: PRIKAZ_RITMA })

  if (!st && !imaModel) {
    return (
      <div className="nema-podataka-blok">
        <div className="nema-podatka">nema podatka</div>
        <p className="sporedno">Podaci o vazduhu za grad {grad.naziv} trenutno nisu dostupni.</p>
        <p className="izvor">Izvor: {vazduh.izvor}.</p>
      </div>
    )
  }

  // Današnji sati po lokalnom vremenu; prošli i tekući sat po vremenu iz podataka (ne po satu uređaja)
  const sadaIso = sada?.vrijeme ?? st.vrijeme
  const danas = danZa(sadaIso, zona)
  const najbolji = vazduh.najbolji_danas
  // Kad se prikazuje mjerenje stanice: samo vremenski prozor najboljeg vazduha, bez indeksa iz modela
  const samoProzor = vazduh.najbolji_samo_prozor
  // Najbolji period pokriva cijeli (ostatak) dana: vazduh je sličan svaki sat, pa se nijedan sat ne ističe
  const obuhvat = obuhvatNajboljeg(najbolji, sada?.vrijeme, zona)
  const uNajboljem = (t) => najbolji && !obuhvat && t >= najbolji.od && t < najbolji.do
  const sati = vazduh.prognoza
    .filter((s) => danZa(s.vrijeme, zona) === danas && s.european_aqi !== null)
    .map((s) => ({
      vrijeme: s.vrijeme,
      vrijednost: Math.round(s.european_aqi),
      boja: BOJE_AQI[s.kategorija],
      proslo: s.vrijeme < sadaIso,
      tekuci: s.vrijeme === sadaIso,
      dodatno: [s.naziv_kategorije, `PM2.5: ${formatirajBroj(s.pm2_5, JEDINICA_PM)}`,
        uNajboljem(s.vrijeme) ? (vazduh.ritam ? 'najbolji do kraja dana po modelu' : 'najbolji vazduh do kraja dana') : null,
      ].filter(Boolean).join(' · '),
    }))
  const savjet = vazduh.savjet
  // Uobičajeni dnevni ritam sa stanice (EEA, tekuća sezona); samo gradovi sa stanicom. Kad postoji, zamjenjuje
  // prozor iz modela u zelenom okviru (i kad kaže „nema velike razlike")
  const ritam = prozorRitma(vazduh.ritam)
  // Grad sa ritmom: isti grafik dana, ali stubići su uobičajen dan (medijana po satu, tekuća sezona); današnje
  // mjerenje stanice za taj sat je u oblačiću. Prošli i tekući sat po vremenu iz podataka (bez modela: sat uređaja).
  const izmjerenoUSatu = new Map((vazduh.mjerenja_danas ?? []).map((m) => [Date.parse(m.vrijeme) - (Date.parse(m.vrijeme) % 3600000), m]))
  const sadaMs = Date.parse(sada?.vrijeme ?? new Date().toISOString())
  const tekuciMs = sadaMs - (sadaMs % 3600000)
  const satiRitma = (vazduh.ritam?.sati ?? []).filter((s) => s.vrijeme).map((s) => {
    const t = Date.parse(s.vrijeme)
    const m = izmjerenoUSatu.get(t)
    return {
      vrijeme: s.vrijeme,
      vrijednost: Math.round(s.european_aqi),
      boja: BOJE_AQI[s.kategorija],
      proslo: t < tekuciMs,
      tekuci: t === tekuciMs,
      dodatno: [s.naziv_kategorije, `PM2.5 obično: ${formatirajBroj(s.medijana_pm2_5, JEDINICA_PM)}`,
        m ? `danas izmjereno: ${Math.round(m.european_aqi)} (PM2.5 ${formatirajBroj(m.pm2_5, JEDINICA_PM)})` : null,
      ].filter(Boolean).join(' · '),
    }
  })
  const { prikaz, prekidac } = izborGrafikaVazduha(ritam !== null && satiRitma.length > 0, sati.length > 0,
    izborGrafika.grad === grad.naziv ? izborGrafika.prikaz : PRIKAZ_RITMA)
  const grafikRitma = prikaz === PRIKAZ_RITMA
  const satiGrafika = grafikRitma ? satiRitma : sati
  // Link ka EEA tabeli preporuka, iz teksta izvora u bazi (data/aqi_savjeti.csv)
  const linkEea = savjet?.izvor.match(/https?:\/\/[^\s)]+/)?.[0]

  return (
    <div className="panel-md panel-md-vazduh">
      <div className="md-kolona">
        {st ? (
          <>
            <div className="glavna-brojka">
              <div className="sporedno">Evropski indeks (iz PM2.5) · mjerenje {kadaJe(st.vrijeme, zona)}</div>
              <ObjasnjenjeIndeksa />
              <div className="vazduh-red">
                <VelikaBrojka key={`${grad.naziv}-st-${st.vrijeme}`} vrijednost={Math.round(st.european_aqi)} jedinica="" decimale={0} />
                {st.kategorija && <OznakaKategorije kategorija={st.kategorija} naziv={st.naziv_kategorije} />}
              </div>
            </div>
            <p className="izvor">{st.izvor}, {tekstStarosti(st.starost_h)}</p>
            <div className="podkartice">
              <div className="podkartica">
                <small>Sitne čestice PM2.5</small>
                <b>{formatirajBroj(st.pm2_5, JEDINICA_PM)}</b>
              </div>
              {st.prosjek_24h_pm2_5 !== null && (
                <div className="podkartica">
                  <small>PM2.5, prosjek 24 h</small>
                  <b>{formatirajBroj(st.prosjek_24h_pm2_5, JEDINICA_PM)}</b>
                </div>
              )}
            </div>
          </>
        ) : (
          <>
            <div className="glavna-brojka">
              <div className="sporedno">Evropski indeks kvaliteta vazduha · {nazivDana(sada.vrijeme, zona)} {intervalSata(sada.vrijeme, zona)}</div>
              <ObjasnjenjeIndeksa />
              <div className="vazduh-red">
                <VelikaBrojka key={`${grad.naziv}-${sada.vrijeme}`} vrijednost={Math.round(sada.european_aqi)} jedinica="" decimale={0} />
                <OznakaKategorije kategorija={sada.kategorija} naziv={sada.naziv_kategorije} />
              </div>
            </div>
            <p className="izvor">
              <span className="oznaka-procjena">procjena</span>modela (CAMS, ~11 km), ne mjerenje stanice; ne prikazuje
              dobro zagađenje u kotlinama
            </p>
            {vazduh.ima_stanicu && (
              <p className="sporedno mali-tekst">Stanica u ovom gradu trenutno nema mjerenje mlađe od 4 h, pa se prikazuje model.</p>
            )}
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
          </>
        )}

        {/* Izvori i metode: ništa se ne briše, samo se otvara na klik */}
        <KakoRacunamo>
          {st && (
            <p>
              <b>Mjerenje stanice:</b> {st.napomena} Stanica {st.stanica} (WAQI {st.stanica_id}): US AQI za PM2.5{' '}
              {formatirajBroj(st.us_aqi_pm2_5)}, preračunato po EPA tabeli iz {st.epa_tabela}. Prosjek 24 h se
              prikazuje kad ima bar 18 od 24 izmjerena sata (sada {st.sati_u_prosjeku}).
            </p>
          )}
          {st && imaModel ? (
            <p>
              <b>Procjena modela za ovaj sat:</b> {Math.round(sada.european_aqi)} ({sada.naziv_kategorije}).{' '}
              {vazduh.napomena}{prekidac ? ' Prognoza modela po satu je na grafiku pod „Prognoza modela".' : ''}
            </p>
          ) : (
            <p><b>{st ? 'Model (grafik i najbolji vazduh):' : 'Zašto procjena?'}</b> {vazduh.napomena}</p>
          )}
          {vazduh.ritam && (
            <p>
              <b>Uobičajeni ritam (zeleni okvir i stubići na grafiku):</b> medijana PM2.5 po satu u danu (lokalno vrijeme),
              iz mjerenja stanice, preračunata u evropski indeks. Najbolji i najgori sati su 3 uzastopna sata sa
              najnižom i najvišom medijanom (traže se u svih 24 sata, i noću); „nema velike razlike" znači da se najbolji
              i najgori sat razlikuju za manje od 10 bodova indeksa. To je uobičajen dan, ne prognoza za danas.{' '}
              {vazduh.ritam.napomena} Izvor: {vazduh.ritam.izvor}.
            </p>
          )}
          <p>
            <b>Indeks i savjet:</b> evropski indeks kvaliteta vazduha (EEA) iz modela, po satu. Indeks je najveći od
            podindeksa pet zagađivača (PM2.5, PM10, NO₂, ozon, SO₂), pa ga ponekad određuje gas, a ne čestice; „najbolji vazduh do kraja dana" je najduži niz
            uzastopnih preostalih sati danas čiji je indeks u prognozi najniži (do 5 iznad najnižeg).
          </p>
          {savjet && (
            <p>
              <b>Savjeti:</b> {savjet.napomena}
              {linkEea && <> (<a href={linkEea} target="_blank" rel="noreferrer">EEA</a>)</>}
            </p>
          )}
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
          {ritam
            ? <Clock size={18} strokeWidth={2} aria-hidden="true" className="najcistije-ikona" />
            : <Sun size={18} strokeWidth={2} aria-hidden="true" className="najcistije-ikona" />}
          <span>
            {ritam
              ? (ritam.bezRazlike
                ? <>{ritam.kada === 'zimi' ? 'Zimi' : 'Ljeti'} obično <b className="tekst-bolje">nema velike razlike</b> između sati.</>
                : <>{ritam.kada === 'zimi' ? 'Zimi' : 'Ljeti'} je vazduh obično najbolji <b className="tekst-bolje">{ritam.najbolji}</b>, a najgori {ritam.najgori}.</>)
              : najbolji && samoProzor
              ? (obuhvat
                ? <>Po prognozi modela vazduh je {obuhvat === 'cijeli_dan' ? 'danas ' : ''}<b className="tekst-bolje">{obuhvat === 'cijeli_dan' ? 'sličan cijeli dan' : 'sličan do kraja dana'}</b>.</>
                : <>Najbolji vazduh do kraja dana: <b className="tekst-bolje">{intervalSati(najbolji.od, najbolji.do, zona)}</b>.</>)
              : najbolji && obuhvat
              ? <>Vazduh je {obuhvat === 'cijeli_dan' ? 'danas ' : ''}<b className="tekst-bolje">{obuhvat === 'cijeli_dan' ? 'sličan cijeli dan' : 'sličan do kraja dana'}</b> (indeks oko {formatirajBroj(Math.round(najbolji.najnizi_aqi))}).</>
              : najbolji
              ? <>Najbolji vazduh do kraja dana: <b className="tekst-bolje">{intervalSati(najbolji.od, najbolji.do, zona)}</b> (indeks oko {formatirajBroj(Math.round(najbolji.najnizi_aqi))}).</>
              : 'Za ostatak dana nema prognoze.'}
          </span>
        </div>
        {ritam
          ? <p className="izvor">Uobičajen dan po mjerenjima stanice, ne prognoza za danas.</p>
          : najbolji && vazduh.napomena_najboljeg && <p className="izvor">{vazduh.napomena_najboljeg}</p>}
      </div>

      {satiGrafika.length > 0 && (
        <section className="md-kolona grafik-blok md-grafik">
          <div className="grafik-blok-vrh">
            <h3>
              {grafikRitma ? `Uobičajen dan ${ritam.kada} · mjerenja stanice`
                : prekidac ? 'Prognoza modela po satu, danas · procjena'
                : st ? 'Indeks po satu po modelu, danas · procjena' : 'Indeks po satu, danas'} · lokalno vrijeme
            </h3>
            {prekidac && (
              <div className="segmenti segmenti-mali" role="group" aria-label="Šta prikazuje grafik vazduha">
                {[[PRIKAZ_RITMA, 'Uobičajen dan'], [PRIKAZ_MODELA, 'Prognoza modela']].map(([p, natpis]) => (
                  <button key={p} type="button" className={p === prikaz ? 'aktivno' : ''} aria-pressed={p === prikaz}
                    onClick={() => setIzborGrafika({ grad: grad.naziv, prikaz: p })}>
                    {natpis}
                  </button>
                ))}
              </div>
            )}
          </div>
          <GrafikDana key={grafikRitma ? `ritam-${grad.naziv}` : `model-${grad.naziv}`} sati={satiGrafika} zona={zona}
            jedinica="EAQI" naziv={grafikRitma ? `Uobičajeno ${ritam.kada}` : 'Indeks'}
            osaY={{ beginAtZero: true, title: { text: 'indeks' } }} />
          {prekidac && !grafikRitma && (
            <p className="izvor">Prognoza modela – može potcijeniti zagađenje u kotlinama.</p>
          )}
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
