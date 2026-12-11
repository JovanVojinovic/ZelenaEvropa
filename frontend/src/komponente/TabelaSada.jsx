import { OZNAKA_ZONE_MAPE, ZONA_MAPE, decimaleZaKolonu, formatirajBroj, kadaJe } from '../formati'

// Tabela kao zamjena za boje na mapi u režimu „Sada" (struja: rang po vrijednosti; vazduh: po indeksu)
export default function TabelaSada({ podaci, naKlik }) {
  const { pokazatelj, vrijednosti, tacke, bez_podatka: bezPodatka, razlozi_bez_podatka: razlozi = [] } = podaci
  if (pokazatelj.kod === 'vazduh') {
    const redovi = tacke.filter((t) => t.vazduh?.european_aqi != null)
      .sort((a, b) => a.vazduh.european_aqi - b.vazduh.european_aqi)
    return (
      <table className="tabela">
        <thead>
          <tr><th>Država</th><th>Glavni grad</th><th className="broj">Indeks (EAQI)</th><th>Kategorija</th><th className="broj">PM2.5 (µg/m³)</th></tr>
        </thead>
        <tbody>
          {redovi.map((t) => (
            <tr key={t.iso3} onClick={() => naKlik(t.iso3)} className="klikabilno">
              <td>{t.drzava}</td><td>{t.grad}</td>
              <td className="broj">{formatirajBroj(Math.round(t.vazduh.european_aqi))}</td>
              <td>{t.vazduh.naziv_kategorije}</td>
              <td className="broj">{formatirajBroj(t.vazduh.pm2_5)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    )
  }
  const decimale = decimaleZaKolonu(vrijednosti.map((v) => v.vrijednost))
  const redovi = [...vrijednosti].sort((a, b) => (pokazatelj.vece_je_bolje ? b.vrijednost - a.vrijednost : a.vrijednost - b.vrijednost))
  return (
    <table className="tabela">
      <thead>
        <tr><th>Rang</th><th>Država</th><th className="broj">{pokazatelj.naziv} ({pokazatelj.jedinica})</th><th>Posljednji potpuni sat ({OZNAKA_ZONE_MAPE})</th></tr>
      </thead>
      <tbody>
        {redovi.map((v, i) => (
          <tr key={v.iso3} onClick={() => naKlik(v.iso3)} className="klikabilno">
            <td>{i + 1}</td>
            <td>{v.naziv}</td>
            <td className="broj">{formatirajBroj(v.vrijednost, '', decimale)}</td>
            <td>{kadaJe(v.vrijeme, ZONA_MAPE)}{v.stariji_podatak ? ' (stariji podatak)' : ''}</td>
          </tr>
        ))}
      </tbody>
      {bezPodatka.length > 0 && (
        <tfoot>
          <tr><td colSpan={4}>Nema podatka: {bezPodatka.join(', ')}</td></tr>
          {razlozi.map((r) => (
            <tr key={r.iso3} className="sporedno"><td colSpan={4}>{r.naziv}: {r.razlog}</td></tr>
          ))}
        </tfoot>
      )}
    </table>
  )
}
