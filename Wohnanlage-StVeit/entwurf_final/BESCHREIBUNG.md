# Variante A FINAL v3 – Mehrparteienhaus St. Veit an der Glan

Maßgeblich ist `raumliste.json` (erzeugt von `gen_final.py`, dort auch die Prüfung; PNG via `node render.js`; Lageplan in `../lageplan/`). Vorgängerstände unverändert unter `v1/` und `v2/`. Höhensystem: `HOEHEN.md`. Flächen = Rechteckmaße bis Wandachse. Alle Werte Entwurfsannahmen.

## Kennzahlen
| | v1 | v2 |
|---|---|---|
| Geschosshöhe / lichte Höhe | 3,00 / 2,51 | **3,10 / 2,61** (OKFF 0 / 3,10 / 6,20) |
| Gebäudehöhe | 9,15 (9,65 mit Attika) | **9,45 (9,95 mit Attika; Schachtkopf 10,35 in v3)** |
| WNF Whg 1–4 je | 148,0 m² | 148,0 m² (Entwurf A 143,0; +3,5 %) |
| WNF Penthouse | 243,6 m² | 243,6 m² |
| BGF Haus | 956,8 m² | 956,8 m² (EG/OG1 26 × 13, PH 26 × 10,8) |
| Nebengebäude geschlossen | – | 42,56 m² (Garage 30,24 + Müll/Fahrrad 12,32) |
| BGF inkl. Nebengebäude / GFZ | 956,8 / 0,478 | **999,36 / 0,4997 (≤ 0,5)** |
| Stellplätze | 12 (Lageplan v2) | 12: 2 Garage + 4 Carport + 6 offen |

Kern EG/OG1: Stiegenhaus 26,0 m² (PH 20,0), Lift 2,0 × 2,5 m Achse = lichte 1,75 × 2,25 m (Kabine 1,1 × 1,4), Technik 8,0 + Schacht 3,0 = 11,0 m².

## Änderungsliste v2 → v3 (Korrekturrunde, Entscheidungen Auftraggeber/Planer)
1. **Terrasse Penthouse:** Die Rohdecke (28 cm) im Streifen y 0–2,2 wird selbst 2 % nach Süden geneigt (44 mm; OK 6,000 Tür → 5,956 Südrand, UK 5,72 → 5,676, Dicke konstant). PIR überall 110 mm (λ 0,022 [A], U 0,187; mit 0,023: 0,195), Belag eben auf Stelzlagern 20–64 mm, Belag-OK 6,168 = 3,2 cm unter OKFF PH. Lichte Höhe OG1 darunter 2,61 m (Tür) / **2,566 m** (Südrand, ≥ 2,55). Abdichtungsanschluss an der Tür nur mit Entwässerungsrinne + Überdachung (Ausnahme, Abdichter bestätigt, „zu prüfen“). v2 hatte das Gefälle in der Dämmung (110–154 mm).
2. **Balkone OG1:** Kragplatte 20 cm konstant, 2 % (44 mm) geneigt: OK 2,90 (Anschluss) → 2,856 (Rand), UK 2,70 → 2,656. Belag eben, OK +3,07 (3 cm unter OKFF) am Anschluss; Aufbau abgeleitet 170 mm am Anschluss (Belag 20 + Stelzlager 130 + Abdichtung/Schutzlage 20 [A]) bis 214 mm am Rand.
3. **Gelände/Sockel:** Gelände-OK an der Fassade −0,30 (Spritzwasserzone), Gefälle weg von der Fassade (Annahme 2 %, max. 5 %); nur Haustür Nord und Garage/Zugang barrierefrei auf Schwellenniveau (−0,02 [A]) mit Rinne. EG-Terrassen: Belag-OK −0,20 (Gelände −0,30 + Aufbau 0,10 [A]), lichte Höhe unter Balkon 2,90 m; **Stufe/Rampe zur Terrassentür offen** (Annahme Stufe 0,20). Neu: `raumliste.json` → `meta.gelaende`. Gebäudehöhen über Gelände an der Fassade je +0,30 m.
4. **Grundriss Penthouse:** Wand x = 5,5 von y 9–13 bis **y = 6,5 verlängert** (TIW 20 cm, Wandscheibe in „Küche / Essen“ y 6,5–9, durchgehende Auflagerlinie y 6,5–13) mit Durchgang 1,3 m (Sturz, Annahme); Öffnung Wohnen|Küche in y = 6,5 von 2,4 auf 2,0 m verkleinert (Pfeiler an der Wand). Möbel angepasst (Insel nach Ost, Esstisch West). Raumflächen und WNF PH unverändert (243,6 m², 0,0 %); Küche/Essen 27,5 m² bleibt ein Raum. Statik-Hinweis: Wandstück y 6,5–7,8 steht über dem OG1-Flur (Überzug/Wandscheibe). Vermerk **„Überzug/Unterzug unter PH-Südwand (Statiker)“** (y = 2,2) in `raumliste.json` (`meta.vermerke` V-01, PH `hoehen.vermerke`).
5. **Liftschachtkopf:** OK +10,35 (0,90 über Dach OK 9,45) statt +10,00 (nur 0,05 über Attika 9,95), 0,40 m über Attika – **Annahme**; Höhenbeschränkung laut Bebauungsplan prüfen (über Gelände 10,65).
6. `gen_final.py` prüft neu: Terrasse (Gefälle, Koten, Stelzlager, U, lichte Höhe Südrand), Balkon (Koten, Aufbau), Gelände/Sockel/Eingänge, PH-Wand x = 5,5 (inkl. WNF ≤ 5 %), Schachtkopf. Pläne EG/OG1/PH (SVG+PNG), `HOEHEN.md`, `pruefung.md` aktualisiert; `raumliste.json` nur ergänzt (Wände OG1 mit `z_bis_hinweis`, Türen mit `intern_in_wandscheibe`).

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
- v3 offen: Stufe/Rampe EG-Terrassentür; Gelände-Höhenbezug/Gefälle, Höhenlage Garage/Weg; Stelzlager-Bereiche Terrasse/Balkon (Hersteller); Abdichtung Terrassentür (Ausnahme); Statik Terrassen-Rohdecke (Knick y = 2,2), Überzug unter PH-Südwand und über OG1-Flur (x = 5,5, y 6,5–7,8); Schachtkopf 10,35/Bebauungsplan. Nachzuziehen außerhalb `entwurf_final/`: `aufbauten/`, `tragwerk/`, `schnitte_ansichten/` (Plan C–C, Ansichten), Archicad/IFC/Elektro.
- PH: Technik PH 8,6 und Schacht 3,6 liegen weiter an der PH-Südkante; PH-Dachdecke spannt in y (TIW x = 5,5 jetzt y 6,5–13, x = 20,5 für y 7,8–13, und y = 6,5), Öffnung 2,0 m in y = 6,5 und Durchgang 1,3 m in x = 5,5 mit Sturz (Statiker).
- Schall: Wohnküche PH grenzt mit Vorsatzschale an Technik; Aufzug körperschallentkoppeln, Nachweis OIB-RL 5 offen. Wohnküche in Whg 35,8 m² ist kleiner als v1 (48,8), Mindestmaß ≥ 30 erfüllt.
- Fensterhöhen/Brüstungen, Türbreiten, Möblierung sind Annahmen; Statik, Brand-, Schallschutz nicht nachgewiesen. Tragwerk, Elektro, Schnitte, IFC, Archicad aus dieser Raumliste neu zu erzeugen.
