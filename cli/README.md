# Cockpit-CLI

Kommandozeile für das Immobilien-Cockpit: gleiche Berechnung und gleiche
Datenbank (`immobilien.db`) wie die Web-App. Auch für KI-Agenten geeignet
(`--json` bei jedem Befehl, keine Rückfragen). Aufgebaut nach der Idee von
[CLI-Anything](https://github.com/HKUDS/CLI-Anything).

Voraussetzung: `pip install -r requirements.txt` (im Projektordner).

```bash
python cli/cockpit.py fields                       # alle Felder + Standardwerte
python cli/cockpit.py pdf gutachten.pdf            # Werte aus Gutachten lesen
python cli/cockpit.py calc kaufpreis=250000 objekt_wohnflaeche_qm=60 \
    miete_kaltmiete_monat=850 darlehen1_summe=200000 eigenkapital=70000 \
    name="Testwohnung" --save
python cli/cockpit.py calc --pdf gutachten.pdf miete_kaltmiete_monat=900
python cli/cockpit.py list
python cli/cockpit.py show 1
python cli/cockpit.py verlauf 1 --jahre 15
python cli/cockpit.py vergleich 1 2
python cli/cockpit.py delete 1 --yes
```

- Zahlen ohne Tausenderpunkt; Dezimalkomma oder -punkt.
- `calc` speichert nur mit `--save`.
- Airbnb: `airbnb_aktiv=on`; `airbnb_nachtpreis=120` gilt für alle Monate,
  `airbnb_nachtpreis_12=160` nur für Dezember.
- Felder auch aus Datei: `--input objekt.json`.
- `--db pfad.db` verwendet eine andere Datenbank.

Tests: `python -m unittest discover -s cli`
