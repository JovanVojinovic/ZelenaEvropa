"""Definicije godišnjih pokazatelja: odakle dolaze i kako se tumače.

`izvorni_kod` je naziv kolone (OWID), šifra indikatora (World Bank) ili
skup + filter (Eurostat).
"""

EU_KOD = "EU27"  # iso3 koji koristimo za prosjek EU (agregat EU27 iz izvora)

IZVOR_OWID_CO2 = "Our World in Data, CO₂ and Greenhouse Gas Emissions (owid-co2-data)"
IZVOR_OWID_ENERGIJA = "Our World in Data, Energy dataset (owid-energy-data)"
IZVOR_WB = "World Bank, World Development Indicators"
IZVOR_EUROSTAT = "Eurostat"

POKAZATELJI = [
    # --- OWID CO2 ---
    dict(kod="co2_po_stanovniku", naziv="CO₂ po stanovniku", jedinica="t", vece_je_bolje=False,
         izvor=IZVOR_OWID_CO2, izvorni="owid_co2:co2_per_capita", na_mapi=True,
         opis="Emisija CO₂ iz fosilnih goriva i industrije po stanovniku godišnje (tone)."),
    dict(kod="co2_ukupno", naziv="CO₂ ukupno", jedinica="Mt", vece_je_bolje=False,
         izvor=IZVOR_OWID_CO2, izvorni="owid_co2:co2", zbirni=True,
         opis="Ukupna godišnja emisija CO₂ iz fosilnih goriva i industrije (miliona tona)."),
    dict(kod="ghg_po_stanovniku", naziv="Gasovi staklene bašte po stanovniku", jedinica="t CO₂e",
         vece_je_bolje=False, izvor=IZVOR_OWID_CO2, izvorni="owid_co2:ghg_excluding_lucf_per_capita",
         opis="Svi gasovi staklene bašte preračunati u CO₂ ekvivalent, po stanovniku (tone), bez promjena u korišćenju zemljišta i šumarstvu."),
    # --- OWID energija ---
    dict(kod="udio_oie_u_energiji", naziv="Udio OIE u primarnoj energiji", jedinica="%", vece_je_bolje=True,
         izvor=IZVOR_OWID_ENERGIJA, izvorni="owid_energija:renewables_share_energy",
         opis="Udio obnovljivih izvora u ukupnoj primarnoj energiji."),
    dict(kod="udio_oie_u_struji", naziv="Udio OIE u proizvodnji struje", jedinica="%", vece_je_bolje=True,
         izvor=IZVOR_OWID_ENERGIJA, izvorni="owid_energija:renewables_share_elec",
         opis="Udio obnovljivih izvora (voda, vjetar, sunce, biomasa...) u proizvodnji struje."),
    dict(kod="udio_fosilnih_u_struji", naziv="Udio fosilnih goriva u struji", jedinica="%", vece_je_bolje=False,
         izvor=IZVOR_OWID_ENERGIJA, izvorni="owid_energija:fossil_share_elec",
         opis="Udio uglja, gasa i nafte u proizvodnji struje."),
    dict(kod="udio_uglja_u_struji", naziv="Udio uglja u struji", jedinica="%", vece_je_bolje=False,
         izvor=IZVOR_OWID_ENERGIJA, izvorni="owid_energija:coal_share_elec",
         opis="Udio uglja (uključujući lignit) u proizvodnji struje."),
    dict(kod="ugljenicni_intenzitet_struje", naziv="Ugljenični intenzitet struje", jedinica="g CO₂/kWh",
         vece_je_bolje=False, izvor=IZVOR_OWID_ENERGIJA, izvorni="owid_energija:carbon_intensity_elec",
         opis="Koliko grama CO₂ nastaje za jedan kWh proizvedene struje."),
    # --- World Bank ---
    dict(kod="stanovnistvo", naziv="Broj stanovnika", jedinica="", vece_je_bolje=True,
         izvor=IZVOR_WB + " (SP.POP.TOTL)", izvorni="wb:SP.POP.TOTL", zbirni=True,
         opis="Ukupan broj stanovnika."),
    dict(kod="bdp_po_stanovniku", naziv="BDP po stanovniku", jedinica="US$", vece_je_bolje=True,
         izvor=IZVOR_WB + " (NY.GDP.PCAP.CD)", izvorni="wb:NY.GDP.PCAP.CD",
         opis="Bruto domaći proizvod po stanovniku, u tekućim američkim dolarima."),
    dict(kod="udio_suma", naziv="Udio šuma", jedinica="%", vece_je_bolje=True,
         izvor=IZVOR_WB + " (AG.LND.FRST.ZS)", izvorni="wb:AG.LND.FRST.ZS",
         opis="Udio površine pod šumom u ukupnoj kopnenoj površini."),
    dict(kod="izlozenost_pm25", naziv="Sitne čestice (PM2.5)", jedinica="µg/m³", vece_je_bolje=False,
         izvor=IZVOR_WB + " (EN.ATM.PM25.MC.M3)", izvorni="wb:EN.ATM.PM25.MC.M3", na_mapi=True,
         opis="Prosječna godišnja izloženost stanovništva sitnim česticama PM2.5 (µg/m³)."),
    # --- Eurostat ---
    dict(kod="udio_oie_u_bruto_potrosnji", naziv="Udio OIE u bruto finalnoj potrošnji energije", jedinica="%",
         vece_je_bolje=True, izvor=IZVOR_EUROSTAT + " (nrg_ind_ren)",
         izvorni="eurostat:nrg_ind_ren:nrg_bal=REN,unit=PC", na_mapi=True,
         opis="Zvanična mjera udjela obnovljivih izvora, ista u kojoj su postavljeni ciljevi za 2030."),
    dict(kod="otpad_po_stanovniku", naziv="Komunalni otpad po stanovniku", jedinica="kg", vece_je_bolje=False,
         izvor=IZVOR_EUROSTAT + " (env_wasmun)", izvorni="eurostat:env_wasmun:wst_oper=GEN,unit=KG_HAB",
         na_mapi=True, opis="Količina komunalnog otpada nastala po stanovniku godišnje (kg). Mala prijavljena "
                             "količina (npr. Kosovo, Rumunija, Albanija, BiH) ne mora značiti da otpada ima manje: "
                             "može značiti i da dio otpada nije prikupljen ni izmjeren (npr. mjesta bez organizovanog "
                             "odvoza, divlja odlagališta)."),
    dict(kod="stopa_reciklaze_komunalnog_otpada", naziv="Stopa reciklaže komunalnog otpada", jedinica="%",
         vece_je_bolje=True, izvor=IZVOR_EUROSTAT + " (cei_wm011)",
         izvorni="eurostat:cei_wm011:wst_oper=RCY,unit=PC",
         opis="Udio komunalnog otpada koji se reciklira (uključujući kompostiranje)."),
]

# Redosljed na mapi (prva 4 pokazatelja iz specifikacije)
REDOSLJED_MAPE = ["co2_po_stanovniku", "udio_oie_u_bruto_potrosnji", "otpad_po_stanovniku", "izlozenost_pm25"]

PO_KODU = {p["kod"]: p for p in POKAZATELJI}
