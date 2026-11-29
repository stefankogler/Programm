# Bauteilaufbauten - Wohnanlage St. Veit an der Glan

Stand 2026-11-29 | Vorentwurf | Mehrparteienhaus 5 WE (EG 2, 1.OG 2, Penthouse 1), ca. 480 m Seehöhe, Kärnten.
**Höhensystem v3** (`../entwurf_final/HOEHEN.md`, `raumliste.json` → `meta.hoehen`; Bezug OKFF EG = ±0,00): Geschosshöhe 3,10 m, lichte Raumhöhe **2,61 m** (3,10 − 0,20 Fußboden − 0,28 Decke − 0,01 Putz; unter dem Südrand der Terrasse 2,566 m). Bodenplatte BP mit Fußbodenaufbau **16 cm auf der Platte (OKRD −0,16)**, Geschossdecke GD mit **20 cm** (OKRD = OKFF − 0,20), **Terrasse TD v3:** Rohdecke 28 cm selbst 2 % nach Süden geneigt (OK 6,000 → 5,956), PIR 110 mm konstant (λ 0,022 [A], U 0,187), Belag eben OK 6,168 auf Stelzlagern 20 bis 64 mm; **Balkon BA v3:** Kragplatte 20 cm, 2 % geneigt (OK 2,900 → 2,856), Belag eben OK 3,07, Aufbau 170 bis 214 mm, Isokorb K [A]. Gelände an der Fassade −0,30, Sockel +0,30 über Gelände (siehe `DETAILS.md`). Abgeglichen mit `../wandtypen.md` (WTW/STW Stahlbeton 25 cm, Bodenplatte 40 cm, FD 63,8 cm). Skripte: `gen_aufbauten.py` (Rechnung, JSON, SVG, Tabellen) + `render_png.js` (PNG). Anschlussdetails: `DETAILS.md`; Bauphysik (Wärmebrücken, Glaser, Sommer, Schall): `bauphysik.md`. **[A] = Annahme.**
Grundlage: `../geruest.json` (Außenwand 0,38 m, Decke 0,28 m, Flachdach, Bodenplatte, Penthouse-Terrasse auf Dach 1.OG; Baukörper 26 x 13 m; Geschoßhöhe seit v2 3,10 m). Änderungen v3 gegenüber v2: TD (Gefälle von der Dämmung in die Rohdecke), BA (geneigte Kragplatte, Aufbau 170 bis 214 mm), Bodenplatte BP als „BP 100“ (Gesamtdicke 1000 mm inkl. Kies), Gelände −0,30/Sockel (nur `DETAILS.md`).

> **ALLE WERTE SIND ANNAHME/RICHTWERT (Vorentwurf).** Wärmeleitfähigkeiten (λ) und Rohdichten sind typische Bemessungswerte aus Erfahrung und nicht aus Herstellerdatenblättern oder ÖNORM B 8110-7 abgeglichen: **zu prüfen**. Die Anforderungswerte der OIB-Richtlinien konnten nur teilweise per Websuche bestätigt werden (Original-PDFs waren nicht abrufbar), alles andere ist als „zu prüfen" markiert. Rechenweg: R_T = Rsi + Σ(d/λ) + Rse nach ÖNORM EN ISO 6946, Berechnung per Python (`aufbauten.json` enthält alle Werte). Nicht berücksichtigt: Korrekturen nach EN ISO 6946 Anhang F (Befestiger, Umkehrdach), Ständer-/Federschienenanteile, Wärmebrücken, Erdreichwirkung nach EN ISO 13370.

## 1. Übersicht

| Bauteil | Gesamtdicke [cm] | U [W/m²K] | OIB-RL 6 Richtwert (zu prüfen) | Ergebnis |
|---|---:|---:|---:|---|
| Außenwand 38 cm (Stahlbeton + WDVS Mineralwolle) | 38,0 | **0,21** | ≤ 0,35 | ok |
| Wohnungstrennwand (Stahlbeton + Vorsatzschale) | 34,0 | **0,58** | ≤ 0,90 | ok |
| Stiegenhauswand (Wohnung zu Stiegenhaus) | 37,0 | **0,32** | ≤ 0,40 | ok |
| Geschossdecke EG/1.OG mit Fußbodenheizung (Fußbodenaufbau 20 cm) | 49,0 | **0,38** | ≤ 0,90 | ok |
| Flachdach Penthouse (Gründach, Warmdach) | 63,8 | **0,18** | ≤ 0,20 | ok |
| Terrasse Penthouse auf Dach 1.OG (Warmdach, Plattenbelag, PIR 110 mm konstant, Rohdecke 2 % geneigt) | 45,8 (Tür) bis 50,2 (Südrand) | **0,19** (0,187, überall gleich) | ≤ 0,20 | ok (λ 0,023: 0,195; Grenze bei λ ≈ 0,0237) |
| Bodenplatte gegen Erdreich (EG, Fußbodenaufbau 16 cm; inkl. Kies 20) | 100,0 | **0,16** | ≤ 0,40 | ok |
| Balkon OG1 (Kragplatte 20 cm, 2 % geneigt, Isokorb K [A]) | 37,0 (Anschluss) bis 41,4 (Rand) | nicht erforderlich | - | Anschluss siehe `DETAILS.md` |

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

### Terrasse Penthouse auf Dach 1.OG (Warmdach, Plattenbelag, PIR, Rohdecke 2 % geneigt) - v3
![TD](aufbau_TD.png)

| Nr | Schicht (von außen (oben) nach innen (unten)) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| | Rsi / Rse (EN ISO 6946) | | | 0,10 / 0,04 |
| 1 | Feinsteinzeugplatte, eben | 2,0 | 1,300 | 0,015 |
| 2 | *Stelzlager höhenverstellbar (Luft)* - nicht angerechnet (Höhe 20 mm an der Tür, 64 mm am Südrand (Belag eben)) | 2,0 (bis 6,4 am Rand) | - | - |
| 3 | *Schutz-/Drainagematte* - nicht angerechnet | 0,5 | - | - |
| 4 | Abdichtung Bitumen 2-lagig | 0,8 | 0,170 | 0,047 |
| 5 | Dämmung PIR [A], konstant 110 mm, parallel zur Rohdecke ([A] Herstellerwert zu prüfen; Dicke überall 110 mm) | 11,0 | 0,022 | 5,000 |
| 6 | Dampfsperre Bitumen | 0,5 | 0,170 | 0,029 |
| 7 | Stahlbeton-Rohdecke, 2 % geneigt (Dicke konstant) (OK 6,000 an der Tür, 5,956 am Südrand) | 28,0 | 2,500 | 0,112 |
| 8 | Spachtel/Deckenputz | 1,0 | 0,700 | 0,014 |
| | **Summe** | **45,8** (Südrand 50,2) | | **R_T = 5,36** |

**U = 1 / R_T = 1 / 5,36 = 0,19 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,20 (Decke gegen Außenluft (Terrasse)): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`TD 46 STB-Terrasse`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Rohdecke 28 cm STB).

**Terrasse TD (Höhensystem v3, verbindlich):** Terrasse Süd 26 x 2,2 m (57,2 m²) auf der Rohdecke über OG1. **Die Rohdecke (STB 28 cm) selbst ist mit 2 % nach Süden geneigt** (2,2 m × 2 % = 44 mm; Dicke konstant 28 cm, Knick bei y = 2,2): OK **+6,000** an der Tür (= OKRD PH = OKFF PH − 0,20) → **+5,956** am Südrand, UK +5,720 → +5,676. Die Dämmung folgt der Rohdecke: PIR λ 0,022 (Herstellerwert [A], zu prüfen) **überall 110 mm**, Dampfsperre, Abdichtung und Drainmatte parallel dazu. Der **Belag liegt eben** (OK **+6,168 = 3,2 cm unter OKFF PH**) auf höhenverstellbaren Stelzlagern **20 mm an der Tür bis 64 mm am Südrand**. Aufbau über der Rohdecke an der Tür **16,8 cm** (20 Belag + 20 Stelzlager + 5 Drainmatte + 8 Abdichtung + 110 PIR + 5 Dampfsperre), am Südrand 21,2 cm (5,956 + 0,128 + 0,064 + 0,020 = 6,168). Lichte Höhe OG1 darunter 2,61 m (Tür) bzw. **2,566 m** (Südrand, ≥ 2,55). Entwässerungsrinne mit Gitterrost (ca. 10 cm) vor den Fenstertüren/Hebeschiebetüren, Rost-OK = Belag-OK; Abdichtung am Türanschluss nur mit Rinne **und Überdachung** als Ausnahme von der Anschlusshöhe 15 cm (ÖNORM B 7220/Flachdachrichtlinie, barrierefreie Schwelle; Abdichter bestätigt, **zu prüfen**), Detail `DETAILS.md` Nr. 3. Tragwerk: Überzug/Unterzug unter der PH-Südwand (y = 2,2, Statiker), Rohdecke mit Knick.

**U-Wert (EN ISO 6946, Python):** PIR 110 mm konstant, daher U **überall 0,187** (R_T 5,358; v2 mit 110 bis 154 mm: Mittel 0,157, dünnste Stelle 0,187); mit λ 0,023 **0,195**; mit λ 0,025 0,210. Grenze 0,20 wird ab λ ≈ 0,0237 überschritten, Herstellerwert und Alterung zu prüfen. Die Dämmdicke für U = 0,20 beträgt bei λ 0,022 mindestens ca. 102 mm (Reserve 8 mm).

**Zu klären:** PIR-Bemessungswert, Brandschutz PIR (Abschottung am Fassadenanschluss, OIB-RL 2), Trittschall zur Wohnung darunter (OIB-RL 5), Schnee- und Verkehrslast, Entwässerung der Rinne, Stelzlager-Bereich 20 bis 64 mm (Herstellerangabe), Randanschluss/Attika an der Südkante, Statik der geneigten Rohdecke.

### Balkon OG1 (Kragplatte 20 cm, 2 % geneigt, Isokorb K [A]) - v3
![BA](aufbau_BA.png)

| Nr | Schicht (von oben nach unten) | d [cm] | λ [W/mK] | R [m²K/W] |
|---|---|---:|---:|---:|
| 1 | Feinsteinzeugplatte, eben | 2,0 | 1,300 | - |
| 2 | *Stelzlager höhenverstellbar (Luft, Gefälleausgleich)* - nicht angerechnet (Höhe 130 mm am Anschluss, 174 mm am freien Rand [A]) | 13,0 (bis 17,4 am Rand) | - | - |
| 3 | Abdichtung/Schutzlage (Bitumen/Flüssigkunststoff) ([A] Abdichtung + Schutzlage zusammen 20 mm, parallel zur Kragplatte) | 2,0 | 0,170 | - |
| 4 | Stahlbeton-Kragplatte 20 cm, 2 % geneigt (Isokorb K [A]) (OK 2,900 am Anschluss, 2,856 am freien Rand) | 20,0 | 2,500 | - |
| | **Summe** | **37,0** (Rand 41,4) | | U nicht erforderlich |

**Balkon OG1 (BA, v3 verbindlich):** zwei auskragende Balkone je 2,2 m tief × 11 m breit (Südseite, x 0 bis 11 und 15 bis 26). Kragplatte Stahlbeton **20 cm konstant, 2 % (44 mm) nach außen geneigt:** OK **+2,900** am Anschluss (= OKRD OG1) → **+2,856** am freien Rand, UK +2,700 → +2,656. **Belag eben**, OK **+3,07 = 3 cm unter OKFF OG1**. Aufbau Belag-OK minus Platten-OK: **170 mm am Anschluss** (Belag 20 + Stelzlager 130 + Abdichtung/Schutzlage 20 [A]) bis **214 mm am Rand** (Stelzlager 174); die frühere Gefälleschicht (12 mm) entfällt, das Gefälle liegt in der Platte. Geländer 1,00 m (OK +4,07). Thermisch getrennter Anschluss über **Isokorb Typ K [A]** (Dämmkörper ca. 8 cm in der Dämmebene, Hersteller und Statik offen). Ein U-Wert ist für die auskragende, unbeheizte Platte nicht erforderlich; maßgeblich ist der Anschluss-ψ (Annahme ca. 0,15 W/mK, siehe `bauphysik.md` W5). EG darunter: Terrasse, UK Kragplatte parallel zum Terrassenbelag, lichte Höhe überall 2,90 m.

**Anschluss (Beschreibung):** Die Kragplatte ist mit dem Isokorb an die Geschossdecke OG1 (28 cm) angeschlossen. Das WDVS (Mineralwolle) läuft ≥ 15 cm über Belag-OK, darunter XPS-Sockelplatte mit Sockelprofil; die Abdichtung ist an der Wand ≥ 15 cm über Belag hochgezogen (Klemmschiene), an den Fenstertüren wie bei der Terrasse mit Schwelle/Rinne (Ausnahme zu prüfen). Entwässerung über die Stirn oder Rinne am Plattenrand (offen). Geländer an der Stirn der Kragplatte befestigen. Detail: `DETAILS.md` Nr. 5. Zu prüfen: Statik (Durchbiegung der geneigten Kragplatte, Gegengewicht), Isokorb-Typ, Stelzlager-Bereich 130 bis 174 mm (Herstellerangabe; Alternative: Abdichtung mit Gefälle, Belag nicht eben, dann geringere Aufbauhöhe), Brandschutz (R 90 [A]), Absturzsicherung OIB-RL 4, Abdichtung/Tropfkante.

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
| | **Summe** | **100,0** | | **R_T = 6,45** |

**U = 1 / R_T = 1 / 6,45 = 0,16 W/(m²K)** - OIB-RL 6 Richtwert ≤ 0,40 (Fußboden/Bodenplatte gegen Erdreich): **eingehalten** (Grenzwert nicht verifiziert, zu prüfen).

Archicad-Bauteilbezeichnung: **`BP 100 FBH-WU-XPS`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: Bodenplatte 40 cm WU-STB (Wandtyp BP 40)).

Höhensystem v2/v3: Fußbodenaufbau auf der Platte **16 cm** (Parkett 1,5 + Heizestrich 6,5 + Trittschall 3 + Dämmung 5), OKRD −0,16, OKFF ±0,00; Platte 40 (UK −0,56), XPS 14 (UK −0,70), Magerbeton 10 (UK −0,80), Kies 20 (UK −1,00); EG-Wände stehen auf OKRD −0,16; Liftgrube 1,50 m unter OKFF EG (Annahme). Gesamtdicke **1000 mm = Fußbodenaufbau 160 + Bodenplatte-Rohbau 400 + Unterbau 440** (XPS 140 + Magerbeton 100 + Kies 200); die Archicad-Bezeichnung lautet daher „BP 100“ (v2: „BP 80“ mit 800 mm ohne Kies, Namen und Schichtsummen stimmten nicht überein). Plattendicke 40 cm laut `wandtypen.md` (Tragwerk-Empfehlung Plattengründung, Statik bestätigt noch nicht, zu prüfen). U-Wert ohne Erdreichwirkung (Rse = 0), kein Nachweis nach EN ISO 13370. Bodenplatte als WU-Beton (weiße Wanne) mit Perimeterdämmung XPS unter der Platte; Sockel: Perimeterdämmung XPS 12 bis 14 cm an der erdberührten Außenwand (ca. 1,0 m unter GOK bzw. bis Frosttiefe, nicht berechnet). Frosttiefe St. Veit (ca. 480 m) lokal prüfen (Fundamentgründung ≥ Frosttiefe, Gemeinde/Geotechnik, zu prüfen). Baugrund, Grundwasserstand, Radonvorsorge (Kärnten: Radonpotenzial zu prüfen) und Tragfähigkeit sind **nicht bekannt, zu prüfen**. XPS unter Platte: Zulassung für Lastabtrag/Setzung (Druckspannung) beachten. Fundamentdimensionierung (Streifenfundamente, Platte) nur über Statik.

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
| TD Decke gegen Außenluft (Terrasse), PIR 110 mm konstant, überall gleich | 0,19 (0,187) | ≤ 0,20 | 0,01 |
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

9. Terrasse TD: Statik der 2 % geneigten Rohdecke (Knick y = 2,2, Überzug unter PH-Südwand), PIR-λ (Grenze ca. 0,0237, Reserve gering), Stelzlager 20 bis 64 mm (Hersteller), Abdichtungsanschluss/Schwellenabsatz 3,2 cm an den Türen nur mit Rinne und Überdachung (Details in `DETAILS.md`).
10. Balkon: geneigte Kragplatte (44 mm) mit Isokorb/Statik, Stelzlager 130 bis 174 mm, Fenstertürschwelle.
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

Verbundbauteile für die lokale Archicad-Sitzung (Tapir/Python). Schichtfolge wie im Diagramm, Dicken in mm, Baustoff wie in `archicad_aufbauten.json`. Alle Werte Vorentwurfsannahmen [A]. Schichten mit λ "-" sind in Archicad als Skin ohne Wärmeleitfähigkeit anzulegen (nicht in U angerechnet). Die PE-Folie (0,2 mm) ist keine eigene Skin-Dicke von Belang, Umgang in Archicad (eigene Skin oder weglassen) ist **zu prüfen**. Bodenplatte: U-Wert ohne Erdreichwirkung. Die Gesamtdicke der Wandverbundbauteile ist die Rohbaudicke aus `wandtypen.md` plus Putz/WDVS/Vorsatzschale; Bodenplatte BP 100: Gesamtdicke 1000 mm inkl. Kies 200 (v3, vorher Name „BP 80“ mit 800 mm ohne Kies), alternativ getrennt „Fussbodenaufbau EG 160“ + „Bodenplatte-Rohbau 400“ + „Unterbau 440“. TD und BA sind geneigte Platten (2 %): Dicke/OK gelten an der Tür bzw. am Anschluss, Spalte „Rand“ am Südrand bzw. freien Rand (Belag bleibt eben, Stelzlager gleichen aus). Spalte OK: Oberkante der Schicht in m über OKFF EG (nur Schichten mit Höhenbezug, Höhensystem v3).

### AW 38 STB-WDVS - Außenwand 38 cm (Stahlbeton + WDVS Mineralwolle)

Schichtfolge von außen nach innen; U = 0,21 W/(m²K); Gesamtdicke 380,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |
|---|---|---:|---:|---:|---:|---|
| 1 | Außenputz (Silikonharz, armiert) | 5 | 0,800 | - | - |  |
| 2 | Mineralwolle-Fassadendämmplatte (WDVS) | 160 | 0,036 | - | - | Brandschutz: A1; Brandriegel bei EPS nicht nötig |
| 3 | Stahlbeton | 200 | 2,500 | - | - |  |
| 4 | Innenputz Kalk-Gips | 15 | 0,700 | - | - |  |

### WTW 34 STB-VS - Wohnungstrennwand (Stahlbeton + Vorsatzschale)

Schichtfolge von Wohnung A nach Wohnung B; U = 0,58 W/(m²K); Gesamtdicke 340,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |
|---|---|---:|---:|---:|---:|---|
| 1 | Innenputz Kalk-Gips | 15 | 0,700 | - | - |  |
| 2 | Stahlbeton | 250 | 2,500 | - | - |  |
| 3 | Mineralwolle-Dämmplatte | 50 | 0,040 | - | - | in Federschiene/Ständer, Ständeranteil nicht berücksichtigt |
| 4 | Gipskartonplatte 2 x 1,25 cm | 25 | 0,250 | - | - |  |

### STW 37 STB-MW - Stiegenhauswand (Wohnung zu Stiegenhaus)

Schichtfolge von Wohnung nach Stiegenhaus; U = 0,32 W/(m²K); Gesamtdicke 370,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |
|---|---|---:|---:|---:|---:|---|
| 1 | Innenputz Kalk-Gips | 15 | 0,700 | - | - |  |
| 2 | Stahlbeton | 250 | 2,500 | - | - |  |
| 3 | Mineralwolle-Dämmplatte A1 (Fluchtweg) | 100 | 0,036 | - | - |  |
| 4 | Dünnputz/Spachtel | 5 | 0,800 | - | - |  |

### GD 49 STB-FBH - Geschossdecke EG/1.OG mit Fußbodenheizung (Fußbodenaufbau 20 cm)

Schichtfolge von oben (Wohnung oben) nach unten; U = 0,38 W/(m²K); Gesamtdicke 490,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |
|---|---|---:|---:|---:|---:|---|
| 1 | Parkett | 15 | 0,130 | +3,10 | - |  |
| 2 | Heizestrich Zement | 65 | 1,400 | +3,085 | - | inkl. Heizrohre, Fußbodenheizung |
| 3 | PE-Folie | 0,2 | - | +3,02 | - | nicht angerechnet |
| 4 | EPS-T Trittschalldämmung (s' <= 10 MN/m3) | 30 | 0,040 | +3,02 | - |  |
| 5 | EPS-W 20 Heizrohrdämmung | 40 | 0,038 | +2,99 | - |  |
| 6 | Ausgleichsschüttung gebunden | 50 | 0,160 | +2,95 | - |  |
| 7 | Stahlbeton | 280 | 2,500 | +2,90 | - |  |
| 8 | Spachtel/Deckenputz | 10 | 0,700 | +2,62 | - |  |

### FD 64 STB-Gruendach - Flachdach Penthouse (Gründach, Warmdach)

Schichtfolge von außen (oben) nach innen (unten); U = 0,18 W/(m²K); Gesamtdicke 638,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |
|---|---|---:|---:|---:|---:|---|
| 1 | Extensive Begrünung (Substrat, Vegetation) | 100 | - | +9,448 | - | nicht angerechnet; nicht angerechnet (Konvention, zu prüfen) |
| 2 | Filtervlies + Drän-/Speicherschicht | 30 | - | +9,348 | - | nicht angerechnet |
| 3 | Wurzelfeste Schutzlage | 5 | - | +9,318 | - | nicht angerechnet |
| 4 | Abdichtung Bitumen 2-lagig, wurzelfest | 8 | 0,170 | +9,313 | - |  |
| 5 | Gefälledämmung EPS-W 25, mittlere Dicke 20 (14 bis 26, 2 % Gefälle) | 200 | 0,038 | +9,305 | - |  |
| 6 | Dampfsperre Bitumen | 5 | 0,170 | +9,105 | - |  |
| 7 | Stahlbeton | 280 | 2,500 | +9,10 | - |  |
| 8 | Spachtel/Deckenputz | 10 | 0,700 | +8,82 | - |  |

### TD 46 STB-Terrasse - Terrasse Penthouse auf Dach 1.OG (Warmdach, Plattenbelag, PIR, Rohdecke 2 % geneigt)

Schichtfolge von außen (oben) nach innen (unten); U = 0,19 W/(m²K); Gesamtdicke 458,0 mm an Tür/Anschluss, 502,0 mm am Rand.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |
|---|---|---:|---:|---:|---:|---|
| 1 | Feinsteinzeugplatte, eben | 20 | 1,300 | +6,168 | - |  |
| 2 | Stelzlager höhenverstellbar (Luft) | 20 (Rand 64) | - | +6,148 | - | nicht angerechnet; Höhe 20 mm an der Tür, 64 mm am Südrand (Belag eben) |
| 3 | Schutz-/Drainagematte | 5 | - | +6,128 | +6,084 | nicht angerechnet |
| 4 | Abdichtung Bitumen 2-lagig | 8 | 0,170 | +6,123 | +6,079 |  |
| 5 | Dämmung PIR [A], konstant 110 mm, parallel zur Rohdecke | 110 | 0,022 | +6,115 | +6,071 | [A] Herstellerwert zu prüfen; Dicke überall 110 mm |
| 6 | Dampfsperre Bitumen | 5 | 0,170 | +6,005 | +5,961 |  |
| 7 | Stahlbeton-Rohdecke, 2 % geneigt (Dicke konstant) | 280 | 2,500 | +6,00 | +5,956 | OK 6,000 an der Tür, 5,956 am Südrand |
| 8 | Spachtel/Deckenputz | 10 | 0,700 | +5,72 | +5,676 |  |

### BP 100 FBH-WU-XPS - Bodenplatte gegen Erdreich (EG, Fußbodenaufbau 16 cm auf der Platte)

Schichtfolge von innen (oben) nach Erdreich (unten); U = 0,16 W/(m²K) (ohne Erdreichwirkung); Gesamtdicke 1000,0 mm.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |
|---|---|---:|---:|---:|---:|---|
| 1 | Parkett | 15 | 0,130 | ±0,00 | - |  |
| 2 | Heizestrich Zement | 65 | 1,400 | −0,015 | - | inkl. Heizrohre |
| 3 | PE-Folie | 0,2 | - | −0,08 | - | nicht angerechnet |
| 4 | EPS-T Trittschalldämmung (s' <= 10 MN/m3) | 30 | 0,040 | −0,08 | - |  |
| 5 | EPS-W 20 Heizrohrdämmung | 50 | 0,038 | −0,11 | - |  |
| 6 | WU-Beton-Bodenplatte 40 (weiße Wanne) | 400 | 2,500 | −0,16 | - |  |
| 7 | XPS Perimeterdämmung unter Platte, druckfest | 140 | 0,036 | −0,56 | - |  |
| 8 | Sauberkeitsschicht Magerbeton | 100 | - | −0,70 | - | nicht angerechnet; nicht angerechnet (gegen Erdreich) |
| 9 | Rollierung/Tragschicht Kies | 200 | - | −0,80 | - | nicht angerechnet; Erdreich |

### BA 37 STB-Kragplatte - Balkon OG1 (Kragplatte 20 cm, 2 % geneigt, Isokorb K [A])

Schichtfolge von oben (Belag) nach unten (Kragplatte); Gesamtdicke 370,0 mm an Tür/Anschluss, 414,0 mm am Rand.

| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |
|---|---|---:|---:|---:|---:|---|
| 1 | Feinsteinzeugplatte, eben | 20 | 1,300 | +3,07 | - |  |
| 2 | Stelzlager höhenverstellbar (Luft, Gefälleausgleich) | 130 (Rand 174) | - | +3,05 | - | nicht angerechnet; Höhe 130 mm am Anschluss, 174 mm am freien Rand [A] |
| 3 | Abdichtung/Schutzlage (Bitumen/Flüssigkunststoff) | 20 | 0,170 | +2,92 | +2,876 | [A] Abdichtung + Schutzlage zusammen 20 mm, parallel zur Kragplatte |
| 4 | Stahlbeton-Kragplatte 20 cm, 2 % geneigt (Isokorb K [A]) | 200 | 2,500 | +2,90 | +2,856 | OK 2,900 am Anschluss, 2,856 am freien Rand |

### Alternative BP getrennt: Fussbodenaufbau EG 160 / Bodenplatte-Rohbau 400 / Unterbau 440

Statt des Gesamtverbunds „BP 100 FBH-WU-XPS“ (nicht zusätzlich verwenden); die Summe 160 + 400 + 440 = 1000 mm entspricht dem Gesamtverbund.

| Name | Schichten | Summe [mm] | OK [m] | UK [m] |
|---|---|---:|---:|---:|
| Fussbodenaufbau EG 160 | Parkett 15; Heizestrich Zement 65; PE-Folie 0,2; EPS-T Trittschalldämmung (s' <= 10 MN/m3) 30; EPS-W 20 Heizrohrdämmung 50 | 160 | ±0,00 | −0,16 |
| Bodenplatte-Rohbau 400 | WU-Beton-Bodenplatte 40 (weiße Wanne) 400 | 400 | −0,16 | −0,56 |
| Unterbau 440 | XPS Perimeterdämmung unter Platte, druckfest 140; Sauberkeitsschicht Magerbeton 100; Rollierung/Tragschicht Kies 200 | 440 | −0,56 | −1,00 |
