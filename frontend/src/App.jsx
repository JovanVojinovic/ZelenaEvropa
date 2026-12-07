import { useEffect, useState } from 'react'
import { preuzmi } from './api'
import './App.css'

function App() {
  const [stanjeBackenda, setStanjeBackenda] = useState('provjeravam...')

  useEffect(() => {
    preuzmi('/health')
      .then((podaci) => setStanjeBackenda(podaci.status === 'ok' ? 'radi' : 'ne radi'))
      .catch(() => setStanjeBackenda('nije dostupan'))
  }, [])

  return (
    <main className="stranica">
      <h1>Zelena Evropa</h1>
      <p>Interaktivna platforma o Zelenoj agendi sa podacima uživo.</p>
      <p className="stanje">Backend: <strong>{stanjeBackenda}</strong></p>
    </main>
  )
}

export default App
