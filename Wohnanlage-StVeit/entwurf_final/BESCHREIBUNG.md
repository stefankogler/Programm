# Variante A FINAL – Mehrparteienhaus St. Veit an der Glan

Maßgeblich ist `raumliste.json` (erzeugt von `gen_final.py`, dort auch die Prüfung; PNG via `node render.js`). BGF/GFZ unverändert: 338 + 338 + 280,8 = 956,8 m², GFZ 0,478 (EG/OG 26×13, PH 26×10,8, Rücksprung Süd 2,2 m). `entwurf_A/` und alle bestehenden Dateien blieben unverändert. Flächen = Rechteckmaße bis Wandachse.

## Flächen
| Einheit | WNF final | Entwurf A | Änderung |
|---|---|---|---|
| Whg 1–4 je | 148,0 m² | 143,0 | +3,5 % |
| Penthouse | 243,6 m² | 243,6 | 0 % |
Kern EG/OG1: Stiegenhaus 26,0 · Lift 5,0 · Technik 8,0 · Schacht 3,0 (zusammen 11 m², vorher 21 m²) · Taschen 2×2,5×2 m = 10 m² an die Wohnungen abgegeben.

## Änderungsliste gegenüber entwurf_A
1. **Kern/Südfassade frei:** Die Haustechnik-Zone (16 m²) an der Südfassade entfällt. Die Südkante des Kerns (y 0–2,5) geht je zur Hälfte an die Wohnungen (Bad Eltern, Südfenster); dahinter Technik 8 m² (y 2,5–6,5, Tür vom Stiegenhaus) und Schacht 3 m². Haustür Nord, Stiegenhaus 26 m² mit Treppe, Lift im Kern, Wohnungstüren zum Stiegenhaus unverändert. Neue Wohnungstrennwand x = 13 (y 0–2,5).
2. **Abstellraum je Wohnung:** Abstell 6,2 m² innen am Flur (Whg 1–4 und PH).
3. **Eltern mit Außenlicht:** Whg: Eltern in die Südost-Ecke (Südfenster), Bad Eltern in der Kern-Tasche. PH: Eltern in der Südost-Ecke (Süd- und Ostgiebel-Fenster). Die Ankleide entfällt (Schrankflächen im Zimmer, Abstell 6,2 m² als Ersatz).
4. **Bad 2/HWR entflochten:** Bad 2 10,4 m² (vorher 6,0 inkl. HWR) plus eigener HWR 6,8 m².
5. **Kind 1** (vorher 22,8) liegt jetzt im Nordwesten (19,5 m², Giebel- und Nordfenster); Kind 2 18,2 m² unverändert.
6. **Tragwerk:** Längsachse y = 6,5 (TIW 20 cm / Kernquerwand 25 cm) durchgehend über 26 m in EG, OG1 und PH; Querachsen x = 11 und 15 durchgehend. Dafür PH-West: Wohn-/Essküche 74,8 m² in „Wohnen/Essen“ (47,3) und „Küche“ (27,5) getrennt, Verbindung durch 2,4-m-Öffnung (Annahme: Sturz/Unterzug). PH Ost nutzt dasselbe Nordband wie die Wohnungen.

## Annahmen / offene Punkte
- Technik/Haustechnik im Kern 21 → 11 m²; Müll-/Fahrrad-/Heizungsraum (ca. 10 m²) ist zu verlagern (Nebengebäude o. Ä.), Netzanschluss/Zähler (elektro.md nennt Südwand des Technikraums) neu zu verorten. Technik grenzt an Eltern (Schallschutz).
- PH: Technik PH 8,6 m² und Schacht 3,6 m² liegen weiter an der PH-Südkante (hinter der Dachterrasse); Auflösung würde PH-WNF über 247 m² heben.
- Fensterhöhen/Brüstungen (F 1,50/0,90, Tür 2,20, raumhoch 2,40), Türbreiten, Aufschlag, Möblierung sind Annahmen. Flur netto ca. 1,14 m breit.
- Lange schmale Räume HWR/Abstell (1,2–1,3 m × 5,2 m) und Kind 1 (3,0 × 6,5 m) sind Raumprogramm-Kompromisse. Statik, Brand-, Schallschutz nicht nachgewiesen; elektro/tragwerk/ifc nicht nachgezogen.
