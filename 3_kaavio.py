"""Vaihe 3: piirrä jouston hyöty e-metaanin hinnan ja vuoden mukaan."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

KANSIO = Path(__file__).parent
df = pd.read_csv(KANSIO / "tulokset.csv")
taulu = df.pivot(index="metaani", columns="vuosi", values="jouston_hyoty_MEUR")

fig, ax = plt.subplots(figsize=(9, 5), dpi=160)
taulu.plot.bar(ax=ax, color=["#86b6ef", "#3987e5", "#1c5cab"], width=0.78,
               edgecolor="white", linewidth=1.5, rot=0)
for palkit in ax.containers:
    ax.bar_label(palkit, labels=[f"{v:.1f}".replace(".", ",") for v in palkit.datavalues],
                 padding=2, fontsize=8, color="#333333")
ax.set_title("Jouston hyöty on suurin, kun e-metaanin hinta on matala",
             loc="left", fontsize=13, pad=28)
ax.text(0, 1.03, "Joustavan ja jatkuvan ajon kate-ero, M€/vuosi (50 MW)",
        transform=ax.transAxes, fontsize=9.5, color="#555555")
ax.set_xlabel("E-metaanin hinta, €/MWh")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(length=0)
ax.set_yticks([])
ax.legend(title=None, frameon=False)
fig.text(0.01, 0.01, "Hintadata: laskurisi.fi. Omat oletukset; ei sisällä investointia eikä kiinteitä kuluja.",
         fontsize=7.5, color="#666666")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(KANSIO / "jouston_hyoty.png")
print("Tallennettu: jouston_hyoty.png")
