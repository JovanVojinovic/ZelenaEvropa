import { formatirajBroj } from '../formati'

export default function TabelaRanga({ podaci, naKlik }) {
  const { pokazatelj, vrijednosti, bez_podatka: bezPodatka } = podaci
  return (
    <table className="tabela">
      <thead>
        <tr>
          <th>Rang</th>
          <th>Država</th>
          <th className="broj">{pokazatelj.naziv} ({pokazatelj.jedinica})</th>
          <th className="broj">Godina</th>
        </tr>
      </thead>
      <tbody>
        {vrijednosti.map((v) => (
          <tr key={v.iso3} onClick={() => naKlik(v.iso3)} className="klikabilno">
            <td>{v.rang}</td>
            <td>{v.naziv}</td>
            <td className="broj">{formatirajBroj(v.vrijednost)}</td>
            <td className="broj">{v.godina}</td>
          </tr>
        ))}
      </tbody>
      {bezPodatka.length > 0 && (
        <tfoot>
          <tr>
            <td colSpan={4}>Nema podatka: {bezPodatka.join(', ')}</td>
          </tr>
        </tfoot>
      )}
    </table>
  )
}
