# Aufbauanleitung Archicad 29 (für die lokale Claude-Sitzung mit Tapir)

Projekt Mehrparteienhaus St. Veit an der Glan (EG 2 Whg, OG1 2 Whg, Penthouse), Grundstück 50 x 40 m.
Ziel: Das Archicad-Modell stimmt in Geschossen, Höhen, Wänden, Türen, Fenstern und Zonen mit `entwurf_final/raumliste.json` überein.

## 0. Grundregeln

- **Verbindliche Quelle:** `entwurf_final/raumliste.json` (v2) und `entwurf_final/HOEHEN.md`. Der maschinenlesbare Auszug ist `archicad/build_plan.json` (Meter, aus der Raumliste abgeleitet, Skript `archicad/gen_build_plan.py`). Bei Widerspruch gilt die Raumliste. Raumprogramm, Wandlagen und Höhen nicht ändern.
- Das IFC `ifc/wohnhaus.ifc` (Skript `ifc/build_ifc.py`) ist eine Kontrollvorlage: gleiche Daten, gleiche Anzahl. Es kann in Archicad geöffnet werden, um Lage und Höhen zu vergleichen, ist aber nur Rohbaugeometrie. Das Modell wird mit echten Archicad-Bauteilen (Verbundbauteile) aufgebaut.
- Nach **jedem Schritt** prüfen (Abschnitt 8). Nichts als „erledigt“ melden, was nicht in Archicad kontrolliert wurde (Elementanzahl, Höhe, Ansicht).
- Stil (Schwarz-Weiß, Möbel farbig) siehe `archicad/STIL_ENTWURF.md`; wird erst nach dem Modellaufbau eingerichtet.
- Alle Annahmen in der Raumliste (`meta.annahmen`) bleiben Annahmen, auch im Archicad-Modell (Türhöhe 2,10 m, Fensterlagen, Möbel).

## 1. Vorbereitung und Tapir

1. Archicad 29 starten, neues Projekt: Einheiten Meter (Länge m, Fläche m², Winkel Grad), Raster/Genauigkeit 3 Stellen.
2. **Tapir-Befehle ermitteln, nichts erfinden.** Die Eingabeschemas der Tapir-Befehle (Befehlsnamen und Parameter) stehen im Add-on und können aus `C:\Users\s.kogler\Downloads\tapir\TapirAddOn_AC29_Win.apx` gelesen werden (zusätzlich die Tapir-Dokumentation zu dieser Version). Erst die tatsächlich vorhandenen Befehle auflisten, dann je Arbeitsschritt (Geschosse, Bauteile, Wände, Platten, Türen/Fenster, Zonen, Objekte) festhalten, ob ein Tapir-Befehl dafür existiert und welche Parameter er verlangt. Befehle oder Parameter, die im Schema nicht stehen, werden nicht verwendet.
3. Verbindung testen (z. B. einen lesenden Befehl wie Projektinfo/Geschosse abfragen, sofern im Schema vorhanden) und das Ergebnis dokumentieren.
4. Was Tapir nicht kann (typisch zu prüfen: Verbundbauteile anlegen, Baustoffe, Stiftsatz, Grafische Überschreibung, Layouts, Referenzlinienlage): kurze manuelle Anleitung für die Benutzeroberfläche schreiben oder über IFC-Import bzw. die Archicad-Python-API lösen, und dem Auftraggeber melden.
5. `build_plan.json` einlesen (Python 3). Alle Zahlen für Positionen, Höhen und Anzahl kommen daraus, nicht aus dem Gedächtnis.

## 2. Koordinaten, Ursprung, Offset

- **Haus-lokal** (Raumliste): x West→Ost 0–26, y Süd→Nord 0–13 (Penthouse ab y = 2,2), Einheit m. Der Punkt (0|0) ist der Schnittpunkt der Wandachsen der Südwestecke.
- **Projektnullpunkt in Archicad = Haus-Ursprung (0|0).** Dann sind die Werte aus `build_plan.json` ohne Umrechnung zu verwenden.
- Wandachse = Linienzug der Raumliste. Die Außenwand (38 cm) liegt mit je 19 cm beiderseits der Achse. Außenkante Baukörper: x −0,19 … 26,19, y −0,19 … 13,19.
- **Grundstück:** Das Haus liegt auf dem Grundstück bei (12 | 8). Grundstückskoordinaten = Haus-lokal + (12, 8). Nur für Nebengebäude, Lageplan und Zufahrt relevant; `build_plan.json → nebengebaeude` enthält beide Systeme (`rect_abs`, `rect_lokal`). Das Grundstück 0–50 x 0–40 liegt dann in Haus-lokal bei −12 … 38 / −8 … 32.
- Höhen: OKFF EG = ±0,00 (Geschossbezug, Projekt-Nullpunkt Z = 0). Keine Geländehöhe ansetzen (Gelände = OKFF EG ist Annahme, zu klären).

## 3. Geschosse

Geschosse anlegen bzw. anpassen (Namen exakt wie unten, weil das Vergleichsskript die Geschosse am Namen erkennt):

| Name | Höhe (OKFF) | Höhe bis nächstes Geschoss |
|---|---|---|
| EG | ±0,00 | 3,10 |
| OG1 | +3,10 | 3,10 |
| PH | +6,20 | (Dach, siehe Abschnitt 7) |

Geschosshöhe 3,10 ist verbindlich (alle Geschosse). Wände reichen **nicht** exakt von Geschoss zu Geschoss, sondern von OKRD (Rohdecke) bis UK der Rohdecke darüber; die Basis/Oberkante der Wände wird relativ zum Geschoss gesetzt (Werte `basis_relativ_geschoss_m` und `hoehe_m` je Wand in `build_plan.json`):

| Geschoss | Wand von (abs.) | Wand bis (abs.) | Basis relativ zum Geschoss | Höhe |
|---|---|---|---|---|
| EG | −0,16 (OKRD Bodenplatte) | +2,62 | −0,16 | 2,78 |
| OG1 | +2,90 (OKRD) | +5,72 | −0,20 | 2,82 |
| PH | +6,00 (OKRD) | +8,82 | −0,20 | 2,82 |

Lichte Raumhöhe überall 2,61 m = 3,10 − 0,20 − 0,28 − 0,01 (EG: 0,16 Fußbodenaufbau statt 0,20, Wände stehen auf −0,16, lichte Höhe ebenfalls 2,61).

## 4. Verbundbauteile (Archicad-Bauteile)

Vorlage: `aufbauten/archicad_aufbauten.json` (Schichten außen→innen bzw. oben→unten mit Dicken in mm). Pro Eintrag ein Verbundbauteil gleichen Namens anlegen, Baustoffe mit passender Schraffur/Füllung (Stil siehe `STIL_ENTWURF.md`: im Entwurf wird der tragende Kern schwarz). Den **Kern** (tragender Stahlbeton) als Kernschicht markieren.

| Archicad-Name | Verwendung | Gesamtdicke | Kern / Hinweis |
|---|---|---|---|
| AW 38 STB-WDVS | Außenwände | 380 mm | Stahlbeton 200 |
| WTW 34 STB-VS | Wohnungstrennwand (Wohnung↔Wohnung, Kern↔Wohnung) | 340 mm | Stahlbeton 250; Vorsatzschale 75 mm (Dämmung 50 + GKP 25) |
| STW 37 STB-MW | Stiegenhauswand (Wohnung↔Stiegenhaus) | 370 mm | Stahlbeton 250; Mineralwolle 100 |
| GD 49 STB-FBH | Geschossdecken über EG und OG1 | 490 mm | Stahlbeton 280; Fußbodenaufbau 200 oben, Putz 10 unten |
| FD 64 STB-Gruendach | Dachplatte Penthouse | 638 mm | Stahlbeton 280; Dachaufbau 348 |
| TD 46 STB-Terrasse | Terrassendecke PH (Dach über OG1) | 458 mm | Stahlbeton 280; Aufbau 168 (Belag-OK +6,168) |
| BP 80 WU-XPS | Bodenplatte EG | 800 mm (Schichtsumme 1000,2 mit Kies) | WU-Beton 400; siehe Hinweis |
| BA 37 STB-Kragplatte | Balkone OG1 | 370 mm | Stahlbeton-Kragplatte 200; Belagaufbau 170 darüber |

**Nicht in `archicad_aufbauten.json` enthalten, daher als Einfachbauteile anzulegen** (Werte aus `wandtypen.md`/`wandtypen.json`):

| Archicad-Name | Verwendung | Dicke |
|---|---|---|
| TIW 20 STB | tragende Innenwand, Stahlbeton C30/37 | 200 mm |
| NIW 11,5 | nichttragende Innenwand (Ziegel/Trockenbau inkl. Putz) | 115 mm |
| KW 25 STB | Kernwand Kern↔Kern (Lift/Technik/Schacht/Stiegenhaus untereinander), nur Stahlbeton | 250 mm |

**Hinweis Bodenplatte:** Der Name „BP 80“ meint 0,80 m (Fußbodenaufbau 0,16 + WU-Beton 0,40 + XPS 0,14 + Magerbeton 0,10); die Rollierung Kies 0,20 steht zusätzlich in der Schichtliste (Summe 1,0002 m). Entscheiden: Kies als letzte Schicht im Verbund (dann Gesamtdicke 1,00) oder als eigene Platte darunter. Dem Auftraggeber melden; die Datei `archicad_aufbauten.json` wurde nicht verändert.

**Wanddicke und Referenzlinie:** Die Raumliste führt für Wohnungstrenn- und Kernwände nur den Rohbau (25 cm Stahlbeton), die Verbundbauteile WTW 34 / STW 37 sind mit Dämmung/Vorsatzschale dicker (34 bzw. 37 cm). Die **Achse des Stahlbetonkerns** liegt auf dem Linienzug der Raumliste, die Zusatzschichten liegen auf der Wohnungsseite außerhalb der 25 cm. Vorgehen: Referenzlinie auf die Mitte des Kerns setzen, falls Archicad (in den Wandeinstellungen) diese Lage anbietet; sonst Referenzlinie versetzen und die Lage am Ergebnis messen (Kernoberfläche muss ±12,5 cm zur Achse liegen). Bei AW: Referenzlinie in der Mitte der 38 cm. Die Wirkung vor dem Massenaufbau an **einer** Wand prüfen.

## 5. Mapping Wandtyp (Raumliste) → Archicad-Bauteil

Das Feld `archicad_bauteil` je Wand steht fertig in `build_plan.json → elemente.<Geschoss>.waende`. Regeln (identisch zum IFC-Skript):

| Raumliste `typ` | Bedingung | Archicad-Bauteil | Dicke (Rohbau) | tragend |
|---|---|---|---|---|
| AW | – | AW 38 STB-WDVS | 38 cm | ja |
| WTW/KW | Stiegenhaus ↔ Wohnung | STW 37 STB-MW | 25 cm Kern | ja |
| WTW/KW | Wohnung ↔ Wohnung; Technik/Lift/Schacht ↔ Wohnung | WTW 34 STB-VS | 25 cm Kern | ja |
| WTW/KW | Kern ↔ Kern | KW 25 STB | 25 cm | ja |
| TIW | – | TIW 20 STB | 20 cm | ja |
| NIW | – | NIW 11,5 | 11,5 cm | nein |

Die Zuordnung WTW/KW → WTW 34 / STW 37 / KW 25 ist abgeleitet (Raumliste führt nur „WTW/KW“); bei Zweifel mit dem Auftraggeber klären. Die eine Wand mit `vorsatzschale: true` (W-PH-14, x = 11, y 2,2–6,5, Penthouse) bekommt die Vorsatzschale (Mineralwolle 50 + GKP 2 x 12,5 = 75 mm) auf der Westseite (Wohnen/Essen).

## 6. Reihenfolge des Aufbaus

Immer ein Geschoss abschließen und prüfen (Abschnitt 8), dann das nächste.

**6.1 Bodenplatte (EG-Ebene, vor den EG-Wänden)**
- Platte mit Verbund BP 80 WU-XPS, Umriss `build_plan.json → platten[PL-BP].polygon` (−0,19/−0,19 bis 26,19/13,19).
- **Höhen:** WU-Beton-Bodenplatte **Oberkante −0,16, Unterkante −0,56**; darüber Fußbodenaufbau 0,16 bis OKFF ±0,00; darunter XPS bis −0,70, Magerbeton bis −0,80, Kies bis −1,00. Die Oberkante des Verbundbauteils liegt damit bei ±0,00 (Fußbodenaufbau ist Teil des Verbunds). Nach dem Setzen die Höhe der WU-Beton-Schicht kontrollieren: OK −0,16, nicht ±0,00.
- Liftgrube: Annahme −1,50 unter OKFF im Schacht K:LI (x 13–15, y 4–6,5), nur falls modelliert; als Annahme kennzeichnen.

**6.2 EG**
1. Wände aus `elemente.EG.waende` (28): Linienzug start→ende, Bauteil `archicad_bauteil`, Basis −0,16, Höhe 2,78. AW-Enden an den Ecken um 0,19 m verlängern (`aw_enden_verlaengern_um_m`) bzw. die Ecken per Verschneidung sauber ausbilden. Priorität/Verschneidung (tragende Wände vor Trennwänden) prüfen.
2. Fenster (21) und Türen (26) in die Wände setzen (Abschnitt 6.6).
3. Zonen (26) anlegen (Abschnitt 6.7).
4. Terrassen auf Gelände EG (`terrassen_eg`, 2 Stück, Belag-OK −0,03, Annahme) falls modelliert.
5. Prüfung Abschnitt 8, IFC-Export und Vergleich.

**6.3 Geschossdecke über EG (im Geschoss OG1)**
- Platte GD 49 STB-FBH, Umriss `platten[PL-GD1]`: Oberkante Verbund = OKFF OG1 (+3,10), Dicke 0,49 → Rohdecke OK +2,90 / UK +2,62 (Dicke 0,28), Putz bis +2,61.
- Treppenöffnung (x 11,125–14,875, y 8,4–12,875) im Kern ausnehmen.

**6.4 OG1**
Wie EG: Wände (28, Basis −0,20, Höhe 2,82), Fenster 21, Türen 25, Zonen 26. Dann **Balkone** (6.8) in OG1.

**6.5 Geschossdecke über OG1 und Terrassendecke (im Geschoss PH)**
- Platte GD 49 STB-FBH über y 2,01–13,19 (`PL-GD2`, Rohdecke OKRD +6,00, UK +5,72), Treppenöffnung wie oben.
- Terrassendecke `PL-TD` (y −0,19–2,01): Verbund TD 46 STB-Terrasse, Rohdecke OKRD +6,00, **kein Deckenversprung**, Belag-OK +6,168, Aufbau 0,168, Gefälle 2 % nach Süden, Entwässerungsrinne vor den Fenstertüren (x 0,4–10,4). Geländer Dachterrasse 1,00 m ist Annahme.

**6.6 Fenster, Türen**
- Positionen aus `elemente.<Geschoss>.fenster` (Wand, `achse_koordinate`, `von_m`–`bis_m` längs der Wandachse, Brüstung, Höhe, Art F/FT/EV) und `tueren` (Wand-ID, `position_mitte`, Breite, Höhe 2,10 m). Jeder Eintrag nennt die Wirtswand (`wand_id`).
- Aufschlag: `aufschlag.band_bei` = Seite des Türbands entlang der Wand (kleineres/größeres x bzw. y), `schwenkt_nach` = Seite, zu der das Blatt öffnet, `schwenkt_in_raum` = Zielraum. Je Aufschlagkombination eine Tür im Plan optisch kontrollieren (Schwingbogen, Spiegelung).
- Lift = Schiebetür (kein Aufschlag). In PH gibt es eine **Öffnung 2,40 m** (T-PH-06, Wand y = 6,5) ohne Türblatt mit Sturz/Unterzug (Statiker): als Tür-/Öffnungsobjekt ohne Blatt setzen, damit die Anzahl der Türen stimmt (die Raumliste zählt sie als Tür).
- Fenstergrößen: F Brüstung 0,90/Höhe 1,50, FT 0/2,20, EV 0/2,40 (aus der Raumliste, nicht aus den Fenster-Annahmen schätzen).

**6.7 Zonen**
- Je Eintrag in `elemente.<Geschoss>.raeume` eine Zone, Name = `name`, Nummer = `id`, Kategorie nach `wohnung` (Whg 1–4, PH, Kern → Zonengruppe „Wohnung 1“ … „Penthouse“, „Allgemein (Kern)“). Anzahl 26 / 26 / 19.
- Die Fläche der Raumliste ist **Achsmaß** (Rechteck bis Wandachse, z. B. Wohnnutzfläche 148 m² je Regelwohnung); Archicad liefert Nettoflächen. Erwartete Nettofläche je Raum: `rect_netto` (siehe auch IFC `NetFloorArea`); Summen je Wohnung im IFC: Whg 1–4 je 130,68 m², Penthouse 216,32 m², Kern 103,10 m². Abweichung bis ca. ±1 % ist durch Wandverschneidung erklärbar, mehr melden.
- Der Zonenrand liegt in Archicad an der Wandinnenseite (Nettozone, Ergebnis wie `rect_netto`).

**6.8 Balkone OG1 und Terrassen**
- 2 Balkone (B-OG1-1 Whg 3 x 0–11, B-OG1-2 Whg 4 x 15–26), je 2,2 m tief, auf der Südseite: Kragplatte BA 37 STB-Kragplatte, **Kragplatte 20 cm: OK +2,90, UK +2,70**, Belag-OK +3,07 (3 cm unter OKFF), Geländer 1,00 m (OK +4,07). Isokorb Typ K thermisch getrennt (Annahme, Hersteller/Statik offen): als Eigenschaft/Text an der Platte vermerken, nicht modellieren.
- Umriss laut `balkone_og1[].polygon` (bis zur Außenkante der AW, y −0,19).

**6.9 Dach (Geschoss PH, oben)**
- Dachplatte `PL-DACH`: Verbund FD 64 STB-Gruendach, Rohdecke OKRD **+9,10**, UK +8,82, Dachaufbau 0,348 → OK Substrat +9,448; Attika umlaufend H 0,50 über Substrat, d 0,25, OK +9,948 (Annahme).
- Gebäudehöhe 9,45 m (mit Attika 9,95 m) über OKFF EG. Liftschachtkopf ragt ca. 0,8 m über das Dach (Annahme).

**6.10 Kern: Stiegenhaus und Lift**
- Wände des Kerns kommen aus der Raumliste (x = 11, 15, Querwände y = 2,5 / 4 / 6,5 und Lift 13–15 x 4–6,5).
- Treppe schematisch (`build_plan.json → stiegenhaus`): zweiläufig, 2 x 9 Steigungen (17,2 cm), Auftritt 28 cm, Laufbreite 1,20 m, Zwischenpodest, EG→OG1 und OG1→PH. Nur ein Platzhalter, keine Ausführung.
- Lift: Schacht als Raum/Zone K:LI, Kabine optional als Objekt.

**6.11 Nebengebäude (Garage, Müll-/Fahrradraum, Carport)**
- Daten in `build_plan.json → nebengebaeude` (absolut und lokal). Garage 41,4–47,0 / 7,6–13,0 (abs), Müll-/Fahrradraum 41,4–47,0 / 5,4–7,6, Carport 34,5–39,5 / 24–34 (offen, 4 Stellplätze).
- Wanddicke 0,25, Wandhöhe 2,60, Flachdach 0,20, Bodenplatte 0,20 sind **Annahmen**. Garage: 2 Tore Nord; Müll/Fahrrad: Tür West; Carport: 6 Stahlstützen 20 x 20, Dach OK 2,65.
- Diese Elemente in eigenen Geschossen/Ebenen oder Ebene „Nebengebäude“ halten, damit sie die Zählung EG/OG1/PH nicht verfälschen (das Vergleichsskript erkennt die Geschosse am Namen „eg“, „og1“, „ph“; Nebengebäude-Geschosse deshalb z. B. „Garage“, „Muell-Fahrradraum“, „Carport“ nennen, nicht „EG Garage“).

**6.12 Möbel**
- `elemente.<Geschoss>.moebel` (58 / 58 / 37): `art`, `raum`, `rect` (Haus-lokal). Objekte aus der Archicad-Bibliothek passend wählen (Küche, Insel, Sofa, Bett, Schrank, WC, Waschtisch, Dusche, Wanne, Waschmaschine, Trockner, Esstisch, Couchtisch, Sessel, Kommode, Regal, Schreibtisch), auf die Ebene „Möbel_Farbe“ (siehe `STIL_ENTWURF.md`). Das Vergleichsskript zählt Möbel nicht; Zählung manuell gegen `soll_anzahl`.

## 7. Wichtige Höhen auf einen Blick (OKFF EG = ±0,00)

| Ebene | Höhe |
|---|---|
| WU-Bodenplatte UK / OK | −0,56 / −0,16 |
| XPS / Magerbeton / Kies UK | −0,70 / −0,80 / −1,00 |
| OKFF EG / OG1 / PH | 0,00 / +3,10 / +6,20 |
| OKRD OG1 / PH | +2,90 / +6,00 |
| UK Rohdecke über EG / OG1 / PH | +2,62 / +5,72 / +8,82 |
| OKRD Dach / OK Substrat / OK Attika | +9,10 / +9,448 / +9,948 |
| Balkon Kragplatte OK / UK / Belag / Geländer | +2,90 / +2,70 / +3,07 / +4,07 |
| Terrasse PH Belag-OK | +6,168 |

## 8. Prüfschritte nach jedem Geschoss

1. **Elementanzahl in Archicad** (Interaktive Liste/Schedule oder per Tapir-Abfrage, sofern im Schema vorhanden) gegen `build_plan.json → soll_anzahl` bzw. `raumliste.json`:

| Geschoss | Wände | Türen | Fenster | Zonen | Möbel |
|---|---|---|---|---|---|
| EG | 28 | 26 | 21 | 26 | 58 |
| OG1 | 28 | 25 | 21 | 26 | 58 |
| PH | 23 | 17 | 18 | 19 | 37 |
| gesamt | 79 | 68 | 60 | 71 | 153 |

   Türen inkl. Lift (je Geschoss 1), Haustür (EG), Wohnungstüren und PH-Öffnung. Wenn Archicad Wände an Kreuzungen teilt oder zusammenführt, weichen die Wandzahlen ab: dann Wandlinien so modellieren, dass je Raumlisten-Wand genau eine Archicad-Wand entsteht (nicht durchgehende Wände über mehrere Raumlisten-Wände ziehen).
2. **Höhen:** Stichprobe je Geschoss: Wandbasis/-oberkante, Plattenober- und -unterkante (Tabelle Abschnitt 7), Bodenplatte OK −0,16.
3. **IFC-Export** des Archicad-Modells (Ablage > Speichern unter > IFC, Übersetzer so wählen, dass Geschosse als IfcBuildingStorey, Zonen als IfcSpace und Wände als IfcWall exportiert werden; Geschossnamen EG/OG1/PH unverändert lassen).
4. **Vergleichsskript** (das Skript nicht ändern):
   `python pruefung\vergleich_archicad_vs_raumliste.py <archicad_export.ifc>`
   Es zählt je Geschoss IfcWall (inkl. IfcWallStandardCase), IfcDoor, IfcWindow, IfcSpace gegen die Raumliste und endet mit „ALLES STIMMT“ oder „ABWEICHUNGEN gefunden“. Die Referenz `ifc/wohnhaus.ifc` besteht diese Prüfung (28/26/21/26, 28/25/21/26, 23/17/18/19).
5. Abweichungen zuerst im `build_plan.json` nachsehen (ID, Wand, Raum), nicht „anpassen, bis es passt“. Meldung an den Auftraggeber: Anzahl je Typ je Geschoss, Abweichung und Ursache.
6. Zwischenstand sichern (Projekt speichern, IFC ablegen), dann nächstes Geschoss.

## 9. Offene Punkte (an den Auftraggeber melden, nicht selbst entscheiden)

- `archicad_aufbauten.json`: BP 80 – Gesamtdicke 800 gegen Schichtsumme 1000,2 (Kies 200 zusätzlich).
- Wanddicke Raumliste (25 cm Rohbau) gegen Verbunddicke WTW 34 / STW 37 (Referenzlinie am Kern, Zusatzschichten auf der Wohnungsseite).
- Wandtypen TIW 20, NIW 11,5, KW 25 existieren noch nicht als Verbundbauteile.
- Mapping WTW/KW → WTW 34 / STW 37 / KW 25 ist abgeleitet.
- Annahmen: Türhöhe, Fenster-/Türlagen, Aufschlag, Möbel, Nebengebäude-Maße, Attika, Liftgrube/-kopf, Treppenmaße, Dachterrassen-Geländer, Gelände = OKFF EG, Lage des öffentlichen Wegs (Ostgrenze).
- Offene Statik-/Hersteller-Punkte: Isokorb Typ K, Öffnung 2,40 m in tragender Wand PH (Sturz/Unterzug), Liftmaße.
- Tapir: welche Befehle im Schema der installierten Version existieren, siehe Abschnitt 1; Fehlendes manuell oder über IFC lösen.
