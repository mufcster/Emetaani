"""Vie simuloinnin tulokset ja oletukset Exceliin (tulokset.xlsx)."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

KANSIO = Path(__file__).parent
KOHDE = KANSIO / "tulokset.xlsx"

df = pd.read_csv(KANSIO / "tulokset.csv")
oletukset = pd.read_csv(KANSIO / "oletukset.csv", sep=";", decimal=",", encoding="utf-8-sig")

OTSIKKOTAYTTO = PatternFill("solid", fgColor="1F3864")
OTSIKKOFONTTI = Font(bold=True, color="FFFFFF")


def muotoile(ws, leveydet):
    for solu in ws[1]:
        solu.fill = OTSIKKOTAYTTO
        solu.font = OTSIKKOFONTTI
        solu.alignment = Alignment(vertical="center", wrap_text=True)
    for i, leveys in enumerate(leveydet, start=1):
        ws.column_dimensions[get_column_letter(i)].width = leveys
    ws.freeze_panes = "A2"


wb = Workbook()

# --- Välilehti 1: Tulokset ---
ws = wb.active
ws.title = "Tulokset"
ws.append(["E-metaani €/MWh", "Vuosi", "Sähkön raja €/MWh", "Tunteja datassa",
           "Käyttöaste", "Kate jatkuva M€", "Kate joustava M€", "Jouston hyöty M€"])
for r, rivi in enumerate(df.itertuples(index=False), start=2):
    ws.append([rivi.metaani, rivi.vuosi, rivi.raja_sahko, rivi.tunnit_data,
               rivi[4] / 100,                  # käyttöaste prosentteina
               rivi.kate_jatkuva_MEUR, rivi.kate_joustava_MEUR,
               f"=G{r}-F{r}"])                 # kaava näkyy Excelissä
    ws.cell(r, 5).number_format = "0.0 %"
    for sarake in (6, 7, 8):
        ws.cell(r, sarake).number_format = "0.00"
muotoile(ws, [17, 8, 18, 16, 12, 17, 18, 18])
ws.auto_filter.ref = ws.dimensions

# --- Välilehti 2: Jouston hyöty (taulukko ja kaavio) ---
ys = wb.create_sheet("Jouston hyöty")
hinnat = sorted(df["metaani"].unique())
vuodet = sorted(df["vuosi"].unique())
ys.append(["E-metaani €/MWh"] + [str(v) for v in vuodet])
viimeinen = len(df) + 1
for r, p in enumerate(hinnat, start=2):
    ys.cell(r, 1, int(p))
    for s, v in enumerate(vuodet, start=2):
        ys.cell(r, s, f"=SUMIFS(Tulokset!$H$2:$H${viimeinen},"
                      f"Tulokset!$A$2:$A${viimeinen},$A{r},"
                      f"Tulokset!$B$2:$B${viimeinen},{int(v)})").number_format = "0.00"
muotoile(ys, [17] + [10] * len(vuodet))

kaavio = BarChart()
kaavio.title = "Jouston hyöty, M€/vuosi"
kaavio.x_axis.title = "E-metaanin hinta, €/MWh"
kaavio.y_axis.title = "M€"
kaavio.x_axis.delete = False
kaavio.y_axis.delete = False
kaavio.width, kaavio.height = 20, 10
kaavio.add_data(Reference(ys, min_col=2, max_col=len(vuodet) + 1, min_row=1,
                          max_row=len(hinnat) + 1), titles_from_data=True)
kaavio.set_categories(Reference(ys, min_col=1, min_row=2, max_row=len(hinnat) + 1))
ys.add_chart(kaavio, f"A{len(hinnat) + 4}")

# --- Välilehti 3: Oletukset ---
os_ = wb.create_sheet("Oletukset")
os_.append(["Muuttuja", "Arvo", "Yksikkö", "Varmuus", "Lähde ja perustelu"])
for rivi in oletukset.itertuples(index=False):
    os_.append(list(rivi))
muotoile(os_, [24, 10, 28, 24, 100])
for rivi in os_.iter_rows(min_row=2):
    for solu in rivi:
        solu.alignment = Alignment(vertical="top", wrap_text=True)

try:
    wb.save(KOHDE)
    print("Tallennettu:", KOHDE.name)
except PermissionError:
    print("Tallennus ei onnistunut: sulje tulokset.xlsx Excelistä ja aja uudelleen.")
