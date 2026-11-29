# Elektro-Grundplanung – Wohnanlage St. Veit an der Glan (ENTWURF)

> **Status: Entwurf, nicht ausführungsreif.** Vom Elektroplaner/Elektriker zu prüfen und zu dimensionieren. Grundlage sind die freigegebenen Grundrisse (`geruest.json`, `gen2.py`), die nicht verändert wurden. Alles mit **(Annahme)** ist nicht aus den Unterlagen belegt. Normbezug (ÖVE/ÖNORM E 8015-1, E 8001 bzw. Nachfolgenormen) ist durchgehend **zu prüfen**; es werden keine Normwerte behauptet.

Pläne: `elektro_EG`, `elektro_OG1`, `elektro_PH` (je `.svg`/`.png`). Quelle der Zahlen: `elektro.json` (erzeugt von `gen_elektro.py`).

## 1 Konzept

**Einspeisung (Annahme):** Hausanschluss aus dem Netz der Kärnten Netz GmbH über die Erschließungsstraße (im Lageplan nördlich) zum Hausanschlusskasten (HAK) an der Südwand des Technikraums (EG, Kern x 11–15). Trasse über das Grundstück (im Hinweisplan West-Seite) ist nicht geklärt. Netzanschluss, Hausanschlusskasten-Position und Leistung sind beim Netzbetreiber anzufragen.

**Zählerstandort:** Zähler-/Hauptverteiler (ZV/HV) im Technikraum EG, zentral für 5 Wohnungen + Allgemeinteil. Zählerplätze (Annahme): 5 Wohnungen, 1 Allgemein (Stiegenhaus, Lift, Außenbeleuchtung, Technik), 1 Reserve/PV-Erzeugung (siehe offene Punkte), Ladeinfrastruktur noch zu klären. Zählerart (Smart Meter) und Platzbedarf lt. Vorgabe Netzbetreiber (zu prüfen).

**Steigleitung:** Ein Schacht im Kern, im Plan als Annahme in der Westecke des Technik-/Müllraums (alle Geschosse deckungsgleich, Position noch nicht im Grundriss festgelegt). Von dort Kabeltrasse über das Stiegenhaus zu den Wohnungsverteilern (UV) in den Fluren. Die Wohnung Penthouse hat im Grundriss keinen Flur: UV im Wohnbereich neben dem Eingang vom Windfang (Annahme, Gestaltung mit Architekt abstimmen).

**Wohnungsverteiler:** je Wohnung ein UV im Flur (PH: Eingangsbereich), mit Hauptschalter, Leitungsschutz und Fehlerstromschutz; Auslegung zu prüfen.

**Stromkreisaufteilung je Wohnung (Vorschlag, Annahme, Kreisanzahl zu prüfen):**
1. Licht Wohn-/Essbereich, Flur
2. Licht Schlaf-/Kinder-/Arbeitszimmer, Bad, Abstell
3. Steckdosen Wohnen/Essen
4. Steckdosen Schlafen
5. Steckdosen Kind/Arbeiten (PH: getrennt je Zimmer)
6. Küche Arbeitsfläche (eigener Kreis)
7. Küche Kühlschrank/Dunstabzug
8. Herd (Kraft 3~)
9. Geschirrspüler
10. Waschmaschine
11. Trockner
12. Bad (Steckdosen, Lüfter), FI-geschützt
13. Daten/Medienverteiler (Flur)
14. Reserve
Fehlerstromschutz für Steckdosen-/Nassraumkreise nach geltender Norm (zu prüfen).

**Stiegenhaus/Allgemein:** LED-Beleuchtung mit Bewegungsmeldern (Stiegenhaus, Windfang), Rauchmelder im Stiegenhaus (Annahme, brandschutzrechtlich zu prüfen), Lift-Anschluss als eigener Kreis (Schachtkopf PH bzw. Schachtgrube EG, Lage Annahme, Herstellervorgabe maßgebend). Haustür im Stiegenhaus Nordseite mit Klingeltableau/Außensprechstelle (Annahme, Haustürlage im Grundriss nicht dargestellt).

**Außen/Lageplan:** Außenbeleuchtung (im Plan 4 Mast-/Wandleuchten, Anzahl Annahme) plus Leuchten Terrasse/Garten; **E-Ladeinfrastruktur: Leerverrohrung** zu allen 12 Stellplätzen (Trasse mit Abzweig je Stellplatz, nur Leerrohr; Rohrquerschnitt, Zählung/Lastmanagement und Wallbox-Ausbau später, zu prüfen).

**Anschlussleistung/Gleichzeitigkeit (grobe Annahme, Größenordnung):**

| Posten | Annahme |
|---|---|
| Wohnung (Whg 1–4) | ca. 10 kW installiert-Bedarf je Whg (Herd, Geschirrspüler, WM, Trockner, Licht, Steckdosen) |
| Penthouse | ca. 14 kW |
| Allgemein (Lift, Licht, Außen, Technik) | ca. 8 kW |
| Summe vor Gleichzeitigkeit | ca. 62 kW |
| Gleichzeitigkeitsfaktor | ca. 0,6 (Annahme, Faktor lt. Netzbetreiber/Norm zu prüfen) |
| Hausbedarf | ca. 37 kW |
| E-Ladung 12 Stellplätze | bei 11 kW je Platz ca. 132 kW ungesteuert; Lastmanagement nötig, dann z. B. 20–30 kW (Annahme) |
| Gesamt grob | ca. 60–70 kW, d. h. Größenordnung Hauptsicherung 100 A (Annahme, ungeprüft; Netzanfrage maßgebend) |

## 2 Symbole
- **L** = Lichtauslass (Decke/Wand)
- **S** = Schalter / Taster
- **ST** = Steckdose (Schuko, 1-fach/2-fach je Stelle)
- **H** = Herdanschluss (Kraft 3~)
- **SP** = Geschirrspüler-Anschluss
- **WM** = Waschmaschinen-Anschluss
- **TR** = Trockner-Anschluss
- **D** = Datendose (Cat.-Verkabelung)
- **TV** = TV/SAT-Dose
- **GS** = Gegensprechstelle innen mit Türöffner
- **K** = Wohnungsklingel (Taster Stiegenhaus)
- **RM** = Rauchmelder
- **LF** = Ventilator-/Lüfteranschluss
- **UV** = Wohnungsverteiler (UV)
- **AL** = Außenleuchte
- **AS** = Außensteckdose (Terrasse/Garten)
Weitere: **BM** Bewegungsmelder, **GA** Außensprechstelle, **HAK** Hausanschlusskasten, **SL** Steigleitung, **LI** Lift-Anschluss, **ZV** Zähler-/Hauptverteiler. Steckdosen zählen je Stelle (1-fach/2-fach nicht unterschieden).

## 3 Stückzahlen je Wohnung
Whg 1–4 sind gleich ausgestattet (Whg 2/4 gespiegelt). Positionen der Schalter sind indikativ; Türen mit Aufschlag liegen jetzt im Türplan vor (`../grundriss_*_tueren.svg`, Stand 2026-11-29), die Symbolpositionen wurden **nicht** angepasst – Schalter sind je Tür auf der Bandgegenseite (Schlossseite) in ca. 0,2 m Abstand vom Türstock zu setzen (siehe Hinweis unten). Penthouse-Räume Eltern/Ankleide/Bad en suite/Kind 1/Kind 2 sind an die um 1,0 m verschobene Wand x = 7,5 angepasst (Symbole innerhalb der Räume). Mindestausstattung (Wohnküche ≥ 8 Steckdosen inkl. Küchengeräte, Schlafen ≥ 6) ist eingehalten; Richtwerte aus E 8015-1 zu prüfen. Küchenzeile an Nordwand der Wohnküche (Annahme).

### Whg 1 (identisch Whg 2, 3, 4)
| Raum | L | S | ST | H | SP | WM | TR | D | TV | GS | K | RM | LF | UV | AL | AS |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Wohnen/Essen/Küche | 3 | 3 | 10 | 1 | 1 |  |  | 1 | 1 |  |  |  |  |  |  |  |
| Schlafen | 1 | 2 | 6 |  |  |  |  |  | 1 |  |  | 1 |  |  |  |  |
| Bad | 2 | 1 | 2 |  |  |  |  |  |  |  |  |  | 1 |  |  |  |
| Flur | 2 | 2 | 1 |  |  |  |  | 1 |  | 1 |  | 1 |  | 1 |  |  |
| Kind | 1 | 1 | 5 |  |  |  |  | 1 | 1 |  |  | 1 |  |  |  |  |
| Abstell | 1 | 1 | 1 |  |  | 1 | 1 |  |  |  |  |  |  |  |  |  |
| Arbeiten | 1 | 1 | 4 |  |  |  |  | 2 |  |  |  |  |  |  |  |  |
| Flur(Eingang) |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |
| Garten Süd (Aussen) |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 |
| **Summe** | **11** | **11** | **29** | **1** | **1** | **1** | **1** | **5** | **3** | **1** | **1** | **3** | **1** | **1** | **1** | **1** |

Steckdosen Wohnküche: 10 (inkl. Küchengeräte). Der Waschmaschinen-/Trockneranschluss liegt im Abstell. Außen-Leuchte/-Steckdose nur im EG (Garten); OG1-Wohnungen haben keine (kein Balkon im Grundriss).

### Penthouse
| Raum | L | S | ST | H | SP | WM | TR | D | TV | GS | K | RM | LF | UV | AL | AS |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Wohnen/Essen/Küche | 5 | 4 | 13 | 1 | 1 |  |  | 2 | 2 | 1 |  | 1 |  | 1 |  |  |
| Eltern | 2 | 2 | 8 |  |  |  |  | 1 | 1 |  |  | 1 |  |  |  |  |
| Ankleide | 1 | 1 | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Bad en suite | 3 | 2 | 3 |  |  |  |  |  |  |  |  |  | 1 |  |  |  |
| Kind 1 | 1 | 1 | 6 |  |  |  |  | 1 | 1 |  |  | 1 |  |  |  |  |
| Kind 2 | 1 | 1 | 5 |  |  |  |  | 1 | 1 |  |  | 1 |  |  |  |  |
| Gäste-Bad | 2 | 1 | 2 |  |  | 1 | 1 |  |  |  |  |  | 1 |  |  |  |
| Arbeiten | 2 | 2 | 6 |  |  |  |  | 3 |  |  |  |  |  |  |  |  |
| Terrasse Süd |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2 | 1 |
| Wohnen/Essen/Küche(Eingang) |  |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |
| **Summe** | **17** | **14** | **45** | **1** | **1** | **1** | **1** | **8** | **5** | **1** | **1** | **4** | **2** | **1** | **2** | **1** |

Kein Abstell im Grundriss: Waschmaschine/Trockner im Gäste-Bad (Annahme). Steckdosen Wohnküche: 13 inkl. Küchengeräte.

### Kern/Allgemein (alle Geschosse)
| Position | Stück |
|---|--:|
| Hausanschlusskasten | 1 |
| Zähler-/Hauptverteiler | 1 |
| Steigleitung (Schachtpunkte, je Geschoss) | 3 |
| Lichtauslässe (Technik, Windfang, Stiegenhaus) | 16 |
| Schalter Technik | 2 |
| Steckdosen Technik/Windfang | 3 |
| Bewegungsmelder | 9 |
| Lift-Anschluss (EG Grube, PH Kopf) | 2 |
| Rauchmelder Stiegenhaus | 3 |
| Außensprechstelle Haustür | 1 |
| Außenleuchte Haustür | 1 |

### Gesamtsumme Gebäude
Lichtauslässe 77, Schalter 60, Steckdosen 164, Herd 5, Geschirrspüler 5, Waschmaschine 5, Trockner 5, Datendosen 28, TV 17, Gegensprechstellen 5, Klingeln 5, Rauchmelder 19, Lüfter 6, Wohnungsverteiler 5, Bewegungsmelder 9, Außenleuchten am Haus 5 (plus 4 Masten im Lageplan), Außensteckdosen 3.

## 4 Offene Prüfpunkte
1. **Netzbetreiber Kärnten Netz:** Netzanschluss anfragen (Leistung, Hausanschlusskasten-Lage, Zählerplätze, Trasse), Anforderungen an Ladeinfrastruktur und PV.
2. **PV-Vorbereitung Flachdach:** Leerrohr vom Dach durch Steigschacht in Technikraum, Zählerplatz Erzeugungsanlage, Wechselrichter-Platz, Statik/Brandschutz/Absturzsicherung zu prüfen.
3. **Blitzschutz und Erdung:** Erfordernis nach Normen/Behörde zu prüfen (äußerer Blitzschutz, Überspannungsschutz, Fundamenterder/Potentialausgleich); in Entwurf nicht enthalten.
4. **Ladeinfrastruktur:** Rohrquerschnitt, Lastmanagement, Abrechnung je Stellplatz und rechtliche Vorgaben zu klären.
5. **Türen/Schalterlagen, Küchenplanung** (Hinweis zum Türplan: Folgende Symbole liegen im Schwenkbereich einer Tür und sind zu versetzen: Whg 1/3 Steckdose Abstell (7,2/9,2) an der Flurtür; Whg 2/4 gespiegelt; PH Steckdose Ankleide (10,7/8,0) am Zweiteingang Stiegenhaus, PH Steckdose Eltern (7,2/6,5) an der Tür zur Ankleide, PH Steckdose Kind 1 (3,0/8,7) an der Tür von Eltern, PH Waschmaschine Gäste-Bad (18,6/9,4) an der Tür vom Wohnen; Küchenzeile Nordwand PH Wohnen vs. Türen Gäste-Bad/Arbeiten in y = 9 klären): Positionen nach Türplan und Küchenplan; UV im Penthouse.
6. **Brandschutz/Rauchmelder:** Ort und Pflicht nach Landesrecht/Norm zu prüfen; Brandschutz Steigschacht.
7. **Lift:** Herstellerangaben (Leistung, Schachtlage), Notruf/Telefon.
8. **Normen:** ÖVE/ÖNORM E 8015-1 / E 8001 (bzw. aktuelle Nachfolgenormen), Mindestausstattung, Fehlerstromschutz, Gleichzeitigkeit – zu prüfen.
9. Beleuchtungsplanung Außen (Lichtverschmutzung/Blendung), Jalousie-/Raffstoreantriebe, Rollläden, Smart-Home: nicht enthalten.
