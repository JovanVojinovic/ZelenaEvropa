"""Padežni oblici naziva država, za rečenice u aplikaciji (npr. trag zagonetke „Graniči se sa Finskom").

Ključ je iso3; test provjerava da su pokrivene sve države iz data/drzave.csv.
"""

# Instrumental (s kim? s čim?): „sa Finskom", „sa Bosnom i Hercegovinom"
INSTRUMENTAL = {
    "AUT": "Austrijom", "BEL": "Belgijom", "BGR": "Bugarskom", "HRV": "Hrvatskom", "CYP": "Kiprom",
    "CZE": "Češkom", "DNK": "Danskom", "EST": "Estonijom", "FIN": "Finskom", "FRA": "Francuskom",
    "DEU": "Njemačkom", "GRC": "Grčkom", "HUN": "Mađarskom", "IRL": "Irskom", "ITA": "Italijom",
    "LVA": "Letonijom", "LTU": "Litvanijom", "LUX": "Luksemburgom", "MLT": "Maltom", "NLD": "Holandijom",
    "POL": "Poljskom", "PRT": "Portugalijom", "ROU": "Rumunijom", "SVK": "Slovačkom", "SVN": "Slovenijom",
    "ESP": "Španijom", "SWE": "Švedskom", "ALB": "Albanijom", "BIH": "Bosnom i Hercegovinom", "XKX": "Kosovom",
    "MNE": "Crnom Gorom", "MKD": "Sjevernom Makedonijom", "SRB": "Srbijom", "UKR": "Ukrajinom",
    "MDA": "Moldavijom", "GEO": "Gruzijom", "TUR": "Turskom", "GBR": "Ujedinjenim Kraljevstvom",
    "NOR": "Norveškom", "CHE": "Švajcarskom", "ISL": "Islandom",
}


def instrumental(iso3: str, naziv: str) -> str:
    """Naziv u instrumentalu; ako oblik nije upisan, „državom <naziv>" (uvijek gramatički ispravno)."""
    return INSTRUMENTAL.get(iso3, f"državom {naziv}")
