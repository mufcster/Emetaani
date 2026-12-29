# Joustava e-metaani: kannattaako 50 MW:n laitosta ajaa jatkuvasti vai sähkön hinnan mukaan?

Itsenäinen harjoitusprojekti, joka perustuu vain julkisiin lähteisiin ja omiin oletuksiini. Se ei ole arvio minkään yrityksen hankkeen todellisesta kannattavuudesta.

## Tulokset lyhyesti

Perustapaus: e-metaani 200 €/MWh, investointi 300 M€, investointituki 45,8 M€, reaalinen WACC 7 %, sähkön tuntihinnat 2023–2025, ei velkaa.

| Ajotapa | NPV, M€ | IRR | Nollakatehinta, €/MWh |
|---|---|---|---|
| Joustava | **−45,8** | 4,5 % | **234** |
| Jatkuva | −99,5 | 1,0 % | 274 |

- Perusoletuksilla investointi ei täytä 7 %:n tuottovaatimusta. E-metaanista pitäisi saada noin 234 €/MWh.
- Joustava ajo parantaa NPV:tä noin 54 M€ ja laskee nollakatehintaa noin 40 €/MWh. Tämä on yläraja (ks. rajaukset).
- Eniten tulokseen vaikuttavat e-metaanin hinta, investointikustannus ja korko.

## Skenaariot (joustava ajo)

| | Heikko | Perus | Vahva |
|---|---|---|---|
| E-metaani, €/MWh | 170 | 200 | 230 |
| Investointi, M€ | 360 | 300 | 300 |
| WACC | 9 % | 7 % | 6 % |
| Sähkön hintataso | 120 % | 100 % | 85 % |
| Metaanin hyötysuhde | 52 % | 54 % | 56 % |
| Lämmön hinta, €/MWh | 20 | 25 | 35 |
| **NPV, M€** | **−189,1** | **−45,8** | **54,6** |
| IRR | −3,1 % | 4,5 % | 8,5 % |
| Nollakatehinta, €/MWh | 344 | 234 | 195 |

## Herkkyysanalyysi

Yksi oletus muuttuu kerrallaan. Vaihteluvälit ovat omia valintojani.

![Tornadokaavio](tornado.png)

## Jouston arvo eri e-metaanin hinnoilla

Mitä korkeampi e-metaanin hinta, sitä vähemmän sähkön kalliiden tuntien välttäminen on arvoista. Tässä vertailussa ei ole käyttötuntien ylärajaa, investointia eikä kiinteitä kuluja.

![Jouston hyöty](jouston_hyoty.png)

## Menetelmä

- **Ajosääntö:** laitos käy, kun sähkön tuntihinta on alempi kuin yhdestä sähkö-MWh:sta saatava tuotto (metaani ja lämpö, vähennettynä CO2:lla, siirrolla ja verolla).
- **Investointilaskelma:** rakentaminen 2027–2029, tuotanto 2030–2049. Käyttö on rajattu noin 7 040 huipunkäyttötuntiin vuodessa, mikä vastaa julkaistua noin 190 GWh:n tuotantoa. Joustava ajo valitsee halvimmat tunnit.
- **Oletukset:** kaikki luvut, lähteet ja varmuusluokat ovat tiedostossa [`oletukset.csv`](oletukset.csv). Osa on julkaistua tietoa, osa johdettua ja osa omia oletuksiani.

## Rajaukset

- Sähkön hinnat oletetaan tunnetuiksi etukäteen, ja käynnistys ja pysäytys ovat ilmaisia. Jouston arvo on siksi todennäköisesti yliarvioitu.
- Vuosien 2023–2025 hintojen oletetaan toistuvan koko käyttöiän.
- RFNBO-säännösten aikakorrelaatiota ja sähkön hankintasopimuksia ei mallinneta.
- Vety- tai kaasuvarastoa, paikallisverkon maksuja, käyttöpääomaa, velkaa ja jäännösarvoa ei mallinneta.
- Verotus on yksinkertaistettu: tasapoisto ja tappioiden vähentäminen ilman aikarajaa.

## Ajaminen

1. Lataa vuosien 2023–2025 tuntihinnat (CSV) sivulta laskurisi.fi ja tallenna ne nimillä `2023.csv`, `2024.csv` ja `2025.csv`. Hintadataa ei ole tässä repositoriossa.
2. Asenna kirjastot: `pip install -r requirements.txt`
3. Aja skriptit järjestyksessä.

| Skripti | Mitä tekee |
|---|---|
| `1_hae_data.py` | Yhdistää hintadatan |
| `2_simuloi.py` | Vertaa jatkuvaa ja joustavaa ajoa |
| `3_kaavio.py` | Piirtää jouston hyödyn |
| `vie_exceliin.py` | Vie simuloinnin tulokset Exceliin |
| `4_investointi.py` | Laskee vuosittaisen kassavirran |
| `5_tunnusluvut.py` | NPV, IRR, nollakatehinta ja Excel-laskelma |
| `6_herkkyys.py` | Herkkyysanalyysi ja tornadokaavio |
| `7_skenaariot.py` | Heikko, perus- ja vahva skenaario |
