# IFC-Modell Wohnanlage St. Veit an der Glan (v2)

`wohnhaus.ifc` (IFC4, IfcOpenShell 0.9), Einheit **Meter**, Höhen bezogen auf **OKFF EG = ±0,00**.
Verbindliche Quelle: `../entwurf_final/raumliste.json` (v2), dazu `../entwurf_final/HOEHEN.md`, `../lageplan/lageplan.json` (über `raumliste.json` → `nebengebaeude`, `grundstueck`), `../wandtypen.md`, `../aufbauten/archicad_aufbauten.json`.
Neu erzeugen: `python3 build_ifc.py` · Vorschau: `python3 vorschau.py` (`vorschau.png`: 3D + Schnittgrundrisse EG/OG1/PH).
Prüfung gegen die Raumliste: `python3 ../pruefung/vergleich_archicad_vs_raumliste.py wohnhaus.ifc` → ALLES STIMMT.

## Koordinaten
Haus-lokal: x West→Ost (0–26), y Süd→Nord (0–13, PH ab 2,2), Ursprung = Schnittpunkt der Wandachsen SW-Ecke. `IfcBuilding "Mehrparteienhaus"` liegt auf dem Grundstück bei (12 | 8) (Grundstück 50 × 40 m, `IfcSite` mit Umriss und Pset). Das Nebengebäude-Gebäude liegt im Grundstücks-Koordinatensystem (Ursprung SW-Ecke Grundstück). Wandlinienzüge der Raumliste = Wandachsen, Dicke symmetrisch.

## Höhen (aus `meta.hoehen`)
| Ebene | Höhe [m] |
|---|---|
| OKFF EG / OG1 / PH | ±0,00 / +3,10 / +6,20 |
| Bodenplatte WU-Beton 40 cm | OK −0,16, UK −0,56 (EG-Wände stehen auf −0,16) |
| Fußbodenaufbau EG | 0,16 darüber (IfcCovering je Raum, OKRD −0,16 bis OKFF) |
| XPS 14 / Magerbeton 10 / Kies 20 | UK −0,70 / −0,80 / −1,00 (je ein IfcCovering unter der Platte) |
| Geschossdecken STB 28 | UK 2,62–OKRD 2,90 (OG1) bzw. 5,72–6,00 (PH); OKRD = OKFF − 0,20 |
| Dachplatte | 8,82–9,10; Dachaufbau 0,348 (OK Substrat 9,448), Attika OK 9,948 |
| Terrassendecke PH | Rohdecke OKRD 6,00, Aufbau 0,168, Belag-OK 6,168 |
| Balkone OG1 | Kragplatte 20 cm OK 2,90 / UK 2,70, Belag-OK 3,07, Geländer-OK 4,07 |

## Inhalt (Elementanzahl)
- **Haus-Geschosse EG / OG1 / PH (1:1 aus Raumliste, Zählung durch das Vergleichsskript bestätigt):**
  - IfcWall 28 / 28 / 23 (je Wand ein Element mit `Pset_Wohnanlage.RaumlisteID`, Typ, `Archicad_Bauteil`, `z_von`/`z_bis`; AW mit IfcMaterialLayerSet 38 cm; die eine Wand mit `vorsatzschale=true` (W-PH-14) zusätzlich IfcCovering CLADDING 75 mm + Pset `Pset_Wohnanlage_Vorsatzschale`)
  - IfcDoor 26 / 25 / 17 (Wohnungs-, Haus-, Innen-, Liftschiebetüren, 1 Öffnung ohne Türblatt PH; `OperationType` aus dem Aufschlag der Raumliste, zusätzlich Klartext `Pset_Wohnanlage.Aufschlag`)
  - IfcWindow 21 / 21 / 18 (F, FT, EV; Art, Brüstung, Höhe aus Raumliste)
  - IfcSpace 26 / 26 / 19 mit `Qto_SpaceBaseQuantities.NetFloorArea` (**netto**: Achsmaß abzüglich halber Wanddicken; Achsmaß-Fläche der Raumliste als `GrossFloorArea` und in `Pset_Wohnanlage`)
  - IfcFurniture 58 / 58 / 37, IfcCovering Fußbodenaufbau je Raum 26 / 26 / 19 (mit IfcRelCoversSpaces)
- IfcSlab: Bodenplatte, Decke über EG, Decke über OG1, Terrassendecke PH, Dachplatte, 2 Balkon-Kragplatten (Isokorb K als `Pset_Isokorb` + Property), Zwischenpodeste. IfcCovering: Terrassenaufbau PH, Dachaufbau (Gründach), 2 Balkonbeläge, 2 EG-Terrassenbeläge auf Gelände.
- IfcRailing: 2 Balkongeländer 1,00 m + Geländer Dachterrasse 1,00 m (Annahme). Attika als IfcBuildingElementProxy (damit die IfcWall-Zählung der Raumliste stimmt).
- Stiegenhaus schematisch: je 1 IfcStair (HALF_TURN) mit 2 IfcStairFlight + Podest für EG→OG1 und OG1→PH, Treppenöffnungen in den Decken. Lift: Liftschacht = Kernwände + IfcSpace K:LI, IfcTransportElement (Kabine schematisch), Liftgrube −1,50 und Schachtkopf (+0,8 m über Dach) als IfcBuildingElementProxy.
- 6 IfcZone: Wohnung 1–4, Penthouse, Allgemein (Kern) mit den IfcSpace und Nettoflächensumme.
- Nebengebäude (eigenes IfcBuilding, 3 Geschosse "Garage", "Muell-Fahrradraum", "Carport"): Garage 5,6 × 5,4 m (4 Wände, Bodenplatte, Flachdach, 2 Garagentore, 2 Stellplatz-Spaces), Müll-/Fahrradraum 5,6 × 2,2 m (4 Wände, Dach, Tür West), Carport 5 × 10 m offen (6 Stützen, Dach, 4 Stellplatz-Spaces).
- Gesamt: 706 IfcProduct (ohne 133 IfcOpeningElement), davon 87 IfcWall (79 Haus + 8 Nebengebäude), 71 IfcDoor, 60 IfcWindow, 79 IfcSpace, 153 IfcFurniture, 81 IfcCovering, 14 IfcSlab.

## Validierung
`ifcopenshell.validate` (inkl. EXPRESS-Regeln): 0 Meldungen. Alle Produkte mit Geometrie tessellierbar (483 Körper). Vergleichsskript: alle 12 Zeilen (Wand/Tür/Fenster/Space je Geschoss) OK; die Nebengebäude-Geschosse heißen bewusst nicht wie EG/OG1/PH, damit sie das Skript nicht stören.

## Import in Archicad
Ablage > Öffnen/Zusammenführen > IFC-Modell. Einheit Meter. Der Import liefert nur Rohbaugeometrie (Quader-Extrusionen); die Schichtaufbauten stehen als `IfcMaterialLayerSet` und `Pset_Wohnanlage` im Modell, die Archicad-Verbundbauteile entstehen nach `../archicad/AUFBAU_ANLEITUNG.md`.

## Annahmen / Einschränkungen
- Nicht in der Raumliste enthalten (Annahmen, im Modell als Pset-Hinweis markiert): Möbelhöhen, Fenster-/Türrahmen, Türhöhe 2,10 m, Treppenmaße, Kabine, Schachtkopf 0,8 m, Dachterrassen-Geländer, EG-Terrassenbelag 0,10 dick, Nebengebäude-Dicken/-Höhen, Carport-Stützen, Attika-Geometrie.
- Wandgeometrie = Rohbaudicke aus `dicke_cm` (WTW/Kern 25, TIW 20, NIW 11,5, AW 38); die Dämm-/Vorsatzschichten von WTW 34 / STW 37 liegen im IFC nicht als Geometrie vor (nur Property `Archicad_Bauteil`). AW-Enden sind zur Eckausbildung um 0,19 m verlängert (Achslänge im Pset).
- Plattenaußenmaße = Außenkante der Außenwände (−0,19 … 26,19 / 13,19), kein Bodenplattenüberstand.
- Das Wandtyp→Archicad-Mapping für `WTW/KW` (WTW 34 / STW 37 / KW 25) ist abgeleitet aus den angrenzenden Räumen (Stiegenhaus gegen Wohnung = STW 37).
- Auffälligkeit `aufbauten/archicad_aufbauten.json`: Verbund "BP 80 WU-XPS" nennt `gesamtdicke_mm` 800, die Schichtsumme ist 1000,2 (Kies 200 mm zusätzlich). Datei wurde nicht geändert.
- Hinweis `OperationType`: Betrachter steht auf der Aufschlagseite, Blick auf die Tür; maßgeblich ist der Klartext im Pset.
