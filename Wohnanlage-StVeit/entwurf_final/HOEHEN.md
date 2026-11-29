# Höhensystem v3 (verbindlich) – Mehrparteienhaus St. Veit an der Glan

Bezug: OKFF EG = ±0,00 m. Alle Werte Entwurfsannahmen (Aufbauten nach `aufbauten/aufbauten.json`). Maschinenlesbar: `raumliste.json` → `meta.hoehen`, je Geschoss `hoehen`, `balkone_terrassen`. Skript/Prüfung: `gen_final.py`. Stand v2 unter `v2/HOEHEN.md`. **v3 (Korrekturrunde):** geneigte Terrassen-Rohdecke, geneigte Balkon-Kragplatte, Gelände −0,30 an der Fassade, Schachtkopf 10,35.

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
| OK Liftschachtkopf | **+10,35** | **v3 Annahme:** 0,90 über Dach OK 9,45 (vorher 10,00 = nur 0,05 über Attika); 0,40 über Attika |
| Gelände-OK an der Fassade | **−0,30** | v3 (Spritzwasserzone 30 cm), siehe Abschnitt Gelände |

**Gebäudehöhe 9,45 m (mit Attika 9,95 m, mit Schachtkopf 10,35 m)** über OKFF EG. **v3:** Gelände-OK an der Fassade liegt bei −0,30, die Höhen über Gelände sind daher je +0,30 m: Substrat 9,75 / Attika 10,25 / Schachtkopf 10,65 m. Höhenbeschränkung und Bezugsniveau laut Bebauungsplan sind zu prüfen (Annahme; Ansicht wirkt). Schachtkopf 0,90 m über Dach ist Annahme (Hersteller/Überfahrt offen).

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

## Terrasse Penthouse (Dach über 1.OG) – v3 verbindlich

Streifen y 0 bis 2,2 (x 0–26), 57,2 m². **Die Rohdecke (STB 28 cm) selbst wird mit 2 % nach Süden geneigt** (2,2 m × 2 % = **44 mm**); Oberkante und Unterkante laufen mit, Plattendicke bleibt 28 cm. PIR überall 110 mm (folgt der Rohdecke), Belag waagrecht auf höhenverstellbaren Stelzlagern.

| Kote | Tür (y = 2,2) | Südrand (y = 0) |
|---|---|---|
| Rohdecke-OK | **+6,000** (= OKRD PH) | **+5,956** |
| Rohdecke-UK | +5,720 | +5,676 |
| Aufbau über Rohdecke (ohne Belag/Stelzlager) | 128 mm | 128 mm |
| Stelzlager (höhenverstellbar) | **20 mm** | **64 mm** |
| Belag-OK (eben) | **+6,168** = 3,2 cm unter OKFF PH (+6,20) | **+6,168** |
| Lichte Höhe OG1 darunter (UK − 0,01 Putz − OKFF 3,10) | 2,61 m | **2,566 m** (= 2,61 − 0,044, ≥ 2,55) |

Aufbau außen → innen (Rsi 0,10 / Rse 0,04, EN ISO 6946, nur Schichten mit λ):

| Schicht | d [mm] | λ [W/mK] | R [m²K/W] |
|---|---|---|---|
| Feinsteinzeugplatte, eben | 20 | 1,3 | 0,015 |
| Stelzlager, höhenverstellbar (Luft, nicht angerechnet) | 20 (Tür) bis 64 (Südrand) | – | – |
| Schutz-/Drainagematte (nicht angerechnet) | 5 | – | – |
| Abdichtung Bitumen 2-lagig | 8 | 0,17 | 0,047 |
| Dämmung PIR (λ 0,022 [A]), konstant, parallel zur geneigten Rohdecke | 110 | 0,022 | 5,000 |
| Dampfsperre Bitumen | 5 | 0,17 | 0,029 |
| Stahlbeton Rohdecke, 2 % geneigt, Dicke konstant | 280 | 2,5 | 0,112 |
| Deckenputz | 10 | 0,7 | 0,014 |
| Rsi + Rse | | | 0,140 |
| **R_T / U** | | | **5,358 / U = 0,187 W/m²K** (überall gleich) |

* U 0,187 ≤ 0,20; mit λ 0,023: U 0,195 ≤ 0,20; Grenze 0,20 wird ab λ ≈ 0,0237 überschritten.
* Aufbauhöhe über Rohdecke an der Tür: 20 + 20 + 5 + 8 + 110 + 5 = **168 mm** → Belag-OK 6,000 + 0,168 = **6,168**. Am Südrand liegt die Rohdecke 44 mm tiefer: 5,956 + 0,128 + 0,064 + 0,020 = 6,168 (Stelzlager 20 bis 64 mm).
* Das Gefälle liegt damit vollständig in der Rohdecke (v2: in der Dämmung 110–154 mm; Variante „Belag folgt Gefälle“ aus `aufbauten/DETAILS.md` entfällt).
* **Entwässerungsrinne** (Gitterrost, ca. 10 cm) vor den Fenstertüren/Hebeschiebetüren, Rost-OK = Belag-OK. **Abdichtungsanschluss an der Tür nur mit Entwässerungsrinne + Überdachung als Ausnahme** (Abdichter bestätigt, „zu prüfen“; ÖNORM B 7220 und Flachdachrichtlinie, barrierefreie Schwelle 3,2 cm). Annahme.
* Tragwerk (Vermerke in `raumliste.json`): Knick der Rohdecke bei y = 2,2; **Überzug/Unterzug unter PH-Südwand y = 2,2 (Statiker)**; OG1-Südwände enden an der geneigten Deckenunterkante (z_bis 5,676 bei y = 0).
* Zu klären: PIR-Bemessungswert, Brandschutz PIR (Abschottung), Trittschall zur Wohnung darunter, Randanschluss/Attika Südkante der Terrasse.

## Balkone OG1 – v3 verbindlich

2 Balkone je 2,2 m tief × 11 m breit (x 0–11 und 15–26, Südseite).

| Merkmal | Anschluss | freier Rand (2,2 m) |
|---|---|---|
| Kragplatte Stahlbeton, **Dicke 20 cm konstant, 2 % (44 mm) nach außen geneigt** | OK **+2,900** (= OKRD OG1), UK +2,700 | OK **+2,856**, UK +2,656 |
| Belag (eben auf höhenverstellbaren Stelzlagern) | OK **+3,07 = 3 cm unter OKFF OG1** | +3,07 |
| Aufbau Belag-OK − Platten-OK | **170 mm** = Belag 20 + Stelzlager 130 + Abdichtung/Schutzlage 20 [A] | **214 mm** = Belag 20 + Stelzlager 174 + Abdichtung/Schutzlage 20 |
| Geländer 1,00 m | OK +4,07 | +4,07 |

* Anschluss thermisch getrennt, Isokorb-Typ „K“ (Annahme, Hersteller offen). Stelzlager 130–174 mm sind Annahme (Herstellerbereiche prüfen); Alternative: Abdichtung mit Gefälle in der Platte, Belag nicht eben (dann Aufbauhöhe geringer).
* EG darunter: Terrasse (siehe Gelände): Belag-OK −0,20, Kragplatte UK 2,70 → 2,656 verläuft parallel zum Terrassenbelag (2 % nach Süd), lichte Höhe überall **2,90 m**.

## Gelände / Sockel – v3

| Merkmal | Wert |
|---|---|
| Gelände-OK an der Fassade | **−0,30** (Spritzwasserzone 30 cm unter OKFF EG) |
| Gefälle von der Fassade weg | Annahme **2 %** (Grenze **5 %**), Gelände fällt von der Fassade zum Grundstück; an den Grundstücksgrenzen rechnerisch Süd −0,46 / West und Ost −0,54 (Vermessung offen) |
| Sockel | Sockelabdichtung und WDVS-Sockelprofil ≥ 30 cm über Gelände = **≥ 0,00**; Perimeter-XPS ≥ 30 cm unter Gelände (bis −0,70 durchgehend, erfüllt). `aufbauten/DETAILS.md` (Sockel mit Gelände ±0,00 / +0,30) ist nachzuziehen |
| Eingang Haustür Nord | barrierefrei auf Schwellenniveau: Belag-OK außen −0,02 [A] mit Rinne, Eingangspodest eben; Fußweg ≤ 5 % bis Gelände −0,30 (≥ 5,6 m, Fußweg FW-2 vorhanden ca. 24 m) |
| Eingang Garage/Zugang (Nebengebäude, Müll-/Fahrradraum) | barrierefrei auf Schwellenniveau −0,02 [A] mit Rinne; **Annahme:** gleicher Höhenbezug wie Haus, Vorplatz ≤ 5 % von der Garage weg – Höhenlage zu klären |
| EG-Terrassen (unter den Balkonen) | Terrassenboden/Gelände −0,30 + Aufbau 0,10 [A] (Belag 20 + Stelzlager/Splittbett 80) = Belag-OK **−0,20** an der Fassade, parallel zum Gelände 2 % (Rand −0,244); lichte Höhe unter dem Balkon 2,90 m |
| Zugang Terrassentür EG | **OFFENE ANNAHME:** Stufe 0,20 m (Belag −0,20 → Schwelle ±0,00); Alternative Rampe/Podest bzw. Stelzenterrasse auf −0,03 (Abgrenzung zum Gelände, barrierefreier Zugang) vom Planer zu entscheiden |

Maschinenlesbar: `raumliste.json` → `meta.gelaende`.

## Offene Punkte

* Statik: Rohdecke Terrasse (Knick y = 2,2, Bewehrung, Durchbiegung), Überzug/Unterzug unter PH-Südwand y = 2,2, Kragplatte/Isokorb, Gegengewicht; ψ-Wert im Energieausweis.
* Abdichtung Terrassentür (Rinne + Überdachung, Ausnahme), PIR-Bemessungswert/Brandschutz, Stelzlager-Bereiche (Terrasse 20–64, Balkon 130–174 mm).
* Gelände: Höhenbezug/Vermessung, Gefälle (2 % Annahme), Eingänge, Stufe/Rampe EG-Terrassentür, Höhenlage Garage/Zugang, Bebauungsplan (Gebäudehöhe inkl. Schachtkopf 10,35, über Gelände 10,65).
* Nachzuziehen (außerhalb `entwurf_final/`): `aufbauten/` (DETAILS Terrasse „Geometriebefund“, Balkon, Sockel +0,30, Dach/Lift 10,25), `tragwerk/`, `schnitte_ansichten/` (Plan C–C, Ansichten: Gelände, Terrassengefälle, Schachtkopf), Archicad/IFC/Elektro aus der neuen Raumliste.
