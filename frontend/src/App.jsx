import { Route, Routes, useLocation } from 'react-router-dom'
import GornjaTraka from './komponente/GornjaTraka'
import Podnozje from './komponente/Podnozje'
import StranicaMapa from './stranice/StranicaMapa'
import StranicaUskoro from './stranice/StranicaUskoro'
import './App.css'

// Stranice koje još nisu napravljene: u meniju postoje, a prikazuju natpis „uskoro"
const USKORO = [
  { putanja: '/moj-dan', natpis: 'Moj dan', naslov: 'Struja i vazduh u tvom gradu', opis: 'Koliko je struja sada čista, kada je najbolje uključiti veš-mašinu i kakav je vazduh danas.' },
  { putanja: '/vijesti', natpis: 'Vijesti', naslov: 'Vijesti o Zelenoj agendi', opis: 'Naslovi i kratki opisi iz regiona i Evrope, sa linkom ka izvornom članku.' },
  { putanja: '/zagonetka', natpis: 'Zagonetka', naslov: 'Pogodi državu', opis: 'Svakog dana nova država koju pogađaš po njenim pokazateljima.' },
  { putanja: '/lekcije', natpis: 'Lekcije', naslov: 'Lekcije o Zelenoj agendi', opis: 'Pet kratkih lekcija o oblastima Zelene agende.' },
  { putanja: '/kviz', natpis: 'Kviz', naslov: 'Kviz', opis: 'Pitanja napravljena iz stvarnih podataka sa mape.' },
  { putanja: '/prijava', natpis: 'Prijava', naslov: 'Prijava', opis: 'Nalog za čuvanje rezultata kviza i zagonetke.' },
]

export default function App() {
  // Stranica sa mapom je široka (~1600 px); stranice za čitanje ostaju uže (~1200 px), vidi docs/dizajn.md
  const { pathname } = useLocation()
  return (
    <div className="aplikacija" data-sirina={pathname === '/' ? 'siroko' : 'obicno'}>
      <GornjaTraka />
      <main className="sadrzaj">
        <Routes>
          <Route path="/" element={<StranicaMapa />} />
          {USKORO.map((s) => (
            <Route key={s.putanja} path={s.putanja} element={<StranicaUskoro key={s.putanja} {...s} />} />
          ))}
          <Route
            path="*"
            element={<StranicaUskoro natpis="Greška 404" naslov="Stranica ne postoji" opis="Provjeri adresu ili se vrati na mapu." bezOznake />}
          />
        </Routes>
      </main>
      <Podnozje />
    </div>
  )
}
