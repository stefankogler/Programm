# Immobilien-Kalkulator

Lokales Programm: PDF-Gutachten hochladen, Kennzahlen automatisch herauslesen
lassen, prüfen/korrigieren und Rendite-/Cashflow-Berechnung erhalten. Alle
berechneten Objekte werden lokal gespeichert (SQLite-Datei `immobilien.db`)
und lassen sich später wieder aufrufen.

## Start

**Linux/macOS:**
```
./start.sh
```

**Windows:** Doppelklick auf `start.bat`

Das Skript legt beim ersten Start automatisch eine virtuelle Umgebung an,
installiert die Abhängigkeiten und öffnet den Kalkulator im Browser unter
`http://127.0.0.1:5000`. Alles läuft lokal auf deinem Rechner, es werden
keine Daten irgendwohin hochgeladen.

## Ablauf

1. PDF-Gutachten hochladen.
2. Das Programm durchsucht den Text nach Kaufpreis/Verkehrswert, Wohnfläche,
   Baujahr, Miete usw. und zeigt die gefundenen Werte in einem Formular an.
3. Werte prüfen und korrigieren (Gutachten sind unterschiedlich aufgebaut,
   die automatische Erkennung ist eine Heuristik und kein Garant für
   Vollständigkeit/Richtigkeit — bei eingescannten PDFs ohne Text muss alles
   manuell eingetragen werden), Finanzierungsannahmen eintragen
   (Eigenkapital, Zins, Tilgung, Kaufnebenkosten, Instandhaltungsrücklage).
4. Berechnung ansehen: Kaufnebenkosten, Gesamtkaufpreis, Brutto-/
   Nettomietrendite, Kaufpreisfaktor, monatliche Annuität, Cashflow pro
   Monat/Jahr, Eigenkapitalrendite.
5. Objekt wird gespeichert und erscheint unter "Gespeicherte Objekte" zum
   späteren Vergleich.

## Berechnete Kennzahlen

- **Kaufnebenkosten**: Grunderwerbsteuer + Notar/Grundbuch + Makler (% frei einstellbar)
- **Bruttomietrendite** = Jahresnettokaltmiete / Kaufpreis
- **Nettomietrendite** = (Jahresnettokaltmiete − Bewirtschaftungskosten) / Gesamtkaufpreis
- **Kaufpreisfaktor** = Kaufpreis / Jahresnettokaltmiete
- **Annuität** = Darlehen × (Zins % + Tilgung %)
- **Cashflow/Monat** = Kaltmiete − Annuität − nicht umlagefähiges Hausgeld − Instandhaltungsrücklage
- **Eigenkapitalrendite (Cash-on-Cash)** = Cashflow p.a. / Eigenkapital

## Manuell (ohne Start-Skript)

```
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
