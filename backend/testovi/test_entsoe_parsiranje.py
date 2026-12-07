"""Test parsiranja ENTSO-E XML-a (izmišljeni brojevi, samo za test)."""
from datetime import datetime, timedelta, timezone

from app.preuzimanje.entsoe import parsiraj_vremenske_serije

PRIMJER = b"""<?xml version="1.0" encoding="UTF-8"?>
<GL_MarketDocument xmlns="urn:iec62325.351:tc57wg16:451-6:generationloaddocument:3:0">
  <TimeSeries>
    <inBiddingZone_Domain.mRID codingScheme="A01">10YCS-CG-TSO---S</inBiddingZone_Domain.mRID>
    <MktPSRType><psrType>B16</psrType></MktPSRType>
    <Period>
      <timeInterval><start>2026-12-06T00:00Z</start><end>2026-12-06T04:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>10</quantity></Point>
      <Point><position>3</position><quantity>30</quantity></Point>
    </Period>
  </TimeSeries>
  <TimeSeries>
    <outBiddingZone_Domain.mRID codingScheme="A01">10YCS-CG-TSO---S</outBiddingZone_Domain.mRID>
    <MktPSRType><psrType>B10</psrType></MktPSRType>
    <Period>
      <timeInterval><start>2026-12-06T00:00Z</start><end>2026-12-06T00:30Z</end></timeInterval>
      <resolution>PT15M</resolution>
      <Point><position>1</position><quantity>5</quantity></Point>
      <Point><position>2</position><quantity>6</quantity></Point>
    </Period>
  </TimeSeries>
</GL_MarketDocument>"""


def test_nedostajuce_pozicije_ponavljaju_prethodnu_vrijednost():
    tacke = [t for t in parsiraj_vremenske_serije(PRIMJER) if t.izvor == "B16"]
    assert [t.mw for t in tacke] == [10, 10, 30, 30]
    assert tacke[0].pocetak == datetime(2026, 12, 6, 0, 0, tzinfo=timezone.utc)
    assert tacke[1].pocetak == datetime(2026, 12, 6, 1, 0, tzinfo=timezone.utc)
    assert all(not t.potrosnja for t in tacke)


def test_serija_sa_izlaznom_zonom_je_potrosnja():
    tacke = [t for t in parsiraj_vremenske_serije(PRIMJER) if t.izvor == "B10"]
    assert len(tacke) == 2
    assert all(t.potrosnja for t in tacke)
    assert tacke[0].trajanje == timedelta(minutes=15)
