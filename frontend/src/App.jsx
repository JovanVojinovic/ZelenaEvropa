import { Route, Routes, useLocation } from 'react-router-dom'
import GornjaTraka from './komponente/GornjaTraka'
import Podnozje from './komponente/Podnozje'
import StranicaMapa from './stranice/StranicaMapa'
import StranicaMojDan from './stranice/StranicaMojDan'
import StranicaPocetna from './stranice/StranicaPocetna'
import StranicaUskoro from './stranice/StranicaUskoro'
import StranicaVijesti from './stranice/StranicaVijesti'
import './App.css'

// Stranice koje još nisu napravljene: u meniju postoje, a prikazuju natpis „uskoro"
const USKORO = [
  { putanja: '/zagonetka', natpis: 'Zagonetka', naslov: 'Pogodi državu', opis: 'Svakog dana nova država koju pogađaš po njenim pokazateljima.' },
  { putanja: '/lekcije', natpis: 'Lekcije', naslov: 'Lekcije o Zelenoj agendi', opis: 'Pet kratkih lekcija o oblastima Zelene agende.' },
  { putanja: '/kviz', natpis: 'Kviz', naslov: 'Kviz', opis: 'Pitanja napravljena iz stvarnih podataka sa mape. Kviz je odložen do kraja projekta.' },
]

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
          {USKORO.map((s) => (
            <Route key={s.putanja} path={s.putanja} element={<StranicaUskoro key={s.putanja} {...s} />} />
          ))}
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
