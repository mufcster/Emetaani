"""Investointilaskelman vaihe 4: herkkyysanalyysi ja tornadokaavio (yksi oletus kerrallaan)."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

KANSIO = Path(__file__).parent
_spec = spec_from_file_location("investointi", KANSIO / "4_investointi.py")
inv = module_from_spec(_spec)
_spec.loader.exec_module(inv)
PERUS = inv.o.copy()
HINNAT = inv.hinnat.copy()

# (nimi, muuttuja, matala, korkea, näyttömuoto)
# Vaihteluvälit ovat omia oletuksia. Muuta niitä tästä.
HERKKYYDET = [
    ("E-metaanin hinta, €/MWh", "metaanin_hinta", 150, 250, "{:.0f}"),
    ("Sähkön hintataso", "sahkokerroin", 0.7, 1.3, "{:.0%}"),
    ("Investointi, M€", "investointi_meur", 270, 390, "{:.0f}"),
    ("WACC", "wacc", 0.06, 0.10, "{:.0%}"),
    ("Metaanin hyötysuhde", "hyoty_metaani", 0.50, 0.58, "{:.0%}"),
    ("Lämmön hinta, €/MWh", "lammon_hinta", 15, 40, "{:.0f}"),
    ("Investointituki, M€", "investointituki_meur", 0, 45.8, "{:.0f}"),
    ("Kiinteät kulut, % inv.", "kiinteat_kulut_osuus", 0.02, 0.04, "{:.0%}"),
    ("Siirto ja vero, €/MWh", "siirto_ja_vero", 4, 10, "{:.0f}"),
    ("CO2:n hinta, €/t", "co2_hinta", 0, 30, "{:.0f}"),
]


def npv(muutos=None):
    """NPV (M€) joustavalla ajolla, kun yksi oletus poikkeaa perustapauksesta."""
    o = PERUS.copy()
    inv.hinnat = HINNAT
    if muutos:
        nimi, arvo = muutos
        if nimi == "sahkokerroin":
            inv.hinnat = HINNAT * arvo        # kaikki tuntihinnat samassa suhteessa
        else:
            o[nimi] = arvo
    inv.o = o
    d = inv.kassavirta(o["metaanin_hinta"])
    perusvuosi = int(o["rakentaminen_alku"]) - 1
    return (d["kassavirta"] / (1 + o["wacc"]) ** (d["vuosi"] - perusvuosi)).sum()


perus = npv()
rivit = []
for nimi, muuttuja, matala, korkea, muoto in HERKKYYDET:
    rivit.append({"oletus": nimi, "matala": muoto.format(matala), "korkea": muoto.format(korkea),
                  "npv_matala": npv((muuttuja, matala)), "npv_korkea": npv((muuttuja, korkea))})
df = pd.DataFrame(rivit)
df["vaihteluvali"] = (df["npv_korkea"] - df["npv_matala"]).abs()
df = df.sort_values("vaihteluvali", ascending=False)
df.round(1).to_csv(KANSIO / "herkkyys.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")

print(f"Perustapauksen NPV (joustava ajo): {perus:.1f} M€\n")
print(df.to_string(index=False, float_format=lambda x: f"{x:.1f}"))

# --- Tornadokaavio: suurin vaikutus ylimpänä ---
d = df.iloc[::-1].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(10, 6), dpi=160)
for sarake, arvot, vari, selite in (("npv_matala", "matala", "#eb6834", "Oletus matala"),
                                    ("npv_korkea", "korkea", "#2a78d6", "Oletus korkea")):
    ax.barh(d.index, d[sarake] - perus, left=perus, color=vari, height=0.65, label=selite)
    for i, r in d.iterrows():
        oikealle = r[sarake] >= perus
        ax.annotate(r[arvot], (r[sarake], i), xytext=(4 if oikealle else -4, 0),
                    textcoords="offset points", va="center",
                    ha="left" if oikealle else "right", fontsize=8, color="#333333")
ax.set_yticks(d.index, d["oletus"])
ax.axvline(perus, color="#555555", linewidth=1)
ax.axvline(0, color="#555555", linewidth=1, linestyle="--")
ax.margins(x=0.09)
ax.set_xlabel("NPV, M€ (katkoviiva: NPV = 0, yhtenäinen viiva: perustapaus)")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_title(f"Mitkä oletukset ratkaisevat? Perustapauksen NPV {perus:.0f} M€",
             loc="left", fontsize=13, pad=24)
ax.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=9)
fig.text(0.01, 0.01, "Joustava ajo, yksi oletus kerrallaan. Vaihteluvälit ovat omia oletuksia.",
         fontsize=7.5, color="#666666")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(KANSIO / "tornado.png")
print("\nTallennettu: herkkyys.csv ja tornado.png")
