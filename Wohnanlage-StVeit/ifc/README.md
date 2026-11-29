# IFC-Modell Wohnanlage St. Veit an der Glan

`wohnhaus.ifc` (IFC4, erzeugt mit IfcOpenShell). Einheit: **Meter** (Fläche m², Volumen m³).
Raumprogramm und Koordinaten stammen unverändert aus `gen2.py` (Stand: Penthouse-Wand bei x = 7,5 m). Wandstärken nach `../wandtypen.md`, Türen aus `../grundrisse_tueren.py` (Türplan `../grundriss_*_tueren.svg/png`). Neu erzeugen: `python3 build_ifc.py`, Vorschau: `python3 vorschau.py`.

## Inhalt
- IfcProject > IfcSite > IfcBuilding > 3 IfcBuildingStorey: EG (0,0 m), OG1 (3,0 m), PH (6,0 m). Gebäudeursprung = SW-Ecke Baukörper (auf dem Grundstück bei x 12 / y 8 m, x Ost, y Nord).
- 53 IfcWall: 12 Außenwände 38 cm, 12 Kern-/Wohnungstrennwände 25 cm (x = 11 / 15, Kern-Querwände), 10 tragende Innenwände 20 cm (x = 7,5 / 18,5, y = 7,5, PH y = 9), 19 nichttragende Innenwände 11,5 cm. Wandhöhe 2,72 m (Rohbau, OKFF = OK Rohdecke).
- 4 IfcSlab: Bodenplatte 40 cm, Decke über EG, Decke über OG1 (28 cm, deckt auch die Südterrasse), Dach (28 cm, nur Penthouse-Fläche; Dachaufbau/Attika nicht modelliert).
- 45 IfcSpace mit Name, Nettofläche (Qto_SpaceBaseQuantities.NetFloorArea) und Pset_Wohnanlage (Wohnung 1-4, Penthouse, Allgemein/Kern). Je Wohnung eine IfcZone (Räume, Fenster, Türen).
- 75 IfcWindow (Brüstung 0,90 m, Höhe 1,50 m; Südfenster der Wohnküchen als Fenstertür 0,0 / 2,20 m), 36 IfcDoor: 6 Wohnungseingangstüren 1,00 x 2,10 m (4 EG/OG1, 2 Penthouse; die zweite PH-Eingangstür von der Stiegenhaus-Seite in die Ankleide ist eine Annahme, da der Kern die PH-Westhälfte von der Wohnküche trennt) und 30 Innentüren (0,90 x 2,10 m, Bad/Abstell-Flurtür 0,80 m) mit `OperationType` (SINGLE_SWING_LEFT/RIGHT) und Textangabe `Pset_Wohnanlage.Aufschlag`.
- 111 IfcOpeningElement (IfcRelVoidsElement) mit Füllung (IfcRelFillsElement).

## Import in Archicad
Ablage > Öffnen > IFC-Modell öffnen (neues Projekt) bzw. Ablage > Zusammenführen > IFC-Modell zusammenführen (Merge in bestehendes Projekt). Einheit Meter, IFC-Übersetzer ggf. auf "Allgemein/Standard" lassen; Geschosse werden aus den IfcBuildingStorey übernommen.

## Einschränkungen
- Reine Rohbaugeometrie (Quader-Extrusionen), keine Schichtaufbauten, Treppen, Lift, Geländer oder Dachaufbau, Fußbodenaufbau nicht modelliert.
- Räume reichen bis zu den Raumachsen aus gen2.py (Flächen = gen2.py-Werte, überlappen daher geometrisch mit den Wänden).
- Lange Fenster der Grundrisszeichnung sind in mehrere Fenster (max. ca. 2,6 m, Pfeiler 0,3 m) geteilt.
- Fensterlage und Türpositionen/Aufschlag sind Annahmen (Erschließung PH-West über Ankleide/Eltern und Wohnung über Abstell sind Folge der freigegebenen Raumgeometrie, mit Planverfasser zu klären); Terrassenbrüstung fehlt.
