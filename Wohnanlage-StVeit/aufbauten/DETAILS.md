# Anschlussdetails – Wohnanlage St. Veit an der Glan

Stand 2026-11-29 · Entwurf/Vorentwurf · **Prinzipskizzen, nicht zur Ausführung.** Alle Maße und Stoffe mit **[A]** sind Annahmen. Alle Norm- und Prüfhinweise sind aus der Erinnerung/Projektunterlagen übernommen und **nicht am Normtext verifiziert: zu prüfen** (Planverfasser, Bauphysiker, Statiker, Brandschutzplaner, Herstellerangaben).

Grundlage: `../entwurf_final/HOEHEN.md` und `../entwurf_final/raumliste.json` (Höhensystem **v3**), `aufbauten.md`/`aufbauten.json` (Schichten), `../wandtypen.md` (Wandstärken: AW 38 = Außenputz 0,5 + WDVS Mineralwolle 16 + STB 20 + Innenputz 1,5; WTW/KW 25; Decke 28; Bodenplatte 40). Bezug sofern nicht anders angegeben: **OKFF EG = ±0,00 m**. Wärmebrücken-IDs (W1 bis W12) und ψ-Annahmen siehe `bauphysik.md`, Abschnitt 2. **v3 (Korrekturrunde):** Gelände an der Fassade −0,30 mit Sockel bis ≥ 0,00 (Detail 1), Terrassen-Rohdecke 2 % geneigt (Detail 3), Balkon-Kragplatte 2 % geneigt (Detail 5), Schachtkopf Lift OK +10,35 (Detail 6), neues Detail 9 Eingangsschwelle mit Rinne. Die Skizzen werden mit `gen_details.py` erzeugt (SVG), `render_details.js` (PNG, Playwright).

## Übersicht

| Nr | Detail | Datei | Wärmebrücke (bauphysik.md) | Prüfhinweis (zu prüfen) |
|---|---|---|---|---|
| 1 | Sockel (Gelände −0,30, Sockel +0,30 über Gelände) | `detail_sockel.svg/png` | W1 | Sockelabdichtung ≥ 0,00, Perimeter-/Sockeldämmung XPS im Spritzwasserbereich, Sockelprofil |
| 2 | Fensteranschluss | `detail_fenster.svg/png` | W3 | Fensterprofil, Montagesystem, Dichtebenen, ψ_Einbau |
| 3 | Terrassenschwelle mit Rinne (Rohdecke 2 % geneigt) | `detail_schwelle.svg/png` | W4 | Abdichtungsanschluss ≥ 15 cm nicht erreichbar (Rinne + Überdachung), Absatz 3,2 cm, Statik geneigte Rohdecke |
| 4 | Attika | `detail_attika.svg/png` | W6 | Anschlusshöhe, Notüberlauf, Absturzsicherung, Brand/Gründach |
| 5 | Balkon mit Isokorb (Kragplatte 2 % geneigt) | `detail_balkon.svg/png` | W5 | Statik geneigte Kragplatte, Isokorb, Stelzlager 130 bis 174 mm, Brand |
| 6 | Dachdurchdringung / Liftschachtkopf | `detail_dach_lift.svg/png` | W8 | Schachtkopfhöhe, Rauchabzug, Abdichtung, Brandschutz |
| 7 | Wohnungstrennwand an Außenwand (Schallflanke) | `detail_wtw_aw.svg/png` | W7 | DnT,w mit Flanken, Vorsatzschale |
| 8 | Bodenplatte/Wand (weiße Wanne, Fugenband) | `detail_bodenplatte.svg/png` | W1 | WU-Konzept, Fugenabdichtung, Grundwasser |
| 9 | Eingangsschwelle mit Rinne (Haustür Nord) | `detail_eingang.svg/png` | W11 | Absatz 2 cm, Abdichtung nur mit Rinne, Podest-Entwässerung |

---

## 1. Sockel (Außenwand EG, Wandfuß) – v3: Gelände −0,30, Sockel +0,30 über Gelände

![Sockel](detail_sockel.png)

Skizzenbeschreibung: Schnitt durch Außenwand EG am Wandfuß, Außen links. **Gelände-OK an der Fassade −0,30** (Spritzwasserzone 30 cm unter OKFF EG), fällt von der Fassade weg (Annahme 2 %, max. 5 %). Der Sockel steht damit **30 cm über Gelände**: Sockelabdichtung und WDVS-Sockelprofil bei **≥ 0,00**. Im Spritzwasserbereich (−0,30 bis ≥ 0,00) liegt die **Perimeter-/Sockeldämmung XPS** bündig zum WDVS (Sockelputz darauf), darunter läuft sie ohne Unterbrechung als Perimeterdämmung bis zur XPS unter der Platte; darüber folgt Mineralwolle-WDVS auf dem Sockelprofil.

| Zone | Schichten (außen → innen) | Maß |
|---|---|---|
| Über Sockelprofil (≥ 0,00) | Außenputz 0,5, Mineralwolle-WDVS 16 (A1), Stahlbeton 20, Innenputz 1,5 | Wand 38 |
| Spritzwasserbereich (−0,30 bis ≥ 0,00, 30 cm über Gelände) | Sockelputz 0,5 auf **XPS-Sockeldämmung 16 [A]**, Sockelabdichtung (bituminöse Dickbeschichtung oder Flüssigkunststoff [A]) bis ≥ 0,00, Stahlbeton 20, Innenputz 1,5 | Dämmung 16 bündig zum WDVS |
| Erdberührt (−0,70 bis −0,30) | Noppenbahn/Filtervlies [A], **XPS-Perimeterdämmung 16 [A]**, Sockelabdichtung/Wandabdichtung, Stahlbeton 20 | ≥ 30 cm unter Gelände (≥ −0,60) erfüllt, durchgehend bis UK Platte −0,70 |
| Bodenplatte | WU-Stahlbeton 40 (OK −0,16, UK −0,56), XPS 14 (UK −0,70), Magerbeton 10 (UK −0,80), Kies 20 (UK −1,00) | siehe `aufbauten.md` BP (Gesamtdicke 1000 mm) |
| Innen | Fußbodenaufbau 16 (Parkett 1,5, Heizestrich 6,5, Trittschall 3, Dämmung 5) mit Randdämmstreifen | OKFF ±0,00 |

Maße:
- Gelände −0,30 an der Fassade (v2: ±0,00); Gelände an den Grundstücksgrenzen rechnerisch Süd −0,46 / West und Ost −0,54 (Vermessung offen).
- **Sockelabdichtung ≥ 30 cm über Gelände = ≥ 0,00**, am Wandfuß an die weiße Wanne/Plattenabdichtung angeschlossen; sie liegt damit auf Höhe OKFF. Oberkante Arbeitsfuge Wand/Platte ±0,00 (Detail 8) fällt in die Abdichtungsebene, Abstimmung mit der Abdichtung nötig.
- **Perimeter-/Sockeldämmung XPS im Spritzwasserbereich** (−0,30 bis ≥ 0,00) und **≥ 30 cm unter Gelände** (Mindestlage −0,60; in der Skizze durchgehend bis −0,70).
- **WDVS-Sockelprofil** (Alu, mit Tropfkante) bei ≥ 0,00; darüber Mineralwolle, darunter XPS (Mineralwolle am Sockel ungeeignet, Prüfbericht B8).
- Wand steht auf OKRD −0,16.

Eingänge: Haustür Nord und Garage/Zugang (Nebengebäude) sind barrierefrei auf Schwellenniveau mit Belag-OK außen −0,02 [A] und Rinne ausgebildet (Detail 9); der Spritzwassersockel liegt an der Wand, an den Türen übernimmt die Rinne mit dem Schwellenprofil die Funktion (Ausnahme, zu prüfen). Die EG-Terrassentüren haben eine offene Stufe 0,20 (Belag −0,20 zur Schwelle ±0,00, Annahme; Alternative Rampe/Podest).

Wärmebrücken-Hinweis: Wandfuß W1, ψ ≈ 0,05 W/mK nur Annahme (Bandbreite 0,00 bis 0,10), setzt voraus, dass die XPS-Dämmung ohne Unterbrechung von der Wand-Dämmebene (Sockel, Perimeter) zur XPS unter der Platte läuft. Ein Versatz oder eine Unterbrechung am Plattenrand erhöht ψ deutlich.

Norm-/Prüfhinweis (zu prüfen): Bauwerksabdichtung/Spritzwasserbereich (ÖNORM B 2209-1, Herstellerangaben, Sockelhöhe); WDVS-Systemzulassung (Sockelprofil, Sockel-/Perimeter-XPS, Brandverhalten); Frosttiefe St. Veit (ca. 480 m) und Baugrund (Prüfbericht B8); Gelände-Höhenbezug und Gefälle (Vermessung, Bebauungsplan); Gebäudehöhen über Gelände je +0,30 m (Substrat 9,75, Attika 10,25, Schachtkopf 10,65).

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

## 3. Terrassenschwelle mit Rinne (Penthouse-Terrasse TD) – v3: Rohdecke 2 % geneigt

![Schwelle](detail_schwelle.png)

Skizzenbeschreibung: Vertikalschnitt an der Hebeschiebetür zur Südterrasse (Dach über 1.OG); Bezug OKFF PH = ±0,00 (= +6,20). **Die Rohdecke (28 cm) ist im Terrassenstreifen selbst 2 % nach Süden geneigt** (44 mm auf 2,2 m, Dicke konstant; Knick an der Tür bei y = 2,2): OK +6,000 an der Tür (−0,20 zu OKFF PH), +5,956 am Südrand. Dämmung, Dampfsperre, Abdichtung und Drainmatte laufen parallel zur Rohdecke, der **Belag liegt eben** (OK −0,032 = +6,168) auf höhenverstellbaren Stelzlagern. Vor den Türen liegt eine Entwässerungsrinne mit Gitterrost, Rost-OK = Belag-OK.

| Schicht (außen → innen), an der Tür | d [mm] | OK [m über OKFF PH] | OK [m über OKFF EG] |
|---|---:|---:|---:|
| Feinsteinzeugplatte, eben | 20 | −0,032 | +6,168 |
| Stelzlager höhenverstellbar (Luft), **20 an der Tür, bis 64 am Südrand** | 20 | −0,052 | +6,148 |
| Schutz-/Drainagematte | 5 | −0,072 | +6,128 |
| Abdichtung Bitumen 2-lagig | 8 | −0,077 | +6,123 |
| Dämmung PIR λ 0,022 [A], **konstant 110**, folgt der Rohdecke | 110 | −0,085 | +6,115 |
| Dampfsperre Bitumen | 5 | −0,195 | +6,005 |
| Stahlbeton-Rohdecke, 2 % geneigt, Dicke konstant | 280 | −0,200 | +6,000 (Südrand +5,956) |

Maße: Aufbauhöhe über Rohdecke **16,8 cm an der Tür** (168 mm) und **21,2 cm am Südrand** (5,956 + 0,128 + 0,064 + 0,020 = 6,168); Absatz Belag zu OKFF PH **3,2 cm**; Rinne ca. 10 breit, Tiefe ca. 8 [A], Rost-OK = Belag-OK; Fußbodenaufbau innen 20 (OKRD = OKFF − 0,20); Abdichtung am Schwellenprofil nur ca. 3 cm über Belag hochgezogen [A] (statt 15 cm); lichte Höhe OG1 darunter **2,61 m (Tür) bis 2,566 m (Südrand, ≥ 2,55)**. U-Wert (EN ISO 6946): **0,187 überall** (PIR 110 mm konstant), mit λ 0,023 0,195; Grenze 0,20 wird ab ca. λ 0,0237 überschritten (geringe Reserve).

Abdichtungsanschluss: nur mit **Entwässerungsrinne und Überdachung** als Ausnahme (Abdichter bestätigt, zu prüfen); Überdachung noch ohne Ausladung/Höhe. Tragwerk: Knick der Rohdecke bei y = 2,2, Überzug/Unterzug unter der PH-Südwand (Statiker), OG1-Südwände enden an der geneigten Deckenunterkante (z_bis 5,676 bei y = 0).

Wärmebrücken-Hinweis: W4, ψ ≈ 0,15 W/mK nur Annahme (0,10 bis 0,25). Unter der Rinne ist die PIR-Dämmung lokal reduziert; Schwellenprofil thermisch getrennt auf druckfester PIR-Leiste. Terrassenrand Südkante/Ost-/Westkante: W12, Randanschluss offen.

Norm-/Prüfhinweis (zu prüfen): Abdichtungsanschluss an der Tür (nach Projektunterlagen ÖNORM B 7220 und Flachdachrichtlinie; Regel 15 cm über Belag, hier Ausnahme mit Rinne + Überdachung); barrierefreie Schwelle (ÖNORM B 1600 u. a., Absatz 3,2 cm vs. üblicher Grenze 2 cm); Rinnenablauf, Notüberlauf; Stelzlager-Bereich 20 bis 64 mm (Herstellerangabe); PIR-Bemessungswert, Brandschutz PIR (Abschottung); Trittschall zur Wohnung darunter; Statik der geneigten Rohdecke (Durchbiegung, Bewehrung am Knick).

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

## 5. Balkon OG1 mit Isokorb K – v3: Kragplatte 2 % geneigt

![Balkon](detail_balkon.png)

Skizzenbeschreibung: Vertikalschnitt an der Südwand OG1, Außen links; Bezug OKFF OG1 = ±0,00 (= +3,10). Zwei Balkone je 2,2 m tief × 11 m breit. **Die Kragplatte (20 cm konstant) ist 2 % nach außen geneigt** (44 mm auf 2,2 m): OK +2,900 am Anschluss, +2,856 am freien Rand; UK +2,700 bzw. +2,656. Der **Belag liegt eben** auf höhenverstellbaren Stelzlagern, OK +3,07 (3 cm unter OKFF OG1); die Stelzlager gleichen das Gefälle aus (130 mm am Anschluss, 174 mm am Rand).

| Bauteil | Aufbau (außen/oben → unten) | Maß | Höhe [m über OKFF EG] |
|---|---|---|---:|
| Belag | Feinsteinzeug 2, eben | 20 mm | OK **+3,07** (3 cm unter OKFF OG1) |
| Stelzlager | höhenverstellbar, gleicht das Gefälle aus | **130 mm (Anschluss) bis 174 mm (Rand)** [A] | +3,05 |
| Abdichtung/Schutzlage | Abdichtung + Schutzlage, parallel zur Kragplatte | 20 mm [A] | +2,92 (Rand +2,876) |
| Kragplatte | Stahlbeton, auskragend 2,20 m, **2 % geneigt** | **200 mm** konstant | OK +2,900 → **+2,856**, UK +2,700 → **+2,656** |
| Isokorb Typ K [A] | thermische Trennung, Dämmkörper ca. 8, in der Dämmebene | 8 x 20 | |
| Geschossdecke OG1 | Stahlbeton 28, eben | 280 mm | OKRD +2,90, UK +2,62 |
| Geländer | Stahl/Glas, Stirnbefestigung | 1,00 über Belag | OK +4,07 |

Aufbauhöhe Belag-OK minus Platten-OK: **170 mm am Anschluss** (Belag 20 + Stelzlager 130 + Abdichtung/Schutz 20), **214 mm am Rand** (Belag 20 + Stelzlager 174 + Abdichtung/Schutz 20). Die frühere Gefälleschicht (12 mm) entfällt; das Gefälle liegt vollständig in der Platte.

Anschlussbeschreibung: Die Kragplatte (OK am Anschluss = OKRD OG1) ist über den Isokorb K mit der Geschossdecke OG1 verbunden; der Dämmkörper liegt in der Dämmebene des WDVS. Der WDVS läuft oberhalb ≥ 15 cm über Belag-OK als Mineralwolle (Sockelprofil), darunter XPS-Sockelplatte; die Abdichtung ist an der Wand ≥ 15 cm über Belag-OK hochgezogen und mit Klemmschiene/Blech gesichert. Unter der Kragplatte läuft das WDVS durch. An den Fenstertüren wird der Anschluss wie bei der Terrasse (Detail 3) mit Schwelle und Rinne ausgebildet (Ausnahme zu prüfen). Entwässerung: Gefälle 2 % vom Haus weg, freier Wasserablauf über die Stirn oder Rinne am Plattenrand (offen). EG darunter: Terrasse mit Belag-OK −0,20 (Rand −0,244), Kragplatten-UK verläuft parallel zum Terrassenbelag, lichte Höhe überall 2,90 m.

Wärmebrücken-Hinweis: W5, ψ ≈ 0,15 W/mK nur Annahme (0,10 bis 0,25), Herstellerwert Isokorb im Energieausweis; ohne thermische Trennung ca. 0,6 bis 1,0. Die Neigung ändert den Isokorb-Anschluss nicht. Geländerbefestigung an der Stirn (punktuell, nicht berechnet).

Norm-/Prüfhinweis (zu prüfen): Statik geneigte Kragplatte/Isokorb (Durchbiegung, Gegengewicht, Betondeckung, Rissbreite); Stelzlager-Bereich 130 bis 174 mm (Herstellerangaben; Alternative: Abdichtung mit Gefälle in der Platte und nicht ebener Belag, dann geringere Aufbauhöhe); Isokorb-Typ und Brandschutz (z. B. R 90 [A]); Absturzsicherung 1,00 m (OIB-RL 4); Abdichtung (ÖNORM B 7220 laut Projektunterlagen); Tropfkante und Wasserablauf Untersicht; Trittschall/Körperschall zum Geländer.

---

## 6. Dachdurchdringung und Liftschachtkopf

![Dachdurchdringung](detail_dach_lift.png)

Skizzenbeschreibung: links Schnitt durch Schachtwand und Schachtkopf (Kern), rechts eine Rohrdurchführung (Entlüftung DN 100 [A]) durch das Flachdach. Bezug OKRD Dach = +9,10, OK Substrat +9,448. **v3: Schachtkopf OK +10,35** (0,90 über Dach OK 9,45, 0,40 über Attika 9,95; v2/Ansichten: +10,00 nur 0,05 über der Attika).

| Bauteil | Aufbau | Maß |
|---|---|---|
| Schachtwand | Stahlbeton 25 (Kernwand), läuft durch die Dachdecke | über Substrat **0,90** [A] (v3, Dach OK 9,45 → Schachtkopf 10,35) |
| Schachtkopfdecke | Stahlbeton 20 [A] mit Entlüftungs-/Rauchabzugsöffnung (zu prüfen) | OK **+10,35** [A] (über Gelände an der Fassade 10,65) |
| Außendämmung Schacht | unten (bis ≥ 15 über Substrat) XPS 16 [A], darüber Mineralwolle-WDVS 16 + Putz (A1), Abdeckblech am Kopf | 16 |
| Dachabdichtung | hochgezogen an der Schachtdämmung, Klemmschiene/Verwahrblech | ≥ 15 über Substrat |
| Dachaufbau | wie FD: Dampfsperre, Gefälledämmung EPS 14 bis 26, Abdichtung, Wurzelschutz, Drän, Substrat, Kiesstreifen 50 [A] | 34,8 |
| Rohrdurchführung | Rohr DN 100 [A], Manschette/Klemmring, Anschlusshöhe ≥ 15, Brandschutzmanschette in der Rohdecke (EI 90 [A]) mit Mineralwolle-Entkopplung | |

Wärmebrücken-Hinweis: W8, ψ ≈ 0,10 W/mK nur Annahme (0,05 bis 0,20) für den Schachtkopf-Umfang; Rohrdurchdringungen punktuell (χ ≈ 0,02 bis 0,10 W/K, Annahme). Dämmung muss am Schachtfuß ohne Lücke an die Dachdämmung anschließen.

Norm-/Prüfhinweis (zu prüfen): Schachtkopfhöhe 0,90 über Dach (Annahme) und Überfahrt nach Liftlieferant; Höhenbeschränkung laut Bebauungsplan (Schachtkopf über Gelände 10,65 m); Dämmaufbau der Schachtkopfdecke (nicht festgelegt); Rauchabzug/Entlüftung des Schachtkopfs (OIB-RL 2, Aufzugsnorm); Anschlusshöhe ≥ 15 cm (ÖNORM B 7220/Flachdachrichtlinie); Brandschutz Durchführungen; Körperschallentkopplung Lift (Prüfbericht B4); Wartungszugang/Absturzsicherung am Dach.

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

Skizzenbeschreibung: Schnitt durch Wandfuß und Bodenplatte als WU-Konstruktion (weiße Wanne), Außen links; die Wand steht auf OKRD −0,16 mit 16 cm Aufkantung, die Arbeitsfuge liegt bei ±0,00 (OKRD + 16 [A]); Gelände an der Fassade −0,30 (v3), Sockelabdichtung bis ≥ 0,00. Gesamtaufbau Bodenplatte 1000 mm = Fußbodenaufbau 160 + Platte 400 + Unterbau 440 (XPS 140, Magerbeton 100, Kies 200).

| Bauteil | Aufbau | Maß [cm] | Höhe [m] |
|---|---|---|---:|
| WU-Bodenplatte | Stahlbeton C30/37 [A], Rissbreite w_k ≤ 0,2 mm [A] | 40 | OK −0,16, UK −0,56 |
| Arbeitsfuge Wand/Platte | **Fugenband/Fugenblech** beschichtet (System offen: Fugenblech, Quellband oder Injektionsschlauch), mittig in der Wand | Fuge ≥ 15 über OKRD [A] | ±0,00 |
| WU-Außenwand | Stahlbeton 20 | 20 | ab −0,16 |
| Perimeterdämmung | XPS 16 [A] an der Wand, XPS 14 unter der Platte | 16 / 14 | UK −0,70 |
| Sauberkeitsschicht | Magerbeton, PE-Gleitfolie darunter | 10 | UK −0,80 |
| Rollierung | Kies | 20 | UK −1,00 |
| Sockelabdichtung | ≥ 30 über Gelände (−0,30), XPS-Sockel (siehe Detail 1) | | ≥ 0,00 |
| Rohrdurchführung | Mauerkragen/Dichtflansch, wasserdicht in der WU-Platte | | |
| Liftgrube | Platte lokal vertieft, UK ca. −1,50 [A], Anschluss mit Fugenband | | −1,50 |

Wärmebrücken-Hinweis: W1 (siehe Sockel), ψ ≈ 0,05 W/mK nur Annahme. Die Liftgrube ist eine zusätzliche, nicht berechnete Wärmebrücke/Erdreichkontakt.

Norm-/Prüfhinweis (zu prüfen): WU-Konzept (Beanspruchungs-/Nutzungsklasse, Rissbreitenbeschränkung, Fugenplanung; ÖBV-Richtlinie Weiße Wannen bzw. ÖNORM B 4710-1 und EN 206 im Projektkontext); Baugrundgutachten, Grundwasser/Hochwasser im Glantal, Radon (Prüfbericht B8); Druckfestigkeit/Zulassung XPS unter der Platte (Setzung); Durchdringungen nur mit Flansch; Frosttiefe/Frostschürze (ca. 1,0 bis 1,2 m, Annahme laut Prüfbericht).

---

## 9. Eingangsschwelle mit Rinne (Haustür Nord) – v3 neu

![Eingangsschwelle](detail_eingang.png)

Skizzenbeschreibung: Vertikalschnitt an der Haustür Nord (E-1, Stiegenhaus), Außen (Vorplatz) links; Bezug OKFF EG = ±0,00. Barrierefreier Zugang auf Schwellenniveau: **Belag-OK außen −0,02 [A]** (Absatz außen/innen 2 cm), Eingangspodest eben, davor/unmittelbar an der Tür eine **Entwässerungsrinne** (Gitterrost ca. 10 breit, Rost-OK = Belag-OK −0,02). Der Fußweg FW-2 führt mit ≤ 5 % zum Gelände (−0,30): Höhendifferenz 0,28 m, Länge ≥ 5,6 m (vorhanden ca. 24 m).

| Zone | Aufbau | Maß / Höhe |
|---|---|---|
| Eingangspodest außen | Belag + Bettung ca. 6 [A] auf Unterbau/Tragschicht (Aufbau offen) | Belag-OK −0,02 |
| Rinne | Entwässerungsrinne mit Gitterrost [A], Ablauf/Notüberlauf | ca. 10 breit, ca. 8 tief |
| Schwellenprofil | thermisch getrennt auf druckfester PIR-/XPS-Leiste [A] | Absatz zu OKFF innen 2 cm |
| Abdichtung | am Schwellenprofil nur ca. 2 cm über Belag hochgezogen (statt 15 cm), unter Belag zur Rinne geführt | Ausnahme, zu prüfen |
| Bodenplatte | WU-Stahlbeton 40 (OK −0,16), XPS 14 darunter, Perimeter-XPS 16 [A] an der Plattenkante | siehe Detail 8 |
| Innen | Fußbodenaufbau 16, Randdämmstreifen | OKFF ±0,00 |

Garage/Zugang Müll-/Fahrradraum (E-2, Nebengebäude): gleiches Prinzip (Schwelle −0,02 mit Rinne vor Garagentor Nord und Tür Müll-/Fahrradraum West); **Annahme:** gleicher Höhenbezug wie das Haus, Vorplatz ≤ 5 % von der Garage weg, Höhenlage zu klären.

Wärmebrücken-Hinweis: W11, ψ ≈ 0,15 W/mK nur Annahme (0,10 bis 0,25). Norm-/Prüfhinweis (zu prüfen): Abdichtungsanschluss ohne 15 cm (ÖNORM B 7220/B 2209-1 im Projektkontext; Vordach/Überdachung festlegen), barrierefreie Schwelle (ÖNORM B 1600, Absatz 2 cm), Rinnenablauf, Entwässerung und Frostsicherheit des Podests, Abstimmung mit Abdichter.

---

## Offene Punkte gesamt

1. Terrasse TD: Statik der 2 % geneigten Rohdecke (Knick y = 2,2, Überzug unter PH-Südwand), Stelzlager 20 bis 64 mm, PIR-Bemessungswert (Grenze λ 0,0237), Abdichtungsanschluss nur mit Rinne + Überdachung (Ausladung/Höhe offen), Schwellenabsatz 3,2 cm, Randanschluss Südkante.
2. Balkon: geneigte Kragplatte (44 mm) mit Isokorb-Typ und Statik, Stelzlager 130 bis 174 mm, Fenstertürschwelle mit Rinne.
3. Sockel/Eingang: Gelände −0,30 und Gefälle (Vermessung, Höhenbezug Bebauungsplan), Eingänge −0,02 mit Rinne, Stufe/Rampe EG-Terrassentür (Annahme Stufe 0,20), Höhenlage Garage/Zugang.
4. Attika/Dach: Notüberlauf bemessen, Anstauhöhe, Absturzsicherung, PV; Schachtkopf Lift OK 10,35 (Höhenbeschränkung, Überfahrt, Dämmaufbau Schachtkopfdecke).
5. Fenster: Profil, Montage, Uw, Sonnenschutzkästen; sommerlicher Wärmeschutz (offen, `bauphysik.md`).
6. Schall: Flankennachweis an Trennwand/Decke.
7. Alle ψ-Werte und Normhinweise: Berechnung bzw. Herstellerwerte, Normtexte prüfen.
