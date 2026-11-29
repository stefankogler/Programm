# Höhensystem v2 (verbindlich) – Mehrparteienhaus St. Veit an der Glan

Bezug: OKFF EG = ±0,00 m. Alle Werte Entwurfsannahmen (Aufbauten nach `aufbauten/aufbauten.json`). Maschinenlesbar: `raumliste.json` → `meta.hoehen`, je Geschoss `hoehen`, `balkone_terrassen`. Skript/Prüfung: `gen_final.py`.

## Geschosse

| Ebene | Höhe [m] | Anmerkung |
|---|---|---|
| OKFF EG | ±0,00 | |
| OKFF OG1 | +3,10 | Geschosshöhe 3,10 |
| OKFF PH | +6,20 | |
| OKRD Bodenplatte (= Rohbau-Standfläche EG-Wände) | −0,16 | Fußbodenaufbau EG 0,16 (Parkett 15 + Heizestrich 65 + Trittschall 30 + Dämmung 50 mm) |
| OKRD OG1 (Rohdecke über EG) | +2,90 | OKFF − 0,20 |
| UK Rohdecke über EG | +2,62 | 3,10 − 0,20 − 0,28 |
| OKRD PH (Rohdecke über OG1) | +6,00 | OKFF − 0,20; UK 5,72 |
| OKRD Dach (Rohdecke PH) | +9,10 | UK 8,82 |
| OK Substrat Dach | +9,448 (≈ 9,45) | Dachaufbau 0,348 |
| OK Attika | +9,948 (≈ 9,95) | Attika H 0,50 / d 0,25 (Annahme) |

**Gebäudehöhe 9,45 m (mit Attika 9,95 m)** über OKFF EG (Gelände = OKFF EG ist Annahme, mit Bebauungsplan abzugleichen). Liftschachtkopf ragt ca. 0,6–1,0 m über das Dach (Annahme, Hersteller).

## Aufbau Geschoss

| Schicht | Maß [m] |
|---|---|
| Fußbodenaufbau OG1/PH | 0,20 (OKRD = OKFF − 0,20) |
| Geschossdecke Rohbau (STB) | 0,28 |
| Deckenputz | 0,01 |
| **Lichte Raumhöhe** (EG, OG1, PH) | **2,61** = 3,10 − 0,20 − 0,28 − 0,01 |

## Bodenplatte EG (korrigiert)

| Schicht | Dicke [m] | Unterkante [m] |
|---|---|---|
| Fußbodenaufbau auf Platte (aufbauten.json BP: 15 + 65 + 30 + 50 mm) | 0,16 | OKRD −0,16 |
| WU-Stahlbetonplatte | 0,40 | −0,56 |
| XPS-Perimeterdämmung | 0,14 | −0,70 |
| Magerbeton | 0,10 | −0,80 |
| Kies/Rollierung | 0,20 | −1,00 |
| Liftgrube (Annahme) | 1,50 unter OKFF EG | −1,50 |

## Terrasse Penthouse (Dach über 1.OG) – Lösung

Ziel: Belag-OK höchstens +2 cm, soll 3–5 cm unter OKFF PH (6,20) liegen; lichte Höhe OG1 darunter ≥ 2,55 m; U ≤ 0,20 W/m²K.

**Lösung: dünnerer Aufbau, KEIN Deckenversprung, Entwässerungsrinne vor den Türen.** Rohdecke der Terrasse bleibt auf OKRD 6,00 (wie PH-Boden), die lichte Höhe im OG1 unter der Terrasse bleibt überall **2,61 m** (≥ 2,55).

Aufbau außen → innen (Rsi 0,10 / Rse 0,04, EN ISO 6946, nur Schichten mit λ):

| Schicht | d [mm] | λ [W/mK] | R [m²K/W] |
|---|---|---|---|
| Feinsteinzeugplatte | 20 | 1,3 | 0,015 |
| Stelzlager niedrig, höhenverstellbar (Luft, nicht angerechnet) | 20 (am Hochpunkt) bis 64 | – | – |
| Schutz-/Drainagematte (nicht angerechnet) | 5 | – | – |
| Abdichtung Bitumen 2-lagig | 8 | 0,17 | 0,047 |
| Gefälledämmung PIR (λ 0,022, Annahme Herstellerwert), 2 % Gefälle nach Süd, mittlere Dicke 132 (110 bis 154) | 132 | 0,022 | 6,000 |
| Dampfsperre Bitumen | 5 | 0,17 | 0,029 |
| Stahlbeton Rohdecke | 280 | 2,5 | 0,112 |
| Deckenputz | 10 | 0,7 | 0,014 |
| Rsi + Rse | | | 0,140 |
| **R_T / U** | | | **6,358 / U = 0,157 W/m²K** |

* Dünnste Stelle (PIR 110 mm, an der Tür): U = 0,187; mit λ 0,023 U = 0,195 → überall ≤ 0,20.
* Aufbauhöhe über Rohdecke am Hochpunkt (Tür) 20 + 20 + 5 + 8 + 110 + 5 = **168 mm** → **Belag-OK = 6,00 + 0,168 = 6,168 = 3,2 cm unter OKFF PH**. (Vorher: 24,3 cm Aufbau, Belag 4 cm über OKFF.)
* Belag liegt eben; Gefälle in der Dämmung, Stelzlager gleichen aus (20 bis 64 mm).
* **Entwässerungsrinne** (Gitterrost, ca. 10 cm) vor den Fenstertüren/Hebeschiebetüren, Rost-OK = Belag-OK; Abdichtungsanschluss an der Tür über der Rinne (barrierefreie Ausnahme, ÖNORM B 7220 und Flachdachrichtlinie zu prüfen). Annahme.
* Zu klären: PIR-Bemessungswert, Brandschutz PIR (Abschottung), Trittschall zur Wohnung darunter.

## Balkone OG1

2 Balkone je 2,2 m tief × 11 m breit (x 0–11 und 15–26, Südseite).

| Merkmal | Wert |
|---|---|
| Kragplatte | Stahlbeton 20 cm, OK +2,90 (= OKRD OG1), UK +2,70 |
| Anschluss | thermisch getrennt, Isokorb-Typ „K“ (Annahme, Hersteller offen) |
| Belagaufbau | 0,17 m: Belag 2 cm + höhenverstellbare Stelzlager ca. 13 cm + Abdichtung/Gefälle 2 cm |
| Belag-OK | +3,07 = 3 cm unter OKFF OG1 |
| Geländer | 1,00 m (OK +4,07) |
| EG darunter | Terrasse auf Gelände, Belag-OK −0,03 (Annahme), lichte Höhe unter Kragplatte ca. 2,73 m |

## Offene Punkte

* Statik Kragplatte/Isokorb, Gegengewicht, Durchbiegung; ψ-Wert im Energieausweis.
* Gelände-Höhenbezug und höchstzulässige Gebäudehöhe laut Bebauungsplan.
* Aufbauten in `aufbauten/aufbauten.json` (TD 53 cm, GD) sind noch nicht auf v2 nachgezogen – dieses Dokument gilt.
