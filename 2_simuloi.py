"""Vaihe 2: vertaa jatkuvaa ja joustavaa ajoa. Oletukset luetaan tiedostosta oletukset.csv."""
from pathlib import Path
import pandas as pd

KANSIO = Path(__file__).parent

# Oletukset yhdestä tiedostosta: muuta lukuja oletukset.csv:ssä, ei täällä
o = pd.read_csv(KANSIO / "oletukset.csv", sep=";", decimal=",",
                encoding="utf-8-sig", index_col="muuttuja")["arvo"].astype(float)

TEHO_MW = o["teho_mw"]                  # elektrolyysi
HYOTY_METAANI = o["hyoty_metaani"]      # MWh e-metaania per MWh sähköä
HYOTY_LAMPO = o["hyoty_lampo"]          # MWh myytyä lämpöä per MWh sähköä
LAMMON_HINTA = o["lammon_hinta"]        # EUR/MWh
CO2_T_PER_MWH = o["co2_t_per_mwh"]      # t CO2 per MWh e-metaania
CO2_HINTA = o["co2_hinta"]              # EUR/t
SIIRTO = o["siirto_ja_vero"]            # EUR/MWh sähköä
METAANIN_HINNAT = [100, 150, 200, 250]  # EUR/MWh, herkkyystarkastelu

hinnat = pd.read_csv(KANSIO / "hinnat_fi.csv", index_col=0, parse_dates=True)["hinta"]

tulokset = []
for p in METAANIN_HINNAT:
    # Yhden sähkö-MWh:n tuotto ennen sähkön ostoa
    arvo = HYOTY_METAANI * (p - CO2_T_PER_MWH * CO2_HINTA) + HYOTY_LAMPO * LAMMON_HINTA - SIIRTO
    for vuosi, h in hinnat.groupby(hinnat.index.year):
        kate = (arvo - h) * TEHO_MW          # EUR per tunti
        kaynnissa = h < arvo                 # joustava ajo
        tulokset.append({
            "metaani": p,
            "vuosi": vuosi,
            "raja_sahko": round(arvo, 1),
            "tunnit_data": len(h),
            "kayttoaste_%": round(kaynnissa.mean() * 100, 1),
            "kate_jatkuva_MEUR": round(kate.sum() / 1e6, 2),
            "kate_joustava_MEUR": round(kate[kaynnissa].sum() / 1e6, 2),
        })

df = pd.DataFrame(tulokset)
df["jouston_hyoty_MEUR"] = (df["kate_joustava_MEUR"] - df["kate_jatkuva_MEUR"]).round(2)
df.to_csv(KANSIO / "tulokset.csv", index=False)
print(df.to_string(index=False))
