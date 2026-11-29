# Bauphysik – Überschlag (Entwurfsstand 2026-11-29)

Projekt: Mehrparteienhaus St. Veit an der Glan (480 m, Kärnten). Grundlage: `aufbauten.json` (U-Werte nach EN ISO 6946), `../entwurf_final/raumliste.json` (Geometrie, Höhensystem v2), `DETAILS.md` (Anschlussdetails). Erzeugt mit `gen_bauphysik.py` (Python).

> **Alle Werte sind Annahmen [A] bzw. grobe Überschläge und ersetzen keinen Nachweis.** ψ-Werte sind Annahmen aus der Erinnerung (typische Größenordnungen), keine Herstellerwerte und keine Wärmebrückenberechnung. Stoffwerte (μ, λ, ρ) und die Normbezüge (ÖNORM B 8110-2/-3, EN ISO 13788, EN ISO 10211, ÖNORM B 8115, OIB-RL 5/6) sind nicht am Normtext verifiziert: **zu prüfen** durch Bauphysiker.

## 1. U-Werte (neu gerechnet, EN ISO 6946)

| Bauteil | U [W/m²K] | R_T [m²K/W] | Anmerkung |
|---|---:|---:|---|
| AW Außenwand 38 cm (Stahlbeton + WDVS Mineralwolle) | 0,212 | 4,72 |  |
| WTW Wohnungstrennwand (Stahlbeton + Vorsatzschale) | 0,578 | 1,73 |  |
| STW Stiegenhauswand (Wohnung zu Stiegenhaus) | 0,316 | 3,17 |  |
| GD Geschossdecke EG/1.OG mit Fußbodenheizung (Fußbodenaufbau 20 cm) | 0,384 | 2,60 | Wärmestrom nach oben, Rsi = Rse = 0,10 (vorher 0,17/0,17: 0,36) |
| FD Flachdach Penthouse (Gründach, Warmdach) | 0,178 | 5,61 | mittlere Dämmdicke 20 cm; Tiefpunkt 14 cm: U ≈ 0,25 (lokal) |
| TD Terrasse Penthouse auf Dach 1.OG (Warmdach, Plattenbelag, PIR) | 0,157 | 6,36 | dünnste Stelle (PIR 110 mm) 0,187, mit λ 0,023 0,195; Grenze 0,20 wird bei λ > 0,0237 W/mK überschritten; Flächenmittel über das Gefälle 0,159 |
| BP Bodenplatte gegen Erdreich (EG, Fußbodenaufbau 16 cm auf der Platte) | 0,155 | 6,45 | ohne Erdreichwirkung (EN ISO 13370 zu prüfen) |
| BA Balkon OG1 (Kragplatte, Isokorb K [A]) | nicht erforderlich | - | Anschluss siehe DETAILS.md |

## 2. Wärmebrücken-Liste (ψ nur Annahme)

Längen aus `raumliste.json` bzw. Annahme. ψ-Werte sind **Annahmen [A]** (Größenordnung, keine Berechnung nach EN ISO 10211); im Energieausweis sind die Werte der Wärmebrückenberechnung/Herstellerangaben anzusetzen. Reihung nach erwarteter Relevanz in der Liste nicht festgelegt.

| Nr | Wärmebrücke | Länge | ψ [W/mK] (A) | Bandbreite (A) | Detail | Hinweis |
|---|---|---:|---:|---|---|---|
| W1 | Sockel / Wandfuß EG (Perimeter bündig zum WDVS) | 78,0 m | 0,05 | 0,00 bis 0,10 | Sockel, Bodenplatte | Perimeterdämmung XPS durchgehend bis UK Platte; unterbrochene Dämmung ergäbe deutlich mehr |
| W2 | Geschossdecken-Einbindung OG1/PH in die Außenwand (WDVS durchlaufend) | 151,6 m | 0,02 | 0,00 bis 0,05 | Fenster, WTW | durchlaufende Außendämmung vor der STB-Decke (A) |
| W3 | Fensteranschluss (Einbau in der Dämmebene, Laibungsdämmung) | 484,4 m Umfang | 0,03 | 0,01 bis 0,05 | Fenster | ψ_Einbau abhängig von Profil/Montage; bei Einbau in Wandebene 0,06 bis 0,10 (nicht gewählt) |
| W4 | Fenstertür-/Terrassenschwelle mit Rinne (PH-Terrasse) | 7,0 m | 0,15 | 0,10 bis 0,25 | Schwelle | PIR unter der Rinne reduziert, Abdichtung/Schwellenprofil: kritisch |
| W5 | Balkon-Kragplatte OG1 mit Isokorb K | 22,0 m | 0,15 | 0,10 bis 0,25 | Balkon-Isokorb | Herstellerwert Isokorb im Energieausweis; ohne thermische Trennung ca. 0,6 bis 1,0 |
| W6 | Attika (gedämmt, innen und außen) | 73,6 m | 0,10 | 0,05 bis 0,20 | Attika | Attika-Innendämmung 6 cm (A) vorausgesetzt |
| W7 | Wohnungstrenn-/Kernwand durch die Außenwand (WDVS durchlaufend) | 16,9 m | 0,02 | 0,00 bis 0,05 | WTW an AW | Annahme: 2 Wände x 3 Geschosse x 2,82 m |
| W8 | Liftschachtkopf/Dachdurchdringung (punktuell/linear) | 8,0 m | 0,10 | 0,05 bis 0,20 | Dach/Lift | Schacht 2,0 x 2,5 (A) umlaufend, Dämmung 16 außen; Rohrdurchdringungen χ ≈ 0,02 bis 0,10 W/K |
| W9 | Außenecken (Außenmaß bezogen) | 35,6 m | −0,05 | −0,08 bis −0,03 | - | geometrisch, günstig; je nach Bezugsmaß (Außenmaß/Innenmaß) |

Überschlag Σψ·l = **32,5 W/K** (Annahmen). Zum Vergleich der Flächen-Leitwert U·A der opaken Hülle (AW netto 392 m² abzüglich Fenster 252 m², Dach FD 281 m², Terrasse TD 57 m², Bodenplatte 338 m², Fenster ohne Uw nicht enthalten, Fensterfläche aus Rohbauöffnungen): 194,5 W/K. Bezogen auf 1068 m² Hüllfläche entspricht Σψ·l einem Zuschlag ΔU_WB ≈ **0,030 W/m²K** (Annahme; nur Orientierung, kein Nachweis, zu prüfen). Die größten Posten sind erwartungsgemäß Balkon-Isokorb, Fensteranschlüsse und Attika; hier liegt auch der Optimierungshebel.

Konstruktive Hinweise: Fenster in der Dämmebene (Einbau-ψ gering), Perimeterdämmung bündig zum WDVS, thermisch getrennte Balkonplatten, gedämmte Attika, Rinne/Schwelle der Terrasse als kritischer Punkt. Nicht berechnet und **zu prüfen**: Liftgrube (Bodenplatte lokal tiefer), Rollladenkästen/Raffstorekästen (nicht festgelegt), Geländerbefestigungen, PV-Aufständerung, Haustürschwelle.

## 3. Tauwasser-/Glaser-Überschlag

Verfahren: stationäres Glaser-Verfahren, Python (`gen_bauphysik.py`), Sättigungsdampfdruck nach Magnus-Formel, Diffusionsleitkoeffizient Luft δ₀ = 2,0·10⁻¹⁰ kg/(m·s·Pa). Straffer Faden unter der Sättigungslinie, Tauwasser je Tauebene aus Dampfstromdifferenz.

**Annahmen [A] (nicht verifiziert):**

- Tauperiode 60 Tage: innen θ 20 °C / φ 50 %, außen θ −10 °C / φ 80 % (klassische Glaser-Randbedingung; ÖNORM B 8110-2 und die Klimadaten St. Veit/Kärnten (kalte Beckenlage, Auslegung evtl. −15 °C) sind **zu prüfen**).
- Verdunstungsperiode 90 Tage: innen und außen 12 °C / 70 %, Tauebene gesättigt (p_s 12 °C = 1402 Pa).
- Dampfdiffusionswiderstandszahlen μ typische Werte: Stahlbeton 100 (70/150), Kalk-Gips-Innenputz 10, Silikonharzputz 50, Mineralwolle 1, EPS-W 25 μ 50, PIR μ 60, Abdichtung Bitumen 2-lagig sd 100 m, Dampfsperre Bitumen sd 100 m (Variante 1500 m mit Alu-Einlage). Alle μ/sd sind Annahmen, Herstellerwerte **zu prüfen**.
- Grenzwert Tauwasser (aus Erinnerung, DIN 4108-3-Praxis): Verdunstung ≥ Tauwasser, Tauwasser ≤ 500 g/m² bei Anreicherung an kapillar nicht aufnahmefähigen Schichten (hier als Anhalt, **zu prüfen**).
- Nicht erfasst: Baufeuchte (Stahlbeton, Estrich), Konvektion (Luftdichtheit), Strahlungsgewinne, Feuchtespeicherung, kapillare Vorgänge, Gründach-Wasserhaushalt.

### 3.1 Außenwand AW 38 (Stahlbeton + WDVS Mineralwolle)

| Schicht (innen → außen) | d [mm] | λ [W/mK] | μ / sd [m] | sd [m] | θ nach Schicht [°C] | p_s [Pa] |
|---|---:|---:|---:|---:|---:|---:|
| Innenoberfläche (θi 20, φ 50 %: p_i = 1168 Pa) | | | | 0,00 | 19,2 | 2220 |
| Innenputz Kalk-Gips | 15 | 0,700 | μ 10 | 0,15 | 19,0 | 2201 |
| Stahlbeton | 200 | 2,500 | μ 100 | 20,00 | 18,5 | 2133 |
| Mineralwolle-WDVS | 160 | 0,036 | μ 1 | 0,16 | −9,7 | 266 |
| Außenputz Silikonharz | 5 | 0,800 | μ 50 | 0,25 | −9,7 | 265 |
| Außen (θe −10, φ 80 %: p_e = 207 Pa) | | | | 20,56 | | |

Ergebnis: **kein Tauwasser** (Dampfdruckverlauf liegt überall unter der Sättigungslinie; sd gesamt 20,6 m). zu prüfen. Sensitivität μ Stahlbeton 70 (sd gesamt 14,6 m): ebenfalls kein Tauwasser.

Bewertung: Die diffusionsdichte Schicht (Stahlbeton, sd 20 m) liegt innen, die Dämmung außen und diffusionsoffen: erwartungsgemäß unkritisch. Offen: Sockelbereich (XPS, Spritzwasser), Anschluss Fenster, Luftdichtheit der Betonschale und der Fugen.

### 3.2 Flachdach FD (Warmdach, Gründach) – Bauteil von innen nach außen

| Schicht (innen → außen) | d [mm] | λ [W/mK] | μ / sd [m] | sd [m] | θ nach Schicht [°C] | p_s [Pa] |
|---|---:|---:|---:|---:|---:|---:|
| Innenoberfläche (θi 20, φ 50 %: p_i = 1168 Pa) | | | | 0,00 | 19,5 | 2261 |
| Deckenputz | 10 | 0,700 | μ 10 | 0,10 | 19,4 | 2250 |
| Stahlbeton | 280 | 2,500 | μ 100 | 28,00 | 18,8 | 2167 |
| Dampfsperre Bitumen (sd 100 m) | 5 | 0,170 | sd fest | 100,00 | 18,6 | 2146 |
| Dämmung EPS-W 25 200 mm | 200 | 0,038 | μ 50 | 10,00 | −9,5 | 270 |
| Abdichtung Bitumen 2-lagig (sd 100 m) | 8 | 0,170 | sd fest | 100,00 | −9,8 | 264 |
| Außen (θe −10, φ 80 %: p_e = 207 Pa) | | | | 238,10 | | |

Variante Dampfsperre sd 100 m (Annahme Standard): Tauebene „nach Dämmung EPS-W 25 200 mm“ (sd 138,1 m, θ −9,5 °C, p_s 270 Pa): Tauwasser 6,1 g/m² in 60 Tagen; Verdunstung 11,3 g/m² in 90 Tagen. Ergebnis: Verdunstung ≥ Tauwasser: **ja**, Tauwasser ≤ 500 g/m² (A): **ja** – insgesamt „zu prüfen“.

Variante Dampfsperre sd 1500 m (Alu-Einlage, Annahme): Ergebnis: **kein Tauwasser** (Dampfdruckverlauf liegt überall unter der Sättigungslinie; sd gesamt 1638,1 m). zu prüfen.

Bewertung: Beim Warmdach ist die äußere Abdichtung diffusionsdicht, das Tauwasser fällt an der Unterseite der Abdichtung an und kann nur nach innen verdunsten. Ob der Aufbau funktioniert, hängt vom Verhältnis der sd-Werte (Dampfsperre ≫ Abdichtung), der Einbaufeuchte der Dämmung und der Austrocknung der Stahlbeton-Rohdecke (Baufeuchte) ab. Ergebnis des Glaser-Überschlags: siehe oben, **zu prüfen**; ein hygrothermischer Nachweis nach EN 15026/WUFI ist empfohlen (Prüfbericht B7).

### 3.3 Terrasse TD (Warmdach, PIR λ 0,022 [A]), dünnste Stelle 110 mm

| Schicht (innen → außen) | d [mm] | λ [W/mK] | μ / sd [m] | sd [m] | θ nach Schicht [°C] | p_s [Pa] |
|---|---:|---:|---:|---:|---:|---:|
| Innenoberfläche (θi 20, φ 50 %: p_i = 1168 Pa) | | | | 0,00 | 19,4 | 2257 |
| Deckenputz | 10 | 0,700 | μ 10 | 0,10 | 19,4 | 2246 |
| Stahlbeton | 280 | 2,500 | μ 100 | 28,00 | 18,7 | 2159 |
| Dampfsperre Bitumen (sd 100 m) | 5 | 0,170 | sd fest | 100,00 | 18,6 | 2137 |
| Dämmung PIR 110 mm | 110 | 0,022 | μ 60 | 6,60 | −9,5 | 271 |
| Abdichtung Bitumen 2-lagig (sd 100 m) | 8 | 0,170 | sd fest | 100,00 | −9,8 | 265 |
| Außen (θe −10, φ 80 %: p_e = 207 Pa) | | | | 234,70 | | |

Variante Dampfsperre sd 100 m: Tauebene „nach Dämmung PIR 110 mm“ (sd 134,7 m, θ −9,5 °C, p_s 271 Pa): Tauwasser 6,3 g/m² in 60 Tagen; Verdunstung 11,4 g/m² in 90 Tagen. Ergebnis: Verdunstung ≥ Tauwasser: **ja**, Tauwasser ≤ 500 g/m² (A): **ja** – insgesamt „zu prüfen“.

Variante Dampfsperre sd 1500 m (Alu-Einlage): Ergebnis: **kein Tauwasser** (Dampfdruckverlauf liegt überall unter der Sättigungslinie; sd gesamt 1634,7 m). zu prüfen.

Mittlere Dämmdicke 132 mm (Dampfsperre sd 100 m): Tauebene „nach Dämmung PIR 132 mm“ (sd 136,0 m, θ −9,6 °C, p_s 269 Pa): Tauwasser 6,2 g/m² in 60 Tagen; Verdunstung 11,3 g/m² in 90 Tagen. Ergebnis: Verdunstung ≥ Tauwasser: **ja**, Tauwasser ≤ 500 g/m² (A): **ja** – insgesamt „zu prüfen“.

Bewertung: wie FD; PIR mit Alukaschierung ist praktisch dampfdicht, die Terrasse mit Rinne, Stelzlagern und Belag verdunstet nach außen kaum. Die Rinne (Rinnenkörper mit reduzierter Dämmung) ist eine konstruktive Schwachstelle für Tauwasser und Wärmebrücke. **zu prüfen** (EN 15026, Herstellerangaben PIR).

### 3.4 Zusammenfassung Glaser (alle Ergebnisse „zu prüfen“)

| Bauteil | Variante | Tauebene(n) | Tauwasser [g/m²] | Verdunstung [g/m²] | Glaser-Ergebnis |
|---|---|---|---:|---:|---|
| AW | μ Beton 100 | keine | 0 | - | kein Tauwasser |
| AW | μ Beton 70 | keine | 0 | - | kein Tauwasser |
| FD | Dampfsperre sd 100 m | nach Dämmung EPS-W 25 200 mm | 6,1 | 11,3 | rechnerisch ok, zu prüfen |
| FD | Dampfsperre sd 1500 m | keine | 0 | - | kein Tauwasser |
| TD | Dampfsperre sd 100 m, 110 mm | nach Dämmung PIR 110 mm | 6,3 | 11,4 | rechnerisch ok, zu prüfen |
| TD | Dampfsperre sd 1500 m, 110 mm | keine | 0 | - | kein Tauwasser |

## 4. Sommerlicher Wärmeschutz Südverglasung – **offener Nachweis**

Ein Nachweis nach ÖNORM B 8110-3 ist **nicht geführt**. Eingangsdaten fehlen (g-Werte, Sonnenschutz, Fensterrahmenanteil, Lüftungskonzept, Nutzerdaten, speicherwirksame Masse je Raum, Klimadaten Kärnten). Unten stehen nur die aus der Raumliste ableitbaren Kennzahlen.

Aufenthaltsräume (Wohnen/Schlafen) mit Südfenstern; Fensterfläche = Rohbauöffnung (Breite x Höhe laut Raumliste, **nicht** Glasfläche), Raumfläche bis Wandachse (keine Nettofläche):

| Geschoss | Raum | Raumfläche [m²] | Südfenster-Öffnung [m²] | Verhältnis |
|---|---|---:|---:|---:|
| EG | Whg 1:WK (Wohnküche) | 35,8 | 9,8 | 27 % |
| EG | Whg 1:EL (Eltern) | 22,8 | 3,6 | 16 % |
| EG | Whg 2:WK (Wohnküche) | 35,8 | 9,8 | 27 % |
| EG | Whg 2:EL (Eltern) | 22,8 | 3,6 | 16 % |
| OG1 | Whg 3:WK (Wohnküche) | 35,8 | 9,8 | 27 % |
| OG1 | Whg 3:EL (Eltern) | 22,8 | 3,6 | 16 % |
| OG1 | Whg 4:WK (Wohnküche) | 35,8 | 9,8 | 27 % |
| OG1 | Whg 4:EL (Eltern) | 22,8 | 3,6 | 16 % |
| PH | PH:W_WO (Wohnen / Essen) | 47,3 | 19,0 | 40 % |
| PH | PH:E_EL (Eltern) | 19,4 | 4,2 | 22 % |

Bewertung (qualitativ, A): Hohe Südverglasung (Wohnküchen bis ca. 27 % der Raumfläche, im PH Dachterrasse mit 5,6 m breiter Hebeschiebetür) bei Südlage und Raumhöhe 2,61 m; **günstig** die hohe speicherwirksame Masse (Stahlbeton 20 bis 28 cm, Estrich schwimmend), **ungünstig** raumhohe Verglasung ohne definierten Sonnenschutz; die Balkone OG1 überdecken die EG-Terrassen (Teilverschattung der Südfenster EG).

**Offene Punkte:** (1) g-Wert der Verglasung und Sonnenschutz (außenliegend, Raffstore/Markise) festlegen; (2) Nachweis nach ÖNORM B 8110-3 je kritischem Raum (Wohnküche Süd, Eltern, PH); (3) Nachtlüftung/Querlüftung (Fensteröffnung, Absturzsicherung) klären; (4) Anforderung Kärnten/OIB-RL 6 prüfen; (5) Kühlung nicht vorgesehen. Ohne Nachweis ist die Einhaltung **nicht belegt**.

## 5. Schallschutz-Überschlag Wohnungstrennwand und Trenndecke (Massegesetz grob)

Nur Orientierung. Formeln aus der Erinnerung (zu prüfen): Rw ≈ 32,4·lg m′ − 26 (nach Berger), Rw ≈ 28·lg m′ − 18 (Richtwert für schwere einschalige Bauteile, DIN-4109-Beiblatt-Art), Massegesetz Rw ≈ 20·lg(m′·f) − 47 bei 500 Hz. Rohdichte Stahlbeton 2400 kg/m³ (A). Anforderung laut Aufbauten-Dokumentation (nicht verifiziert): DnT,w ≥ 55 dB, L′nT,w ≤ 48 dB (OIB-RL 5, Ausgabe 2023, zu prüfen).

| Bauteil | m′ [kg/m²] | Rw Berger | Rw 28·lg−18 | Massegesetz 500 Hz |
|---|---:|---:|---:|---:|
| Wohnungstrennwand Stahlbeton 25 | 600 | 64 dB | 60 dB | 63 dB |
| Geschossdecke Stahlbeton 28 (ohne Aufbau) | 672 | 66 dB | 61 dB | 64 dB |

Vorsatzschale (Mineralwolle 5 cm, GK 2 x 1,25 cm, m″ ≈ 21 kg/m² [A]): Resonanzfrequenz f₀ ≈ 60·√((1/m₁ + 1/m₂)/d) ≈ **59 Hz** (m₁ = 600, d = 0,05 m): liegt unter dem bauakustischen Bereich (ab 100 Hz); die Schale verschlechtert die Schalldämmung der massiven Wand voraussichtlich nicht, bringt sie aber nur geringfügig (Wirkung ca. 0 bis +3 dB, Annahme). Schalltechnisch geeignete Federschiene/Entkopplung und umlaufend elastische Fugen (siehe DETAILS.md, Wohnungstrennwand) vorsehen.

**Luftschall Trennwand:** Rw der Wand ca. 60 bis 64 dB (Orientierung). Flankenübertragung über die starr angebundene Außenwand und durchlaufende Decken verringert das Bau-Schalldämm-Maß typischerweise um 2 bis 6 dB (Annahme): DnT,w ≈ 55 bis 60 dB, **knapp um die Anforderung 55 dB**, Nachweis nach ÖNORM EN ISO 12354-1 mit Stoßstellendämm-Maßen **offen**. Schwachstellen: Elektro-/Schaltdosen, Installationsschlitze, Türen/Flurwand, Schachtanschlüsse.

**Trittschall Decke:** äquivalenter Norm-Trittschallpegel der Rohdecke L′n,eq,0,w ≈ 164 − 35·lg m′ ≈ 65 dB. Schwimmender Heizestrich (65 mm Zement, m″ ≈ 130 kg/m²) auf Trittschalldämmung s′ ≈ 10 MN/m³ (A): f₀ ≈ 160·√(s′/m″) ≈ 44 Hz, Trittschallverbesserung ΔLw ≈ 30·lg(500/f₀) ≈ 32 dB (Näherung, Obergrenze ca. 30). Abschätzung L′nT,w ≈ 38 dB (inkl. 3 dB Flankenzuschlag, A), rechnerisch unter 48 dB. **Vorbehalt:** In der Schichtfolge sind Trittschalldämmung EPS-T 30 mm und Heizrohrdämmung EPS-W 20 40 mm in Reihe; EPS-W 20 ist keine Trittschalldämmung, s′ gesamt ist **nicht belegt**; Fußbodenheizung, Rohrdurchführungen und Randdämmstreifen sind trittschalltechnisch kritisch. Nachweis nach ÖNORM B 8115-4 oder Messung **offen**.

Weitere Schallpunkte aus dem Prüfbericht: Lift/Technik grenzen an Schlafräume (B4), nur einseitige Vorsatzschale an Trennwänden (B9), Balkonplatten (Körperschall über Isokorb nicht relevant, aber Geländer/Anschlüsse), Terrasse über Wohnung (Trittschall TD). Alle Anforderungswerte **zu prüfen**.

## 6. Offene Punkte (Zusammenfassung)

1. Glaser-Ergebnisse (FD/TD) mit Herstellerwerten μ/sd, Baufeuchte und EN 15026 bestätigen; Dampfsperre sd festlegen.
2. TD: PIR-Bemessungswert λ (Grenze ca. 0,0237 W/mK), Brandschutz PIR, Gefälle/Belagsgeometrie (siehe aufbauten.md Abschnitt TD).
3. Wärmebrücken: ψ-Werte rechnen (EN ISO 10211) bzw. Herstellerwerte einsetzen, besonders Balkon, Fenster, Attika, Schwelle/Rinne.
4. Sommerlicher Wärmeschutz Südverglasung: Nachweis nach ÖNORM B 8110-3 offen.
5. Schallschutz: DnT,w/L′nT,w mit Flankenübertragung nachweisen (Trennwand, Trenndecke, Lift/Technik).
6. Klimarandbedingungen St. Veit (Auslegungstemperatur), OIB-RL 6/5 Ausgabe und Landesrecht Kärnten bestätigen.
7. Erdreichwirkung Bodenplatte (EN ISO 13370) und Liftgrube.
