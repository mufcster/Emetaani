"""Investointilaskelman vaihe 3: NPV, IRR, nollakatehinta ja Excel, jossa kaavat näkyvät."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

KANSIO = Path(__file__).parent
_spec = spec_from_file_location("investointi", KANSIO / "4_investointi.py")
inv = module_from_spec(_spec)
_spec.loader.exec_module(inv)
o = inv.o
WACC = o["wacc"]
PERUSVUOSI = int(o["rakentaminen_alku"]) - 1   # nykyarvo vuoden 2027 alussa


def npv(vuodet, virrat, korko):
    return sum(k / (1 + korko) ** (v - PERUSVUOSI) for v, k in zip(vuodet, virrat))


def haarukoi(f, ala, yla):
    """Etsi nollakohta puolittamalla. Palauttaa None, jos sitä ei ole välillä."""
    if f(ala) * f(yla) > 0:
        return None
    for _ in range(60):
        keski = (ala + yla) / 2
        if f(ala) * f(keski) <= 0:
            yla = keski
        else:
            ala = keski
    return (ala + yla) / 2


def tunnusluvut(joustava):
    df = inv.kassavirta(o["metaanin_hinta"], joustava)

    def npv_hinnalla(p):
        d = inv.kassavirta(p, joustava)
        return npv(d["vuosi"], d["kassavirta"], WACC)

    return (df, npv(df["vuosi"], df["kassavirta"], WACC),
            haarukoi(lambda r: npv(df["vuosi"], df["kassavirta"], r), -0.5, 1.0),
            haarukoi(npv_hinnalla, 50, 600))


def tee_excel(df, nollahinta):
    wb = Workbook()
    ws = wb.active
    ws.title = "Laskelma"
    sininen = Font(color="0000FF")           # sininen = muokattava syöte
    lihava = Font(bold=True)

    ws["A1"], ws["B1"] = "WACC (reaalinen)", float(WACC)
    ws["A2"], ws["B2"] = "Yhteisövero", float(o["yhteisovero"])
    for solu in ("B1", "B2"):
        ws[solu].font = sininen
        ws[solu].number_format = "0.0 %"

    otsikot = ["Vuosi", "Metaanitulo", "Lämpötulo", "Sähkö", "Siirto ja vero", "CO2",
               "Kiinteät kulut", "Pinoston vaihto", "Investointi", "Tuki", "Poisto",
               "Käyttökate", "Verotettava tulos", "Tappiot jäljellä", "Vero",
               "Kassavirta", "Kumulatiivinen"]
    OTSIKKO = 8
    for i, t in enumerate(otsikot, start=1):
        c = ws.cell(OTSIKKO, i, t)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F3864")
        c.alignment = Alignment(wrap_text=True, vertical="center")

    poisto = (o["investointi_meur"] - o["investointituki_meur"]) / o["poistoaika_v"]
    tuotanto = int(o["tuotanto_alku"])
    eka = OTSIKKO + 1
    for r, x in enumerate(df.to_dict("records"), start=eka):
        v = int(x["vuosi"])
        arvot = [v, x["metaanitulo"], x["lampotulo"], x["sahko"], x["siirto_ja_vero"],
                 x["co2"], x["kiinteat"], x["pinoston_vaihto"], x["investointi"], x["tuki"],
                 float(poisto) if tuotanto <= v < tuotanto + o["poistoaika_v"] else 0.0]
        for s, a in enumerate(arvot, start=1):
            ws.cell(r, s, a if s == 1 else float(a))
        ed = f"N{r-1}" if r > eka else "0"
        ws.cell(r, 12, f"=B{r}+C{r}-D{r}-E{r}-F{r}-G{r}")
        ws.cell(r, 13, f"=L{r}-K{r}-H{r}")
        ws.cell(r, 14, f"=MAX(0,{ed}-M{r})")
        ws.cell(r, 15, f"=MAX(0,M{r}-{ed})*$B$2")
        ws.cell(r, 16, f"=L{r}-H{r}-O{r}-I{r}+J{r}")
        ws.cell(r, 17, f"=SUM($P${eka}:P{r})")
        for s in range(2, 18):
            ws.cell(r, s).number_format = "#,##0.0"
    vika = eka + len(df) - 1

    ws["A3"], ws["B3"] = "NPV, M€", f"=NPV(B1,P{eka}:P{vika})"
    ws["A4"], ws["B4"] = "IRR", f"=IRR(P{eka}:P{vika})"
    ws["A5"], ws["B5"] = "Nollakatehinta, €/MWh", float(nollahinta) if nollahinta else "ei löydy"
    ws["C5"] = "Laskettu Pythonilla: ei päivity, jos muutat Excelin lukuja"
    ws["C1"] = f"E-metaanin hinta laskelmassa {o['metaanin_hinta']:.0f} €/MWh, joustava ajo, M€"
    ws["B3"].number_format = "#,##0.0"
    ws["B4"].number_format = "0.0 %"
    ws["B5"].number_format = "0"
    for solu in ("A3", "A4", "A5"):
        ws[solu].font = lihava

    ws.column_dimensions["A"].width = 24
    for s in range(2, 18):
        ws.column_dimensions[get_column_letter(s)].width = 14
    ws.freeze_panes = ws.cell(eka, 2)
    try:
        wb.save(KANSIO / "investointilaskelma.xlsx")
        print("\nTallennettu: investointilaskelma.xlsx")
    except PermissionError:
        print("\nSulje investointilaskelma.xlsx Excelistä ja aja uudelleen.")


print(f"WACC {WACC:.0%}, e-metaanin hinta {o['metaanin_hinta']:.0f} EUR/MWh\n")
print(f"{'Ajotapa':10s} {'NPV M€':>8s} {'IRR':>7s} {'Nollakatehinta EUR/MWh':>24s}")
for nimi, joustava in (("joustava", True), ("jatkuva", False)):
    df, arvo, korko, hinta = tunnusluvut(joustava)
    korko_txt = "-" if korko is None else f"{korko:.1%}"
    hinta_txt = "-" if hinta is None else f"{hinta:.0f}"
    print(f"{nimi:10s} {arvo:8.1f} {korko_txt:>7s} {hinta_txt:>24s}")
    if joustava:
        paa = (df, hinta)
tee_excel(*paa)
