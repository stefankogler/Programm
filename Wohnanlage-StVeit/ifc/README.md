# IFC-Modell Wohnanlage St. Veit an der Glan (v3)

`wohnhaus.ifc` (IFC4, IfcOpenShell 0.9), Einheit **Meter**, Höhen bezogen auf **OKFF EG = ±0,00**.
Verbindliche Quelle: `../entwurf_final/raumliste.json` (v3), dazu `../entwurf_final/HOEHEN.md`, `../lageplan/lageplan.json` (über `raumliste.json` → `nebengebaeude`, `grundstueck`), `../wandtypen.md`, `../aufbauten/archicad_aufbauten.json`.
Neu erzeugen: `python3 build_ifc.py` · Vorschau: `python3 vorschau.py` (`vorschau.png`: 3D mit Gelände, Längsschnitt y–z bei x = 5,0 durch Terrasse/Balkon/Gelände, Schnittgrundrisse EG/OG1/PH).
Prüfung gegen die Raumliste: `python3 ../pruefung/vergleich_archicad_vs_raumliste.py wohnhaus.ifc` → ALLES STIMMT.

## Koordinaten
Haus-lokal: x West→Ost (0–26), y Süd→Nord (0–13, PH ab 2,2), Ursprung = Schnittpunkt der Wandachsen SW-Ecke. `IfcBuilding "Mehrparteienhaus"` liegt auf dem Grundstück bei (12 | 8) (Grundstück 50 × 40 m, `IfcSite` mit Umriss und Pset). Das Nebengebäude-Gebäude liegt im Grundstücks-Koordinatensystem (Ursprung SW-Ecke Grundstück). Wandlinienzüge der Raumliste = Wandachsen, Dicke symmetrisch.

## Höhen (aus `meta.hoehen`, v3)
| Ebene | Höhe [m] |
|---|---|
| OKFF EG / OG1 / PH | ±0,00 / +3,10 / +6,20 |
| Bodenplatte WU-Beton 40 cm | OK −0,16, UK −0,56 (EG-Wände stehen auf −0,16) |
| Fußbodenaufbau EG | 0,16 darüber (IfcCovering je Raum, OKRD −0,16 bis OKFF) |
| XPS 14 / Magerbeton 10 / Kies 20 | UK −0,70 / −0,80 / −1,00 (je ein IfcCovering unter der Platte) |
| Geschossdecke über EG STB 28 | UK 2,62, OKRD 2,90 (OKRD = OKFF − 0,20) |
| Geschossdecke über OG1 STB 28 | UK 5,72, OKRD 6,00, **ab Knick y = 2,2** |
| **Terrassen-Rohdecke PH (v3, geneigt)** | STB 28 konstant, 2 % nach Süden: OK **6,000 (y = 2,2) → 5,956 (y = 0)**, UK 5,720 → 5,676; im Modell bis y = −0,19 (OK 5,952) |
| Terrassenaufbau (v3) | PIR-Paket 128 mm parallel zur Rohdecke, Stelzlagerzone 20 → 64 mm, Belag 20 mm eben, **Belag-OK 6,168**; Rinne x 0,4–10,4 |
| Dachplatte | 8,82–9,10; Dachaufbau 0,348 (OK Substrat 9,448), Attika OK 9,948, **Liftschachtkopf OK 10,35** (v3) |
| **Balkone OG1 (v3)** | Kragplatte 20 cm konstant, 2 % nach Süden: OK **2,900 → 2,856**, UK 2,700 → 2,656; Belag eben OK 3,07, Stelzlager 130 → 174 mm, Geländer-OK 4,07 |
| **Gelände (v3)** | OK an der Fassade **−0,30**, 2 % Gefälle von der Fassade weg (Süd-Grenze −0,46, West/Ost −0,54) |
| **Sockel (v3)** | Abdichtung/Sockelprofil OK 0,00 (30 cm über Gelände), UK −0,70 |
| **EG-Terrassen (v3)** | Belag-OK −0,20 an der Fassade → −0,244 am Rand (2 % wie Gelände), Aufbau 0,10; Stufe/Rampe zur Terrassentür offen |
| **Eingänge (v3)** | Haustür Nord und Garage/Zugang: Belag-OK außen −0,02 mit Entwässerungsrinne |

## Inhalt (Elementanzahl)
- **Haus-Geschosse EG / OG1 / PH (1:1 aus Raumliste, Zählung durch das Vergleichsskript bestätigt):**
  - IfcWall 28 / 28 / 23 (je Wand ein Element mit `Pset_Wohnanlage.RaumlisteID`, Typ, `Archicad_Bauteil`, `z_von`/`z_bis`; AW mit IfcMaterialLayerSet 38 cm; W-PH-14 mit `vorsatzschale=true` zusätzlich IfcCovering CLADDING 75 mm). **v3:** OG1-Wände im Südstreifen y 0–2,2 haben einen geneigten Wandkopf (Profil, +5,72 → +5,676); W-PH-11 (x = 5,5) läuft durchgehend y 6,5–13 mit Durchgang 1,3 m (Statik-Vermerk im Pset). WTW/KW-Wände tragen `Zuordnung_Abschnitte` (Klasse je Abschnitt) und `Zuordnung_Regel`.
  - IfcDoor 26 / 25 / 18 (Wohnungs-, Haus-, Innen-, Liftschiebetüren, 2 Öffnungen ohne Türblatt PH: T-PH-06 2,0 m und T-PH-07 1,3 m mit Sturz-Vermerk)
  - IfcWindow 21 / 21 / 18 · IfcSpace 26 / 26 / 19 mit `Qto_SpaceBaseQuantities.NetFloorArea` (netto; OG1-Räume im Südstreifen mit geneigter Decke, `Pset_Wohnanlage_Decke.Lichte_Höhe_Südrand_m`)
  - IfcFurniture 58 / 58 / 38, IfcCovering Fußbodenaufbau je Raum 26 / 26 / 19 (mit IfcRelCoversSpaces)
- **Geneigte Platten (v3, als IfcSlab mit Profil im y–z-Schnitt, Extrusion in x):** Terrassendecke PH (2 % nach Süden, Knick y = 2,2) und 2 Balkon-Kragplatten (2 % nach außen). Neigung als Property (`Neigung_Prozent`, `Neigung_Grad`, `Neigungsrichtung`, OK/UK an beiden Kanten) im `Pset_Wohnanlage`. Weitere IfcSlab: Bodenplatte, Decke über EG, Decke über OG1, Dachplatte, Zwischenpodeste, Nebengebäude-Platten.
- **IfcCovering v3:** Terrassenaufbau PH in drei Teilen (PIR-Paket parallel zur Rohdecke INSULATION, Stelzlagerzone, Belag eben), je Balkon Abdichtung/Schutzlage + Stelzlagerzone + Belag, Dachaufbau Gründach, 2 EG-Terrassenbeläge (geneigt, parallel zum Gelände), **4 Sockelabdichtungen/Sockelprofile (CLADDING, Süd/Nord/West/Ost, z −0,70…0,00)**, Eingangspodest Haustür.
- **Gelände (v3):** `IfcSite` mit Body-Repräsentation als Dreiecksnetz (`IfcTriangulatedFaceSet`, 58 Dreiecke, Loch = Baukörper) neben dem FootPrint-Umriss; Höhe = −0,30 − 2 % × Abstand zur Außenkante Fassade (Näherung, Ecken euklidisch). Werte und Annahmen in `Pset_Wohnanlage_Gelaende`.
- IfcBuildingElementProxy: Attika, Liftgrube, **Liftschachtkopf (OK 10,35)**, **5 Entwässerungsrinnen** (Dachterrasse PH, Haustür Nord, 2 Garagentore, Tür Müll-/Fahrradraum). IfcRailing: 2 Balkongeländer 1,00 m + Geländer Dachterrasse (Annahme).
- Stiegenhaus schematisch: je 1 IfcStair (HALF_TURN) mit 2 IfcStairFlight + Podest für EG→OG1 und OG1→PH, Treppenöffnungen in den Decken. Lift: IfcTransportElement (Kabine schematisch).
- 6 IfcZone: Wohnung 1–4, Penthouse, Allgemein (Kern) mit den IfcSpace und Nettoflächensumme (130,68 / 216,32 / 103,10 m²).
- Nebengebäude (eigenes IfcBuilding, 3 Geschosse "Garage", "Muell-Fahrradraum", "Carport"): Garage 5,6 × 5,4 m (4 Wände, Bodenplatte, Flachdach, 2 Garagentore, 2 Stellplatz-Spaces), Müll-/Fahrradraum 5,6 × 2,2 m (4 Wände, Dach, Tür West), Carport 5 × 10 m offen (6 Stützen, Dach, 4 Stellplatz-Spaces).
- **Gesamt: 725 IfcProduct, davon 134 IfcOpeningElement (591 übrige):** 87 IfcWall (79 Haus + 8 Nebengebäude), 72 IfcDoor (69 Haus + 3 Nebengebäude), 60 IfcWindow, 79 IfcSpace, 154 IfcFurniture, 92 IfcCovering (v2: 81), 14 IfcSlab, 8 IfcBuildingElementProxy (v2: 3), 3 IfcRailing, 6 IfcColumn, 2 IfcStair, 4 IfcStairFlight, 1 IfcTransportElement, 1 IfcSite (mit Geländekörper), 2 IfcBuilding, 6 IfcBuildingStorey, 6 IfcZone.

## Validierung
`ifcopenshell.validate` (inkl. EXPRESS-Regeln): 0 Meldungen. Alle 715 Produkte mit Geometrie tessellierbar (0 Fehler; inkl. Geländenetz und der geneigten Profile). Vergleichsskript: alle 12 Zeilen (Wand/Tür/Fenster/Space je Geschoss) OK, ALLES STIMMT; die Nebengebäude-Geschosse heißen bewusst nicht wie EG/OG1/PH, damit sie das Skript nicht stören.

## Import in Archicad
Ablage > Öffnen/Zusammenführen > IFC-Modell. Einheit Meter. Der Import liefert nur Rohbaugeometrie (Quader-Extrusionen); die Schichtaufbauten stehen als `IfcMaterialLayerSet` und `Pset_Wohnanlage` im Modell, die Archicad-Verbundbauteile entstehen nach `../archicad/AUFBAU_ANLEITUNG.md`.

## Annahmen / Einschränkungen
- Nicht in der Raumliste enthalten (Annahmen, im Modell als Pset-Hinweis markiert): Möbelhöhen, Fenster-/Türrahmen, Türhöhe 2,10 m, Treppenmaße, Kabine, Dachterrassen-Geländer, EG-Terrassenbelag 0,10 dick, Nebengebäude-Dicken/-Höhen, Carport-Stützen, Attika-Geometrie, **Sockeldicke 2 cm, Eingangspodest 10 cm / 1,5 × 1,0 m, Rinnenmaße (10 cm breit)**.
- **Geneigte Platten:** Plattendicke bleibt vertikal 28 bzw. 20 cm; die Neigung (2 %) setzt sich bis zur Außenkante der Fassade (y = −0,19) fort (Terrasse OK 5,952, Balkon OK 2,896). Das Terrassenplatten-Ende liegt bei y = 2,2 (Knick); die Decke über OG1 beginnt dort (v2: 2,01). Zwischen Knick und PH-Außenwand (y 2,01–2,2) steht die PH-Wand 4 mm über der Rohdecke (Näherung).
- **Gelände** ist ein einfaches Dreiecksnetz ohne Wege, Nebengebäude-Einbindung und Vermessung (Höhenbezug, Gefälle 2 % = Annahmen). Die Nebengebäude-Bodenplatten liegen im IFC bei OK 0,00 (Höhenlage Garage/Weg offen, E-2).
- Wandgeometrie = Rohbaudicke aus `dicke_cm` (WTW/Kern 25, TIW 20, NIW 11,5, AW 38); die Dämm-/Vorsatzschichten von WTW 34 / STW 37 liegen im IFC nicht als Geometrie vor (nur Property `Archicad_Bauteil`). **Referenzlinie/Kernlage:** IFC-Wandachse = Mitte des 25-cm-Stahlbetonkerns; die Archicad-Verbünde WTW 34 / STW 37 sind 34/37 cm dick (Kernmitte 30/45 mm von der Verbundmitte versetzt): beim Archicad-Aufbau zuerst eine Probewand bauen und die Referenzlinie prüfen (`../archicad/AUFBAU_ANLEITUNG.md`, Abschnitt 4). AW-Enden sind zur Eckausbildung um 0,19 m verlängert (Achslänge im Pset).
- Plattenaußenmaße = Außenkante der Außenwände (−0,19 … 26,19 / 13,19), kein Bodenplattenüberstand.
- **Wandtyp→Archicad-Mapping für `WTW/KW`** (STW 37 / WTW 34 / KW 25): je Wand alle Abschnitte entlang der Achse klassifiziert (Räume beidseits), die Wand erhält die höchste Klasse STW > WTW > KW; Abschnittsliste je Wand im Pset und in `../archicad/build_plan.json`. Ergebnis (je EG/OG1/PH): STW 37 = Wände x = 11 (y 0–13, EG/OG1; PH y 6,5–13) und x = 15; WTW 34 = Querwand y = 2,5 (PH y = 6,5), x = 13 (EG/OG1) bzw. W-PH-14; KW 25 = Kern-Kern-Wände (Details Anleitung Abschnitt 5).
- Auffälligkeit `aufbauten/archicad_aufbauten.json`: Verbund "BP 80 WU-XPS" nennt `gesamtdicke_mm` 800, die Schichtsumme ist 1000,2 (Kies 200 mm zusätzlich); TD 46 und BA 37 sind dort noch Stand v2 (Gefälle in Dämmung bzw. Gefällemörtel); Datei wurde nicht geändert (v3-Werte aus `raumliste.json`).
- Hinweis `OperationType`: Betrachter steht auf der Aufschlagseite, Blick auf die Tür; maßgeblich ist der Klartext im Pset.
