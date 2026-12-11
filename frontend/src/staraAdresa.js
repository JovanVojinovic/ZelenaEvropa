// Mapa je do D5 bila na „/", pa su podijeljeni linkovi oblika /?drzava=MNE&rezim=sada.
// Takva adresa i dalje radi: preusmjerava se na /mapa sa istim parametrima (tačno istim tekstom upita).
const PARAMETRI_MAPE = ['drzava', 'rezim', 'pokazatelj', 'kartica', 'tabela']

// pretraga: location.search ("?drzava=MNE&rezim=sada" ili ""); vraća novu adresu ili null (obična početna)
export function adresaMapeIzStare(pretraga) {
  if (!pretraga) return null
  const upit = pretraga.startsWith('?') ? pretraga.slice(1) : pretraga
  const parametri = new URLSearchParams(upit)
  if (!PARAMETRI_MAPE.some((p) => parametri.has(p))) return null
  return `/mapa?${upit}`
}
