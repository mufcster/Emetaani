"""Investointilaskelman vaihe 2: vuosittainen kassavirta (M€, reaalihinnoin, ilman velkaa)."""
from pathlib import Path
import pandas as pd

KANSIO = Path(__file__).parent
o = pd.read_csv(KANSIO / "oletukset.csv", sep=";", decimal=",",
                encoding="utf-8-sig", index_col="muuttuja")["arvo"].astype(float)
hinnat = pd.read_csv(KANSIO / "hinnat_fi.csv", index_col=0, parse_dates=True)["hinta"]

TEHO = o["teho_mw"]
MAX_TUNNIT = o["sahko_gwh_v"] * 1000 / TEHO   # huipunkäyttötunnit, joita julkaistu tuotanto vastaa


def kayttovuosi(metaanin_hinta, joustava=True):
    """Yhden tavallisen vuoden tuotot ja kulut (M€), keskiarvo hintadatan vuosista."""
    raja = (o["hyoty_metaani"] * (metaanin_hinta - o["co2_t_per_mwh"] * o["co2_hinta"])
            + o["hyoty_lampo"] * o["lammon_hinta"] - o["siirto_ja_vero"])
    vuodet = []
    for _, h in hinnat.groupby(hinnat.index.year):
        osuus = 8760 / len(h)                  # karkausvuosi ja puuttuvat tunnit
        if joustava:                           # halvimmat tunnit, vain jos hinta alle rajan
            ajo = h[h < raja].sort_values().iloc[:int(round(MAX_TUNNIT / osuus))]
            tunnit = len(ajo) * osuus
            sahkolasku = ajo.sum() * TEHO * osuus
        else:                                  # sama enimmäismäärä hinnasta välittämättä
            tunnit = MAX_TUNNIT
            sahkolasku = h.mean() * TEHO * tunnit
        sahko = tunnit * TEHO                  # MWh
        metaani = sahko * o["hyoty_metaani"]
        vuodet.append({
            "tunnit": tunnit,
            "metaani_gwh": metaani / 1000,
            "metaanitulo": metaani * metaanin_hinta / 1e6,
            "lampotulo": sahko * o["hyoty_lampo"] * o["lammon_hinta"] / 1e6,
            "sahko": sahkolasku / 1e6,
            "siirto_ja_vero": sahko * o["siirto_ja_vero"] / 1e6,
            "co2": metaani * o["co2_t_per_mwh"] * o["co2_hinta"] / 1e6,
        })
    return pd.DataFrame(vuodet).mean()


def kassavirta(metaanin_hinta, joustava=True):
    k = kayttovuosi(metaanin_hinta, joustava)
    alku = int(o["rakentaminen_alku"])
    tuotanto = int(o["tuotanto_alku"])
    loppu = tuotanto + int(o["kayttoika_v"]) - 1
    kiinteat = o["kiinteat_kulut_osuus"] * o["investointi_meur"]
    poisto_vuodessa = (o["investointi_meur"] - o["investointituki_meur"]) / o["poistoaika_v"]

    rivit, tappiot = [], 0.0
    for v in range(alku, loppu + 1):
        r = {"vuosi": v, "metaanitulo": 0.0, "lampotulo": 0.0, "sahko": 0.0,
             "siirto_ja_vero": 0.0, "co2": 0.0, "kiinteat": 0.0, "pinoston_vaihto": 0.0,
             "investointi": 0.0, "tuki": 0.0, "vero": 0.0}
        if v < tuotanto:                       # rakentaminen
            osuus = o[f"inv_osuus_{v}"]
            r["investointi"] = o["investointi_meur"] * osuus
            r["tuki"] = o["investointituki_meur"] * osuus
        else:                                  # tuotanto
            for nimi in ("metaanitulo", "lampotulo", "sahko", "siirto_ja_vero", "co2"):
                r[nimi] = k[nimi]
            r["kiinteat"] = kiinteat
            if v == int(o["pinoston_vaihto_vuosi"]):
                r["pinoston_vaihto"] = o["pinoston_vaihto_meur"]
        r["kayttokate"] = (r["metaanitulo"] + r["lampotulo"] - r["sahko"] - r["siirto_ja_vero"]
                           - r["co2"] - r["kiinteat"])
        poisto = poisto_vuodessa if tuotanto <= v < tuotanto + o["poistoaika_v"] else 0.0
        # Vero: tappiot vähennetään myöhemmistä voitoista (10 vuoden rajaa ei mallinneta)
        tulos = r["kayttokate"] - poisto - r["pinoston_vaihto"]
        if tulos < 0:
            tappiot -= tulos
        else:
            kaytetty = min(tulos, tappiot)
            tappiot -= kaytetty
            r["vero"] = (tulos - kaytetty) * o["yhteisovero"]
        r["kassavirta"] = (r["kayttokate"] - r["pinoston_vaihto"] - r["vero"]
                           - r["investointi"] + r["tuki"])
        rivit.append(r)
    df = pd.DataFrame(rivit)
    df["kumulatiivinen"] = df["kassavirta"].cumsum()
    return df


if __name__ == "__main__":
    hinta = o["metaanin_hinta"]
    df = kassavirta(hinta)
    df.round(2).to_csv(KANSIO / "kassavirta.csv", index=False, sep=";", decimal=",",
                       encoding="utf-8-sig")

    print(f"E-metaanin hinta {hinta:.0f} EUR/MWh, joustava ajo, luvut M€\n")
    print("Tavallinen tuotantovuosi:")
    for nimi, j in (("joustava", True), ("jatkuva", False)):
        k = kayttovuosi(hinta, j)
        kate = k["metaanitulo"] + k["lampotulo"] - k["sahko"] - k["siirto_ja_vero"] - k["co2"]
        print(f"  {nimi:9s} {k['tunnit']:5.0f} h, metaania {k['metaani_gwh']:5.1f} GWh, "
              f"sähkölasku {k['sahko']:5.1f}, kate ennen kiinteitä kuluja {kate:5.1f}")
    sarakkeet = ["vuosi", "metaanitulo", "lampotulo", "sahko", "kayttokate",
                 "investointi", "tuki", "vero", "kassavirta", "kumulatiivinen"]
    print()
    print(df[sarakkeet].to_string(index=False, float_format=lambda x: f"{x:.1f}"))
    print("\nTallennettu: kassavirta.csv")
