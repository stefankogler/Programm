# Immobilien-Investment-Cockpit (Österreich)

Lokales Programm für die Kalkulation von Renditeobjekten in Österreich -
nachgebaut nach einer vom Nutzer bereitgestellten Excel-Vorlage
("Cockpit"-Rechner). PDF-Gutachten hochladen, Basiswerte automatisch
vorausfüllen lassen, restliche Cockpit-Angaben ergänzen (Finanzierung,
Steuern, Prognose) und eine vollständige Investment-Analyse erhalten:
Kennzahlen heute und in der Zukunft, Vermögensaufbau über die Jahre,
Beleihungsreserve, Break-Even, Kurzzeitvermietungs-Vergleich (Airbnb) und
Szenarien-Vergleich mehrerer Objekte. Alles läuft lokal, keine Cloud, keine
Registrierung.

## Start

**Linux/macOS:** `./start.sh`
**Windows:** Doppelklick auf `start.bat`

Öffnet automatisch `http://127.0.0.1:5000` im Browser.

## Module

- **Cockpit**: Objekt, Kaufpreis & Kaufnebenkosten (Makler, Notar,
  Grundbucheintragungsgebühr, Grunderwerbsteuer pauschal 3,5 % vom
  Kaufpreis, Pfandrechtseintragungsgebühr auf die Darlehenssumme),
  optionales Sanierungskosten-Feld (Abschreibung gesetzlich über 15
  Jahre), Miete direkt als Betrag pro Monat, Steuern (AfA), Rücklagen,
  Bewirtschaftungskosten (Betriebskosten werden beim PDF-Upload
  automatisch erkannt), Finanzierung (bis zu 4 Darlehenstranchen, je mit
  Zinssatz und Laufzeit - Standard 25 Jahre; die Annuität wird so
  berechnet, dass das Darlehen nach genau dieser Laufzeit vollständig
  getilgt ist), Kennzahlen heute/Zukunft, Profi-Kennzahlen
  (Vermögenszuwachs, Beleihungsreserve, Kontostand, Break-Even).
- **Kennzahlen im Verlauf**: Tabelle und Diagramm über mehrere Jahre
  (Wert, Restschuld, Cashflow, Kontostand).
- **Bankgespräch**: druckfreundliche Zusammenfassung für die Bank.
- **Sanierungsplaner**: Investitionsliste mit steuerlicher Behandlung
  (sofort abzugsfähig / Abschreibung über Jahre / ignorieren) und
  Wertsteigerungs-Flag.
- **Kurzzeitvermietung/Airbnb**: optionaler 12-Monats-Rechner mit
  Vergleich Langzeit- vs. Kurzzeitvermietung und österreichischen
  Steuerhinweisen (Kleinunternehmergrenze).
- **Szenarien-Vergleich**: mehrere gespeicherte Objekte nebeneinander.

## Formel-Herkunft

Die Berechnungslogik wurde aus einer vom Nutzer eingefügten Textkopie
der Original-Excel-Vorlage rekonstruiert und anhand eines vollständigen
Beispiels (Kaufpreis 100.000 €) auf den Euro genau gegengeprüft (u. a.
Kaufnebenkosten, AfA-Basis, Annuitätentilgung, Vermögenszuwachs,
Beleihungsreserve, Break-Even-Jahre, Airbnb-Monatswerte - alle Zielwerte
stimmen exakt). Einzige Ausnahme: die Kennzahl "Zinsänderungsrisiko" ließ
sich aus dem kopierten Text nicht widerspruchsfrei rekonstruieren: dort
kommt eine plausible, klar gekennzeichnete Ersatzformel zum Einsatz
(Zinssatz, bei dem der operative Cashflow vor Steuern auf 0 sinkt).

Keine Gewähr für die Richtigkeit der Angaben. Ersetzt keine fundierte
Rechts-, Steuer- oder Finanzberatung.

## Manuell (ohne Start-Skript)

```
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
