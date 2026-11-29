# Startanleitung für die lokale Claude-Code-Sitzung (Archicad)

## Einrichten (einmalig, auf dem Windows-Rechner)
1. Claude Code installieren (Anleitung: code.claude.com/docs).
2. Terminal öffnen im Ordner `KI Archicad`.
3. Repository holen:
   `git clone -b claude/gallant-gauss-60r2gv https://github.com/stefankogler/Programm.git`
4. In den Ordner `Programm/Wohnanlage-StVeit` wechseln und `claude` starten.
5. Archicad: Tapir-Add-on installieren (passend zur Archicad-Version), Python 3 installieren.

## Text zum Einfügen in die neue Sitzung
Projekt: Mehrparteienhaus St. Veit an der Glan (EG 2 Whg, 1.OG 2 Whg, Penthouse), Grundstück 50 x 40 m, GFZ 0,48.
Alle Planungsdaten liegen in diesem Ordner: `geruest.json`, `gen2.py` (Räume), `grundriss_*.svg`, `ifc/wohnhaus.ifc`,
`schnitte_ansichten/`, `aufbauten/`, `elektro/`, `tragwerk/` (falls vorhanden).
Das Raumprogramm ist freigegeben und darf nicht geändert werden.

Aufgaben der Reihe nach:
1. Archicad per Python-API/Tapir ansprechen und Verbindung testen.
2. Widersprüche bereinigen: Innenwand 11,5 cm (IFC) gegen 20 cm (Schnitt), Bodenplatte, Dachaufbau gegen `aufbauten/aufbauten.json`.
3. Türen mit Aufschlag, Treppe und Lift im Kern ergänzen.
4. Modell in Archicad aufbauen (Wände, Decken, Fenster, Türen, Zonen) oder `ifc/wohnhaus.ifc` importieren und bereinigen.
5. Layouts mit Plankopf für Grundrisse, Schnitte und Ansichten vorbereiten, Export als PDF.

Hinweis: Aufbauten, Tragwerk und Elektro sind Entwürfe mit Annahmen. Freigabe durch Planverfasser, Statiker und Elektroplaner nötig.
