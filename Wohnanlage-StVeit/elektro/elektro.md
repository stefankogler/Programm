# Elektro-Grundplanung – Mehrparteienhaus St. Veit an der Glan (ENTWURF)

> **Status: Entwurf, vom Elektroplaner/Elektriker zu prüfen und zu dimensionieren – nicht ausführungsreif.** Alles mit **(Annahme)** ist aus den Unterlagen nicht belegt. Normbezüge (ÖVE/ÖNORM E 8015-1, E 8001 bzw. Nachfolgenormen, OIB-Richtlinien) sind durchgehend **zu prüfen**; es werden keine Normwerte behauptet. Die Mindestausstattung in Abschnitt 3 ist eine Planungsannahme, kein Normnachweis.

Verbindliche Quellen: `entwurf_final/raumliste.json` (v3: Räume, Türen mit Aufschlag, Fenster, Möbel, Höhen, Nebengebäude), `HOEHEN.md`, `BESCHREIBUNG.md`, Pläne EG/OG1/PH und `lageplan/lageplan.json` (Garage, Carport, Stellplätze). Außerhalb von `elektro/` wurde nichts verändert. **Stand v3** (Änderungen gegenüber v2 siehe Abschnitt 10).

Dateien: `elektro_EG|OG1|PH.svg/png`, `elektro_Lageplan.svg/png`, `elektro.json` (alle Symbole mit Koordinaten, Zählung, Prüfung), `gen_elektro.py` (Generator), `render.js` (PNG via Playwright).

## 1 Methode

`gen_elektro.py` liest alle Geometrie aus `raumliste.json` / `lageplan.json` und platziert Symbole regelbasiert:

- **Schalter** an der Türklinkenseite (Gegenseite der Angel laut `aufschlag`) in dem Raum, in den die Tür aufschlägt (bzw. bei Öffnungen und Türen zu Flur/Stiegenhaus); Räume mit mehreren Zugängen erhalten Wechselschalter, Flure Taster (Wohnungstür + Flurenden/-mitte).
- **Steckdosen** an freien Wandabschnitten: ausgeschlossen sind Türlaibung (+0,12 m), Türschwenkbereich (Viertelkreis + 0,12 m), Fenster (+0,10 m, auch Brüstungsfenster), Wandabschnitte hinter Möbeln (+0,15 m), Ecken (< 0,20 m) und im Bad der Bereich < 0,60 m um Wanne/Dusche (Annahme, Schutzbereiche zu prüfen). Verteilung nach „größter Abstand“ plus Bindung an Sofa, Esstisch, Bett, Schreibtisch, Waschtisch.
- **Geräteanschlüsse** (Herd, Geschirrspüler, Kühlschrank, Dunstabzug, Arbeitsplatten-/Inselsteckdosen, Waschmaschine, Trockner) am Möbelstandort aus der Raumliste (Möbel „Küche“, „Insel“, „Waschmaschine“, „Trockner“).
- **Deckenauslässe/Melder** im Raster, verschoben aus Türschwenkbereichen und mit Mindestabstand zu anderen Symbolen.
- **Automatische Prüfung** je Symbol (Abschnitt 8): innerhalb des Raumes (lichte Fläche abzüglich halber Wanddicke), nicht im Türschwenkbereich, nicht in Türlaibung, nicht vor Fenstern, nicht in/hinter Möbeln (Ausnahme: Anschlüsse, die zum Möbel gehören), Mindestabstand zu Nachbarsymbolen. Ergebnis: **766 Symbole geprüft, 0 Verstöße**.

## 2 Konzept

**Einspeisung (Annahme):** Netzanschlusspunkt an der Ostgrenze (der öffentliche Weg an der Ostgrenze ist laut Lageplan selbst eine Annahme), Erdkabel/Leerrohr entlang der Südseite zur **Hauseinführung** in der Südfassade bei x = 25 m (Kerngasse zwischen den Terrassen), durch die Bodenplatte unter Dusche/WC in den **Technikraum EG**. Netzbetreiber, Anschlusspunkt, Leistung und Zählerplatzvorgabe sind anzufragen.

**Technikraum EG (8,0 m², Achsmaß; lichte Fläche ca. 6,6 m²):** Hausanschlusskasten, Zählerverteiler (5 Wohnungen + Allgemein + Wärmepumpe + Lift + Reserve), Hauptverteiler Allgemeinstrom, Datenverteiler/Glasfaser-Übergabe und **Wärmepumpe-Inneneinheit** (nur elektrischer Anschluss, 8 kW Annahme). Die Aufstellung ist sehr knapp (Bedienbereich vor ZV/HV ca. 0,8 m nur mit Verzicht auf weiteres Gerät): **Pufferspeicher (ca. 500 l, Annahme) ist deshalb in der Technik OG1 vorgesehen**, Wechselrichter/Speicher der PV in der Technik PH. Die Wärmepumpen-Außeneinheit bzw. Erdsonde ist im Lageplan nicht verortet: **offene Position** (im Lageplan als rot gestrichelte Fläche ohne Symbol vermerkt, nicht mitgezählt).

**Steigleitung:** im Schacht (3,0 m², x 13–15, y 2,5–4,0) über alle Geschosse; je Geschoss Abzweigkasten (SL) auf der Ostwand. Von dort Kabeltrasse im Stiegenhaus/Flur zu den Wohnungsverteilern. PH-Schacht hat laut Raumliste keine Tür: **Revisionszugang Schacht PH ist ein offener Punkt** (im Plan PH rot markiert, Raumliste unverändert).

**Wohnungsverteiler (UV) + Medienverteiler (MV):** je Wohnung im Flur bzw. in der PH-Diele nahe der Wohnungstür, daneben **Gegensprechstelle (GS)** und **Türöffner-Taster (TÖ)**. Vor der Wohnungstür im Stiegenhaus Klingeltaster (K). **Haustür** (EG, Nordseite): Außensprechstelle/Klingeltableau, elektrischer Türöffner, Außenleuchte und Melder.

**Stiegenhaus/Lift:** LED-Leuchten mit Bewegungsmeldern (1 Melder je ca. 12 m², Annahme), Taster an den Türen, 1 Sicherheitsleuchte je Geschoss (Erfordernis zu prüfen), Rauchmelder (brandschutzrechtlich zu prüfen), Reinigungssteckdose. Lift: Schachtgrube EG (Leuchte/Steckdose, −1,50 m) und Antrieb/Steuerung im Schachtkopf PH (Annahme, Herstellerangabe maßgebend).

**Stromkreisaufteilung je Wohnung (Vorschlag, Annahme):** Licht (2 Kreise), Steckdosen Wohnen / Schlafen / Kind-Arbeiten, Küche Arbeitsfläche, Küche Kühlschrank-Dunstabzug, Herd (Kraft), Geschirrspüler, Waschmaschine, Trockner, Bad (FI), Medienverteiler, Reserve – Kreisanzahl, Schutzeinrichtungen und Selektivität vom Elektroplaner.

**Terrassen/Balkone:** je Terrasse EG und Balkon OG1 2 Wandleuchten + 2 Außensteckdosen (spritzwassergeschützt, vom Innenraum schaltbar) an der Fassade außerhalb der Fenster/Terrassentüren; Dachterrasse PH 6 Leuchten + 3 Steckdosen. Schalter für die Außenleuchten neben der Terrassentür.

**Garage/Müll-Fahrradraum/Carport (Lageplan):** Garage 2 Stellplätze: 2 Leuchten, Präsenzmelder, 4 Steckdosen, 2 Torsteuertaster, **2 Garagentorantriebe** (Annahme: 2 Sektionaltore je 2,5 m in der Nordwand, 0,25 m Wandstärke); Müll-/Fahrradraum: Leuchten, Melder, 4 Ladesteckdosen E-Bike, **Unterverteiler Nebengebäude** und **Verteiler Ladeinfrastruktur** (Lastmanagement). Carport: 4 Leuchten, Melder, Steckdose. Außenanlage: Mast- und Pollerleuchten an Vorplatz, Fahrgasse und Fußwegen.

**E-Ladeinfrastruktur:** nur **Leerverrohrung** für alle **12 Stellplätze** (2 Garage, 4 Carport, 6 offen): Trasse vom Verteiler im Müll-/Fahrradraum entlang x = 40,3 m mit Stichen zu je einem Leerrohr-Ende je Stellplatz; Rohrnennweite, Kabelquerschnitt, Zählung/Abrechnung und Lastmanagement später, Normbezug zu prüfen.

**PV-Vorbereitung Flachdach:** zwei Felder (West/Ost, je ca. 9 × 8,6 m, zusammen ca. 155 m², Annahme ca. 20 kWp), Randstreifen und Kernaufbauten frei; 2 DC-Leerrohre über den Schacht (PVL) zum Wechselrichter-/Speicherplatz in der Technik PH, AC-Einspeisung über Zählerverteiler EG (Zählerplatz Erzeugung vorsehen). Statik, Gründach, Attika, Absturzsicherung, Brandschutz zu prüfen.

## 3 Mindestausstattung je Raumtyp (Annahme, Normbezug E 8015-1 / E 8001 zu prüfen)

| Raumtyp | Annahme Mindestausstattung |
|---|---|
| Wohnkueche | Deckenauslaesse 1 je 12 m2 (min. 2), Pendelauslass über Esstisch und 2 über Insel, Wandauslass Arbeitsplatte; Serienschalter an Klinkenseite Tür + Schalter Terrassenleuchte; Steckdosenstellen min. 5 (1 je 3 m freie Wand), davon 2 am Sofa, 1 am Esstisch; Küche: 3 Arbeitsplattendosen, Herd, Geschirrspüler, Kühlschrank, Dunstabzug, 1 Inselsteckdose; 2 Datendosen + 1 TV/SAT; Raumthermostat |
| Wohnen | wie Wohnkueche ohne Küchenanschluesse: Deckenauslaesse 1 je 12 m2, Pendel Esstisch, Steckdosenstellen min. 6, 3 Datendosen, 2 TV/SAT, Raumthermostat |
| Küche | Deckenauslaesse 1 je 12 m2, Pendel über Insel, Wandauslass Arbeitsplatte, Herd, Geschirrspüler, Kühlschrank, Dunstabzug, 4 Arbeitsplattendosen, Inselsteckdose, Raumthermostat |
| Schlafzimmer | Decke 1 je 14 m2 (min. 1), Schalter Tür + Wechselschalter am Bett, 5 Steckdosenstellen (2 am Bett), 1 Datendose, 1 TV/SAT, Rauchmelder, Raumthermostat |
| Kinderzimmer | Decke 1 je 14 m2 (min. 1), Schalter Tür, 4 Steckdosenstellen (2 am Schreibtisch, 1 am Bett), 2 Datendosen, Rauchmelder, Raumthermostat |
| Gastzimmer | wie Kinderzimmer (PH Gast) |
| Arbeiten | Decke 1 je 12 m2 (min. 2), Schalter, 5 Steckdosenstellen (3 am Schreibtisch), 3 Datendosen, Raumthermostat |
| Bibliothek | Decke 1, Schalter, 3 Steckdosenstellen, 1 Datendose, 1 TV/SAT, Raumthermostat |
| Bad | Decke 1 je 6 m2 (min. 1), Spiegel-Wandauslass je Waschtisch, Steckdose je Waschtisch (Schutzbereich 0,6 m um Wanne/Dusche freigehalten, zu prüfen), Ventilatoranschluss, Raumthermostat, Schalter Klinkenseite |
| Flur | Decke 1 je 2,8 m Länge, Taster Wohnungstür + 2 Taster Flurenden/-mitte, Rauchmelder (2 ab 6 m Länge), 2 Steckdosen, Raumthermostat; mit Wohnungstür: Wohnungsverteiler, Medienverteiler, Gegensprechstelle, Türöffner-Taster |
| Ankleide | Decke 1, Schalter, 2 Steckdosen |
| Abstell | Decke 1, Schalter, 1 Steckdose |
| HWR | Decke 1, Schalter, 2 Steckdosen, Waschmaschinen- und Trockneranschluss (Möbel-Standort), Ventilatoranschluss |
| Technik | EG: Hausanschluss, Zähler-/Hauptverteiler, Datenverteiler/Glasfaser-Übergabe, Wärmepumpe-Inneneinheit; OG1: Reserve + Pufferspeicher; PH: PV-Wechselrichter/Speicher; je 2 Leuchten, 2 Steckdosen, Schalter |
| Schacht | Steigleitung/Abzweigkasten je Geschoss, 1 Leuchte |
| Lift | EG: Schachtgrube (Leuchte, Steckdose, Revisionsanschluss); PH: Antrieb/Steuerung im Schachtkopf (Hersteller) |
| Stiegenhaus | Leuchten mit Bewegungsmeldern (1 Melder je ca. 12 m2), Taster an Wohnungs-/Haustür, Klingel je Wohnungstür, Rauchmelder, 1 Sicherheitsleuchte (Erfordernis zu prüfen), 1 Reinigungssteckdose, EG: Haustür-Sprechstelle, Türöffner |

## 4 Montagehöhen (Annahme, über OKFF)

| Position | Höhe |
|---|---|
| Deckenauslass/-melder | lichte Höhe 2,61 m über OKFF (EG ±0,00 / OG1 +3,10 / PH +6,20; HOEHEN.md) |
| Schalter/Taster | 1,05 m über OKFF (Annahme) |
| Steckdosen Wohnräume | 0,30 m |
| Steckdosen Bad/Küche (Arbeitsplatte) | 1,10 m |
| Gegensprechstelle, Türöffner-Taster, Raumthermostat, Verteiler-Oberkante | 1,50 m |
| Wandauslass Spiegel / Arbeitsplatte | 1,90 m / 0,50 m |
| Außensteckdose / Außenleuchte Fassade | 0,50 m / 2,20 m über Belag-OK (v3: Terrasse EG −0,20, Balkon OG1 +3,07, Dachterrasse PH +6,168, Haustür/Garage/Müllraum-Zugang −0,02; Gelände an der Fassade −0,30) |
| Liftgrube | −1,50 m unter OKFF EG (Annahme, Hersteller) |
| Hauseinführung | unter Bodenplatte (OKRD −0,16, Unterkante BP −0,56), Annahme |

## 5 Stückzahlen je Wohnung und gesamt

Ein Symbol = eine Stelle (Steckdose: Stelle 1–3fach). „Allgemein/Außen“ = Kern (Stiegenhaus, Lift, Technik, Schacht), Fassade Haustür, Lageplan, Garage, Carport, Müll-/Fahrradraum.

| Code | Bezeichnung | Whg 1 (EG) | Whg 2 (EG) | Whg 3 (OG1) | Whg 4 (OG1) | Penthouse | Allgemein/Außen | **Gesamt** |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| L | Lichtauslass Decke | 18 | 18 | 18 | 18 | 27 | 21 | **120** |
| LP | Pendel-/Hängeleuchte (Auslass) | 3 | 3 | 3 | 3 | 4 | – | **16** |
| LW | Wandauslass (Spiegel-/Arbeitsplatten-/Wandleuchte) | 4 | 4 | 4 | 4 | 5 | – | **21** |
| LA | Außenleuchte Fassade/Terrasse/Balkon | 2 | 2 | 2 | 2 | 5 | 8 | **21** |
| LM | Mast-/Pollerleuchte Außenanlage | – | – | – | – | – | 14 | **14** |
| LN | Sicherheitsleuchte (Erfordernis zu prüfen) | – | – | – | – | – | 3 | **3** |
| S | Schalter/Taster (Aus/Wechsel/Serie) | 18 | 18 | 18 | 18 | 26 | 18 | **116** |
| BM | Bewegungs-/Präsenzmelder | – | – | – | – | – | 9 | **9** |
| ST | Steckdose (Schuko, Stelle 1-3fach) | 29 | 29 | 29 | 29 | 44 | 17 | **177** |
| SK | Steckdose Arbeitsplatte Küche | 3 | 3 | 3 | 3 | 4 | – | **16** |
| SI | Steckdose Kücheninsel (Insel/Bodendose) | 1 | 1 | 1 | 1 | 1 | – | **5** |
| SA | Außensteckdose Terrasse/Balkon/Carport (spritzwassergeschuetzt) | 2 | 2 | 2 | 2 | 3 | 1 | **12** |
| SF | Ladesteckdose E-Bike (Fahrradraum) | – | – | – | – | – | 4 | **4** |
| H | Herdanschluss (Kraft 3~) | 1 | 1 | 1 | 1 | 1 | – | **5** |
| GSP | Geschirrspüler-Anschluss | 1 | 1 | 1 | 1 | 1 | – | **5** |
| WM | Waschmaschinen-Anschluss | 1 | 1 | 1 | 1 | 1 | – | **5** |
| TR | Trockner-Anschluss | 1 | 1 | 1 | 1 | 1 | – | **5** |
| KS | Kühlschrank-Anschluss | 1 | 1 | 1 | 1 | 1 | – | **5** |
| DA | Dunstabzug-Anschluss | 1 | 1 | 1 | 1 | 1 | – | **5** |
| LF | Ventilator-/Lüftungsanschluss | 4 | 4 | 4 | 4 | 4 | – | **20** |
| RT | Raumthermostat Fußbodenheizung | 8 | 8 | 8 | 8 | 11 | – | **43** |
| D | Datendose (Cat.-Verkabelung) | 7 | 7 | 7 | 7 | 12 | – | **40** |
| TV | TV/SAT-Dose | 2 | 2 | 2 | 2 | 4 | – | **12** |
| MV | Multimedia-/Medienverteiler Wohnung | 1 | 1 | 1 | 1 | 1 | – | **5** |
| GS | Gegensprechstelle (Video) innen | 1 | 1 | 1 | 1 | 1 | – | **5** |
| TOE | Türöffner-Taster Wohnungseingang | 1 | 1 | 1 | 1 | 1 | – | **5** |
| KL | Klingeltaster Wohnungstür (Stiegenhaus) | – | – | – | – | – | 5 | **5** |
| GA | Außensprechstelle/Klingeltableau Haustür | – | – | – | – | – | 1 | **1** |
| EOE | Elektr. Türöffner Haustür (Türbeschlag) | – | – | – | – | – | 1 | **1** |
| RM | Rauchmelder (vernetzt, Annahme) | 5 | 5 | 5 | 5 | 6 | 3 | **29** |
| UV | Wohnungsverteiler (UV) | 1 | 1 | 1 | 1 | 1 | – | **5** |
| ZV | Zählerverteiler (5 Whg + Allgemein + WP/Lift/Reserve) | – | – | – | – | – | 1 | **1** |
| HV | Hauptverteiler Allgemeinstrom | – | – | – | – | – | 1 | **1** |
| HAK | Hausanschlusskasten | – | – | – | – | – | 1 | **1** |
| SL | Steigleitung/Abzweigkasten im Schacht | – | – | – | – | – | 3 | **3** |
| DV | Datenverteiler/Glasfaser-Hausübergabe | – | – | – | – | – | 1 | **1** |
| UVN | Unterverteiler Nebengebäude (Garage/Carport/Außen) | – | – | – | – | – | 1 | **1** |
| LV | Verteiler Ladeinfrastruktur (Lastmanagement) | – | – | – | – | – | 1 | **1** |
| WR | PV-Wechselrichter/Speicher (Platzhalter) | – | – | – | – | – | 1 | **1** |
| WP | Wärmepumpe Inneneinheit (el. Anschluss) | – | – | – | – | – | 1 | **1** |
| PU | Pufferspeicher (Heizstab/Pumpe, Annahme) | – | – | – | – | – | 1 | **1** |
| LI | Lift-Anschluss (Antrieb/Steuerung bzw. Grube) | – | – | – | – | – | 2 | **2** |
| GT | Garagentorantrieb (Sektionaltor) | – | – | – | – | – | 2 | **2** |
| EV | E-Ladeinfrastruktur: Leerrohr-Ende je Stellplatz | – | – | – | – | – | 12 | **12** |
| PVL | PV-DC-Leerrohr Dachdurchfuehrung | – | – | – | – | – | 1 | **1** |
| HE | Hauseinführung Mehrspartenhaus (Bodenplatte) | – | – | – | – | – | 1 | **1** |
| NAP | Netzanschlusspunkt (Annahme, Ostgrenze) | – | – | – | – | – | 1 | **1** |
| | **Summe Symbole** | **116** | **116** | **116** | **116** | **166** | **136** | **766** |

Je Geschoss: EG 266; OG1 255; PH 185; Lageplan 60.

## 6 Stückzahlen je Raum

| Geschoss | Raum | Wohnung | m² | Rolle | Ausstattung (Code × Anzahl) |
|---|---|---|---:|---|---|
| EG | Stiegenhaus (`K:ST`) | Allgemein/Außen | 26,0 | Stiegenhaus | L 3, LN 1, S 4, BM 2, ST 1, KL 2, EOE 1, RM 1 |
| EG | Lift (`K:LI`) | Allgemein/Außen | 5,0 | Lift | ST 1, LI 1 |
| EG | Technik (`K:TE`) | Allgemein/Außen | 8,0 | Technik | L 2, S 2, ST 2, ZV 1, HV 1, HAK 1, DV 1, WP 1 |
| EG | Schacht (`K:SC`) | Allgemein/Außen | 3,0 | Schacht | L 1, S 1, SL 1 |
| EG | Wohnküche (`Whg 1:WK`) | Whg 1 (EG) | 35,8 | Wohnkueche | L 3, LP 3, LW 1, S 2, ST 5, SK 3, SI 1, H 1, GSP 1, KS 1, DA 1, RT 1, D 2, TV 1 |
| EG | Eltern (`Whg 1:EL`) | Whg 1 (EG) | 22,8 | Schlafzimmer | L 2, S 2, ST 5, RT 1, D 1, TV 1, RM 1 |
| EG | Bad Eltern (`Whg 1:BE`) | Whg 1 (EG) | 5,0 | Bad | L 1, LW 1, S 1, ST 1, LF 1, RT 1 |
| EG | Dusche/WC (`Whg 1:DW`) | Whg 1 (EG) | 5,0 | Bad | L 1, LW 1, S 1, ST 1, LF 1, RT 1 |
| EG | Ankleide (`Whg 1:AK`) | Whg 1 (EG) | 8,0 | Ankleide | L 1, S 1, ST 2 |
| EG | Flur (`Whg 1:FL`) | Whg 1 (EG) | 9,8 | Flur | L 3, S 4, ST 2, RT 1, MV 1, GS 1, TOE 1, RM 2, UV 1 |
| EG | Kind 1 (`Whg 1:K1`) | Whg 1 (EG) | 22,8 | Kinderzimmer | L 2, S 2, ST 4, RT 1, D 2, RM 1 |
| EG | Bad 2 (`Whg 1:B2`) | Whg 1 (EG) | 10,4 | Bad | L 2, LW 1, S 1, ST 2, LF 1, RT 1 |
| EG | HWR (`Whg 1:HW`) | Whg 1 (EG) | 6,8 | HWR | L 1, S 1, ST 2, WM 1, TR 1, LF 1 |
| EG | Abstell (`Whg 1:AB`) | Whg 1 (EG) | 6,2 | Abstell | L 1, S 1, ST 1 |
| EG | Kind 2 (`Whg 1:K2`) | Whg 1 (EG) | 15,6 | Kinderzimmer | L 1, S 2, ST 4, RT 1, D 2, RM 1 |
| EG | Wohnküche (`Whg 2:WK`) | Whg 2 (EG) | 35,8 | Wohnkueche | L 3, LP 3, LW 1, S 2, ST 5, SK 3, SI 1, H 1, GSP 1, KS 1, DA 1, RT 1, D 2, TV 1 |
| EG | Eltern (`Whg 2:EL`) | Whg 2 (EG) | 22,8 | Schlafzimmer | L 2, S 2, ST 5, RT 1, D 1, TV 1, RM 1 |
| EG | Bad Eltern (`Whg 2:BE`) | Whg 2 (EG) | 5,0 | Bad | L 1, LW 1, S 1, ST 1, LF 1, RT 1 |
| EG | Dusche/WC (`Whg 2:DW`) | Whg 2 (EG) | 5,0 | Bad | L 1, LW 1, S 1, ST 1, LF 1, RT 1 |
| EG | Ankleide (`Whg 2:AK`) | Whg 2 (EG) | 8,0 | Ankleide | L 1, S 1, ST 2 |
| EG | Flur (`Whg 2:FL`) | Whg 2 (EG) | 9,8 | Flur | L 3, S 4, ST 2, RT 1, MV 1, GS 1, TOE 1, RM 2, UV 1 |
| EG | Kind 1 (`Whg 2:K1`) | Whg 2 (EG) | 22,8 | Kinderzimmer | L 2, S 2, ST 4, RT 1, D 2, RM 1 |
| EG | Bad 2 (`Whg 2:B2`) | Whg 2 (EG) | 10,4 | Bad | L 2, LW 1, S 1, ST 2, LF 1, RT 1 |
| EG | HWR (`Whg 2:HW`) | Whg 2 (EG) | 6,8 | HWR | L 1, S 1, ST 2, WM 1, TR 1, LF 1 |
| EG | Abstell (`Whg 2:AB`) | Whg 2 (EG) | 6,2 | Abstell | L 1, S 1, ST 1 |
| EG | Kind 2 (`Whg 2:K2`) | Whg 2 (EG) | 15,6 | Kinderzimmer | L 1, S 2, ST 4, RT 1, D 2, RM 1 |
| EG | Terrasse auf Gelände (`B-EG-1`) | Whg 1 (EG) | – | Außen | LA 2, SA 2 |
| EG | Terrasse auf Gelände (`B-EG-2`) | Whg 2 (EG) | – | Außen | LA 2, SA 2 |
| EG | Vorbereich Haustür (`A-HT`) | Allgemein/Außen | – | Außen | LA 1, BM 1, GA 1 |
| OG1 | Stiegenhaus (`K:ST`) | Allgemein/Außen | 26,0 | Stiegenhaus | L 3, LN 1, S 3, BM 2, ST 1, KL 2, RM 1 |
| OG1 | Technik (`K:TE`) | Allgemein/Außen | 8,0 | Technik | L 2, S 2, ST 2, PU 1 |
| OG1 | Schacht (`K:SC`) | Allgemein/Außen | 3,0 | Schacht | L 1, S 1, SL 1 |
| OG1 | Wohnküche (`Whg 3:WK`) | Whg 3 (OG1) | 35,8 | Wohnkueche | L 3, LP 3, LW 1, S 2, ST 5, SK 3, SI 1, H 1, GSP 1, KS 1, DA 1, RT 1, D 2, TV 1 |
| OG1 | Eltern (`Whg 3:EL`) | Whg 3 (OG1) | 22,8 | Schlafzimmer | L 2, S 2, ST 5, RT 1, D 1, TV 1, RM 1 |
| OG1 | Bad Eltern (`Whg 3:BE`) | Whg 3 (OG1) | 5,0 | Bad | L 1, LW 1, S 1, ST 1, LF 1, RT 1 |
| OG1 | Dusche/WC (`Whg 3:DW`) | Whg 3 (OG1) | 5,0 | Bad | L 1, LW 1, S 1, ST 1, LF 1, RT 1 |
| OG1 | Ankleide (`Whg 3:AK`) | Whg 3 (OG1) | 8,0 | Ankleide | L 1, S 1, ST 2 |
| OG1 | Flur (`Whg 3:FL`) | Whg 3 (OG1) | 9,8 | Flur | L 3, S 4, ST 2, RT 1, MV 1, GS 1, TOE 1, RM 2, UV 1 |
| OG1 | Kind 1 (`Whg 3:K1`) | Whg 3 (OG1) | 22,8 | Kinderzimmer | L 2, S 2, ST 4, RT 1, D 2, RM 1 |
| OG1 | Bad 2 (`Whg 3:B2`) | Whg 3 (OG1) | 10,4 | Bad | L 2, LW 1, S 1, ST 2, LF 1, RT 1 |
| OG1 | HWR (`Whg 3:HW`) | Whg 3 (OG1) | 6,8 | HWR | L 1, S 1, ST 2, WM 1, TR 1, LF 1 |
| OG1 | Abstell (`Whg 3:AB`) | Whg 3 (OG1) | 6,2 | Abstell | L 1, S 1, ST 1 |
| OG1 | Kind 2 (`Whg 3:K2`) | Whg 3 (OG1) | 15,6 | Kinderzimmer | L 1, S 2, ST 4, RT 1, D 2, RM 1 |
| OG1 | Wohnküche (`Whg 4:WK`) | Whg 4 (OG1) | 35,8 | Wohnkueche | L 3, LP 3, LW 1, S 2, ST 5, SK 3, SI 1, H 1, GSP 1, KS 1, DA 1, RT 1, D 2, TV 1 |
| OG1 | Eltern (`Whg 4:EL`) | Whg 4 (OG1) | 22,8 | Schlafzimmer | L 2, S 2, ST 5, RT 1, D 1, TV 1, RM 1 |
| OG1 | Bad Eltern (`Whg 4:BE`) | Whg 4 (OG1) | 5,0 | Bad | L 1, LW 1, S 1, ST 1, LF 1, RT 1 |
| OG1 | Dusche/WC (`Whg 4:DW`) | Whg 4 (OG1) | 5,0 | Bad | L 1, LW 1, S 1, ST 1, LF 1, RT 1 |
| OG1 | Ankleide (`Whg 4:AK`) | Whg 4 (OG1) | 8,0 | Ankleide | L 1, S 1, ST 2 |
| OG1 | Flur (`Whg 4:FL`) | Whg 4 (OG1) | 9,8 | Flur | L 3, S 4, ST 2, RT 1, MV 1, GS 1, TOE 1, RM 2, UV 1 |
| OG1 | Kind 1 (`Whg 4:K1`) | Whg 4 (OG1) | 22,8 | Kinderzimmer | L 2, S 2, ST 4, RT 1, D 2, RM 1 |
| OG1 | Bad 2 (`Whg 4:B2`) | Whg 4 (OG1) | 10,4 | Bad | L 2, LW 1, S 1, ST 2, LF 1, RT 1 |
| OG1 | HWR (`Whg 4:HW`) | Whg 4 (OG1) | 6,8 | HWR | L 1, S 1, ST 2, WM 1, TR 1, LF 1 |
| OG1 | Abstell (`Whg 4:AB`) | Whg 4 (OG1) | 6,2 | Abstell | L 1, S 1, ST 1 |
| OG1 | Kind 2 (`Whg 4:K2`) | Whg 4 (OG1) | 15,6 | Kinderzimmer | L 1, S 2, ST 4, RT 1, D 2, RM 1 |
| OG1 | Balkon (auskragend) (`B-OG1-1`) | Whg 3 (OG1) | – | Außen | LA 2, SA 2 |
| OG1 | Balkon (auskragend) (`B-OG1-2`) | Whg 4 (OG1) | – | Außen | LA 2, SA 2 |
| PH | Stiegenhaus (`K:ST`) | Allgemein/Außen | 20,0 | Stiegenhaus | L 2, LN 1, S 1, BM 1, ST 1, KL 1, RM 1 |
| PH | Lift (`K:LI`) | Allgemein/Außen | 5,0 | Lift | ST 1, LI 1 |
| PH | Technik PH (`K:TE`) | Allgemein/Außen | 8,6 | Technik | L 2, S 1, ST 2, WR 1 |
| PH | Schacht (`K:SC`) | Allgemein/Außen | 3,6 | Schacht | L 1, SL 1, PVL 1 |
| PH | Diele (privat) (`PH:Diele`) | Penthouse | 6,0 | Flur | L 2, S 4, ST 1, MV 1, GS 1, TOE 1, RM 1, UV 1 |
| PH | Wohnen / Essen (`PH:W_WO`) | Penthouse | 47,3 | Wohnen | L 4, LP 1, S 2, ST 6, RT 1, D 3, TV 2 |
| PH | Küche / Essen (`PH:W_KU`) | Penthouse | 27,5 | Küche | L 2, LP 3, LW 2, S 2, ST 3, SK 4, SI 1, H 1, GSP 1, KS 1, DA 1, RT 1 |
| PH | Arbeiten (`PH:W_AR`) | Penthouse | 22,0 | Arbeiten | L 2, S 1, ST 5, RT 1, D 3 |
| PH | Gästebad (`PH:W_GB`) | Penthouse | 10,0 | Bad | L 2, LW 1, S 1, ST 2, LF 1, RT 1 |
| PH | Bibliothek (`PH:W_BI`) | Penthouse | 12,0 | Bibliothek | L 1, S 1, ST 3, RT 1, D 1, TV 1 |
| PH | Eltern (`PH:E_EL`) | Penthouse | 19,4 | Schlafzimmer | L 1, S 2, ST 5, RT 1, D 1, TV 1, RM 1 |
| PH | Bad Eltern (`PH:E_BE`) | Penthouse | 12,9 | Bad | L 2, LW 1, S 1, ST 2, LF 1, RT 1 |
| PH | Ankleide (`PH:E_K3`) | Penthouse | 15,1 | Ankleide | L 1, S 1, ST 2 |
| PH | Flur (`PH:E_FL`) | Penthouse | 9,8 | Flur | L 3, S 4, ST 2, RT 1, RM 2 |
| PH | Kind 1 (`PH:E_K1`) | Penthouse | 22,8 | Kinderzimmer | L 2, S 2, ST 4, RT 1, D 2, RM 1 |
| PH | Bad 2 (`PH:E_B2`) | Penthouse | 10,4 | Bad | L 2, LW 1, S 1, ST 2, LF 1, RT 1 |
| PH | HWR (`PH:E_HW`) | Penthouse | 6,8 | HWR | L 1, S 1, ST 2, WM 1, TR 1, LF 1 |
| PH | Abstell (`PH:E_AB`) | Penthouse | 6,2 | Abstell | L 1, S 1, ST 1 |
| PH | Gast (`PH:E_K2`) | Penthouse | 15,6 | Gastzimmer | L 1, S 2, ST 4, RT 1, D 2, RM 1 |
| PH | Dachterrasse Süd (auf Dach 1.OG) (`B-PH-01`) | Penthouse | – | Außen | LA 5, SA 3 |
| Lageplan | Garage (2 Stellplätze) (`N:GA`) | Allgemein/Außen | 30,2 | Garage | L 2, S 2, BM 1, ST 4, GT 2, EV 2 |
| Lageplan | Müll-/Fahrradraum (`N:MR`) | Allgemein/Außen | 12,3 | Müll | L 2, S 1, BM 1, ST 2, SF 4, UVN 1, LV 1 |
| Lageplan | Garagentor-Vorzone (`A-GT`) | Allgemein/Außen | – | Außen | LA 2 |
| Lageplan | Zugang Müll-/Fahrradraum (FW-4) (`A-MT`) | Allgemein/Außen | – | Außen | LA 1 |
| Lageplan | Carport (4 Stellplätze) (`A-CP`) | Allgemein/Außen | – | Außen | LA 4, BM 1, SA 1, EV 4 |
| Lageplan | Offene Stellplätze V1-V6 (`A-VP`) | Allgemein/Außen | – | Außen | EV 6 |
| Lageplan | Außenanlage (Grundstueck) (`A-AUSSEN`) | Allgemein/Außen | – | Außen | LM 14, HE 1, NAP 1 |

## 7 Leistung grob (Annahme, nur Größenordnung)

| Posten | Anschlusswert [kW] | Bedarf [kW] |
|---|---:|---:|
| Whg 1 (EG) | 26.6 | 16.0 |
| Whg 2 (EG) | 26.6 | 16.0 |
| Whg 3 (OG1) | 26.6 | 16.0 |
| Whg 4 (OG1) | 26.6 | 16.0 |
| Penthouse | 32.4 | 19.4 |
| Wohnungen gleichzeitig (Faktor 0.55) | 138.8 | **45.9** |
| Allgemein/Außen (Wärmepumpe 8, Puffer 3, Lift 7,5, Garagentore, Beleuchtung; ohne EV) | 34.6 | 24.2 |
| E-Ladeinfrastruktur 12 × 11 kW (Endausbau, nur Leerrohr jetzt) | 132 | 33.0 (Lastmanagement 25 %) |
| **Summe Bedarf** | | **103.1** |

Daraus grob **ca. 110 kW (≈ 150 A bei 3~ 400 V), Annahme**. Annahmen: Anschlusswerte je Symbol pauschal (siehe symbolkatalog.leistung_kw_annahme), Steckdosen 0,3 kW je Stelle pauschal (nicht 3,68 kW Nennwert); Wohnungsbedarf = 0.6 × Anschlusswert; Gleichzeitigkeit 5 Wohnungen 0.55 (Annahme); Allgemein/Außen: 0,7 × Anschlusswert; E-Ladeinfrastruktur: 12 × 11 kW = 132 kW im Endausbau, mit Lastmanagement 25 % gleichzeitig (Annahme); PV 20 kWp ist Einspeiser, nicht im Bezug enthalten; Alle Werte nur Größenordnung; Netzanfrage und Berechnung durch Elektroplaner. PV-Einspeisung ca. 20 kWp (Annahme) nicht enthalten.

## 8 Automatische Prüfung

Geprüft werden alle 766 Symbole (`elektro.json` → `pruefung`). Kriterien: Symbol im Raum bzw. in der Außenzone; kein Symbol im Türschwenkbereich oder in der Türlaibung; keine Wandsymbole vor Fenstern; keine Symbole in/hinter Möbeln (Ausnahme Möbelanschlüsse: SK, SI, H, GP, WM, TR, KS, DA, LW am Möbel, Geräte/Verteiler); Deckenauslässe dürfen über Möbeln liegen; Bad-Steckdosen ≥ 0,60 m von Wanne/Dusche; Mindestabstand 0,25 m; Außensymbole nicht im Haus/Garage/Zufahrt.

| Plan | Symbole | Verstöße |
|---|---:|---:|
| EG | 266 | 0 |
| OG1 | 255 | 0 |
| PH | 185 | 0 |
| Lageplan | 60 | 0 |

Vollständigkeitsprüfung (Soll/Ist, 247 Prüfpunkte): **247 erfüllt, 0 nicht erfüllt**.

Hinweis: Die Prüfung belegt nur die geometrische Plausibilität im Entwurf; sie ersetzt keine Normprüfung.

## 9 Annahmen und offene Punkte

- Netzanschlusspunkt, Hauseinführung Süd, Leitungstrassen: Annahme; Lage des öffentlichen Weges (Ostgrenze) laut Lageplan ebenfalls Annahme.
- Technik EG 8 m² ist für HAK, ZV, HV, DV, Wärmepumpe-Inneneinheit knapp; Puffer in OG1 (Annahme). Wärmepumpe-Außeneinheit/Erdsonde und deren Schall (K-BV) nicht verortet. Prüfen, ob die 11 m² Technikzone (mit Schacht) für Zählerplätze, Bedienbereiche und Entflechtung reicht.
- Schacht 3 m²: Trennung Elektro/Wasser/Heizung/Lüftung, Brandabschottung je Geschoss (Schottung) zu prüfen; PH-Schacht ohne Tür: Revisionszugang offen.
- OFFEN (v3): Gehtür/Zugang zur Garage fehlt in Raumliste/Lageplan (nur 2 Sektionaltore); Elektro: Torsteuertaster, Beleuchtung und Notentriegelung/Fluchtweg erst nach Festlegung. OFFEN (v3): Revisionszugang Schacht PH (Tür/Klappe, Lage, Seite) – SL/PVL-Zugänglichkeit hängt davon ab. OFFEN (v3): Wärmepumpen-Außeneinheit nicht im Lageplan verortet (Position, Schall, Leitungsweg zur Technik EG).
- Garage laut Lageplan ohne Gehtür; Torbreite/Torart und Müllraumtür (1,0 m, Angel Süd) sind Annahmen; Zugang/Fluchtweg und Torschlupf zu klären.
- Möbelstellung ist schematisch (Raumliste); Steckdosen/Datendosen sind nach Detailmöblierung und Küchenplanung nachzuziehen. Brüstungsfenster blockieren Wandabschnitte pauschal.
- Sicherheitsbeleuchtung, Rauchmelder im Stiegenhaus, Blitzschutz, Erdung/Fundamenterder, Potentialausgleich, Überspannungsschutz, Fluchtwegbeleuchtung: Erfordernis und Ausführung zu prüfen, nicht geplant.
- Beschattung (Raffstore/Rollläden) und Lüftungsanlage nicht festgelegt: nur Ventilatoranschlüsse in Bädern/HWR; bei kontrollierter Wohnraumlüftung entfallen sie bzw. kommen Anschlüsse hinzu.
- Fußbodenheizung: je Raum 1 Raumthermostat; Heizkreisverteiler (Stellantriebe) je Wohnung ist nicht verortet (Annahme: neben UV/MV).
- Beleuchtung: nur Auslässe, kein Lichtkonzept; Leuchtenanzahl 1 je 12–14 m² ist Annahme.
- E-Ladeinfrastruktur: Leerrohr-Nennweite, Last-/Zählerkonzept, Förderung/gesetzliche Vorgaben zu prüfen; Ladepunkt-Lage am Stellplatz Annahme.
- PV: Statik, Gründach (Substrat), Absturzsicherung, Brandschutz, Netzbetreiberanforderungen, Speicher offen; Leistung 20 kWp Annahme.
- Anschlusswerte/Bedarf sind Größenordnungen, keine Berechnung; Hausanschlussleistung mit Netzbetreiber klären.

## 10 Änderungen gegenüber v2 (Planungsstand v3, Elektro nachgezogen)

- **PH-Wand x = 5,5 durchgehend y 6,5–13, Durchgang 1,3 m (T-PH-07, Sturz):** Der Durchgang liegt innerhalb des Raumes „Küche / Essen“ und ist kein Türsymbol; der Generator führt die Wandscheibe (y 6,5–9) als Hindernis. Keine Wandsymbole an der Wandscheibe und keine Deckenauslässe in der Wand (Abstand 0,30 m); Kabelführung durch Sturz/Wandscheibe mit Statiker abzustimmen (Leerrohr im Beton nur nach Freigabe).
- **Öffnung Wohnen|Küche in y = 6,5 nur noch 2,0 m (T-PH-06):** Schalter (Klinkenseite/Öffnungskante) und Steckdosenstellen entlang der Wand neu verteilt, Pfeilerseite frei.
- **Möbel PH:** Insel Ost (x 6,7–9,1), Esstisch West (x 0,9–2,9) in Küche/Essen: Pendelleuchten über Insel/Esstisch und Inselsteckdose am neuen Standort, Steckdosen am Esstisch West statt zwei zusätzlicher Arbeitsplattendosen an freien Wänden (SK 6 → 4 in PH).
- **Gelände/Eingänge:** Gelände-OK −0,30 an der Fassade; Haustür Nord und Garage/Zugang Müll-/Fahrradraum barrierefrei auf Schwellenniveau (Belag −0,02) mit Entwässerungsrinne: im Rinnenbereich keine E-Teile, Außenleuchten/Melder/Sprechstelle über Belag montiert (2,4 / 1,5 m); neu **Zugangsbeleuchtung** neben der Tür Müll-/Fahrradraum (LA im Lageplan). Rinnen im Plan blau gestrichelt (Annahme).
- **Balkone/Terrassen Höhen:** Außensteckdose 0,50 m und Außenleuchte 2,20 m **über Belag-OK**: Terrasse EG −0,20 (Stufe/Rampe zur Terrassentür offen: Steckdosen/Leuchten im Spritzwasserbereich, Belag-OK kann sich ändern), Balkon OG1 +3,07, Dachterrasse PH +6,168 (Rohdecke 2 % geneigt, Belag eben: Höhen am Belag gleich). Absolute Höhe je Außensymbol in `elektro.json` (`hoehe_ueber_belag_bezug_okff_m`).
- **Offene Punkte v3 (Raumliste unverändert):** Gehtür/Zugang Garage; Revisionszugang Schacht PH; Position Wärmepumpen-Außeneinheit (Lageplan).
