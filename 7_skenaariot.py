"""Investointilaskelman vaihe 5: heikko, perus- ja vahva skenaario (useita oletuksia kerralla)."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import pandas as pd

KANSIO = Path(__file__).parent
_spec = spec_from_file_location("investointi", KANSIO / "4_investointi.py")
inv = module_from_spec(_spec)
_spec.loader.exec_module(inv)
PERUS = inv.o.copy()
HINNAT = inv.hinnat.copy()

# Omia oletuksia: muuta ja perustele. Perusskenaario = oletukset.csv sellaisenaan.
SKENAARIOT = {
    "Heikko": {"metaanin_hinta": 170, "investointi_meur": 360, "wacc": 0.09,
               "sahkokerroin": 1.2, "hyoty_metaani": 0.52, "lammon_hinta": 20},
    "Perus": {},
    "Vahva": {"metaanin_hinta": 230, "investointi_meur": 300, "wacc": 0.06,
              "sahkokerroin": 0.85, "hyoty_metaani": 0.56, "lammon_hinta": 35},
}


def laske(muutokset):
    o = PERUS.copy()
    for nimi, arvo in muutokset.items():
        if nimi != "sahkokerroin":
            o[nimi] = arvo
    inv.o = o
    inv.hinnat = HINNAT * muutokset.get("sahkokerroin", 1.0)
    perusvuosi = int(o["rakentaminen_alku"]) - 1

    def npv(hinta, korko):
        d = inv.kassavirta(hinta)
        return (d["kassavirta"] / (1 + korko) ** (d["vuosi"] - perusvuosi)).sum()

    def nollakohta(f, ala, yla):
        if f(ala) * f(yla) > 0:
            return float("nan")
        for _ in range(50):
            keski = (ala + yla) / 2
            if f(ala) * f(keski) <= 0:
                yla = keski
            else:
                ala = keski
        return (ala + yla) / 2

    hinta, korko = o["metaanin_hinta"], o["wacc"]
    return {
        "metaanin_hinta": hinta,
        "investointi_M€": o["investointi_meur"],
        "wacc_%": korko * 100,
        "sahkon_hintataso_%": muutokset.get("sahkokerroin", 1.0) * 100,
        "hyotysuhde_%": o["hyoty_metaani"] * 100,
        "lammon_hinta": o["lammon_hinta"],
        "NPV_M€": npv(hinta, korko),
        "IRR_%": nollakohta(lambda r: npv(hinta, r), -0.5, 1.0) * 100,
        "nollakatehinta": nollakohta(lambda p: npv(p, korko), 50, 600),
    }


df = pd.DataFrame({nimi: laske(m) for nimi, m in SKENAARIOT.items()}).round(1)
df.to_csv(KANSIO / "skenaariot.csv", sep=";", decimal=",", encoding="utf-8-sig",
          index_label="muuttuja")
print(df.to_string(float_format=lambda x: f"{x:.1f}"))
print("\nTallennettu: skenaariot.csv")
