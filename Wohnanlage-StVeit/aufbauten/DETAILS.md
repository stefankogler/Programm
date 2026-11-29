# Anschlussdetails – Wohnanlage St. Veit an der Glan

Stand 2026-11-29 · Entwurf/Vorentwurf · **Prinzipskizzen, nicht zur Ausführung.** Alle Maße und Stoffe mit **[A]** sind Annahmen. Alle Norm- und Prüfhinweise sind aus der Erinnerung/Projektunterlagen übernommen und **nicht am Normtext verifiziert: zu prüfen** (Planverfasser, Bauphysiker, Statiker, Brandschutzplaner, Herstellerangaben).

Grundlage: `../entwurf_final/HOEHEN.md` und `../entwurf_final/raumliste.json` (Höhensystem v2), `aufbauten.md`/`aufbauten.json` (Schichten), `../wandtypen.md` (Wandstärken: AW 38 = Außenputz 0,5 + WDVS Mineralwolle 16 + STB 20 + Innenputz 1,5; WTW/KW 25; Decke 28; Bodenplatte 40). Bezug sofern nicht anders angegeben: **OKFF EG = ±0,00 m**. Wärmebrücken-IDs (W1 bis W9) und ψ-Annahmen siehe `bauphysik.md`, Abschnitt 2. Die Skizzen werden mit `gen_details.py` erzeugt (SVG), `render_details.js` (PNG, Playwright).

## Übersicht

| Nr | Detail | Datei | Wärmebrücke (bauphysik.md) | Prüfhinweis (zu prüfen) |
|---|---|---|---|---|
| 1 | Sockel | `detail_sockel.svg/png` | W1 | Sockelhöhen vs. barrierefreie Eingänge, Perimeter-XPS, Sockelprofil |
| 2 | Fensteranschluss | `detail_fenster.svg/png` | W3 | Fensterprofil, Montagesystem, Dichtebenen, ψ_Einbau |
| 3 | Fenstertür-/Terrassenschwelle mit Rinne | `detail_schwelle.svg/png` | W4 | Abdichtungsanschluss ≥ 15 cm nicht erreichbar, Absatz 3,2 cm, Belag-Geometrie |
| 4 | Attika | `detail_attika.svg/png` | W6 | Anschlusshöhe, Notüberlauf, Absturzsicherung, Brand/Gründach |
| 5 | Balkon mit Isokorb | `detail_balkon.svg/png` | W5 | Statik Kragplatte, Isokorb, Gefälle, Brand |
| 6 | Dachdurchdringung / Liftschachtkopf | `detail_dach_lift.svg/png` | W8 | Schachtkopfhöhe, Rauchabzug, Abdichtung, Brandschutz |
| 7 | Wohnungstrennwand an Außenwand (Schallflanke) | `detail_wtw_aw.svg/png` | W7 | DnT,w mit Flanken, Vorsatzschale |
| 8 | Bodenplatte/Wand (weiße Wanne, Fugenband) | `detail_bodenplatte.svg/png` | W1 | WU-Konzept, Fugenabdichtung, Grundwasser |

---

## 1. Sockel (Außenwand EG, Wandfuß)

![Sockel](detail_sockel.png)

Skizzenbeschreibung: Schnitt durch Außenwand EG am Wandfuß, Außen links. Die Perimeterdämmung läuft bündig zum WDVS bis zur Sockelhöhe, darüber folgt Mineralwolle-WDVS auf einem Sockelprofil.

| Zone | Schichten (außen → innen) | Maß |
|---|---|---|
| Über Sockelprofil (> +0,30) | Außenputz 0,5, Mineralwolle-WDVS 16 (A1), Stahlbeton 20, Innenputz 1,5 | Wand 38 |
| Sockelbereich (−0,70 bis +0,30) | Sockelputz 0,5 (über Gelände) bzw. Noppenbahn/Filtervlies [A] (unter Gelände), **XPS-Sockel-/Perimeterdämmung 16 [A]**, Sockelabdichtung (bituminöse Dickbeschichtung oder Flüssigkunststoff [A]), Stahlbeton 20, Innenputz 1,5 | Dämmung 16 bündig zum WDVS |
| Bodenplatte | WU-Stahlbeton 40 (OK −0,16, UK −0,56), XPS 14 (UK −0,70), Magerbeton 10 (UK −0,80), Kies 20 (UK −1,00) | siehe `aufbauten.md` BP |
| Innen | Fußbodenaufbau 16 (Parkett 1,5, Heizestrich 6,5, Trittschall 3, Dämmung 5) mit Randdämmstreifen | OKFF ±0,00 |

Maße:
- Gelände ±0,00 (Annahme laut HOEHEN.md: Gelände = OKFF EG).
- **Perimeterdämmung ≥ 30 cm unter Gelände** (Mindestlage −0,30); in der Skizze durchgehend bis UK Platte (−0,70).
- **Sockelabdichtung ≥ 30 cm über Gelände** (bis ≥ +0,30), am Wandfuß an die weiße Wanne/Plattenabdichtung angeschlossen.
- **WDVS-Sockelprofil** (Alu, mit Tropfkante) bei ≥ +0,30; darüber Mineralwolle, darunter XPS (Mineralwolle am Sockel ungeeignet, Prüfbericht B8).
- Wand steht auf OKRD −0,16.

Wärmebrücken-Hinweis: Wandfuß W1, ψ ≈ 0,05 W/mK nur Annahme (Bandbreite 0,00 bis 0,10), setzt voraus, dass die XPS-Dämmung ohne Unterbrechung von der Wand-Dämmebene zur XPS unter der Platte läuft. Ein Versatz oder eine Unterbrechung am Plattenrand erhöht ψ deutlich.

Norm-/Prüfhinweis (zu prüfen): Bauwerksabdichtung/Spritzwasserbereich (ÖNORM B 2209-1, Herstellerangaben, Sockelhöhe); WDVS-Systemzulassung (Sockelprofil, Perimeter-XPS, Brandverhalten); Frosttiefe St. Veit (ca. 480 m) und Baugrund (Prüfbericht B8). **Konflikt:** Bei Gelände = OKFF EG ist eine Sockelabdichtung/Spritzwasserzone von 30 cm über Gelände an Haustür und Terrassentüren nicht ohne Rinne/Abstufung herstellbar; Geländehöhe bzw. Türschwellen mit dem Bebauungsplan und der Barrierefreiheit (B12) abgleichen.

---

## 2. Fensteranschluss (Einbau in der Dämmebene)

![Fensteranschluss](detail_fenster.png)

Skizzenbeschreibung: links Horizontalschnitt Laibung, rechts Vertikalschnitt Brüstung mit Fensterbank, Außen jeweils links. Der Rahmen (7,5 tief [A]) sitzt auf Montagekonsolen vor dem Stahlbeton, seine Mitte liegt in der Dämmebene.

| Bauteil | Aufbau (außen → innen) | Maß [cm] |
|---|---|---|
| Wand | Außenputz 0,5, Mineralwolle-WDVS 16, Stahlbeton 20, Innenputz 1,5 | 38 |
| Fensterrahmen | Holz/Alu oder Kunststoff [A], 3-fach-Verglasung [A] | Tiefe 7,5, Lage ab 3,5 bis 11,0 von Putzaußenkante |
| Laibungsdämmung | Mineralwolle/PIR [A] vor dem Rahmen | 3, überdeckt den Rahmen ≥ 2 |
| Fuge Rahmen/STB | Dämmstoff/PU-Schaum zwischen Rahmen, WDVS und STB | ca. 5,5 tief |
| Dichtebenen | innen luftdichtes Anschlussband; Mitte Dämmung/Schaum; außen Kompriband bzw. Anputzleiste (schlagregendicht) | |
| Fensterbank außen | Alu, Gefälle ≥ 5°, Überstand ≥ 3 mit Tropfkante, seitlich aufgekantet | |
| Unterbau Fensterbank | gedämmt (PIR/XPS) [A] | 2 |
| Fensterbank innen | Holz/Stein [A] auf Brüstung | |

Wärmebrücken-Hinweis: W3, ψ_Einbau ≈ 0,03 W/mK nur Annahme (Bandbreite 0,01 bis 0,05). Einbau in der Wandebene (nicht gewählt) wäre mit ca. 0,06 bis 0,10 deutlich ungünstiger. Sturz und Rollladen-/Raffstorekasten nicht dargestellt (nicht festgelegt, zu prüfen).

Norm-/Prüfhinweis (zu prüfen): Fenstereinbau (ÖNORM B 5320 bzw. Montageleitfaden, Dichtebenen innen/außen); Uw, g-Wert, Rahmenprofil und Montagesystem sind nicht festgelegt (Prüfbericht B6); Absturzsicherung der raumhohen Fenstertüren (OIB-RL 4); Schlagregen- und Luftdichtheit.

---

## 3. Fenstertür-/Terrassenschwelle mit Rinne (Penthouse-Terrasse TD)

![Schwelle](detail_schwelle.png)

Skizzenbeschreibung: Vertikalschnitt an der Hebeschiebetür zur Südterrasse (Dach über 1.OG); Bezug OKFF PH = ±0,00 (= +6,20). Rohdecke 28 mit OKRD −0,20, Terrassenaufbau 16,8 darüber, Belag-OK −0,032 (= 3,2 cm unter OKFF PH, +6,168). Vor den Türen liegt eine Entwässerungsrinne mit Gitterrost, Rost-OK = Belag-OK.

| Schicht (außen → innen), an der Tür | d [mm] | OK [m über OKFF PH] |
|---|---:|---:|
| Feinsteinzeugplatte | 20 | −0,032 |
| Stelzlager niedrig, höhenverstellbar (Luft) | 20 | −0,052 |
| Schutz-/Drainagematte | 5 | −0,072 |
| Abdichtung Bitumen 2-lagig | 8 | −0,077 |
| Gefälledämmung PIR λ 0,022 [A], an der Tür **110** (bis 154 am Südrand) | 110 | −0,085 |
| Dampfsperre Bitumen | 5 | −0,195 |
| Stahlbeton-Rohdecke | 280 | −0,20 (UK −0,48) |

Maße: Aufbauhöhe über Rohdecke **16,8** cm; Absatz Belag zu OKFF PH **3,2** cm; Rinne ca. 10 breit, Tiefe ca. 8 [A], Rost-OK = Belag-OK; Fußbodenaufbau innen 20 (OKRD = OKFF − 0,20); Abdichtung am Schwellenprofil nur ca. 3 cm über Belag hochgezogen [A] (statt 15 cm); lichte Höhe darunter 2,61 m. U-Wert (EN ISO 6946): Mittel (PIR 132) 0,157, **dünnste Stelle (PIR 110) 0,187**, mit λ 0,023 0,195; Grenze 0,20 wird ab ca. λ 0,0237 überschritten.

**Geometriebefund (Korrektur gegenüber HOEHEN.md):** Mit 2 % Gefälle über 2,2 m (44 mm) und einem *ebenen* Belag müssten Stelzlager und Dämmung gegenläufig (20 bis 64 mm bzw. 110 bis 154 mm) angeordnet werden; die Summe wäre dann 212 mm (Belag-OK +1,2 cm über OKFF PH), nicht 168 mm. Die Skizze folgt daher der Variante, bei der **Belag und Abdichtung dem Gefälle zur Rinne folgen** (Stelzlager konstant 20 mm; Belag-OK an der Tür −0,032, am Südrand +0,012 über OKFF PH; Geländer und Absturzhöhe daran messen). Alternativen: ebener Belag mit 21,2 cm Aufbau, oder Deckenversprung. Entscheidung offen.

Wärmebrücken-Hinweis: W4, ψ ≈ 0,15 W/mK nur Annahme (0,10 bis 0,25). Unter der Rinne ist die PIR-Dämmung lokal reduziert; Schwellenprofil thermisch getrennt auf druckfester PIR-Leiste.

Norm-/Prüfhinweis (zu prüfen): Abdichtungsanschluss an der Tür (nach Projektunterlagen ÖNORM B 7220 und Flachdachrichtlinie; Regel 15 cm über Belag, hier Ausnahme mit Rinne); barrierefreie Schwelle (ÖNORM B 1600 u. a., Absatz 3,2 cm vs. üblicher Grenze 2 cm); Rinnenablauf, Notüberlauf; PIR-Bemessungswert, Brandschutz PIR (Abschottung); Trittschall zur Wohnung darunter.

---

## 4. Attika (Flachdach Penthouse, Gründach)

![Attika](detail_attika.png)

Skizzenbeschreibung: Vertikalschnitt am Dachrand, Außen links; Bezug OKRD Dach = +9,10 m über OKFF EG.

| Bauteil | Aufbau | Maß [cm] | OK [m über OKFF EG] |
|---|---|---|---:|
| Attika | Stahlbeton, monolithisch mit Dachdecke (Arbeitsfuge zu prüfen) | d 25, H 50 über Substrat | +9,948 |
| Außen | Mineralwolle-WDVS 16 + Außenputz 0,5 bis OK Attika | 16,5 | |
| Abdeckung | Alu-Blech, Gefälle nach innen, Überstand ≥ 4 [A], Tropfkante | | |
| Attika-Innendämmung | PIR [A] auf der Innenseite, durchgehend zur Dachdämmung | 6 | |
| Abdichtung | Bitumen 2-lagig, bis unter die Abdeckung hochgeführt, Klemmschiene/Verwahrung | Anschlusshöhe über Substrat **50 (≥ 15)** | |
| Dachaufbau | Dampfsperre 0,5, Gefälledämmung EPS 14 bis 26 (Mittel 20), Abdichtung 0,8, Wurzelschutz 0,5, Drän 3, Substrat 10 | 34,8 | Substrat +9,448 |
| Kiesstreifen | am Rand | 50 [A] | |
| Notüberlauf (Speier) | durch die Attika, UK ca. 5 über Abdichtungsebene [A] | ca. 10 x 5 [A] | ca. +9,36 |
| Rohdecke | Stahlbeton 28 | 28 | OKRD +9,10 |

Wärmebrücken-Hinweis: W6, ψ ≈ 0,10 W/mK nur Annahme (0,05 bis 0,20); setzt gedämmte Attika innen und außen voraus. Die Attika-Krone unter der Abdeckung ist der kritische Punkt (Luft-/Wasserdichtheit, Kondensat).

Norm-/Prüfhinweis (zu prüfen): Anschlusshöhe ≥ 15 cm über Substrat/Kies (ÖNORM B 7220/Flachdachrichtlinie, hier 50 cm Attika-Höhe); Notüberlauf und Anstauhöhe (Dachentwässerung, ÖNORM EN 12056-3/B 2501, Bemessung offen); Gründach-Randausbildung (Kiesstreifen, Wurzelschutz); Absturzsicherung (OIB-RL 4) und PV-Aufständerung mit Auflast (Prüfbericht B7); Brand (Gründach als harte Bedachung, OIB-RL 2); Statik Attika (Windsog, Absturzlasten).

---

## 5. Balkon OG1 mit Isokorb K

![Balkon](detail_balkon.png)

Skizzenbeschreibung: Vertikalschnitt an der Südwand OG1, Außen links; Bezug OKFF OG1 = ±0,00 (= +3,10). Zwei Balkone je 2,2 m tief × 11 m breit.

| Bauteil | Aufbau (außen/oben → unten) | Maß | Höhe [m über OKFF EG] |
|---|---|---|---:|
| Belag | Feinsteinzeug 2 auf Stelzlagern | 2 | OK **+3,07** (3 cm unter OKFF OG1) |
| Stelzlager | höhenverstellbar, Gefälleausgleich 2 % vom Haus weg | ca. 13 | +3,05 |
| Abdichtung + Gefälleschicht | Abdichtung 0,8 auf Gefällemörtel 1,2 [A] | 2 | +2,92 |
| Kragplatte | Stahlbeton, auskragend 2,20 m | **20** | OK +2,90, UK +2,70 |
| Isokorb Typ K [A] | thermische Trennung, Dämmkörper ca. 8, in der Dämmebene | 8 x 20 | |
| Geschossdecke OG1 | Stahlbeton 28 | 28 | OKRD +2,90, UK +2,62 |
| Geländer | Stahl/Glas, Stirnbefestigung | 1,00 über Belag | OK +4,07 |

Anschlussbeschreibung: Die Kragplatte (OK = OKRD OG1) ist über den Isokorb K mit der Geschossdecke OG1 verbunden; der Dämmkörper liegt in der Dämmebene des WDVS. Der WDVS läuft oberhalb ≥ 15 cm über Belag-OK als Mineralwolle (Sockelprofil), darunter XPS-Sockelplatte; die Abdichtung ist an der Wand ≥ 15 cm über Belag-OK hochgezogen und mit Klemmschiene/Blech gesichert. Unter der Kragplatte läuft das WDVS durch. An den Fenstertüren wird der Anschluss wie bei der Terrasse (Detail 3) mit Schwelle und Rinne ausgebildet (Ausnahme zu prüfen). Entwässerung: Gefälle 2 % vom Haus weg, freier Wasserablauf über die Stirn oder Rinne am Plattenrand (offen). **Offener Punkt:** 2 % Gefälle über 2,2 m ergeben 44 mm, die Gefälleschicht ist nur ca. 12 mm angesetzt; Gefälle in der Kragplatte oder variable Stelzhöhe vorsehen.

Wärmebrücken-Hinweis: W5, ψ ≈ 0,15 W/mK nur Annahme (0,10 bis 0,25), Herstellerwert Isokorb im Energieausweis; ohne thermische Trennung wäre ψ ca. 0,6 bis 1,0. Geländerbefestigung an der Stirn (punktuell, nicht berechnet).

Norm-/Prüfhinweis (zu prüfen): Statik Kragplatte/Isokorb (Durchbiegung, Gegengewicht, Betondeckung, Rissbreite); Isokorb-Typ und Brandschutz (z. B. R 90 [A]); Absturzsicherung 1,00 m (OIB-RL 4); Abdichtung (ÖNORM B 7220 laut Projektunterlagen); Tropfkante und Wasserablauf Untersicht; Trittschall/Körperschall zum Geländer.

---

## 6. Dachdurchdringung und Liftschachtkopf

![Dachdurchdringung](detail_dach_lift.png)

Skizzenbeschreibung: links Schnitt durch Schachtwand und Schachtkopf (Kern), rechts eine Rohrdurchführung (Entlüftung DN 100 [A]) durch das Flachdach. Bezug OKRD Dach = +9,10, OK Substrat +9,448.

| Bauteil | Aufbau | Maß |
|---|---|---|
| Schachtwand | Stahlbeton 25 (Kernwand), läuft durch die Dachdecke | über Substrat ca. 0,80 [A] (0,6 bis 1,0) |
| Schachtkopfdecke | Stahlbeton 20 [A] mit Entlüftungs-/Rauchabzugsöffnung (zu prüfen) | OK ca. +10,25 [A] |
| Außendämmung Schacht | unten (bis ≥ 15 über Substrat) XPS 16 [A], darüber Mineralwolle-WDVS 16 + Putz (A1), Abdeckblech am Kopf | 16 |
| Dachabdichtung | hochgezogen an der Schachtdämmung, Klemmschiene/Verwahrblech | ≥ 15 über Substrat |
| Dachaufbau | wie FD: Dampfsperre, Gefälledämmung EPS 14 bis 26, Abdichtung, Wurzelschutz, Drän, Substrat, Kiesstreifen 50 [A] | 34,8 |
| Rohrdurchführung | Rohr DN 100 [A], Manschette/Klemmring, Anschlusshöhe ≥ 15, Brandschutzmanschette in der Rohdecke (EI 90 [A]) mit Mineralwolle-Entkopplung | |

Wärmebrücken-Hinweis: W8, ψ ≈ 0,10 W/mK nur Annahme (0,05 bis 0,20) für den Schachtkopf-Umfang; Rohrdurchdringungen punktuell (χ ≈ 0,02 bis 0,10 W/K, Annahme). Dämmung muss am Schachtfuß ohne Lücke an die Dachdämmung anschließen.

Norm-/Prüfhinweis (zu prüfen): Schachtkopfhöhe und Überfahrt nach Liftlieferant; Rauchabzug/Entlüftung des Schachtkopfs (OIB-RL 2, Aufzugsnorm); Anschlusshöhe ≥ 15 cm (ÖNORM B 7220/Flachdachrichtlinie); Brandschutz Durchführungen; Körperschallentkopplung Lift (Prüfbericht B4); Wartungszugang/Absturzsicherung am Dach.

---

## 7. Wohnungstrennwand an Außenwand (Schallflanke)

![Wohnungstrennwand](detail_wtw_aw.png)

Skizzenbeschreibung: Horizontalschnitt, Außen oben. Die Wohnungstrennwand (Stahlbeton 25, durchlaufend durch alle Geschosse) ist mit der Außenwand (Stahlbeton 20) monolithisch verbunden; einseitige Vorsatzschale in Wohnung A.

| Bauteil | Aufbau | Maß [cm] |
|---|---|---|
| Außenwand | Außenputz 0,5, Mineralwolle-WDVS 16, Stahlbeton 20, Innenputz 1,5 | 38 |
| Trennwand (WTW) | Stahlbeton 25 (m′ ≈ 600 kg/m²), Wohnung B: Innenputz 1,5 | 26,5 |
| Vorsatzschale Wohnung A | Federschiene, Mineralwolle 5, Gipskarton 2 x 1,25 | 7,5, Gesamtwand 34 |
| Anschlussfuge Schale–AW | elastisch (Acryl/Dichtstoff), keine starre Verbindung | |
| Innenputz AW | Putzschnitt an der WTW-Achse (geringe Wirkung) | |

Skizze zeigt zwei Wege: direkter Weg durch die Trennwand und Flankenweg über die Innenschale der Außenwand (rot gestrichelt). Die starr verbundene STB-Außenwand überträgt Körperschall; das WDVS ist dafür unerheblich.

Wärmebrücken-Hinweis: W7, ψ ≈ 0,02 W/mK nur Annahme (0,00 bis 0,05); die durchlaufende Außendämmung vermeidet eine geometrische Wärmebrücke, der STB-Steg der Trennwand liegt hinter der Dämmebene.

Norm-/Prüfhinweis (zu prüfen): Bauakustik OIB-RL 5, Anforderung DnT,w ≥ 55 dB (Wert nicht verifiziert) mit Flankenübertragung nach ÖNORM EN ISO 12354-1 (Stoßstellendämm-Maße, Statik/Bewehrungsanschluss); Resonanz der Vorsatzschale (rechnerisch f₀ ≈ 59 Hz, `bauphysik.md`); Brandschutz Trennwand (EI 60 [A] nach Gebäudeklasse); Decken-/Estrichanschluss an der Trennwand (Randdämmstreifen, Trittschallflanke); Installationen/Steckdosen in der Trennwand vermeiden (Prüfbericht B9).

---

## 8. Bodenplatte/Wand-Anschluss (weiße Wanne, Fugenband)

![Bodenplatte](detail_bodenplatte.png)

Skizzenbeschreibung: Schnitt durch Wandfuß und Bodenplatte als WU-Konstruktion (weiße Wanne), Außen links; die Wand steht auf OKRD −0,16 mit 16 cm Aufkantung, die Arbeitsfuge liegt bei ±0,00 (OKRD + 16 [A]).

| Bauteil | Aufbau | Maß [cm] | Höhe [m] |
|---|---|---|---:|
| WU-Bodenplatte | Stahlbeton C30/37 [A], Rissbreite w_k ≤ 0,2 mm [A] | 40 | OK −0,16, UK −0,56 |
| Arbeitsfuge Wand/Platte | **Fugenband/Fugenblech** beschichtet (System offen: Fugenblech, Quellband oder Injektionsschlauch), mittig in der Wand | Fuge ≥ 15 über OKRD [A] | ±0,00 |
| WU-Außenwand | Stahlbeton 20 | 20 | ab −0,16 |
| Perimeterdämmung | XPS 16 [A] an der Wand, XPS 14 unter der Platte | 16 / 14 | UK −0,70 |
| Sauberkeitsschicht | Magerbeton, PE-Gleitfolie darunter | 10 | UK −0,80 |
| Rollierung | Kies | 20 | UK −1,00 |
| Sockelabdichtung | ≥ 30 über Gelände, XPS-Sockel (siehe Detail 1) | | +0,30 |
| Rohrdurchführung | Mauerkragen/Dichtflansch, wasserdicht in der WU-Platte | | |
| Liftgrube | Platte lokal vertieft, UK ca. −1,50 [A], Anschluss mit Fugenband | | −1,50 |

Wärmebrücken-Hinweis: W1 (siehe Sockel), ψ ≈ 0,05 W/mK nur Annahme. Die Liftgrube ist eine zusätzliche, nicht berechnete Wärmebrücke/Erdreichkontakt.

Norm-/Prüfhinweis (zu prüfen): WU-Konzept (Beanspruchungs-/Nutzungsklasse, Rissbreitenbeschränkung, Fugenplanung; ÖBV-Richtlinie Weiße Wannen bzw. ÖNORM B 4710-1 und EN 206 im Projektkontext); Baugrundgutachten, Grundwasser/Hochwasser im Glantal, Radon (Prüfbericht B8); Druckfestigkeit/Zulassung XPS unter der Platte (Setzung); Durchdringungen nur mit Flansch; Frosttiefe/Frostschürze (ca. 1,0 bis 1,2 m, Annahme laut Prüfbericht).

---

## Offene Punkte gesamt

1. Terrasse TD: Geometrie Belag/Gefälle (21,2 cm bei ebenem Belag vs. 16,8 cm mit geneigtem Belag), Abdichtungsanschluss an der Tür, Schwellenabsatz 3,2 cm, PIR-Bemessungswert.
2. Balkon: Gefälle der Kragplatte, Isokorb-Typ und Statik, Fenstertürschwelle.
3. Sockel/Eingang: Gelände-Höhe gegenüber OKFF EG (30 cm Spritzwasserzone, barrierefreie Zugänge).
4. Attika/Dach: Notüberlauf bemessen, Anstauhöhe, Absturzsicherung, PV.
5. Fenster: Profil, Montage, Uw, Sonnenschutzkästen.
6. Schall: Flankennachweis an Trennwand/Decke.
7. Alle ψ-Werte und Normhinweise: Berechnung bzw. Herstellerwerte, Normtexte prüfen.
