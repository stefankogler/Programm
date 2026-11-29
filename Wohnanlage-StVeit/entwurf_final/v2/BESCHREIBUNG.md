# Variante A FINAL v2 – Mehrparteienhaus St. Veit an der Glan

Maßgeblich ist `raumliste.json` (erzeugt von `gen_final.py`, dort auch die Prüfung; PNG via `node render.js`; Lageplan in `../lageplan/`). Vorgängerstand v1 unverändert unter `v1/`. Höhensystem: `HOEHEN.md`. Flächen = Rechteckmaße bis Wandachse. Alle Werte Entwurfsannahmen.

## Kennzahlen
| | v1 | v2 |
|---|---|---|
| Geschosshöhe / lichte Höhe | 3,00 / 2,51 | **3,10 / 2,61** (OKFF 0 / 3,10 / 6,20) |
| Gebäudehöhe | 9,15 (9,65 mit Attika) | **9,45 (9,95 mit Attika)** |
| WNF Whg 1–4 je | 148,0 m² | 148,0 m² (Entwurf A 143,0; +3,5 %) |
| WNF Penthouse | 243,6 m² | 243,6 m² |
| BGF Haus | 956,8 m² | 956,8 m² (EG/OG1 26 × 13, PH 26 × 10,8) |
| Nebengebäude geschlossen | – | 42,56 m² (Garage 30,24 + Müll/Fahrrad 12,32) |
| BGF inkl. Nebengebäude / GFZ | 956,8 / 0,478 | **999,36 / 0,4997 (≤ 0,5)** |
| Stellplätze | 12 (Lageplan v2) | 12: 2 Garage + 4 Carport + 6 offen |

Kern EG/OG1: Stiegenhaus 26,0 m² (PH 20,0), Lift 2,0 × 2,5 m Achse = lichte 1,75 × 2,25 m (Kabine 1,1 × 1,4), Technik 8,0 + Schacht 3,0 = 11,0 m².

## Änderungsliste v1 → v2
1. **Höhensystem** (3,10 m, Bodenplatte EG korrigiert OKRD −0,16, Dach OKRD 9,10, Liftgrube −1,50 Annahme): `HOEHEN.md`, `raumliste.json` → `meta.hoehen`, je Geschoss `hoehen`, Wände `z_von_m`/`z_bis_m` (EG −0,16 bis 2,62; OG1 2,90 bis 5,72; PH 6,00 bis 8,82).
2. **Terrasse Penthouse:** Aufbau 16,8 cm statt 24,3 cm (PIR λ 0,022, Stelzlager niedrig), kein Deckenversprung, Belag-OK +6,168 = 3,2 cm unter OKFF PH, Entwässerungsrinne vor den Türen, U 0,157 (dünnste Stelle 0,187) ≤ 0,20; lichte Höhe OG1 darunter 2,61 m.
3. **Balkone OG1:** Kragplatte STB 20 cm, thermisch getrennt (Isokorb K, Annahme), Belag-OK +3,07 (3 cm unter OKFF), Geländer 1,00; EG darunter Terrasse auf Gelände.
4. **Kern schallentkoppelt:** Lift, Technik und Schacht grenzen nur noch an Bad, Dusche/WC, Ankleide (Abstell), Stiegenhaus (EG/OG1) bzw. Ankleide, Diele und – mit Vorsatzschale (blau im Plan) – Wohnen/Essen (PH). Dazu im Südband jeder Wohnung: Wohnküche 35,8 (West/Giebel), Eltern 22,8 mittig (Südfenster), Ankleide 8,0 an der Kernwand, Bad Eltern 5,0 + Dusche/WC 5,0 in der Südtasche (vorher: Eltern 22,8 neben Technik/Lift, Wohnküche 48,8, Bad Eltern 5,0). Nordband: Kind 1 22,8 (vorher 19,5), Flur 9,7 (10,4), Bad 2 10,4, HWR 6,8, Abstell 6,2, Kind 2 15,6 (18,2). PH Ost: Kind 2 wird Ankleide (15,0), WNF gleich. PH West: Arbeiten 22,0 / Gästebad 10,0 / Bibliothek 12,0.
5. **Tragende Achse:** Innenwand x = 7,5 / 18,5 wird x = 5,5 / 20,5 (Spannweiten 5,5 + 5,5; Statiker bestätigen); x = 11, 13, 15 und y = 6,5 unverändert durchlaufend.
6. **Nebengebäude/Zufahrt/Lageplan v3:** `../lageplan/lageplan_v3.svg|png`, `lageplan.json`, Daten auch in `raumliste.json` (`grundstueck`, `nebengebaeude`). **Annahme: öffentlicher Weg an der Ostgrenze – Lage vom Auftraggeber zu bestätigen.** Zufahrt 4 m im Südosten, Garage 2 Pl. + Müll/Fahrradraum, Vorplatz, Carport, offene Plätze, Fußweg zur Haustür Nord.
7. `raumliste.json` ergänzt (Struktur beibehalten): `meta.version/hoehen/schall_kern`, Wand-Attribute `vorsatzschale`, `z_von_m`, `z_bis_m`, Balkon-/Terrassenattribute, `grundstueck`, `nebengebaeude`.

## Annahmen / offene Punkte
- Lage des Weges (Ostgrenze), Fahrtrichtung (Anfahrt aus Norden), Abstände (Haus 5 m, Garage/Carport 3 m laut K-BV zu prüfen), offene Stellplätze in der Abstandsfläche, Carport nicht in BGF.
- Technik-Zone 11 m² (Technik 8 + Schacht 3) wird als „Technik ≥ 11 m²“ gewertet; Technik-Raum allein hat 8 m². Müll/Fahrrad jetzt im Nebengebäude; Keller-/Kellerabteile weiter offen.
- PH: Technik PH 8,6 und Schacht 3,6 liegen weiter an der PH-Südkante; PH-Dachdecke spannt in y (TIW nur x = 5,5/20,5 für y 9–13 und y = 6,5), Öffnung 2,4 m in y = 6,5 mit Sturz (Statiker).
- Schall: Wohnküche PH grenzt mit Vorsatzschale an Technik; Aufzug körperschallentkoppeln, Nachweis OIB-RL 5 offen. Wohnküche in Whg 35,8 m² ist kleiner als v1 (48,8), Mindestmaß ≥ 30 erfüllt.
- Fensterhöhen/Brüstungen, Türbreiten, Möblierung sind Annahmen; Statik, Brand-, Schallschutz nicht nachgewiesen. Tragwerk, Elektro, Schnitte, IFC, Archicad aus dieser Raumliste neu zu erzeugen.
