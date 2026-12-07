import { NavLink, Route, Routes } from 'react-router-dom'
import StranicaMapa from './stranice/StranicaMapa'
import './App.css'

function App() {
  return (
    <>
      <header className="zaglavlje">
        <NavLink to="/" className="logo">Zelena Evropa</NavLink>
        <nav>
          <NavLink to="/" end>Mapa</NavLink>
        </nav>
      </header>
      <main className="stranica">
        <Routes>
          <Route path="/" element={<StranicaMapa />} />
          <Route path="*" element={<p>Stranica ne postoji.</p>} />
        </Routes>
      </main>
    </>
  )
}

export default App
