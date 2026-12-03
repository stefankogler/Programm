# Immo-Dashboard Wien

Dashboard für Zwangsversteigerungen in Wien (Artifact): https://claude.ai/artifact/ToUoDCiLF8n83NH2ANYUkx

- `immo-dashboard.html`: Quelltext der Seite (Pipeline-Board, Ticket mit Kommentaren, Kalkulation, Karte, Kalender, Kontakte, Regionen). Mit dem Artifact-Tool unter derselben URL veröffentlichen. Berechtigungen: `db`, `assets`, `downloads`, `user`.
- `tools/edikte_liste.py`: holt die Wiener Ediktsliste, filtert Wohnungen mit Termin und geringstem Gebot bis zur Grenze, lädt Edikte und Gutachten.
- `GUTACHTEN-LESEN.md`: Leseanweisung, nach der jedes Gutachten gelesen und eingetragen wird.
- `TERMINE-EINTRAGEN.md`: Anweisung, Termine und Fristen aus der Ediktsseite einzutragen.
- `FOTOS-ZUORDNEN.md`: Anweisung, Fotos aus dem Gutachten jeder Wohnung richtig zuzuordnen.
- `GRUNDRISS-HOLEN.md`: Anweisung, den Grundriss aus dem Gutachten zu lösen und einzutragen.
- `../.claude/commands/edikte-aktualisieren.md`: der Befehl `/edikte-aktualisieren` für Claude Code.

## Datenmodell (Collections der Artifact-Datenbank)
- `objekte`: `nr`, `status` (beobachtet, geprueft, besichtigung, bieten, gekauft, abgelegt), `titel`, `adresse`, `bezirk`, `flaeche`, `zimmer`, `zustand` (san, geb, gut), `bestand`, `regime`, `istMiete`, `mieteM2`, `sanierung`, `schaetzwert`, `geringstesGebot`, `preis`, `zins`, `laufzeit`, `ekPct`, `aktenzahl`, `ediktUrl`, `versteigerung`, `notiz`, `eckdaten` [{l,v}], `einschaetzung` {fazit, kurz, pro, contra, stand}, `edikt` {status, gericht, aktenzeichen, ort, termin, vadium, vadiumHinweis, besichtigung[{datum,zeit,hinweis}], hinweise[], kontakt, url, stand}, `fotos` [{id,url,name,gruppe:wohnung|haus|ungeprueft,seite}], `grundrisse` [{id,url,name}], `dokumente` [{id,url,name,bytes}], `lat`, `lng`.
- `aufgaben` (To-Dos und Termine), `kontakte`, `regionen` (Marktwerte je Bezirk), `kommentare`, `verlauf`, `einstellungen/global` (Rechenannahmen).

Die Ampel ist automatisch: grün bei Cashflow ≥ 0, gelb wenn der Preis höchstens 15 % sinken müsste, sonst rot.

Bedienung: `Strg K` öffnet die Suche mit Befehlen (Objekt, To-Do, Kontakt, Seite). Die Seite hat Hell- und Dunkelmodus (Knopf „Design“ links unten).
