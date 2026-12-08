"""Ruta: zaštićeno pokretanje osvježavanja (za spoljni okidač, npr. cron, ako server ne radi stalno)."""
import hmac
from enum import Enum

from fastapi import APIRouter, Header, HTTPException, Query, status

from app.api.sheme import OsvjeziOdgovor
from app.config import OSVJEZI_KLJUC
from app.osvjezavanje import STRUJA, VAZDUH, pokreni_u_pozadini

ruter = APIRouter(prefix="/api", tags=["sistem"])


class StaOsvjeziti(str, Enum):
    zivi = "zivi"
    struja = "struja"
    vazduh = "vazduh"
    vijesti = "vijesti"


@ruter.post(
    "/osvjezi",
    response_model=OsvjeziOdgovor,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Pokreni osvježavanje živih podataka ili vijesti",
    description="Zaštićeno zaglavljem `X-Osvjezi-Kljuc` (vrijednost `OSVJEZI_KLJUC` iz .env). Osvježavanje se pokreće "
                "u pozadini i odgovor stiže odmah (202). Ako osvježavanje istog izvora već radi, ne pokreće se ponovo.",
    responses={403: {"description": "Pogrešan ili nedostaje ključ"}},
)
def osvjezi(sta: StaOsvjeziti = Query(StaOsvjeziti.zivi, description="zivi = struja i vazduh; vijesti = RSS"),
            x_osvjezi_kljuc: str = Header("", description="Ključ za osvježavanje")):
    if not OSVJEZI_KLJUC or not hmac.compare_digest(x_osvjezi_kljuc.encode(), OSVJEZI_KLJUC.encode()):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Pogrešan ključ za osvježavanje")
    izvori = [VAZDUH, STRUJA] if sta == StaOsvjeziti.zivi else [sta.value]
    pokrenuto = pokreni_u_pozadini(izvori)
    return OsvjeziOdgovor(pokrenuto=pokrenuto, vec_radi=[i for i in izvori if i not in pokrenuto])
