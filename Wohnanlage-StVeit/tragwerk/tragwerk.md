# Tragwerkskonzept – Vorbemessung (ENTWURF)

> **Wichtiger Hinweis:** Dieses Dokument ist eine **Vorbemessung / ein Tragwerkskonzept im Entwurfsstadium** und **keine Statik im rechtlichen Sinn**. Alle Zahlen sind **Annahmen** (mit *[A]* gekennzeichnet), nach Eurocode-Prinzipien überschlägig gerechnet (`gen_tragwerk.py`, reproduzierbar) und **durch einen Ziviltechniker / Statiker (Tragwerksplaner) zu prüfen, zu bemessen und zu verantworten**. Normwerte nationaler Festlegungen (ÖNORM B 199x/B 1998-1) wurden nicht am Normtext verifiziert. Der Entwurf basiert auf den freigegebenen Grundrissen; `geruest.json` und `gen2.py` wurden **nicht** verändert.

Projekt: Mehrparteienhaus St. Veit an der Glan (Kärnten), Seehöhe ca. 480 m *[A]*. Stand: 2026-11-29.

## 1 Eingangsdaten (aus `geruest.json` / `gen2.py`)

| Größe | Wert |
|---|---|
| Baukörper | 26,0 × 13,0 m, 3 Geschosse (EG, 1.OG, Penthouse), Flachdach |
| Geschosshöhe | 3,0 m (Rohbau OK–OK), lichte Höhe ca. 2,6 m nach Aufbau |
| Außenwand (gesamt) | 0,38 m |
| Decke | 0,28 m |
| Penthouse | Rücksprung Süd 2,2 m, Terrasse auf Dach 1.OG; BGF PH 280,8 m² |
| Kern / Stiegenhaus | x 11–15, y 0–13 (mittig, durchgehend), Technik/Müll – Lift/Windfang – Stiegenhaus |
| Wohnungen | EG: Whg 1 (West) / Whg 2 (Ost); 1.OG: Whg 3 / Whg 4 (spiegelsymmetrisch um den Kern); PH: Penthouse (West- und Ostteil) |

Koordinaten lokal in m: x West→Ost, y Süd→Nord, Haus-Südwest = 0/0.

## 2 Bauweise

* **Stahlbeton-Massivbau** in Scheibenbauweise: tragende Außenwände, Wohnungstrennwände, tragende Innenwände und **Stahlbeton-Kern** (Stiegenhaus, Liftschacht); **wandgestützte Flachdecken** (Stahlbetonplatten, vierseitig oder zweiseitig gelagert), **keine Unterzüge** im Regelfall (nur Überzug über der PH-Glasfront).
* Baustoffe *[A]*: Beton C30/37 (Wände/Decken, XC1 innen, XC4/XF1 außen), Bodenplatte C30/37 XC2 (wasserundurchlässig/„weiße Wanne“ falls Grundwasser, s. 8), Betonstahl B500B. fcd = 17,0 N/mm², fyd = 435 N/mm².
* **Außenwand 0,38 m [A]:** 20 cm Stahlbeton-Tragschale + 18 cm WDVS/Putz (U ≈ 0,17 W/m²K). Statisch angesetzt wird nur die Tragschale (20 cm). Die geplanten 38 cm bleiben so unverändert gültig.
* **Wohnungstrennwände** (x = 11 und x = 15) und Kernwände: 25 cm Stahlbeton *[A]* (Schallschutz Wohnungstrennwand, OIB-RL 5; tragend und aussteifend).
* **Tragende Innenwände** 20 cm: x = 7,5 (und spiegelbildlich x = 18,5) über die gesamte Haustiefe, y = 7,5 (x 0–7,5 bzw. 18,5–26) zur vierseitigen Lagerung des Wohnbereichs. Alle übrigen Innenwände nichttragend (Trockenbau/Ziegel 11,5 cm, siehe wandtypen.md).
* Brandschutz (OIB-RL 2, Gebäudeklasse im Zuge der Planung festlegen, voraussichtlich GK 4): Stahlbeton 20–25 cm erfüllt R 60/R 90 im Regelfall; Bewehrungsachsabstände prüfen.

## 3 Lastannahmen (Eurocode 1 / ÖNORM B 1991)

| Einwirkung | Wert | Quelle / Annahme |
|---|---|---|
| Eigengewicht Decke 28 cm | 0,28 × 25 = **7,0 kN/m²** | EN 1991-1-1, Wichte Stahlbeton 25 kN/m³ |
| Ausbau Wohnen g₂ | Estrich/Belag/Trittschall 1,8 + Trennwandzuschlag 1,2 + Installation 0,2 = **3,2 kN/m²** | *[A]*, Trennwandzuschlag EN 1991-1-1 6.3.1.2(8) für Wände ≤ 2 kN/m Wandlänge |
| Ständige Last Wohndecke g | **10,2 kN/m²** | Summe |
| Dachaufbau/Terrassenaufbau g₂ | **2,5 kN/m²** (Gefälledämmung, Abdichtung, Kies/extensives Gründach bzw. Plattenbelag) | *[A]* |
| Nutzlast Kat. A (Wohnen) | **2,0 kN/m²** | EN 1991-1-1 Tab. 6.2 / ÖNORM B 1991-1-1 *(nationalen Wert prüfen)* |
| Treppen/Podeste Kat. A | 3,0 kN/m² | dto. |
| Dachterrasse (wie Balkon) | 4,0 kN/m² | dto. *[A]* |
| Nicht begehbares Dach Kat. H | 0,4 kN/m² | dto. (nicht mit Schnee kombiniert) |
| Schneelast sₖ | **2,0 kN/m²** *[A]* | EN 1991-1-3 / ÖNORM B 1991-1-3, Anhang C (Alpen): sₖ = (0,642·Z+0,009)·(1+(A/728)²), A = 480 m: Z=2 → 1,86, Z=3 → 2,78 kN/m². **Schneelastzone Z aus ÖNORM-Karte für St. Veit prüfen**; gewählt 2,0 (Reserve zu Z=2). |
| Schnee Flachdach | s = 0,8·sₖ = **1,6 kN/m²** | μ₁ = 0,8, Cₑ = Cₜ = 1,0 |
| Schneeverwehung Terrasse | μw = min((b₁+b₂)/2h; γh/sₖ) = **3,0** → s = 6,0 kN/m² am Wandfuß (PH-Südwand, h = 3,0 m, γ = 2 kN/m³), linear auf 4,4 kN/m² an der Terrassenkante (lₛ = 5 m) | EN 1991-1-3, 5.3.6. **Terrassendecke wird dadurch bemessungsrelevant** |
| Basis-Staudruck | q_b = ½·ρ·v_b² = ½·1,25·25² = **0,39 kN/m²** *[A]* (v_b,0 = 25 m/s) | EN 1991-1-4 / ÖNORM B 1991-1-4 (Karte prüfen) |
| Spitzengeschwindigkeitsdruck | q_p(z≈9,6 m) = cₑ·q_b = 1,9·0,39 = **0,74 kN/m²** *[A]* (Geländekategorie III) | dto. |
| Windresultierende | (c_pe,D+c_pe,E) = 0,8+0,5 = 1,3: quer zur Längsseite **241 kN**, quer zum Giebel **120 kN** | Gesamtkraft = 1,3·q_p·B·h, h = 9,6 m |
| Sicherheitsbeiwerte | γG = 1,35, γQ = 1,5 | EN 1990 |

Bemessungslasten (Rechenweg): Wohndecke q_Ed = 1,35·10,2 + 1,5·2,0 = **16,77 kN/m²**; Dach PH q_Ed = 1,35·9,5 + 1,5·1,6 (Schnee) = **15,23 kN/m²**; Terrassendecke (Nutzlast 4,0) = 18,83 kN/m², mit Schneeverwehung am Wandfuß 21,8 kN/m² (+30 % gegenüber Wohndecke). Quasi-ständig für Durchbiegung: g + 0,3·q = **10,8 kN/m²**.

## 4 Vorbemessung Decke

**Spannweiten aus dem Grundriss** (Achsmaße, l_eff ≈ c/c): Die Wände x = 7,5 / x = 11 / x = 15 und y = 7,5 spannen die Felder auf:

* Wohn-/Essbereich je Wohnung 7,5 × 7,5 m und Kind/Abstell/Arbeiten 7,5 × 5,5 m: **vierseitig gelagert** (zweiachsig). Maßgebende Feldweite 7,5 m.
* Streifen Schlafen/Bad/Flur zwischen x = 7,5 und x = 11: **einachsig x, 3,5 m**; Kern 4,0 m.
* PH Dach: West einachsig x (7,5 m und 3,5 m), Ost einachsig y (6,8 m über Wohnen, 4,0 m über Bad/Arbeiten).

**Nachweisweg** (EN 1992-1-1, 7.4.2 „l/d-Richtwert“, C30/37, ρ = 0,5 %): l/d ≤ K·[11 + 1,5·√fck·ρ₀/ρ + 3,2·√fck·(ρ₀/ρ−1)^1,5], ρ₀ = √fck·10⁻³ → Basis 20,5; Endfeld K = 1,3 → **26,7**, für l > 7 m ×7/l (Trennwände) → **24,9**. Erforderliche Gesamthöhe h = l/(l/d) + 3,5 cm (Deckung/Bewehrungslage).

Zusätzlich Durchbiegungsabschätzung (Plattenformel, Eckfeld, Ecm = 33 000 N/mm², Kriechzahl φ = 2,5, Rissfaktor 1,8 *[A]*): w = κ·α·q·l⁴/D, quasi-ständige Last 10,8 kN/m².

| Feld | Tragwirkung | Spannweite l [m] | l/d-Grenze | h erf. (l/d, einachsig-konservativ) [cm] | w (quasi-ständig) |
|---|---|---|---|---|---|
| Whg West: Wohnen 7,5 x 7,5 | zweiachsig | 7,5 × 7,5 | 24,9 | 34 | 9,0 (l/833) |
| Whg West: Kind/Abstell/Arbeiten 7,5 x 5,5 | zweiachsig | 7,5 × 5,5 | 24,9 | 34 | 4,4 (l/1250) |
| Whg West: Schlafen/Bad/Flur | einachsig x | 3,5 | 30,8 | 15 | 0,9 (l/3889) |
| Kern: Technik/Lift/Stiegenhaus | einachsig x | 4,0 | 30,8 | 16 | 1,6 (l/2500) |
| PH West: Eltern/Kind 1 | einachsig x | 7,5 | 24,9 | 34 | 19,3 (l/389) |
| PH West: Kind 2/Ankleide/Bad | einachsig x | 3,5 | 30,8 | 15 | 0,9 (l/3889) |
| PH Kern | einachsig x | 4,0 | 30,8 | 16 | 1,6 (l/2500) |
| PH Ost: Wohnen | einachsig y | 6,8 | 26,7 | 29 | 13,0 (l/523) |
| PH Ost: Gäste-Bad/Arbeiten | einachsig y | 4,0 | 30,8 | 16 | 1,6 (l/2500) |

**Beurteilung der geplanten Deckenstärke 28 cm:**

* Wohnbereich 7,5 × 7,5 m: Der konservative l/d-Richtwert (einachsig) würde **34 cm** verlangen; unter Ansatz der vierseitigen Lagerung ergibt die Durchbiegungsabschätzung w ≈ 9,0 mm = l/833 (Grenzwert l/250 gesamt, ≈ l/500 für schadensanfällige Trennwände): **28 cm ausreichend, aber nur bei tatsächlich vierseitiger Lagerung** (Wand y = 7,5 und x = 7,5 müssen durchgehend tragend ausgeführt werden) und mit rechnerischem Durchbiegungsnachweis. Das Feld ist **grenzwertig** (7,5 m > 7 m, Faktor 7/l).
* PH Dach Ost (6,8 m einachsig) und PH West (7,5 m): l/d-Richtwert 29 cm bzw. 34 cm – **grenzwertig**; w = 13,0 mm (l/523) bzw. 19,3 mm (l/389), rechnerisch ok (l/250), kein Reserveplus; PH West nach der Wandverschiebung 7,5 m statt 6,5 m – Durchbiegungsnachweis mit Priorität.
* Alle übrigen Felder (3,5–4,5 m) mit 16–18 cm statisch ausreichend; 28 cm bleibt aus Schall-/Brandschutz-/Einheitlichkeitsgründen sinnvoll.
* Biegung (einachsig, konservative Obergrenze, 7,5 m, Randeinspannung): M_Ed,Stütz = q·l²/8 = **118 kNm/m**, M_Ed,Feld = q·l²/11 = 86 kNm/m; d = 24,5 cm → A_s,Stütz ≈ **11,8 cm²/m** (≈ Ø16/17), A_s,Feld ≈ 8,4 cm²/m (≈ Ø14/18). Zweiachsiger Abtrag liefert deutlich weniger. Querkraft V_Ed = 0,6·q·l = 75 kN/m < V_Rd,c ≈ 136 kN/m: ohne Querkraftbewehrung ok. **Durchstanzen entfällt** (wandgestützt).
* Terrassenstreifen (Süd, 2,2 m, Decke über 1.OG): Schneeverwehung (6,0 kN/m² am Wandfuß) und Nutzlast 4 kN/m² → Bewehrungszulage im Südstreifen; PH-Südwand (y = 2,2) liegt 2,2 m hinter der Auflagerwand y = 0 → Lasteinleitung nachweisen.

**Empfehlung:** Decke **28 cm beibehalten**. Für den Wohnbereich 7,5 m und das PH-Dach (7,5/6,8 m) optional **30 cm** vorsehen (+2 cm Rohbauhöhe, lichte Höhe ≈ 2,58 m), falls der Statiker die Durchbiegung mit 28 cm nicht freigibt. Alternative ohne Mehrdicke: Vorspannung/Überhöhung (nicht empfohlen im Wohnbau).

## 5 Wandlängen und Aussteifung

Aussteifende Wandlängen (ohne Türen; Außenwandpfeiler nach Abzug der Fensteröffnungen, Tragschale 20 cm):

| Geschoss | Wände ∥ x [m] | Σ t·l ∥ x [m²] | Wände ∥ y [m] | Σ t·l ∥ y [m²] | Exzentr. Steifigkeit/Masse e_x, e_y [m] |
|---|---|---|---|---|---|
| EG | 47,0 | 9,80 | 61,4 | 13,73 | 0,00 / 0,48 |
| 1.OG | 47,0 | 9,80 | 61,4 | 13,73 | 0,00 / 0,48 |
| PH | 38,2 | 8,04 | 41,8 | 9,59 | -1,56 / 0,79 |

* Querrichtung (Wind auf die lange Fassade, Wände ∥ x): Kernquerwände y = 3,5/6,5, Innenwände y = 7,5 und die geschlossenen Teile der Nord-/Südwand. **Längsrichtung (Wände ∥ y):** zwei durchgehende Kernwände x = 11 und x = 15 (je 13 m), tragende Innenwände x = 7,5/18,5 und Giebelwände – hohe Steifigkeit.
* Die Aussteifung ist **ausreichend dimensioniert**: mittlere Schubspannung aus Wind τ = 0,025 N/mm² (quer) bzw. 0,009 N/mm² (Giebel) – vernachlässigbar. **Maßgebend wird nicht Wind, sondern Erdbeben** (s. 9).
* Die Ost-West-Symmetrie des Grundrisses (Kern mittig bei x = 13) liefert im EG/1.OG e_x ≈ 0. Im **Penthouse** liegt der Steifigkeitsmittelpunkt wegen des offenen Ostteils (Glasfront, nur x = 15/26) um **1,6 m nach Westen** verschoben → Torsionseffekte beim Erdbebennachweis berücksichtigen (< 30 % von rₛ, aber nicht vernachlässigbar). Außerdem unregelmäßiger Aufriss (Rücksprung Süd 2,2 m = 17 % der Tiefe, einseitig) → EN 1998-1, 4.2.3.3 prüfen.
* Vertikale Wandbeanspruchung (Beispiel, EG-Fuß, 3 Decken; N_Rd unbewehrt nach EN 1992-1-1 12.6.5, C30/37, β = 0,85):

| Wand | N_Ed [kN/m] | N_Rd [kN/m] | Φ | Ausnutzung |
|---|---|---|---|---|
| Außenwand West x=0 (Tragschale 20 cm) | 201 | 1603 | 0,50 | 13 % |
| Innenwand x=7,5 (20 cm), PH-Wand x=7,5 liegt darüber | 364 | 1968 | 0,61 | 18 % |
| Kern-/Trennwand x=11 (25 cm) | 270 | 2880 | 0,72 | 9 % |

  Die Wände sind vertikal gering ausgelastet (< 20 %); die Wandstärken 20/25 cm resultieren aus Schall-, Brand- und Aussteifungsanforderungen, nicht aus der Normalkraft.

## 6 Unterzüge, Überzüge und Wandöffnungen

* **Fensteröffnungen:** nach gen2-Logik je Raumkante ±0,8 m. Öffnungen > 2,5 m (Plan: violett) werden als **Sturz/Wandträger** (Höhe über Fenster ≈ 0,9 m inkl. Decke, l/h ≈ 6 → Wandscheibe) ausgebildet: EG/1.OG Süd-/Westwände Wohnen 5,9 m, Kind 3,9 m; PH Süd 4,9 m, Ost 5,2 m, West 4,7 m, Nord 4,9/5,4 m. Brüstungsfreie Fenstertüren gegebenenfalls als Rahmen/Randbalken.
* **Überzug PH-Glasfront (orange, Dach):** Die Dachdecke PH Ost spannt in y und liegt an der Südkante auf der Wand y = 2,2, die auf 9,4 m verglast ist. Der Überzug (nach oben, im Attika-/Dachaufbau verborgen) übernimmt: Auflager 0,4·q·l = 41,4 kN/m + Eigengewicht/Fassade → w_Ed ≈ **50 kN/m**, l_eff ≈ 9,9 m, M_Ed ≈ **615 kNm**, V_Ed ≈ 248 kN. Vorbemessung **b/h = 40/50 cm über Platte (Gesamthöhe 78 cm)**, A_s ≈ 22 cm² (≈ 5 Ø25), l/h ≈ 12,7. Auflagerpfeiler 0,8 m (x 15–15,8 und 25,2–26) leiten ca. 248 kN in die Wände x = 15 / x = 26 darunter ein. Schneeverwehung/Windsog an der Attika zusätzlich prüfen.
* **Unterzüge:** keine vorgesehen (wandgestützte Flachdecke). Nur falls Sonderpunkt 2 nicht nachweisbar ist.
* **Sonderpunkt 1 – PH-Wand x = 7,5 (UMGESETZT):** Die PH-Innenwand (Eltern | Ankleide, Kind 1 | Bad, Kind 2) stand ursprünglich bei x = 6,5, **1,0 m neben der tragenden OG1-Wand x = 7,5** (Linienlast ca. 109 kN/m ohne Wand darunter, Abfangung nötig). Auf Freigabe des Auftraggebers wurde die Wand auf **x = 7,5** verschoben (Eltern/Kind 1 7,5 m breit, Kind 2/Ankleide/Bad 3,5 m): Sie liegt jetzt **direkt über der OG1-Wand x = 7,5**, Linienlast ca. 107 kN/m wird ohne Abfangung abgetragen; die Wand x = 7,5 ist im EG und 1.OG ebenfalls tragend (Wandprobe oben, 20 cm). Die Dachfelder Eltern/Kind 1 spannen nun 7,5 m (grenzwertig, siehe Kapitel 4). geruest.json bleibt unverändert.
* **Sonderpunkt 2 – PH-Wand y = 9 (x 15–26):** liegt über Whg 4 zwischen den Wänden y = 8,5 / 9,5 (keine tragende Wand darunter). Last ≈ 111 kN/m. Als **Wandscheibe** (l/h ≈ 2,5) auf den Wänden x = 15 / 18,5 / 26 ausbilden; Türöffnungen darin begrenzen und mit Zugband/Bewehrung am Wandfuß. Alternativ Wand auf y = 8,5 bzw. 9,5 verschieben (nicht notwendig).
* **PH-Südwand (y = 2,2):** liegt 2,2 m hinter der Auflagerwand der Decke OG1; Pfeilerlasten (ca. 26–55 kN/m) in die Decke 1.OG einleiten → Zulagebewehrung/Nachweis.

## 7 Stiegenhaus und Lift

* Kern x 11–15 durchgehend von Bodenplatte bis Dach, **monolithisch aus Stahlbeton** (Wände 25 cm), steifster Teil des Gebäudes (mittig, zugleich Aussteifungskern in Quer- und Längsrichtung).
* **Liftschacht aus Stahlbeton (25 cm) [A, Vorschlag]:** im Bereich Lift/Windfang (y 3,5–6,5) mit Westwand bei x = 12,875, lichte Maße 1,88 × 2,75 m (barrierefreie Kabine 1,1 × 2,1 m nach EN 81-20/-70 möglich; Lieferantendaten abwarten). **Schachtgrube ca. 1,5 m** unter EG-Boden (Bodenplatte lokal vertieft, abgedichtet); **Liftüberfahrt**: Schacht muss voraussichtlich ca. 0,6–1,0 m über die Dachfläche PH ragen (Annahme Überfahrt ≈ 3,6 m über PH-Fußboden) → mit Architektur/Liftlieferant klären (Sonderpunkt 3).
* **Treppe:** zweiläufig, 17 Steigungen à 17,6 cm je Geschoss (Lauflänge ≈ 2,24 m + Podeste), Läufe/Podeste Stahlbeton ≈ 20 cm, **schallentkoppelt** gelagert (Tronsole/Elastomerlager), Nutzlast 3,0 kN/m².
* Öffnungen im Kern (Türen, Fenster Stiegenhaus) in der Ausführungsplanung auf ≤ 25 % der Wandlänge begrenzen, damit die Aussteifung erhalten bleibt.

## 8 Gründung

* **Empfehlung: Plattengründung** (Stahlbeton-Bodenplatte t = 40 cm *[A]*, Überstand 0,5 m, umlaufend gedämmte Frostschürze/Randverstärkung bis ≥ 1,0 m Frosttiefe *[A]*) – robust gegen Setzungsunterschiede (Kern + Lastversätze + Liftgrube). Alternative: Streifenfundamente unter den tragenden Wänden, falls der Baugrund tragfähig und homogen ist.
* Lasten (charakteristisch, Überschlag): Σ Eigengewicht Geschoss EG 5383 + 1.OG 5343 + PH 4155 kN, Nutzlast/Schnee, Bodenplatte → N_k ≈ **20352 kN** auf A = 378 m² → mittlere Sohlpressung **σ_k ≈ 54 kN/m²** (σ_Ed ≈ 73 kN/m²). Annahme Bemessungswiderstand ≥ 250 kN/m² *[A]* → rechnerisch erfüllbar bei mitteldichtem Kies/steifem bindigem Boden.
* Setzung grob (starre Platte, E_s = 20 bzw. 50 MN/m²): ≈ 29 bzw. 11 mm *[A]*, nur Größenordnung.
* **Baugrundgutachten ist zwingend** (Schichtung, Grundwasser, Frosttiefe, zulässiger Sohlwiderstand, Erdbebenbaugrundklasse). Lage im Glantal: Grundwasserstand und Hochwasserzone (HORA/Gefahrenzonenplan) prüfen; bei hohem Wasserstand wasserundurchlässige Wanne/Auftriebssicherung.

## 9 Hinweis Erdbeben (Kärnten)

* Kärnten liegt teilweise in erhöhten Erdbebenzonen der **ÖNORM B 1998-1** (Region Villach/Klagenfurt höher als Oberkärnten). **Zone/Bemessungs-Bodenbeschleunigung a_gR für die Gemeinde St. Veit an der Glan ist der ÖNORM-Zonenkarte bzw. Gemeindeliste (ZAMG/GeoSphere) zu entnehmen – hier nur Platzhalter:** a_gR = 1,0 m/s² (≈ 0,10 g, vermutlich konservativ).
* Vereinfachtes Ersatzkraftverfahren (EN 1998-1, 4.3.3.2), Bedeutungskategorie II (γ_I = 1,0), Baugrundklasse C *[A]* (S = 1,5), Verhaltensbeiwert q = 1,5 (Stahlbetonwände, geringe Duktilität DCL) *[A]*: T₁ = 0,05·H^¾ = 0,26 s (Plateau), S_d = a_g·S·2,5/q = 2,50 m/s² = **0,255 g**; Gewicht W ≈ 15321 kN (g + 0,3·q) → **F_b = 0,85·S_d·W ≈ 3319 kN**.
* Gegenüberstellung: Wind quer ≈ 241 kN → **Erdbeben ist rund 14-fach maßgebender**. Mittlere Schubspannung im EG: τ_x ≈ **0,34 N/mm²** (Wände ∥ x, schwächere Richtung), τ_y ≈ 0,24 N/mm² – nur mit **duktiler Bewehrung (Randglieder, Mindestbewehrung, EN 1998-1 DCL)** und Nachweis der Wandscheiben (Schub, Kippen/Zug in Gründung) erreichbar. Die Gebäudegeometrie (kompakt, symmetrischer Kern) ist günstig; ungünstig: PH-Rücksprung, große Öffnungen in Südwand und Wänden ∥ x.
* Vereinfachter Verzicht auf den Nachweis ist ab a_g·S > ca. 0,04–0,08 g nicht möglich (hier a_g·S ≈ 0,15 g) → **Erdbebennachweis erforderlich**.

## 10 Zusammenfassung der Empfehlungen

1. Decke **28 cm beibehalten**; Wohnfelder 7,5 × 7,5 m nur mit vierseitiger Lagerung (Wände x = 7,5 und y = 7,5 durchgehend tragend) – Option **30 cm** in diesen Feldern und im PH-Dach, falls der Nachweis es verlangt.
2. **PH-Wand x = 6,5 → x = 7,5 verschieben** (Lastabtrag auf OG1-Wand) – **umgesetzt** (Grundriss PH freigegeben und aktualisiert).
3. PH-Wand y = 9 als **Wandscheibe** nachweisen; Terrassenstreifen (Schneeverwehung 6,0 kN/m²) mit Zulagebewehrung.
4. **Überzug 40/50 cm** über PH-Glasfront (oder Stahlträger im Attika-Bereich).
5. Außenwand 38 cm = 20 cm STB + 18 cm WDVS; Wohnungstrennwände und Kernwände **25 cm** (Schall) – keine Änderung der geplanten Wandstärke nötig.
6. **Plattengründung** auf Frostschürze, Baugrundgutachten.
7. **Erdbeben** als maßgebende horizontale Einwirkung behandeln.

## 11 Offene Punkte für den Statiker / Ziviltechniker

* Schneelastzone und Windlast (v_b,0, Geländekategorie) für den Standort bestätigen; Nutzlasten nach ÖNORM B 1991-1-1.
* Erdbebenzone/a_gR, Baugrundklasse, Duktilitätsklasse, Regelmäßigkeit (PH-Rücksprung, Exzentrizität PH 1,6 m).
* Rechnerischer Durchbiegungs-/Rissnachweis 7,5 m-Felder (Kriechen, Schwinden, Bauablauf); Entscheid 28 cm vs. 30 cm.
* Wandscheibe y = 9 (Lastversatz PH x = 7,5 entfällt, Dachfeld 7,5 m prüfen), Lasteinleitung PH-Südwand in Decke 1.OG, Überzug 9,4 m.
* Aussteifungsnachweis (Türöffnungen, Kernöffnungen, Torsion), Wandschub und Randglieder.
* Baugrundgutachten: Sohlwiderstand, Setzungen, Grundwasser/Hochwasser, Frosttiefe; Gründungsart endgültig.
* Liftdaten (Schachtmaße, Grube, Überfahrt, Lasten), Stiegenhaus-Schallentkopplung, Brandschutzklasse.
* Dach-/Terrassenaufbau (Auflasten, Gefälle, Attika), Windsog auf dem Flachdach.

## 12 Dateien

`tragwerk.json` (maschinenlesbar: Wände tragend ja/nein, Deckenstärken, Felder, Öffnungen) · `tragwerk_EG|OG1|PH.svg/.png` (Pläne) · `gen_tragwerk.py`, `gen_md.py` (Rechnung/Generator, reproduzierbar) · `_rechenwerte.json` (Zwischenwerte).

**Normen/Quellen (zu verifizieren):** EN 1990, EN 1991-1-1/-1-3/-1-4 mit ÖNORM B 1991-1-1/-1-3/-1-4; EN 1992-1-1 mit ÖNORM B 1992-1-1; EN 1997-1 mit ÖNORM B 1997-1-1; EN 1998-1 mit ÖNORM B 1998-1; OIB-Richtlinien 2 und 5.
