import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import GornjaTraka from './komponente/GornjaTraka'
import Podnozje from './komponente/Podnozje'
import StranicaMapa from './stranice/StranicaMapa'
import StranicaMojDan from './stranice/StranicaMojDan'
import StranicaPocetna from './stranice/StranicaPocetna'
import StranicaUskoro from './stranice/StranicaUskoro'
import StranicaVijesti from './stranice/StranicaVijesti'
import StranicaZagonetka from './stranice/StranicaZagonetka'
import './App.css'

export default function App() {
  // Stranica sa mapom je široka (~1600 px); stranice za čitanje ostaju uže (~1200 px), vidi docs/dizajn.md
  const { pathname } = useLocation()
  return (
    <div className="aplikacija" data-sirina={pathname === '/mapa' ? 'siroko' : 'obicno'}>
      <GornjaTraka />
      <main className="sadrzaj">
        <Routes>
          {/* Početna (D5); stari linkovi /?drzava=… se preusmjeravaju na /mapa (StranicaPocetna) */}
          <Route path="/" element={<StranicaPocetna />} />
          <Route path="/mapa" element={<StranicaMapa />} />
          <Route path="/moj-dan" element={<StranicaMojDan />} />
          <Route path="/vijesti" element={<StranicaVijesti />} />
          <Route path="/zagonetka" element={<StranicaZagonetka />} />
          {/* Kviz je zamijenjen zagonetkom, lekcije su uklonjene (korak 7): stari linkovi se preusmjeravaju */}
          <Route path="/kviz" element={<Navigate to="/zagonetka" replace />} />
          <Route path="/lekcije" element={<Navigate to="/" replace />} />
          <Route
            path="*"
            element={<StranicaUskoro natpis="Greška 404" naslov="Stranica ne postoji" opis="Provjeri adresu ili se vrati na početnu." bezOznake />}
          />
        </Routes>
      </main>
      <Podnozje />
    </div>
  )
}
