# Auftrag für Claude Code (lokal, ArchiCAD läuft mit leerem Projekt)

Ziel: Bestandsgrundriss "Wohnung Top 31, Wien (Dachgeschoss)" als Grundlage für einen Umbau in ArchiCAD anlegen und als `Top31_Bestand.pln` speichern.

Quellen in diesem Ordner:
- `Bestand_Top_31.ifc` (Wände, Räume, Böden, Fenster, Meter)
- `Bestand_Top_31.dxf` (cm; Ebenen Waende, Raeume, Fenster, Text)
- `Wohnungsgrundriss_Top_31.pdf` (Übersicht mit Maßen)
- `erzeuge_ifc_dxf.py`, `erzeuge_grundriss_pdf.py` (Geometrie als Code)

Aufgaben:
1. Prüfe, welche ArchiCAD-Version läuft und welche Schnittstelle nutzbar ist (Python-API `archicad`, Tapir-Add-on o. ä.).
2. Lege Wände (Stärke 14 cm Platzhalter, Höhe 300 cm), Zonen mit Name und Fläche, Fenster (110 x 178 cm, Brüstung 85 cm) an. Wenn Wände per API nicht möglich sind: IFC öffnen/zusammenfügen und Körper in Wände umwandeln.
3. Speichere als `Top31_Bestand.pln` und melde, was automatisch ging und was manuell nötig ist.

Offene Annahmen (vor dem Umbau vor Ort prüfen!):
- Maße aus einer schiefen Foto-Skizze geschätzt, einzelne Kanten (Zimmer 2) nur grob.
- Raumnamen außer "Bad" (Raum links unten, 7,13 m²) geraten. Türen fehlen. Unklar, ob das WC (1,44 m²) zur Wohnung gehört.
- Dachschrägen und tragende Wände nicht erfasst.
