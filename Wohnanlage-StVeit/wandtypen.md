# Wandtypen und Bauteilstärken – verbindliche Tabelle

Stand 2026-11-29 · Entwurf/Annahmen, durch Planverfasser und Statiker zu bestätigen. Maschinenlesbar: `wandtypen.json`.

Die Skripte `ifc/build_ifc.py`, `schnitte_ansichten/gen_ansichten.py` und `tragwerk/gen_tragwerk.py` verwenden diese Werte. Die Raumgeometrie (`gen2.py`) bleibt unverändert; Wandstärken sind Rohbaudicken (Achslage = Raumkante).

## Tabelle

| ID | Bauteil | Dicke [cm] | tragend | Aufbau / Anmerkung | Lage |
|---|---|---|---|---|---|
| AW | Außenwand | **38** | ja | Außenputz 0,5 + WDVS Mineralwolle 16 + Stahlbeton 20 + Innenputz 1,5 (= 20 cm STB + 18 cm WDVS/Putz) | Süd/Nord/West/Ost, alle Geschosse |
| WTW/KW | Wohnungstrenn- und Kernwände (x = 11, x = 15, Kern-Querwände y = 3,5/6,5) | **25** | ja | Stahlbeton 25 cm (Rohbau, ohne Putz/Vorsatzschale), C30/37 | x = 11 und x = 15 über die ganze Haustiefe, Kern-Querwände, Liftschacht |
| TIW | Tragende Innenwände | **20** | ja | Stahlbeton 20 cm (Rohbau), C30/37 | EG/1.OG: x = 7,5 und x = 18,5 (ganze Tiefe), y = 7,5 (x 0–7,5 und 18,5–26); PH: x = 7,5 (über OG1-Wand), y = 9 (x 15–26, Wandscheibe) |
| NIW | Nichttragende Innenwände | **11,5** | nein | Annahme: Ziegel/Trockenbau 11,5 cm inkl. Putz bzw. Beplankung (leichte Trennwand) | alle übrigen Innenwände (Zimmer-, Bad-, Abstell-Trennwände) |
| GD | Geschossdecke (über EG, über OG1; Terrassen-/Dachdecke gleiche Rohdecke) | **28** | ja | Stahlbeton 28 cm; Fußbodenaufbau darüber 20 cm (Parkett, Heizestrich, Trittschall, Dämmung, Ausgleich); Deckenputz 1 cm; fertige Decke gesamt 49 cm | alle Geschosse |
| BP | Bodenplatte | **40** | ja | WU-Stahlbeton 40 cm (Tragwerk-Empfehlung Plattengründung); darüber Fußbodenaufbau ca. 16 cm, darunter XPS 14 + Magerbeton 10 + Kies 20 | unter EG |
| FD | Dachaufbau Penthouse-Flachdach (Warmdach, Gründach) | **63,8** | ja | Rohdecke 28 + Dachaufbau 34,8 (Begrünung 10, Drän 3, Abdichtung 1,3, Gefälledämmung ø 20, Dampfsperre 0,5) + Deckenputz 1; Attika H 0,50 / d 0,25 (Annahme) | Dach PH; Terrassendach (TD) 53,3 cm: Rohdecke 28 + Aufbau 24,3 + Putz 1 |

Quellen: AW: aufbauten.json (AW), tragwerk.json aussenwand_aufbau, geruest.json wand_aussen; WTW/KW: tragwerk.json (Kern 25 cm, Schall/Aussteifung); TIW: tragwerk.json (tragende Innenwand 20 cm); NIW: Annahme (bisher IFC 11,5 / Tragwerk 10 / Schnitt 20); GD: geruest.json decke, tragwerk.json, aufbauten.json (GD); BP: tragwerk.json gruendung/decken.bodenplatte (40 cm); aufbauten.json BP rechnet noch mit 30 cm; FD: aufbauten.json (FD): Gesamt 638 mm; Aufbau über Rohdecke 348 mm ≈ 0,35 m.

## Geprüfte Widersprüche

| Punkt | vorher | jetzt | Änderung |
|---|---|---|---|
| Innenwand | Schnitt 20 cm · IFC 11,5/25 cm · Tragwerk 10/20 cm | tragend 20 cm / nichttragend 11,5 cm / Kern 25 cm in IFC, Schnitten, Tragwerk | gen_ansichten.py (Dicke je Wand nach Lage), build_ifc.py (wall_t), gen_tragwerk.py (10 → 11,5 cm) |
| Bodenplatte | Schnitt 30 cm · IFC 28 cm · aufbauten.json 30 cm · Tragwerk 40 cm | 40 cm (Tragwerk-Empfehlung) | gen_ansichten.py BODENPL 0,40; build_ifc.py T_BP 0,40; aufbauten.json NICHT geändert (offen) |
| Dach | Schnitt/Ansichten Dachaufbau 0,60 m (Gebäudehöhe 9,50) · aufbauten.json FD 34,8 cm über Rohdecke | Dachaufbau 0,35 m; Gebäudehöhe 9,15 m, mit Attika 9,65 m | gen_ansichten.py DACH_OK |
| Fußbodenaufbau | Schnitt 0,10 m · aufbauten.json GD 0,20 m · IFC keiner | 0,20 m (OKRD = OKFF − 0,20), lichte Höhe 2,52 m | gen_ansichten.py AUF 0,20; IFC bleibt Rohbau (OKFF = OK Rohdecke) |
| Wohnungstrenn-/Stiegenhauswand | aufbauten.json WTW/STW: STB 22 cm · Tragwerk/IFC 25 cm | 25 cm STB verbindlich | keine Änderung an aufbauten.json (außerhalb des Auftrags) – offener Punkt |
| Außenwand | 38 cm überall (20 STB + 18) | unverändert 38 cm | keine |

## Offene Punkte / Annahmen

* aufbauten.json/aufbauten.md nachziehen: WTW/STW Stahlbeton 22 → 25 cm (Gesamtdicke 31 → 34 bzw. 34 → 37 cm), Bodenplatte WU-Beton 30 → 40 cm (BP-Aufbau 70 → 80 cm), U-Werte neu rechnen. Bis dahin gilt diese Tabelle.
* Nichttragende Innenwand 11,5 cm ist Annahme (Ziegel oder Trockenbau); Schallschutz zwischen Zimmern/Bad nach OIB-RL 5 nicht nachgewiesen.
* Lichte Raumhöhe 2,52 m (3,00 − 0,20 Fußboden − 0,28 Decke) liegt knapp über dem Mindestmaß 2,50 m (zu prüfen, Deckenputz −1 cm = 2,51 m); mit 30-cm-Decke (Tragwerk-Option) 2,50 m.
* Terrassendach: Aufbau 24,3 cm über Rohdecke → Terrassenbelag ca. 4 cm über OKFF PH (Schwelle, barrierefreier Anschluss prüfen). Schnitt zeichnet Terrassenaufbau vereinfacht mit 0,20 m.
* Dachaufbau und Attika sind im IFC nicht modelliert (nur Rohdecke 28 cm); Bodenplatte im IFC ohne Überstand 0,5 m und ohne lokale Liftgrube.
* Tragwerk-Ausbaulast g2 = 3,2 kN/m² (Wohnen) bzw. 2,5 kN/m² (Dach) ist mit den Aufbauten (GD, FD inkl. Gründach) abzugleichen.
