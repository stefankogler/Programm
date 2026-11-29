# Bauteilaufbauten - Wohnanlage St. Veit an der Glan

Stand 2026-11-29 | Vorentwurf | Mehrparteienhaus 5 WE (EG 2, 1.OG 2, Penthouse 1), ca. 480 m Seehöhe, Kärnten.
**Höhensystem v2** (`../entwurf_final/HOEHEN.md`, `raumliste.json` → `meta.hoehen`; Bezug OKFF EG = ±0,00): Geschosshöhe 3,10 m, lichte Raumhöhe **2,61 m** (3,10 − 0,20 Fußboden − 0,28 Decke − 0,01 Putz). Bodenplatte BP mit Fußbodenaufbau **16 cm auf der Platte (OKRD −0,16)**, Geschossdecke GD mit **20 cm** (OKRD = OKFF − 0,20), **Terrasse TD neu** (Aufbau 16,8 cm, PIR λ 0,022 [A]), neuer Aufbau **Balkon BA** (OG1, Kragplatte 20 cm, Isokorb K [A]). Abgeglichen mit `../wandtypen.md` (WTW/STW Stahlbeton 25 cm, Bodenplatte 40 cm, FD 63,8 cm). Skripte: `gen_aufbauten.py` (Rechnung, JSON, SVG, Tabellen) + `render_png.js` (PNG). Anschlussdetails: `DETAILS.md`; Bauphysik (Wärmebrücken, Glaser, Sommer, Schall): `bauphysik.md`. **[A] = Annahme.**
Grundlage: `../geruest.json` (Außenwand 0,38 m, Decke 0,28 m, Flachdach, Bodenplatte, Penthouse-Terrasse auf Dach 1.OG; Baukörper 26 x 13 m; Geschoßhöhe seit v2 3,10 m).

> **ALLE WERTE SIND ANNAHME/RICHTWERT (Vorentwurf).** Wärmeleitfähigkeiten (λ) und Rohdichten sind typische Bemessungswerte aus Erfahrung und nicht aus Herstellerdatenblättern oder ÖNORM B 8110-7 abgeglichen: **zu prüfen**. Die Anforderungswerte der OIB-Richtlinien konnten nur teilweise per Websuche bestätigt werden (Original-PDFs waren nicht abrufbar), alles andere ist als „zu prüfen" markiert. Rechenweg: R_T = Rsi + Σ(d/λ) + Rse nach ÖNORM EN ISO 6946, Berechnung per Python (`aufbauten.json` enthält alle Werte). Nicht berücksichtigt: Korrekturen nach EN ISO 6946 Anhang F (Befestiger, Umkehrdach), Ständer-/Federschienenanteile, Wärmebrücken, Erdreichwirkung nach EN ISO 13370.

## 1. Übersicht

| Bauteil | Gesamtdicke [cm] | U [W/m²K] | OIB-RL 6 Richtwert (zu prüfen) | Ergebnis |
|---|---:|---:|---:|---|
| Außenwand 38 cm (Stahlbeton + WDVS Mineralwolle) | 38,0 | **0,21** | ≤ 0,35 | ok |
| Wohnungstrennwand (Stahlbeton + Vorsatzschale) | 34,0 | **0,58** | ≤ 0,90 | ok |
| Stiegenhauswand (Wohnung zu Stiegenhaus) | 37,0 | **0,32** | ≤ 0,40 | ok |
| Geschossdecke EG/1.OG mit Fußbodenheizung (Fußbodenaufbau 20 cm) | 49,0 | **0,38** | ≤ 0,90 | ok |
| Flachdach Penthouse (Gründach, Warmdach) | 63,8 | **0,18** | ≤ 0,20 | ok |
| Terrasse Penthouse auf Dach 1.OG (Warmdach, Plattenbelag, PIR), an der Tür | 45,8 | **0,16** (Mittel), dünnste Stelle **0,19** | ≤ 0,20 | ok (dünnste Stelle 0,187; λ 0,023: 0,195) |
| Bodenplatte gegen Erdreich (EG, Fußbodenaufbau 16 cm) | 80,0 | **0,16** | ≤ 0,40 | ok |
| Balkon OG1 (Kragplatte 20 cm, Isokorb K [A]) | 37,0 | nicht erforderlich | - | Anschluss siehe `DETAILS.md` |

Randbedingungen: Rsi/Rse nach ÖNORM EN ISO 6946 (waagrechter Wärmestrom 0,13/0,04; nach oben 0,10/0,04; nach unten 0,17; Bauteile zu Innenräumen beidseitig Rsi). **v2-Änderung:** Geschossdecke GD jetzt mit Wärmestrom nach oben, Rsi = Rse = 0,10 (konservativ; vorher 0,17/0,17 mit U 0,36, jetzt 0,38). Bodenplatte: Rse = 0 gesetzt (Bauteil-U-Wert ohne Erdreich, Konvention **zu prüfen**; Nachweis HWB mit Erdreichwirkung nach EN ISO 13370 und Gebäudegeometrie B' ist separat zu führen). Dachbegrünung und Plattenbelag auf Stelzlager werden bei Warmdach nicht angerechnet (übliche Konvention, zu prüfen).

## 2. Aufbauten

### Außenwand 38 cm (Stahlbeton + WDVS Mineralwolle)
![AW](aufbau_AW.png)

| Nr | Schicht (von außen nach innen) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| | Rsi / Rse (EN ISO 6946) | | | 0,13 / 0,04 |
| 1 | Außenputz (Silikonharz, armiert) | 0,5 | 0,800 | 0,006 |
| 2 | Mineralwolle-Fassadendämmplatte (WDVS) (Brandschutz: A1; Brandriegel bei EPS nicht nötig) | 16,0 | 0,036 | 4,444 |
| 3 | Stahlbeton | 20,0 | 2,500 | 0,080 |
| 4 | Innenputz Kalk-Gips | 1,5 | 0,700 | 0,021 |
| | **Summe** | **38,0** | | **R_T = 4,72** |

**U = 1 / R_T = 1 / 4,72 = 0,21 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,35 (Wand gegen Außenluft): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`AW 38 STB-WDVS`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Rohbau 20 cm STB (Wandtyp AW 38)).

Brand: Mineralwolle A1 als WDVS-Dämmung ist die brandschutztechnisch günstige Lösung. Bei EPS-WDVS wären je nach Gebäudeklasse Brandriegel/Sturzschutz erforderlich (OIB-RL 2, zu prüfen). Alternative Ziegelwand (z. B. 25 cm Hochlochziegel + WDVS) bei gleicher Gesamtstärke möglich, nicht berechnet. Bei Flächenheizung/Niedertemperatursystemen nennt eine Sekundärquelle (klimaaktiv Factsheet U-Wert, Suchergebnis, Kontext nicht geklärt) für Außenwände 0,24 W/m²K: Aufbau läge mit 0,21 darunter (zu prüfen).

### Wohnungstrennwand (Stahlbeton + Vorsatzschale)
![WTW](aufbau_WTW.png)

| Nr | Schicht (von Wohnung A nach Wohnung B) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| | Rsi / Rse (EN ISO 6946) | | | 0,13 / 0,13 |
| 1 | Innenputz Kalk-Gips | 1,5 | 0,700 | 0,021 |
| 2 | Stahlbeton | 25,0 | 2,500 | 0,100 |
| 3 | Mineralwolle-Dämmplatte (in Federschiene/Ständer, Ständeranteil nicht berücksichtigt) | 5,0 | 0,040 | 1,250 |
| 4 | Gipskartonplatte 2 x 1,25 cm | 2,5 | 0,250 | 0,100 |
| | **Summe** | **34,0** | | **R_T = 1,73** |

**U = 1 / R_T = 1 / 1,73 = 0,58 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,90 (Wand zwischen Wohn-/Betriebseinheiten): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`WTW 34 STB-VS`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Rohbau 25 cm STB (Wandtyp WTW/KW 25)).

Flächenmasse tragende Schicht: ca. 600 kg/m² (25 cm Stahlbeton, ρ 2400 angenommen). Luftschall: Näherung nach Massegesetz grob 58 bis 62 dB R_w (nur Orientierung, ANNAHME). Der Nachweis DnT,w ≥ 55 dB inkl. Flankenübertragung (OIB-RL 5) ist bauakustisch zu führen, **zu prüfen**. Die Vorsatzschale dient hier primär der Wärmedämmung (U ≤ 0,90 zwischen Nutzungseinheiten, zu prüfen); sie kann bei schlechter Abstimmung die Schalldämmung verschlechtern (Resonanz): Schalltechnisch geeignete Federschiene und Mineralwolle verwenden, zu prüfen. Brand: tragende, raumabschließende Wand, Anforderung siehe Abschnitt 3.

### Stiegenhauswand (Wohnung zu Stiegenhaus)
![STW](aufbau_STW.png)

| Nr | Schicht (von Wohnung nach Stiegenhaus (unbeheizt angenommen)) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| | Rsi / Rse (EN ISO 6946) | | | 0,13 / 0,13 |
| 1 | Innenputz Kalk-Gips | 1,5 | 0,700 | 0,021 |
| 2 | Stahlbeton | 25,0 | 2,500 | 0,100 |
| 3 | Mineralwolle-Dämmplatte A1 (Fluchtweg) | 10,0 | 0,036 | 2,778 |
| 4 | Dünnputz/Spachtel | 0,5 | 0,800 | 0,006 |
| | **Summe** | **37,0** | | **R_T = 3,17** |

**U = 1 / R_T = 1 / 3,17 = 0,32 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,40 (Wand gegen unbeheizte Gebäudeteile (bei beheiztem Stiegenhaus 0,90)): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`STW 37 STB-MW`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Rohbau 25 cm STB (Wandtyp WTW/KW 25)).

Annahme: Stiegenhaus unbeheizt/nicht gedämmte Hülle. Ist das Stiegenhaus beheizt (innerhalb der thermischen Hülle), entfällt die Dämmung bis auf den Wohnungstrenn-Anspruch (Richtwert 0,90), zu prüfen. Dämmung und Putz im Fluchtweg: mindestens nichtbrennbar/schwer entflammbar nach OIB-RL 2 (zu prüfen). Schall: Wand zum Stiegenhaus ebenfalls schalltechnisch nach OIB-RL 5 nachzuweisen (zu prüfen).

### Geschossdecke EG/1.OG mit Fußbodenheizung (Fußbodenaufbau 20 cm)
![GD](aufbau_GD.png)

| Nr | Schicht (von Wohnung oben nach Wohnung unten) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| | Rsi / Rse (EN ISO 6946) | | | 0,10 / 0,10 |
| 1 | Parkett | 1,5 | 0,130 | 0,115 |
| 2 | Heizestrich Zement (inkl. Heizrohre, Fußbodenheizung) | 6,5 | 1,400 | 0,046 |
| 3 | *PE-Folie* - nicht angerechnet | 0,02 | - | - |
| 4 | EPS-T Trittschalldämmung (s' <= 10 MN/m3) | 3,0 | 0,040 | 0,750 |
| 5 | EPS-W 20 Heizrohrdämmung | 4,0 | 0,038 | 1,053 |
| 6 | Ausgleichsschüttung gebunden | 5,0 | 0,160 | 0,312 |
| 7 | Stahlbeton | 28,0 | 2,500 | 0,112 |
| 8 | Spachtel/Deckenputz | 1,0 | 0,700 | 0,014 |
| | **Summe** | **49,0** | | **R_T = 2,60** |

**U = 1 / R_T = 1 / 2,60 = 0,38 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,90 (Decke zwischen Wohn-/Betriebseinheiten): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`GD 49 STB-FBH`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Rohdecke 28 cm STB (Wandtyp GD 28)).

Höhen (Beispiel Decke über EG): OKFF OG1 +3,10, Fußbodenaufbau 0,20, OKRD +2,90, Rohdecke 0,28, UK Rohdecke +2,62, Deckenputz 0,01, **lichte Höhe 2,61 m**. Gleiches Maß über OG1 (OKRD +6,00) und PH. Flächenmasse STB-Decke 28 cm: ca. 672 kg/m² (ρ 2400 angenommen). Schwimmender Heizestrich auf Trittschall-Dämmung EPS-T (s' ≤ 10 MN/m³ angenommen, nach Herstellerdaten prüfen) und Heizrohrdämmung; R der Dämmlagen unter dem Estrich = 1,80 m²K/W (Mindestwert nach ÖNORM EN 1264-4 bei Wohnungstrenndecke aus Erinnerung ca. 0,75, zu prüfen). Anforderung OIB-RL 5: Trittschall L'nT,w ≤ 48 dB, Luftschall DnT,w ≥ 55 dB (Websuche, Ausgabe 2023, zu prüfen). Der Nachweis ist per Berechnung (ÖNORM B 8115-4) oder Messung zu führen, hier **nicht erbracht**. Ränder: Randdämmstreifen, keine Schallbrücken durch Estrich oder Rohre.

### Flachdach Penthouse (Gründach, Warmdach)
![FD](aufbau_FD.png)

| Nr | Schicht (von außen (oben) nach innen (unten)) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| | Rsi / Rse (EN ISO 6946) | | | 0,10 / 0,04 |
| 1 | *Extensive Begrünung (Substrat, Vegetation)* - nicht angerechnet (nicht angerechnet (Konvention, zu prüfen)) | 10,0 | - | - |
| 2 | *Filtervlies + Drän-/Speicherschicht* - nicht angerechnet | 3,0 | - | - |
| 3 | *Wurzelfeste Schutzlage* - nicht angerechnet | 0,5 | - | - |
| 4 | Abdichtung Bitumen 2-lagig, wurzelfest | 0,8 | 0,170 | 0,047 |
| 5 | Gefälledämmung EPS-W 25, mittlere Dicke 20 (14 bis 26, 2 % Gefälle) | 20,0 | 0,038 | 5,263 |
| 6 | Dampfsperre Bitumen | 0,5 | 0,170 | 0,029 |
| 7 | Stahlbeton | 28,0 | 2,500 | 0,112 |
| 8 | Spachtel/Deckenputz | 1,0 | 0,700 | 0,014 |
| | **Summe** | **63,8** | | **R_T = 5,61** |

**U = 1 / R_T = 1 / 5,61 = 0,18 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,20 (Decke/Dach gegen Außenluft): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`FD 64 STB-Gruendach`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Rohdecke 28 cm STB).

Flachdach Penthouse als Warmdach mit extensivem Gründach. Gefälle 2 % durch Gefälledämmung (Mindestdicke am Tiefpunkt 14 cm angenommen; U am Tiefpunkt mit 14 cm EPS: 0,25 W/m²K, mittlere Dicke ist für den U-Wert maßgebend, zu prüfen). Auflast Gründach (extensiv, wassergesättigt grob 1,0 bis 1,5 kN/m², ANNAHME) und Schneelast bei 480 m Seehöhe sind in der Statik zu prüfen. Brand: Dachfläche auf Brandverhalten/Funkenflug (Gründach gilt als harte Bedachung bei ausreichender Substratdicke bzw. Kiesstreifen an Anschlüssen, zu prüfen). Kiesstreifen/Attika und Anschlusshöhen ≥ 15 cm (ÖNORM B 7220/Flachdachrichtlinie, zu prüfen).

### Terrasse Penthouse auf Dach 1.OG (Warmdach, Plattenbelag, PIR) - neu
![TD](aufbau_TD.png)

| Nr | Schicht (von außen (oben) nach innen (unten)) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| | Rsi / Rse (EN ISO 6946) | | | 0,10 / 0,04 |
| 1 | Feinsteinzeugplatte | 2,0 | 1,300 | 0,015 |
| 2 | *Stelzlager niedrig, höhenverstellbar (Luft)* - nicht angerechnet (Höhe 20 mm an der Tür) | 2,0 | - | - |
| 3 | *Schutz-/Drainagematte* - nicht angerechnet | 0,5 | - | - |
| 4 | Abdichtung Bitumen 2-lagig | 0,8 | 0,170 | 0,047 |
| 5 | Gefälledämmung PIR λ 0,022 [A], 11,0 bis 15,4 cm (Mittel) ([A] Herstellerwert zu prüfen; 110 mm an der Tür (Rinne, tiefste Stelle), 154 mm am Südrand; Mittel 132 mm) | 13,2 (Mittel; 11,0 bis 15,4) | 0,022 | 6,000 |
| 6 | Dampfsperre Bitumen | 0,5 | 0,170 | 0,029 |
| 7 | Stahlbeton | 28,0 | 2,500 | 0,112 |
| 8 | Spachtel/Deckenputz | 1,0 | 0,700 | 0,014 |
| | **Summe** | **45,8** | | **R_T = 6,36** |

**U = 1 / R_T = 1 / 6,36 = 0,16 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,20 (Decke gegen Außenluft (Terrasse)): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`TD 46 STB-Terrasse`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Rohdecke 28 cm STB).

**Terrasse TD neu (Höhensystem v2):** Terrasse Süd 26 x 2,2 m (57,2 m²) auf der Rohdecke über OG1, OKRD +6,00 (= OKFF PH − 0,20); Rohdecke bleibt eben, lichte Höhe OG1 darunter überall 2,61 m (≥ 2,55). Aufbau an der Tür **16,8 cm** (20 Belag + 20 Stelzlager + 5 Drainmatte + 8 Abdichtung + 110 PIR + 5 Dampfsperre), Belag-OK +6,168 = **3,2 cm unter OKFF PH**. Gefälledämmung PIR λ 0,022 (Herstellerwert [A], zu prüfen) 110 mm an der Tür bis 154 mm am Südrand (2 % Gefälle über 2,2 m), Mittel 132 mm. Entwässerungsrinne mit Gitterrost (ca. 10 cm) vor den Fenstertüren/Hebeschiebetüren, Rost-OK = Belag-OK; Abdichtung am Türanschluss über der Rinne (Ausnahme von 15 cm Anschlusshöhe, ÖNORM B 7220/Flachdachrichtlinie, barrierefreie Schwelle, zu prüfen), Detail `DETAILS.md` Nr. 3.

**U-Wert (EN ISO 6946, Python):** Mittel (PIR 132 mm) **0,157**; Flächenmittel über das Gefälle 0,159; **dünnste Stelle (PIR 110 mm) 0,187**; mit λ 0,023 0,195; mit λ 0,025 0,210 (Grenze 0,20 wird ab λ ≈ 0,0237 überschritten, Herstellerwert und Alterung zu prüfen). Die Dämmdicke für U = 0,20 beträgt bei λ 0,022 mindestens ca. 102 mm.

**Geometriebefund (Abweichung von HOEHEN.md/raumliste.json):** Dort ist das Gefälle als "2 % nach Süd, Dämmung 110 bis 154 mm, Belag eben auf Stelzlagern 20 bis 64 mm, Aufbau 16,8 cm" beschrieben; das ist geometrisch nicht schlüssig. Bei ebenem Belag ist Stelzlagerhöhe + Dämmdicke konstant, die Dämmung kann sich nur gegenläufig zu den Stelzlagern ändern (Tür: 64 mm Stelz + 110 mm PIR, Südrand: 20 mm + 154 mm): Aufbau dann 21,2 cm, Belag-OK +1,2 cm über OKFF PH. Die Aufbautabelle gilt daher für die Variante **Belag und Abdichtung folgen dem Gefälle zur Rinne** (Stelzlager konstant 20 mm; Belag-OK an der Tür −0,032, am Südrand +0,012 über OKFF PH). Die Entscheidung (geneigter Belag, ebener Belag mit 21,2 cm oder Deckenversprung) ist offen und mit Statik/Planverfasser zu klären. Zu klären außerdem: PIR-Bemessungswert, Brandschutz PIR (Abschottung am Fassadenanschluss, OIB-RL 2), Trittschall zur Wohnung darunter (OIB-RL 5), Schnee- und Verkehrslast, Entwässerung der Rinne.

### Balkon OG1 (Kragplatte 20 cm, Isokorb K [A])
![BA](aufbau_BA.png)

| Nr | Schicht (von oben nach unten) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| 1 | Feinsteinzeugplatte | 2,0 | 1,300 | - |
| 2 | *Stelzlager höhenverstellbar (Luft, Gefälleausgleich)* - nicht angerechnet (ca. 13 cm laut HOEHEN.md) | 13,0 | - | - |
| 3 | Abdichtung (Bitumen/Flüssigkunststoff) ([A] Aufteilung Abdichtung/Gefälle 8 + 12 mm Annahme) | 0,8 | 0,170 | - |
| 4 | Gefälleschicht (Gefällemörtel) 2 % ([A] 2 % über 2,2 m = 44 mm: Gefälle in Kragplatte oder Stelzhöhe, zu klären) | 1,2 | 1,400 | - |
| 5 | Stahlbeton-Kragplatte 20 cm (Isokorb K [A]) | 20,0 | 2,500 | - |
| | **Summe** | **37,0** | | U nicht erforderlich |

**Balkon OG1 (BA, neu):** zwei auskragende Balkone je 2,2 m tief × 11 m breit (Südseite, x 0 bis 11 und 15 bis 26), Kragplatte Stahlbeton **20 cm**, OK +2,90 (= OKRD OG1), UK +2,70. Belagaufbau 17 cm (Belag 2, höhenverstellbare Stelzlager ca. 13, Abdichtung 0,8 + Gefälleschicht 1,2 [A]), **Belag-OK +3,07 = 3 cm unter OKFF OG1**; Geländer 1,00 m (OK +4,07). Thermisch getrennter Anschluss über **Isokorb Typ K [A]** (Dämmkörper ca. 8 cm in der Dämmebene, Hersteller und Statik offen). Ein U-Wert ist für die auskragende, unbeheizte Platte nicht erforderlich; maßgeblich ist der Anschluss-ψ (Annahme ca. 0,15 W/mK, siehe `bauphysik.md` W5).

**Anschluss (Beschreibung):** Die Kragplatte ist mit dem Isokorb an die Geschossdecke OG1 (28 cm) angeschlossen. Das WDVS (Mineralwolle) läuft ≥ 15 cm über Belag-OK, darunter XPS-Sockelplatte mit Sockelprofil; die Abdichtung ist an der Wand ≥ 15 cm über Belag hochgezogen (Klemmschiene), an den Fenstertüren wie bei der Terrasse mit Schwelle/Rinne (Ausnahme zu prüfen). Gefälle 2 % vom Haus weg; **offen:** 2 % über 2,2 m sind 44 mm, die Gefälleschicht ist nur ca. 12 mm angesetzt, Gefälle in der Kragplatte oder variable Stelzhöhe klären. Geländer an der Stirn der Kragplatte befestigen. Detail: `DETAILS.md` Nr. 5. Zu prüfen: Statik (Durchbiegung, Gegengewicht), Isokorb-Typ, Brandschutz (R 90 [A]), Absturzsicherung OIB-RL 4, Abdichtung/Tropfkante.

### Bodenplatte gegen Erdreich (EG, Fußbodenheizung)
![BP](aufbau_BP.png)

| Nr | Schicht (von innen (oben) nach Erdreich (unten)) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| | Rsi / Rse (EN ISO 6946) | | | 0,17 / 0,00 |
| 1 | Parkett | 1,5 | 0,130 | 0,115 |
| 2 | Heizestrich Zement (inkl. Heizrohre) | 6,5 | 1,400 | 0,046 |
| 3 | *PE-Folie* - nicht angerechnet | 0,02 | - | - |
| 4 | EPS-T Trittschalldämmung (s' <= 10 MN/m3) | 3,0 | 0,040 | 0,750 |
| 5 | EPS-W 20 Heizrohrdämmung | 5,0 | 0,038 | 1,316 |
| 6 | WU-Beton-Bodenplatte 40 (weiße Wanne) | 40,0 | 2,500 | 0,160 |
| 7 | XPS Perimeterdämmung unter Platte, druckfest | 14,0 | 0,036 | 3,889 |
| 8 | *Sauberkeitsschicht Magerbeton* - nicht angerechnet (nicht angerechnet (gegen Erdreich)) | 10,0 | - | - |
| 9 | *Rollierung/Tragschicht Kies* - nicht angerechnet (Erdreich) | 20,0 | - | - |
| | **Summe** | **80,0** | | **R_T = 6,45** |

**U = 1 / R_T = 1 / 6,45 = 0,16 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,40 (Fußboden/Bodenplatte gegen Erdreich): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`BP 80 WU-XPS`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Bodenplatte 40 cm WU-STB (Wandtyp BP 40)).

Höhensystem v2: Fußbodenaufbau auf der Platte **16 cm** (Parkett 1,5 + Heizestrich 6,5 + Trittschall 3 + Dämmung 5), OKRD −0,16, OKFF ±0,00; Platte 40 (UK −0,56), XPS 14 (UK −0,70), Magerbeton 10 (UK −0,80), Kies 20 (UK −1,00); EG-Wände stehen auf OKRD −0,16; Liftgrube 1,50 m unter OKFF EG (Annahme). Plattendicke 40 cm laut `wandtypen.md` (Tragwerk-Empfehlung Plattengründung, Statik bestätigt noch nicht, zu prüfen). U-Wert ohne Erdreichwirkung (Rse = 0), kein Nachweis nach EN ISO 13370. Bodenplatte als WU-Beton (weiße Wanne) mit Perimeterdämmung XPS unter der Platte; Sockel: Perimeterdämmung XPS 12 bis 14 cm an der erdberührten Außenwand (ca. 1,0 m unter GOK bzw. bis Frosttiefe, nicht berechnet). Frosttiefe St. Veit (ca. 480 m) lokal prüfen (Fundamentgründung ≥ Frosttiefe, Gemeinde/Geotechnik, zu prüfen). Baugrund, Grundwasserstand, Radonvorsorge (Kärnten: Radonpotenzial zu prüfen) und Tragfähigkeit sind **nicht bekannt, zu prüfen**. XPS unter Platte: Zulassung für Lastabtrag/Setzung (Druckspannung) beachten. Fundamentdimensionierung (Streifenfundamente, Platte) nur über Statik.

## 3. Vergleich mit OIB-Richtlinien (Ausgabe Mai 2023, aktuell; Umsetzung in Kärnten zu prüfen)

### OIB-RL 6 - Energieeinsparung (U-Werte, Neubau Wohngebäude)
Die U-Wert-Anforderungen stehen in Punkt 4.4 der OIB-RL 6 (Ausgabe Mai 2023, Wien in Kraft seit 23.02.2024, Quelle: Wiener Bautechnik-Hinweis/Websuche). Der Tabellentext selbst konnte nicht abgerufen werden. Die in der Übersicht verwendeten Richtwerte (Wand außen 0,35, Dach/Decke gegen Außenluft 0,20, gegen Erdreich 0,40, gegen unbeheizte Gebäudeteile 0,40, Trennbauteile zwischen Nutzungseinheiten 0,90) stammen aus der Kenntnis früherer Ausgaben und sind **nicht verifiziert: zu prüfen** (Tabelle Punkt 4.4 und Landesbestimmung Kärnten). Die Werte mit Flächenheizung/Bauteilaktivierung können strenger sein (Suchergebnis klimaaktiv: 0,24 für Außenwand mit Flächenheizung, 0,26 für Kellerdecke mit Fußbodenheizung; Kontext zu prüfen). Zusätzlich bleibt der Gesamtnachweis (HWB, Gesamtenergieeffizienz, erneuerbare Wärmeversorgung) zu führen, das ist mit U-Werten allein nicht erledigt.

| Bauteil | U berechnet | Richtwert | Reserve |
|---|---:|---:|---:|
| AW Wand gegen Außenluft | 0,21 | ≤ 0,35 | 0,14 |
| WTW Wand zwischen Wohn-/Betriebseinheiten | 0,58 | ≤ 0,90 | 0,32 |
| STW Wand gegen unbeheizte Gebäudeteile (bei beheiztem Stiegenhaus 0,90) | 0,32 | ≤ 0,40 | 0,08 |
| GD Decke zwischen Wohn-/Betriebseinheiten | 0,38 | ≤ 0,90 | 0,52 |
| FD Decke/Dach gegen Außenluft | 0,18 | ≤ 0,20 | 0,02 |
| TD Decke gegen Außenluft (Terrasse), Mittel (dünnste Stelle 0,19) | 0,16 | ≤ 0,20 | 0,04 (0,01 an der dünnsten Stelle) |
| BP Fußboden/Bodenplatte gegen Erdreich | 0,16 | ≤ 0,40 | 0,24 |

Hinweis: Die Wohnungstrenn-Bauteile (WTW, GD) erfüllen die Richtwerte nur mit der angegebenen Zusatzdämmung/Trittschallschicht; ohne Vorsatzschale läge U der Trennwand bei ca. 2,49 W/m²K.

### OIB-RL 2 - Brandschutz (Gebäudeklasse prüfen)
- **Gebäudeklasse:** Das Gebäude hat 3 oberirdische Geschoße (EG, 1.OG, Penthouse), 5 Wohnungen, Grundfläche 338 m², Fluchtniveau des Penthouses 6,20 m (OKFF PH, Höhensystem v2; Annahme, zu prüfen). Damit ist nach OIB-RL 2 voraussichtlich **GK 2 oder GK 3** einschlägig, **nicht GK 4/5** (GK 4 und 5 beginnen erst ab 4 oberirdischen Geschoßen bzw. Fluchtniveau > 11 m, Definition nicht im Wortlaut abgerufen, zu prüfen). Die genaue Einstufung (Unterschied GK 2/3 hängt von Zahl der Wohnungen, Grundfläche und Fluchtniveau ab) ist **zu prüfen**.
- **Konservative Auslegung hier auf GK 4**, damit eine spätere Höherstufung (z. B. Keller/Aufstockung) nichts kippt: tragende Wände und Stützen R 60, Geschoßdecken REI 60, Wohnungstrennwände und -decken EI 60 / REI 60, Wände zum Stiegenhaus EI 60. Diese Zahlen sind Richtwerte aus Erinnerung und der üblichen Praxis, **nicht verifiziert**: Tabelle 1b der OIB-RL 2 (Ausgabe Mai 2023) vor Planungsfreigabe prüfen (die Websuche bestätigte nur, dass die Anforderungen nach GK in Tabelle 1b stehen; GK 4/5 mit höchstens 6 oberirdischen Geschoßen: 30 min Feuerwiderstand oder A2 laut Erläuterungen als Zusatzforderung).
- **Erfüllung der Aufbauten:** Stahlbeton 20 bis 28 cm erreicht bei üblicher Betondeckung nach Eurocode 2 (ÖNORM EN 1992-1-2) typischerweise R/REI 90 und mehr (Nachweis der Achsabstände in der Statik, zu prüfen). Dämmstoffe: Mineralwolle A1 (AW, STW), EPS (E) in Decken/Boden eingebettet, PIR (B/C) im Terrassendach: Brandverhalten des Dachaufbaus, Anschluss Fassade/Penthouse und Brandabschottung zu prüfen (Brandwand/Brandüberschlag zu Nachbargrenze: Abstand Baukörper zur Grenze aus Lageplan, zu prüfen).
- **Außenwand/WDVS:** Mineralwolle-WDVS (A1) vermeidet Brandriegel-Diskussion; bei EPS-WDVS bei GK 3/4 Anforderungen (B-s2,d0, Brandriegel) zu prüfen.

### OIB-RL 5 - Schallschutz (Websuche, Ausgabe Mai 2023, zu prüfen)
| Bauteil | Anforderung | Aufbau/Annahme |
|---|---|---|
| Wohnungstrenndecke | Luftschall DnT,w ≥ 55 dB; Trittschall L'nT,w ≤ 48 dB | GD, Nachweis fehlt, zu prüfen |
| Wohnungstrennwand | DnT,w ≥ 55 dB | WTW, Massegesetz grob 58 bis 62 dB (R_w), Flanken zu prüfen |
| Stiegenhauswand | Anforderung zu prüfen (Wert nicht recherchiert) | STW |
| Terrasse über Wohnung | zu prüfen (nicht recherchiert) | TD |

Anmerkung: DnT,w (Bau-Schalldämm-Maß am Bau) und R'w sind nicht gleichzusetzen. Die Werte sind Anforderungen am fertigen Bau, einschließlich Flankenübertragung. Haustechnik (Installationsgeräusche, Fußbodenheizungsverteiler) ist separat nach OIB-RL 5 zu prüfen.

## 4. Offene Prüfpunkte
1. OIB-RL 6 (Mai 2023) Punkt 4.4: tatsächliche Grenzwerte inkl. Flächenheizung/Zwischendecken prüfen; Landesrecht Kärnten (Übernahme OIB 2023?).
2. Bemessungswerte λ/ρ aus Herstellerdatenblättern bzw. ÖNORM B 8110-7 ersetzen; PIR-Alterung, Korrekturen EN ISO 6946 Anhang F.
3. Gebäudeklasse nach OIB-RL 2 festlegen (voraussichtlich GK 2/3), Tabelle 1b/1a Werte, Fassade/WDVS, Dachbrand, Abstände zur Grundstücksgrenze.
4. Bauakustik: Trittschall-/Luftschall-Nachweis Geschossdecke und Trennwand mit Flanken; Stiegenhauswand, Terrasse über Wohnung.
5. Stiegenhaus beheizt oder unbeheizt (Auswirkung auf STW).
6. Bodenplatte: Baugrund, Grundwasser, Frosttiefe, Radon, Setzung unter XPS, U mit Erdreichwirkung (EN ISO 13370).
7. Dach/Terrasse: Schneelast (Seehöhe 480 m, Kärnten), Auflast Gründach, Gefälle/Entwässerung, Anschlusshöhen ÖNORM B 7220.
8. Statik: Betondeckung/Achsabstand für REI 60 bzw. REI 90, Bauteilstärken 38 cm Außenwand / 25 cm Wohnungstrenn- und Stiegenhauswand / 28 cm Decke / 40 cm Bodenplatte bestätigen.

9. Terrasse TD: Geometrie Belag/Gefälle (geneigter Belag mit 16,8 cm oder ebener Belag mit 21,2 cm), PIR-λ (Grenze ca. 0,0237), Abdichtungsanschluss/Schwellenabsatz 3,2 cm an den Türen (Details in `DETAILS.md`).
10. Balkon: Gefälle 44 mm, Isokorb/Statik, Fenstertürschwelle.
11. Tauwasser: Glaser-Überschlag Flachdach/Terrasse nur mit Annahmen (siehe `bauphysik.md`), hygrothermischer Nachweis offen.
12. Sommerlicher Wärmeschutz Südverglasung: offener Nachweis (`bauphysik.md`).

## 5. Dateien
- `archicad_aufbauten.json` - Liste für die Archicad-Sitzung (name, schichten [baustoff, dicke_mm, lambda], u_wert)
- `gen_aufbauten.py`, `render_png.js` - Rechnung/Diagramme reproduzierbar erzeugen
- `DETAILS.md`, `detail_*.svg|png`, `gen_details.py`, `render_details.js` - Anschlussdetails (Sockel, Fenster, Schwelle/Rinne, Attika, Balkon-Isokorb, Dach/Lift, Wohnungstrennwand, Bodenplatte)
- `bauphysik.md`, `gen_bauphysik.py` - Wärmebrücken-Liste, Glaser-Überschlag, sommerlicher Wärmeschutz (offen), Schallschutz-Überschlag
- `aufbauten.json` - maschinenlesbar (Schichten, Dicken in mm, λ, ρ, U-Werte, OIB-Richtwert) für Archicad-Bauteilprofile und andere Gewerke
- `aufbau_AW/WTW/STW/GD/FD/TD/BP/BA.svg|png` - Schichtdiagramme

Quellen (Websuche, Original-PDFs nicht abrufbar): OIB-Richtlinien Ausgabe Mai 2023 (oib.or.at; Textstellen über Landesveröffentlichungen, z. B. RIS Tirol Anlage 5/6/2, Wiener Leitfaden Bauphysik OIB 2023, Rigips Technik Aktuell REI 90 und A2 2023-09), klimaaktiv Factsheet U-Wert 2023.

## 6. Archicad-Aufbauten

Verbundbauteile für die lokale Archicad-Sitzung (Tapir/Python). Schichtfolge wie im Diagramm, Dicken in mm, Baustoff wie in `archicad_aufbauten.json`. Alle Werte Vorentwurfsannahmen [A]. Schichten mit λ "-" sind in Archicad als Skin ohne Wärmeleitfähigkeit anzulegen (nicht in U angerechnet). Die PE-Folie (0,2 mm) ist keine eigene Skin-Dicke von Belang, Umgang in Archicad (eigene Skin oder weglassen) ist **zu prüfen**. Bodenplatte: U-Wert ohne Erdreichwirkung. Die Gesamtdicke der Wandverbundbauteile ist die Rohbaudicke aus `wandtypen.md` plus Putz/WDVS/Vorsatzschale; Kies unter der Bodenplatte ist in der Gesamtdicke nicht enthalten. Spalte OK: Oberkante der Schicht in m über OKFF EG (nur Schichten mit Höhenbezug, Höhensystem v2).

### AW 38 STB-WDVS - Außenwand 38 cm (Stahlbeton + WDVS Mineralwolle)

Schichtfolge von außen nach innen; U = 0,21 W/(m²K); Gesamtdicke 380,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | Hinweis |
|---|---|---:|---:|---:|---|
| 1 | Außenputz (Silikonharz, armiert) | 5 | 0,800 | - |  |
| 2 | Mineralwolle-Fassadendämmplatte (WDVS) | 160 | 0,036 | - | Brandschutz: A1; Brandriegel bei EPS nicht nötig |
| 3 | Stahlbeton | 200 | 2,500 | - |  |
| 4 | Innenputz Kalk-Gips | 15 | 0,700 | - |  |

### WTW 34 STB-VS - Wohnungstrennwand (Stahlbeton + Vorsatzschale)

Schichtfolge von Wohnung A nach Wohnung B; U = 0,58 W/(m²K); Gesamtdicke 340,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | Hinweis |
|---|---|---:|---:|---:|---|
| 1 | Innenputz Kalk-Gips | 15 | 0,700 | - |  |
| 2 | Stahlbeton | 250 | 2,500 | - |  |
| 3 | Mineralwolle-Dämmplatte | 50 | 0,040 | - | in Federschiene/Ständer, Ständeranteil nicht berücksichtigt |
| 4 | Gipskartonplatte 2 x 1,25 cm | 25 | 0,250 | - |  |

### STW 37 STB-MW - Stiegenhauswand (Wohnung zu Stiegenhaus)

Schichtfolge von Wohnung nach Stiegenhaus; U = 0,32 W/(m²K); Gesamtdicke 370,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | Hinweis |
|---|---|---:|---:|---:|---|
| 1 | Innenputz Kalk-Gips | 15 | 0,700 | - |  |
| 2 | Stahlbeton | 250 | 2,500 | - |  |
| 3 | Mineralwolle-Dämmplatte A1 (Fluchtweg) | 100 | 0,036 | - |  |
| 4 | Dünnputz/Spachtel | 5 | 0,800 | - |  |

### GD 49 STB-FBH - Geschossdecke EG/1.OG mit Fußbodenheizung (Fußbodenaufbau 20 cm)

Schichtfolge von oben (Wohnung oben) nach unten; U = 0,38 W/(m²K); Gesamtdicke 490,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | Hinweis |
|---|---|---:|---:|---:|---|
| 1 | Parkett | 15 | 0,130 | +3,10 |  |
| 2 | Heizestrich Zement | 65 | 1,400 | +3,085 | inkl. Heizrohre, Fußbodenheizung |
| 3 | PE-Folie | 0,2 | - | +3,02 | nicht angerechnet |
| 4 | EPS-T Trittschalldämmung (s' <= 10 MN/m3) | 30 | 0,040 | +3,02 |  |
| 5 | EPS-W 20 Heizrohrdämmung | 40 | 0,038 | +2,99 |  |
| 6 | Ausgleichsschüttung gebunden | 50 | 0,160 | +2,95 |  |
| 7 | Stahlbeton | 280 | 2,500 | +2,90 |  |
| 8 | Spachtel/Deckenputz | 10 | 0,700 | +2,62 |  |

### FD 64 STB-Gruendach - Flachdach Penthouse (Gründach, Warmdach)

Schichtfolge von außen (oben) nach innen (unten); U = 0,18 W/(m²K); Gesamtdicke 638,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | Hinweis |
|---|---|---:|---:|---:|---|
| 1 | Extensive Begrünung (Substrat, Vegetation) | 100 | - | +9,448 | nicht angerechnet; nicht angerechnet (Konvention, zu prüfen) |
| 2 | Filtervlies + Drän-/Speicherschicht | 30 | - | +9,348 | nicht angerechnet |
| 3 | Wurzelfeste Schutzlage | 5 | - | +9,318 | nicht angerechnet |
| 4 | Abdichtung Bitumen 2-lagig, wurzelfest | 8 | 0,170 | +9,313 |  |
| 5 | Gefälledämmung EPS-W 25, mittlere Dicke 20 (14 bis 26, 2 % Gefälle) | 200 | 0,038 | +9,305 |  |
| 6 | Dampfsperre Bitumen | 5 | 0,170 | +9,105 |  |
| 7 | Stahlbeton | 280 | 2,500 | +9,10 |  |
| 8 | Spachtel/Deckenputz | 10 | 0,700 | +8,82 |  |

### TD 46 STB-Terrasse - Terrasse Penthouse auf Dach 1.OG (Warmdach, Plattenbelag, PIR)

Schichtfolge von außen (oben) nach innen (unten); U = 0,16 W/(m²K); Gesamtdicke 458,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | Hinweis |
|---|---|---:|---:|---:|---|
| 1 | Feinsteinzeugplatte | 20 | 1,300 | +6,168 |  |
| 2 | Stelzlager niedrig, höhenverstellbar (Luft) | 20 | - | +6,148 | nicht angerechnet; Höhe 20 mm an der Tür |
| 3 | Schutz-/Drainagematte | 5 | - | +6,128 | nicht angerechnet |
| 4 | Abdichtung Bitumen 2-lagig | 8 | 0,170 | +6,123 |  |
| 5 | Gefälledämmung PIR λ 0,022 [A], 11,0 bis 15,4 cm (Mittel) | 110 (bis 154) | 0,022 | +6,115 | [A] Herstellerwert zu prüfen; 110 mm an der Tür (Rinne, tiefste Stelle), 154 mm am Südrand; Mittel 132 mm |
| 6 | Dampfsperre Bitumen | 5 | 0,170 | +6,005 |  |
| 7 | Stahlbeton | 280 | 2,500 | +6,00 |  |
| 8 | Spachtel/Deckenputz | 10 | 0,700 | +5,72 |  |

### BP 80 WU-XPS - Bodenplatte gegen Erdreich (EG, Fußbodenaufbau 16 cm auf der Platte)

Schichtfolge von innen (oben) nach Erdreich (unten); U = 0,16 W/(m²K) (ohne Erdreichwirkung); Gesamtdicke 800,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | Hinweis |
|---|---|---:|---:|---:|---|
| 1 | Parkett | 15 | 0,130 | ±0,00 |  |
| 2 | Heizestrich Zement | 65 | 1,400 | −0,015 | inkl. Heizrohre |
| 3 | PE-Folie | 0,2 | - | −0,08 | nicht angerechnet |
| 4 | EPS-T Trittschalldämmung (s' <= 10 MN/m3) | 30 | 0,040 | −0,08 |  |
| 5 | EPS-W 20 Heizrohrdämmung | 50 | 0,038 | −0,11 |  |
| 6 | WU-Beton-Bodenplatte 40 (weiße Wanne) | 400 | 2,500 | −0,16 |  |
| 7 | XPS Perimeterdämmung unter Platte, druckfest | 140 | 0,036 | −0,56 |  |
| 8 | Sauberkeitsschicht Magerbeton | 100 | - | −0,70 | nicht angerechnet; nicht angerechnet (gegen Erdreich) |
| 9 | Rollierung/Tragschicht Kies | 200 | - | −0,80 | nicht angerechnet; Erdreich |

### BA 37 STB-Kragplatte - Balkon OG1 (Kragplatte 20 cm, Isokorb K [A])

Schichtfolge von oben (Belag) nach unten (Kragplatte); Gesamtdicke 370,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | Hinweis |
|---|---|---:|---:|---:|---|
| 1 | Feinsteinzeugplatte | 20 | 1,300 | +3,07 |  |
| 2 | Stelzlager höhenverstellbar (Luft, Gefälleausgleich) | 130 | - | +3,05 | nicht angerechnet; ca. 13 cm laut HOEHEN.md |
| 3 | Abdichtung (Bitumen/Flüssigkunststoff) | 8 | 0,170 | +2,92 | [A] Aufteilung Abdichtung/Gefälle 8 + 12 mm Annahme |
| 4 | Gefälleschicht (Gefällemörtel) 2 % | 12 | 1,400 | +2,912 | [A] 2 % über 2,2 m = 44 mm: Gefälle in Kragplatte oder Stelzhöhe, zu klären |
| 5 | Stahlbeton-Kragplatte 20 cm (Isokorb K [A]) | 200 | 2,500 | +2,90 |  |
