"""Vaihe 1: lue laskurisi.fi:n CSV-tiedostot ja yhdistä ne yhdeksi hintadataksi."""
from pathlib import Path
import pandas as pd

KANSIO = Path(__file__).parent
tiedostot = sorted(KANSIO.glob("20??.csv"))
if not tiedostot:
    raise SystemExit("Kansiosta ei löydy tiedostoja kuten 2025.csv. Lataa ne tähän kansioon.")

osat = []
for t in tiedostot:
    print(f"Luetaan {t.name}...")
    df = pd.read_csv(t, sep=";", decimal=",", encoding="utf-8-sig")
    aika = pd.to_datetime(df.iloc[:, 0], format="%Y-%m-%d %H:%M")
    # 1 snt/kWh = 10 EUR/MWh
    osat.append(pd.Series(df.iloc[:, 1].astype(float).values * 10, index=aika, name="hinta"))

hinnat = pd.concat(osat).dropna().sort_index()
hinnat.index.name = "aika"
hinnat.to_csv(KANSIO / "hinnat_fi.csv")

print("\nHinta vuosittain, EUR/MWh (ALV 0 %):")
print(hinnat.groupby(hinnat.index.year).describe().round(1))
