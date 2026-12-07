// Adresa backenda iz .env (VITE_API_URL); lokalno podrazumijevano port 8000
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function preuzmi(putanja) {
  const odgovor = await fetch(`${API_URL}${putanja}`)
  if (!odgovor.ok) throw new Error(`Greška ${odgovor.status}`)
  return odgovor.json()
}
