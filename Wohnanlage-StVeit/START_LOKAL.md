# Startanleitung für die lokale Claude-Code-Sitzung (Archicad)

Stand: Planung v3. Verbindliche Quelle ist `entwurf_final/raumliste.json` (Höhen in `entwurf_final/HOEHEN.md`).
Alte Entwürfe liegen nur zur Nachvollziehbarkeit in `archiv_alt_v0/`, `entwurf_A/`, `entwurf_B/`, `entwurf_final/v1/`, `entwurf_final/v2/` und dürfen NICHT zum Bauen verwendet werden.

## Einrichten (einmalig)
1. Repository klonen: `git clone -b claude/gallant-gauss-60r2gv https://github.com/stefankogler/Programm.git` (später `git pull`).
2. Im Ordner `Programm` `claude` starten. Archicad 29 mit Tapir-Add-on, Python 3 und Paket `archicad` müssen laufen.

## Bauen
Folge `Wohnanlage-StVeit/archicad/AUFBAU_ANLEITUNG.md` (Abschnitt 10 enthält den fertigen Bauauftrag) und `archicad/STIL_ENTWURF.md` (Darstellung). Nach jedem Geschoss: IFC aus Archicad exportieren und
`python Wohnanlage-StVeit/pruefung/vergleich_archicad_vs_raumliste.py export.ifc` ausführen.

## Weitere Unterlagen
`pruefung/PRUEFBERICHT_BAUTECHNIK.md` (Befunde), `aufbauten/`, `tragwerk/`, `elektro/`, `schnitte_ansichten/`, `lageplan/`, `ifc/`.
Aufbauten, Tragwerk und Elektro sind Entwürfe mit Annahmen und brauchen Freigabe durch Planverfasser, Statiker, Elektroplaner und Bauphysiker.
