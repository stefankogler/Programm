# Garagenpark Friesach – Website

Statische Website (kein Build nötig). Start lokal:

    cd garagenpark && python3 -m http.server 8000   # dann http://localhost:8000

- `index.html` – Startseite (aus dem Claude-Design-Entwurf übernommen)
- `assets/` – Bilder, Schriften, React + dc-runtime (lokal eingebunden)

## Offen
- Impressum und Datenschutz: Texte aus der Jimdo-Seite übernehmen (Footer-Links zeigen noch auf `#impressum` / `#datenschutz`)
- Logo von der alten Seite (aktuell Platzhalter „GF")
- Google-Fonts-Reste lokal hosten (DSGVO)
- Vormerk-Formular: echtes Backend statt `mailto:`
