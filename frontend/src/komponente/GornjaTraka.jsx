import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { Leaf, Menu, Moon, Sun, X } from 'lucide-react'
import { postaviTemu, useTema } from '../tema'

const MENI = [
  { do: '/', naziv: 'Mapa', kraj: true },
  { do: '/moj-dan', naziv: 'Moj dan' },
  { do: '/vijesti', naziv: 'Vijesti' },
  { do: '/zagonetka', naziv: 'Zagonetka' },
  { do: '/lekcije', naziv: 'Lekcije' },
  { do: '/kviz', naziv: 'Kviz' },
]

export default function GornjaTraka() {
  const tema = useTema()
  const tamna = tema === 'dark'
  // Na telefonu je meni skriven iza „hamburger" dugmeta
  const [otvoren, setOtvoren] = useState(false)
  const zatvori = () => setOtvoren(false)

  return (
    <header className="gornja-traka">
      <div className="traka-unutra">
        <NavLink to="/" className="logo" onClick={zatvori}>
          <span className="logo-znak" aria-hidden="true"><Leaf size={18} strokeWidth={2} /></span>
          Zelena Evropa
        </NavLink>

        <nav id="glavni-meni" className={`meni ${otvoren ? 'otvoren' : ''}`} aria-label="Glavni meni">
          {MENI.map((s) => (
            <NavLink key={s.do} to={s.do} end={s.kraj} onClick={zatvori}>
              {s.naziv}
            </NavLink>
          ))}
          <NavLink to="/prijava" className="prijava-u-meniju" onClick={zatvori}>Prijava</NavLink>
        </nav>

        <div className="traka-desno">
          <button
            type="button"
            className="dugme-ikona"
            onClick={() => postaviTemu(tamna ? 'light' : 'dark')}
            aria-label={tamna ? 'Uključi svijetlu temu' : 'Uključi tamnu temu'}
            title={tamna ? 'Svijetla tema' : 'Tamna tema'}
          >
            {tamna ? <Sun size={18} strokeWidth={2} /> : <Moon size={18} strokeWidth={2} />}
          </button>
          <NavLink to="/prijava" className="dugme dugme-obrubljeno prijava" onClick={zatvori}>Prijava</NavLink>
          <button
            type="button"
            className="dugme-ikona hamburger"
            onClick={() => setOtvoren(!otvoren)}
            aria-expanded={otvoren}
            aria-controls="glavni-meni"
            aria-label={otvoren ? 'Zatvori meni' : 'Otvori meni'}
          >
            {otvoren ? <X size={20} strokeWidth={2} /> : <Menu size={20} strokeWidth={2} />}
          </button>
        </div>
      </div>
    </header>
  )
}
