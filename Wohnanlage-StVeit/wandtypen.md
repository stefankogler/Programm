# Wandtypen und Bauteilstärken – verbindliche Tabelle

Stand 2026-11-29 · Entwurf/Annahmen, durch Planverfasser und Statiker zu bestätigen. Maschinenlesbar: `wandtypen.json`.

Die Skripte `ifc/build_ifc.py`, `schnitte_ansichten/gen_ansichten.py` und `tragwerk/gen_tragwerk.py` verwenden diese Werte. Die Raumgeometrie (`gen2.py`) bleibt unverändert; Wandstärken sind Rohbaudicken (Achslage = Raumkante).

## Tabelle

| ID | Bauteil | Dicke [cm] | tragend | Aufbau / Anmerkung | Lage |
|---|---|---|---|---|---|
| AW | Außenwand | **38** | ja | Außenputz 0,5 + WDVS Mineralwolle 16 + Stahlbeton 20 + Innenputz 1,5 (= 20 cm STB + 18 cm WDVS/Putz) | Süd/Nord/West/Ost, alle Geschosse |
| WTW/KW | Wohnungstrenn- und Kernwände (x = 11, x = 15, Kern-Querwände y = 3,5/6,5) | **25** | ja | Stahlbeton 25 cm (Rohbau, ohne Putz/Vorsatzschale), C30/37 | x = 11 und x = 15 über die ganze Haustiefe, Kern-Querwände, Liftschacht |
| TIW | Tragende Innenwände | **20** | ja | Stahlbeton 20 cm (Rohbau), C30/37 | EG/1.OG: x = 5,5 und x = 20,5 (y 0–6,5 und 7,8–13, Flur/Durchgang y 6,5–7,8), Längsachse y = 6,5 (x 0–11 und 15–26); PH: x = 5,5 (y 6,5–13), x = 20,5 (y 7,8–13), y = 6,5 (x 0–11 und 15–26) (laut entwurf_final/raumliste.json v3) |
| NIW | Nichttragende Innenwände | **11,5** | nein | Annahme: Ziegel/Trockenbau 11,5 cm inkl. Putz bzw. Beplankung (leichte Trennwand) | alle übrigen Innenwände (Zimmer-, Bad-, Abstell-Trennwände) |
| GD | Geschossdecke (über EG, über OG1; Terrassen-/Dachdecke gleiche Rohdecke) | **28** | ja | Stahlbeton 28 cm; Fußbodenaufbau darüber 20 cm (Parkett, Heizestrich, Trittschall, Dämmung, Ausgleich; OKRD = OKFF − 0,20); Deckenputz 1 cm; fertige Decke gesamt 49 cm; U = 0,38 (Wärmestrom nach oben) | alle Geschosse |
| BP | Bodenplatte | **40** | ja | WU-Stahlbeton 40 cm (Tragwerk-Empfehlung Plattengründung); darüber Fußbodenaufbau 16 cm (Parkett 1,5 + Estrich 6,5 + Trittschall 3 + Dämmung 5; OKRD −0,16), darunter XPS 14 + Magerbeton 10 + Kies 20 (Gesamtverbund „BP 100“ = 1000 mm = Fußboden 160 + Platte 400 + Unterbau 440); U = 0,16 (ohne Erdreich) | unter EG |
| FD | Dachaufbau Penthouse-Flachdach (Warmdach, Gründach) | **63,8** | ja | Rohdecke 28 + Dachaufbau 34,8 (Begrünung 10, Drän 3, Abdichtung 1,3, Gefälledämmung ø 20, Dampfsperre 0,5) + Deckenputz 1; Attika H 0,50 / d 0,25 (Annahme) | Dach PH; Terrassendach (TD, v3) 45,8 cm an der Tür (50,2 am Südrand): Rohdecke 28 (2 % nach Süden geneigt, Dicke konstant) + Aufbau 16,8 (Südrand 21,2) + Putz 1; Belag eben OK 3,2 cm unter OKFF PH, PIR 110 mm konstant (λ 0,022 [A]), U 0,187; Balkon OG1 (BA, v3): Kragplatte 20 (2 % geneigt), Belagaufbau 17 (Anschluss) bis 21,4 (Rand), Isokorb K [A] |

Quellen: AW: aufbauten.json (AW), tragwerk.json aussenwand_aufbau, geruest.json wand_aussen; WTW/KW: tragwerk.json (Kern 25 cm, Schall/Aussteifung); TIW: tragwerk.json (tragende Innenwand 20 cm); NIW: Annahme (bisher IFC 11,5 / Tragwerk 10 / Schnitt 20); GD: geruest.json decke, tragwerk.json, aufbauten.json (GD); BP: tragwerk.json gruendung/decken.bodenplatte (40 cm); aufbauten.json BP: 40 cm (nachgeführt 2026-11-29, Höhensystem v2); FD: aufbauten.json (FD): Gesamt 638 mm; Aufbau über Rohdecke 348 mm ≈ 0,35 m; TD/BA: aufbauten.json v3 (`aufbauten/aufbauten.md`).

## Geprüfte Widersprüche

| Punkt | vorher | jetzt | Änderung |
|---|---|---|---|
| Innenwand | Schnitt 20 cm · IFC 11,5/25 cm · Tragwerk 10/20 cm | tragend 20 cm / nichttragend 11,5 cm / Kern 25 cm in IFC, Schnitten, Tragwerk | gen_ansichten.py (Dicke je Wand nach Lage), build_ifc.py (wall_t), gen_tragwerk.py (10 → 11,5 cm) |
| Bodenplatte | Schnitt 30 cm · IFC 28 cm · aufbauten.json 30 cm · Tragwerk 40 cm | 40 cm (Tragwerk-Empfehlung) | gen_ansichten.py BODENPL 0,40; build_ifc.py T_BP 0,40; aufbauten.json am 2026-11-29 nachgeführt (BP 40 cm, Fußbodenaufbau 16 cm) |
| Dach | Schnitt/Ansichten Dachaufbau 0,60 m (Gebäudehöhe 9,50) · aufbauten.json FD 34,8 cm über Rohdecke | Dachaufbau 0,35 m; Gebäudehöhe seit Höhensystem v2 9,45 m, mit Attika 9,95 m (Geschosshöhe 3,10) | gen_ansichten.py DACH_OK |
| Fußbodenaufbau | Schnitt 0,10 m · aufbauten.json GD 0,20 m · IFC keiner | 0,20 m (OKRD = OKFF − 0,20), lichte Höhe seit v2 2,61 m (EG: Fußbodenaufbau 0,16) | gen_ansichten.py AUF 0,20; IFC bleibt Rohbau (OKFF = OK Rohdecke) |
| Wohnungstrenn-/Stiegenhauswand | aufbauten.json WTW/STW: STB 22 cm · Tragwerk/IFC 25 cm | 25 cm STB verbindlich | aufbauten.json am 2026-11-29 nachgeführt (WTW 34 cm, STW 37 cm) |
| Außenwand | 38 cm überall (20 STB + 18) | unverändert 38 cm | keine |

## Offene Punkte / Annahmen

* Erledigt 2026-11-29: `aufbauten/aufbauten.json`/`aufbauten.md` auf Wandtypen und Höhensystem v2 nachgeführt (WTW 34 cm, STW 37 cm, BP 100 cm inkl. Kies, GD 49 cm, TD 45,8 cm an der Tür, Balkon BA), U-Werte neu gerechnet (AW 0,21, WTW 0,58, STW 0,32, GD 0,38, FD 0,18, TD 0,187 überall (v3: PIR 110 konstant), BP 0,16); v3: TD-Rohdecke und BA-Kragplatte 2 % geneigt.
* Nichttragende Innenwand 11,5 cm ist Annahme (Ziegel oder Trockenbau); Schallschutz zwischen Zimmern/Bad nach OIB-RL 5 nicht nachgewiesen.
* Lichte Raumhöhe 2,61 m (3,10 − 0,20 Fußboden − 0,28 Decke − 0,01 Putz, Höhensystem v2); EG mit Fußbodenaufbau 0,16 auf OKRD −0,16.
* Terrassendach (v3): Rohdecke 2 % nach Süden geneigt (OK 6,000 → 5,956), Aufbau 16,8 cm über Rohdecke an der Tür (21,2 am Südrand), Belag eben OK 3,2 cm unter OKFF PH (Absatz zur Schwelle, Abdichtungsanschluss nur mit Rinne + Überdachung, zu prüfen); Statik der geneigten Rohdecke offen (siehe `aufbauten/aufbauten.md`, Abschnitt Terrasse).
* Dachaufbau und Attika sind im IFC nicht modelliert (nur Rohdecke 28 cm); Bodenplatte im IFC ohne Überstand 0,5 m und ohne lokale Liftgrube.
* Tragwerk-Ausbaulast g2 = 3,2 kN/m² (Wohnen) bzw. 2,5 kN/m² (Dach) ist mit den Aufbauten (GD, FD inkl. Gründach) abzugleichen.
