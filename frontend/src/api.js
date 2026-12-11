// Adresa backenda iz .env (VITE_API_URL); lokalno podrazumijevano port 8000
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function preuzmi(putanja) {
  const odgovor = await fetch(`${API_URL}${putanja}`)
  if (!odgovor.ok) throw new Error(`Greška ${odgovor.status}`)
  return odgovor.json()
}

// POST sa JSON tijelom (zagonetka); greška nosi status, da stranica može razlikovati npr. 410 (stara zagonetka)
export async function posalji(putanja, tijelo = {}) {
  const odgovor = await fetch(`${API_URL}${putanja}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(tijelo),
  })
  if (!odgovor.ok) {
    const greska = new Error(`Greška ${odgovor.status}`)
    greska.status = odgovor.status
    throw greska
  }
  return odgovor.json()
}
