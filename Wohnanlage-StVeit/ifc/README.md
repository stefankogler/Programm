# IFC-Modell Wohnanlage St. Veit an der Glan

`wohnhaus.ifc` (IFC4, erzeugt mit IfcOpenShell). Einheit: **Meter** (Fläche m², Volumen m³).
Raumprogramm und Koordinaten stammen unverändert aus `gen2.py`.

## Inhalt
- IfcProject > IfcSite > IfcBuilding > 3 IfcBuildingStorey: EG (0,0 m), OG1 (3,0 m), PH (6,0 m). Gebäudeursprung = SW-Ecke Baukörper (auf dem Grundstück bei x 12 / y 8 m, x Ost, y Nord).
- 53 IfcWall: Außenwände 38 cm (je Geschoss 4), tragende Innenwände 25 cm (Kern x = 11 / 15), übrige Innenwände 11,5 cm (nicht tragend). Wandhöhe 2,72 m.
- 4 IfcSlab: Bodenplatte, Decke über EG, Decke über OG1 (28 cm, deckt auch die Südterrasse), Dach (nur Penthouse-Fläche).
- 45 IfcSpace mit Name, Nettofläche (Qto_SpaceBaseQuantities.NetFloorArea) und Pset_Wohnanlage (Wohnung 1-4, Penthouse, Allgemein/Kern). Je Wohnung eine IfcZone (Räume, Fenster, Türen).
- 75 IfcWindow (Brüstung 0,90 m, Höhe 1,50 m; Südfenster der Wohnküchen als Fenstertür 0,0 / 2,20 m), 5 IfcDoor (Wohnungseingangstüren 1,00 x 2,10 m).
- 80 IfcOpeningElement (IfcRelVoidsElement) mit Füllung (IfcRelFillsElement).

## Import in Archicad
Ablage > Öffnen > IFC-Modell öffnen (neues Projekt) bzw. Ablage > Zusammenführen > IFC-Modell zusammenführen (Merge in bestehendes Projekt). Einheit Meter, IFC-Übersetzer ggf. auf "Allgemein/Standard" lassen; Geschosse werden aus den IfcBuildingStorey übernommen.

## Einschränkungen
- Reine Rohbaugeometrie (Quader-Extrusionen), keine Schichtaufbauten, Treppen, Lift, Geländer oder Dachaufbau.
- Räume reichen bis zu den Raumachsen aus gen2.py (Flächen = gen2.py-Werte, überlappen daher geometrisch mit den Wänden).
- Lange Fenster der Grundrisszeichnung sind in mehrere Fenster (max. ca. 2,6 m, Pfeiler 0,3 m) geteilt.
- Fensterlage und Türpositionen sind Annahmen; Terrassenbrüstung fehlt.
