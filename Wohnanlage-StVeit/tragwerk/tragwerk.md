# Tragwerkskonzept – Vorbemessung (ENTWURF für den Statiker)

> **Status:** Vorbemessung/Tragwerkskonzept im Entwurfsstadium, **keine Statik im rechtlichen Sinn**. Alle Annahmen sind mit **[A]** gekennzeichnet; Schnee, Wind, Erdbeben (Zone St. Veit a. d. Glan), Baugrund und alle ÖNORM-Normwerte sind **Platzhalter bzw. „zu prüfen“** (nicht am Normtext verifiziert). Bemessung, Nachweise und Haftung liegen beim Ziviltechniker/Statiker. Stand 2026-11-29.
>
> **Quelle der Wahrheit:** `entwurf_final/raumliste.json` (v2: Wände mit Typ/tragend/Linienzug/z_von/z_bis/Vorsatzschale, Türen, Fenster, Räume, Kern, Balkone/Terrassen, Höhen) und `aufbauten/aufbauten.json`. Die Skripte `gen_tragwerk.py` und `gen_md.py` lesen diese Dateien direkt (keine duplizierten Raumlisten); der alte Stand (Achsen 7,5/18,5, Geschosshöhe 3,00) wurde vollständig ersetzt. Reproduzieren: `python3 gen_tragwerk.py && python3 gen_md.py && node render.js`.
>
> Zugehörig: `tragwerk.json` (alle Zahlen), `tragwerk_EG|OG1|PH.svg/png` (Pläne), **`fragen_an_statiker.md`** (Fragenliste).

## 1 Kurzfassung

* **Tragsystem:** Stahlbeton-Scheibenbau, wandgestützte Flachdecken 28 cm **ohne Unterzüge im Regelfall**. Tragende Wandachsen: x = 0 / **5,5** / 11 / 13 / 15 / **20,5** / 26 und y = 0 / **6,5** / 13 (Felder 5,5 × 6,5 m; Kern 4,0 × 6,5 m). Kern x = 11/15 + Kernquerwände y = 2,5/4/6,5 + Liftschacht (25 cm) steift aus.
* **Decken 28 cm genügen** rechnerisch in allen 36 Feldern: maßgebende l/d-Dicke ≤ 24 cm, Durchbiegungsnäherung max. 3,5 mm. Mindestbewehrung (3,7 cm²/m) und Stützmomente bestimmen die Bewehrung; keine Aufdickung nötig.
* **Wände sind gering ausgelastet** (unbewehrt gerechnet: Innenwände ≤ 16 %, schlanke Außenwandpfeiler 0,4 m bis 49 % – als Stützen zu bewehren). **Maßgebend sind nicht die Wände, sondern Öffnungen, Lastversatz und Gründung.**
* **Kritische Punkte (siehe Abschnitt 7–11):**
  1. **PH-Glasfront West** (Öffnungsanteil 84 %, 10,8 m Spannweite): Randüberzug 25/78 cm im Attikaquerschnitt, M_Ed 562 kNm, Durchbiegungsnäherung l/241 (grenzwertig) – Alternative Fassadenpfeiler als Stützen.
  2. **Lastversatz PH-Südwand Ost** (y = 2,2 steht auf der Terrassendecke): Wandscheibe auf OG1-Wänden x = 15/20,5/26, w_Ed ≈ 51 kN/m, Querkraft > V_Rd,c (Bügel/Stabwerkmodell).
  3. **Auflagerlücke PH-Küche:** Wand x = 5,5 beginnt im PH erst bei y = 9 → 2,5 m Lücke, deckengleicher Unterzug M_Ed 69 kNm, V_Ed 95 kN (> V_Rd,c 82 kN) – Planung prüfen (Wand bis y = 6,5 verlängern). EG/OG1: 1,3 m Flurlücken x = 5,5/20,5 (Randstreifen).
  4. **Balkone OG1:** Kragplatte 20 cm, l = 2,2 m: m_Ed 38,3 kNm/m, v_Ed 33,4 kN/m; Kippsicherheit 5,6 (Rückverankerung durch Eigengewicht des 6,5-m-Feldes); Isokorb K Hersteller-Nachweis, Dehnfugen bei 11 m Breite.
  5. **Gründung:** Plattengründung 40 cm, σ_k ≈ 57 kN/m² (σ_d 78), Setzung 13–34 mm *[A]*; **Liftgrube −1,50 m als weiße Wanne: Auftriebssicherung bei Grundwasser ≥ −0,5 m nicht erfüllt** (Szenario, Baugrundgutachten).
  6. **Erdbeben/Aussteifung (Platzhalter agR = 1,0 m/s²):** F_b ≈ 2985 kN ≫ Wind (250 kN); PH-Torsion (e_x 1,33 m, e_y -1,28 m).
  7. **Stürze:** 11 Eckverglasungen/raumhohe Öffnungen (bis 5,5 m) und weitere Fenster ≥ 2,8 m mit nur 0,5 m Sturzhöhe (inkl. Decke): Querkraft > V_Rd,c → Bügelsturz/Randunterzug; 29 von 30 Türöffnungen in tragenden Wänden sind unkritisch, Ausnahme **T-PH-06 (Öffnung 2,4 m)**.

## 2 Eingangsdaten (aus raumliste.json)

| Größe | Wert |
|---|---|
| Baukörper | 26,0 × 13,0 m (EG/OG1), PH 26,0 × 10,8 m (Rücksprung Süd 2,2 m) |
| Höhen (OKFF) | EG ±0,00 · OG1 3,10 · PH 6,20 (Geschosshöhe 3,10 m) |
| OKRD / UK Rohdecke | Bodenplatte -0,16 · OG1 2,90 · PH 6,00 · Dach 9,10; UK Decke 2,62 / 5,72 / 8,82 |
| Decke | Stahlbeton 28 cm; lichte Höhe 2,61 m; Wandhöhe netto EG 2,78 / OG1 2,82 / PH 2,82 m |
| Dach | Gründach-Warmdach, Aufbau 34,8 cm, Attika H 0,50 / d 0,25 m (Annahme der Planung) |
| Öffnungen in tragenden Wänden | 30 Türen/Öffnungen, 60 Fenster/Fenstertüren/Eckverglasungen |
| Kern | Stiegenhaus x 11–15, Liftschacht lichte 1,75 × 2,25 m (Achsen 2,0 × 2,5 m, Wände 25 cm), Technik/Schacht, Liftgrube -1,50 m |
| Balkone / Terrassen | Balkone OG1 2 × 2,2 × 11 m (Kragplatte 20 cm, Isokorb K [A]); Terrasse PH 26 × 2,2 m auf der Decke über OG1; Terrassen EG auf Gelände |

### Wände je Geschoss (Typ, Länge)

| Geschoss | Typ | Anzahl | Länge [m] | tragend |
|---|---|---|---|---|
| EG | Außenwand 38 | 4 | 78,0 | ja |
| EG | Trenn-/Kernwand 25 | 6 | 42,5 | ja |
| EG | tragende Innenwand 20 | 6 | 45,4 | ja |
| EG | nichttragend 11,5 | 12 | 65,8 | nein |
| OG1 | Außenwand 38 | 4 | 78,0 | ja |
| OG1 | Trenn-/Kernwand 25 | 6 | 42,5 | ja |
| OG1 | tragende Innenwand 20 | 6 | 45,4 | ja |
| OG1 | nichttragend 11,5 | 12 | 65,8 | nein |
| PH | Außenwand 38 | 4 | 73,6 | ja |
| PH | Trenn-/Kernwand 25 | 6 | 31,9 | ja |
| PH | tragende Innenwand 20 | 4 | 31,2 | ja |
| PH | nichttragend 11,5 | 9 | 52,0 | nein |

Tragende Achsen laut raumliste: x = 11 und x = 15 (Wohnungstrenn-/Kernwand, 25 cm, volle Tiefe) sowie x = 5,5 / 20,5 (TIW, 20 cm, v2: vorher 7,5 / 18,5) und x = 13 (y 0-2,5 Trennwand der Südtaschen, 25 cm); x-Richtung: y = 6,5 (volle Breite 0-26 m, TIW 20 cm bzw. Kernquerwand 25 cm) in EG, OG1, PH. Die Deckenfelder wurden **automatisch aus den als tragend markierten Wänden** gebildet (Rasterzellen, Stützlinie = Wandanteil ≥ 50 %, Randlinie mit Fensteranteil ≥ 60 % = Randunterzug/Sturzband „U“), nicht per Hand angelegt.

## 3 Lastannahmen

| Einwirkung | Wert [kN/m²] | Herleitung |
|---|---|---|
| Decke 28 cm + Deckenputz | 7,14 | 0,28 × 25 + 0,14 [A γ = 25 kN/m³] |
| Fußbodenaufbau GD (Wohnen/Technik) | 1,88 | aufbauten.json GD: Parkett 0,10, Heizestrich Zement 1,27, EPS-T Trittschalldämmung (s' <= 10 MN/m3) 0,00, EPS-W 20 Heizrohrdämmung 0,01, Ausgleichsschüttung gebunden 0,49 |
| Gründach FD (Warmdach) inkl. Reserve | 2,21 | aufbauten.json FD: Extensive Begrünung (Substrat, Vegetation) 1,40, Filtervlies + Drän-/Speicherschicht 0,30, Wurzelfeste Schutzlage 0,02, Abdichtung Bitumen 2-lagig, wurzelfest 0,09, Gefälledämmung EPS-W 25, mittlere Dicke 20 (14 bis 26, 2 % Gefälle) 0,04, Dampfsperre Bitumen 0,06; Substrat gesättigt 1,4 und Drän 0,3 [A], +0,3 Reserve (Attikakies/PV) [A] |
| Terrasse PH | 0,77 | Schichten nach raumliste v2 (Feinsteinzeug, Stelzlager 0,1 [A], Abdichtung, PIR 132 mm, Dampfsperre); aufbauten.json TD ist überholt |
| Fußboden auf Bodenplatte | 1,39 | aufbauten.json BP: Parkett, Heizestrich, Trittschall, Dämmung |
| Außenwand (Wandfläche) | 5,16 | aufbauten.json AW (Putz, WDVS 160, STB 200, Innenputz); statisch nur Tragschale 20 cm |
| Leichte Trennwände 11,5 cm | 1,5 je m² Wandfläche | [A]; je Feld aus der tatsächlichen Wandlage der darüberliegenden Geschossebene als Flächenlast (Σ Länge × Höhe × 1,5 / Feldfläche) |
| Nutzlast Wohnen / Treppe / Technik | 2,0 / 3,0 / 5,0 | EN 1991-1-1 Kat. A, Treppe, Technik [A]; ÖNORM B 1991-1-1 zu prüfen |
| Balkon / Dachterrasse | 4,0 | [A] |
| Schnee Gelände sk (PLATZHALTER) | 2,0 | aus ÖNORM B 1991-1-3 (Zone, Seehöhe ca. 480 m) zu entnehmen; Dach s = 0,8·sk = 1,60 |
| Schneeverwehung Terrasse PH | Mittel 3,17 | Methodik EN 1991-1-3 5.3.6: h = 3,78 m (OK Attika − Belag), μw = 1,72, Länge 7,56 m; am Wandfuß 3,44 [A] |
| Wind (PLATZHALTER) | q_p = 0,74 | vb,0 = 25 m/s, ce = 1,9 [A], Windzone/Geländekategorie zu prüfen |

Bemessungslasten je Zone (ULS 1,35 G + 1,5 Q, Terrasse: maßgebende Leitaktion Nutzlast/Schnee, ψ0 [A]):

| Zone | g_k | q_k | s_k | q_d [kN/m²] | q_qp [kN/m²] |
|---|---|---|---|---|---|
| wohnen | 9,02 | 2,0 | 0,00 | 15,17 | 9,62 |
| treppe | 8,14 | 3,0 | 0,00 | 15,48 | 9,04 |
| technik | 9,02 | 5,0 | 0,00 | 19,67 | 10,52 |
| schacht | 9,02 | 2,0 | 0,00 | 15,17 | 9,62 |
| terrasse | 7,90 | 4,0 | 3,17 | 19,63 | 9,10 |
| dach | 9,35 | 0,0 | 1,60 | 15,02 | 9,35 |

## 4 Tragsystem und Aussteifung

* Vertikal: Decke → Wandscheiben (AW-Tragschale 20 cm, TIW 20 cm, Kern/Trennwand 25 cm) → Bodenplatte 40 cm. Die tragenden Wände liegen in allen Geschossen übereinander; **einzige Ausnahme ist die PH-Südwand y = 2,2** (Lastversatz, Abschnitt 8).
* Horizontal: Wandscheiben in beiden Richtungen; Kern (Stiegenhaus + Lift + Kernquerwände) als Aussteifungskern. Starre Deckenscheiben (28 cm).

| Geschoss | Wände ∥ x: Σl / Σt·l | Wände ∥ y: Σl / Σt·l | Steifigkeitsmitte (x, y) | Massenmitte | Exzentrizität e_x / e_y |
|---|---|---|---|---|---|
| EG | 53,5 m / 11,20 m² | 64,9 m / 14,61 m² | 13,00 / 6,57 | 13,00 / 6,50 | 0,00 / 0,07 m |
| OG1 | 53,5 m / 11,20 m² | 64,9 m / 14,61 m² | 13,00 / 6,57 | 13,00 / 6,50 | 0,00 / 0,07 m |
| PH | 47,7 m / 9,84 m² | 42,8 m / 9,86 m² | 14,33 / 6,32 | 13,00 / 7,60 | 1,33 / -1,28 m |

(Wände ∥ y: aussteifend gegen Wind/Erdbeben in x-Richtung. Fenster/Türen ≥ 1,5 m aus den Wandscheiben abgezogen, kleinere Türen koppelt der Sturz.) EG/OG1 sind symmetrisch (e ≈ 0). Im **PH** liegt die Steifigkeitsmitte um ≈ 1,3 m versetzt (Westseite ohne Wand x = 5,5 für y < 9, Glasfront): Torsion berücksichtigen.

**Wind** (Platzhalter): F_y = 250 kN (lange Fassade), F_x = 125 kN; M_y = 1242 kNm. **Erdbeben** (Platzhalter agR = 1,0 m/s², S = 1,5, q = 1,5): T₁ = 0,27 s, S_d = 0,255 g, Gewicht W = 13781 kN → **F_b = 2985 kN** (EG/OG1/PH: 531/1084/1371 kN), M = 20516 kNm. Mittlere Wandschubspannung EG: τ_EQ = 0,27 (x) / 0,20 (y) N/mm² (Vergleich f_ctd,unbew. = 1,33 N/mm²); Wind nur 0,022 N/mm². Exzentrizität der Aufstandskraft 1,12 m < B/6 = 2,17 m (keine klaffende Fuge). **Erdbeben ist maßgebend und hängt vollständig vom Platzhalter ab.**

## 5 Decken – Spannfelder je Geschoss

Verfahren (alle [A]): Streifenmethode/Marcus-Näherung, Auflagerlinie = tragende Wand, d = 24,5 cm, C30/37, B500B; Feldmoment q·l²/8 | /11 | /14 je nach durchlaufenden Rändern, Stützmoment q·l²/10; Querkraft V_Ed mit 0,5/0,6 q·l ≤ V_Rd,c (alle Felder erfüllt); **l/d** nach EN 1992-1-1 (7.16) mit ρ = 0,5 % und K = 1,0/1,3/1,5 (zweiachsig: kürzere Spannweite); Durchbiegung (quasi-ständig) mit Kriechzahl 2,5 und Rissfaktor 1,8 als grobe Näherung. Ränder: W = tragende Wand, U = Randunterzug/Sturzband (Öffnungsanteil ≥ 60 %), N = keine Auflagerung (Prozent = Wandanteil bei Lücke).

### 5.1 Decke über EG (Boden OG1, Balkon-Kragplatten s. 9)
| Feld | Lage [m] | Tragart | l [m] | Ränder W E S N | q_d [kN/m²] | M Feld / Stütz [kNm/m] | As Feld / Stütz [cm²/m] | l/d vorh. / Grenze | w_qp [mm] |
|---|---|---|---|---|---|---|---|---|---|
| EG-F1 | x 0,0–5,5, y 0,0–6,5 | zweiachsig | 5,5 × 6,5 | W:U E:W S:U N:W | 15,2 | 27,6 / 30,3 | 3,7 / 2,9 | 22,4 / 26,7 | 3,2 (l/1746) |
| EG-F2 | x 5,5–11,0, y 0,0–6,5 | zweiachsig | 5,5 × 6,5 | W:W E:W S:U N:W | 16,5 | 23,6 / 33,1 | 3,7 / 3,2 | 22,4 / 30,8 | 2,5 (l/2163) |
| EG-F3 | x 11,0–13,0, y 0,0–2,5 | zweiachsig | 2,0 × 2,5 | W:W E:W S:W N:W | 15,2 | 3,1 / 4,3 | 3,7 / 0,4 | 8,2 / 30,8 | 0,0 (l/45574) |
| EG-F4 | x 13,0–15,0, y 0,0–2,5 | zweiachsig | 2,0 × 2,5 | W:W E:W S:W N:W | 15,2 | 3,1 / 4,3 | 3,7 / 0,4 | 8,2 / 30,8 | 0,0 (l/45574) |
| EG-F5 | x 15,0–20,5, y 0,0–6,5 | zweiachsig | 5,5 × 6,5 | W:W E:W S:U N:W | 16,5 | 23,6 / 33,1 | 3,7 / 3,2 | 22,4 / 30,8 | 2,5 (l/2163) |
| EG-F6 | x 20,5–26,0, y 0,0–6,5 | zweiachsig | 5,5 × 6,5 | W:W E:U S:U N:W | 15,2 | 27,6 / 30,3 | 3,7 / 2,9 | 22,4 / 26,7 | 3,2 (l/1746) |
| EG-F7 | x 11,0–13,0, y 2,5–6,5 | zweiachsig | 2,0 × 4,0 | W:W E:W S:W N:W | 19,7 | 5,3 / 7,4 | 3,7 / 0,7 | 8,2 / 30,8 | 0,1 (l/39034) |
| EG-F8 | x 13,0–15,0, y 2,5–4,0 | zweiachsig | 2,0 × 1,5 | W:W E:W S:W N:W | 15,2 | 1,9 / 2,6 | 3,7 / 0,2 | 6,1 / 30,8 | 0,0 (l/150000) |
| EG-F9 | x 13,0–15,0, y 4,0–6,5 | Aussparung | – | – | – | – | Liftschacht (keine Decke) | – | – |
| EG-F10 | x 0,0–5,5, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W E:W(80 %) S:W N:U | 16,5 | 30,1 / 33,1 | 3,7 / 3,2 | 22,4 / 26,7 | 3,5 (l/1581) |
| EG-F11 | x 5,5–11,0, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W(80 %) E:W S:W N:W | 17,7 | 25,3 / 35,4 | 3,7 / 3,4 | 22,4 / 30,8 | 2,8 (l/1998) |
| EG-F12 | x 11,0–15,0, y 6,5–13,0 | zweiachsig | 4,0 × 6,5 | W:W E:W S:W N:W | 15,5 | 15,5 / 21,7 | 3,7 / 2,1 | 16,3 / 30,8 | 0,9 (l/4318) |
| EG-F13 | x 15,0–20,5, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W E:W(80 %) S:W N:W | 17,7 | 25,3 / 35,4 | 3,7 / 3,4 | 22,4 / 30,8 | 2,8 (l/1998) |
| EG-F14 | x 20,5–26,0, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W(80 %) E:W S:W N:U | 16,5 | 30,1 / 33,1 | 3,7 / 3,2 | 22,4 / 26,7 | 3,5 (l/1581) |

### 5.2 Decke über OG1 (Boden Penthouse + Terrasse y 0–2,2)
| Feld | Lage [m] | Tragart | l [m] | Ränder W E S N | q_d [kN/m²] | M Feld / Stütz [kNm/m] | As Feld / Stütz [cm²/m] | l/d vorh. / Grenze | w_qp [mm] |
|---|---|---|---|---|---|---|---|---|---|
| OG1-F1 | x 0,0–5,5, y 0,0–6,5 | zweiachsig | 5,5 × 6,5 | W:U E:W S:U N:W | 16,7 | 30,3 / 33,4 | 3,7 / 3,2 | 22,4 / 26,7 | 3,1 (l/1778) |
| OG1-F2 | x 5,5–11,0, y 0,0–6,5 | zweiachsig | 5,5 × 6,5 | W:W E:W S:U N:W | 16,7 | 23,8 / 33,4 | 3,7 / 3,2 | 22,4 / 30,8 | 2,3 (l/2433) |
| OG1-F3 | x 11,0–13,0, y 0,0–2,5 | zweiachsig | 2,0 × 2,5 | W:W E:W S:W N:W | 19,6 | 4,0 / 5,6 | 3,7 / 0,5 | 8,2 / 30,8 | 0,0 (l/47272) |
| OG1-F4 | x 13,0–15,0, y 0,0–2,5 | zweiachsig | 2,0 × 2,5 | W:W E:W S:W N:W | 19,1 | 3,9 / 5,4 | 3,7 / 0,5 | 8,2 / 30,8 | 0,0 (l/47829) |
| OG1-F5 | x 15,0–20,5, y 0,0–6,5 | zweiachsig | 5,5 × 6,5 | W:W E:W S:U N:W | 17,4 | 24,8 / 34,7 | 3,7 / 3,3 | 22,4 / 30,8 | 2,4 (l/2309) |
| OG1-F6 | x 20,5–26,0, y 0,0–6,5 | zweiachsig | 5,5 × 6,5 | W:W E:U S:U N:W | 17,4 | 31,6 / 34,7 | 3,7 / 3,3 | 22,4 / 26,7 | 3,3 (l/1687) |
| OG1-F7 | x 11,0–13,0, y 2,5–6,5 | zweiachsig | 2,0 × 4,0 | W:W E:W S:W N:W | 19,7 | 5,3 / 7,4 | 3,7 / 0,7 | 8,2 / 30,8 | 0,1 (l/39034) |
| OG1-F8 | x 13,0–15,0, y 2,5–4,0 | zweiachsig | 2,0 × 1,5 | W:W E:W S:W N:W | 15,2 | 1,9 / 2,6 | 3,7 / 0,2 | 6,1 / 30,8 | 0,0 (l/150000) |
| OG1-F9 | x 13,0–15,0, y 4,0–6,5 | Aussparung | – | – | – | – | Liftschacht (keine Decke) | – | – |
| OG1-F10 | x 0,0–5,5, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W E:W(80 %) S:W N:U | 16,1 | 29,2 / 32,1 | 3,7 / 3,1 | 22,4 / 26,7 | 3,4 (l/1635) |
| OG1-F11 | x 5,5–11,0, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W(80 %) E:W S:W N:W | 16,7 | 23,8 / 33,4 | 3,7 / 3,2 | 22,4 / 30,8 | 2,6 (l/2139) |
| OG1-F12 | x 11,0–15,0, y 6,5–13,0 | zweiachsig | 4,0 × 6,5 | W:W E:W S:W N:W | 16,3 | 16,3 / 22,8 | 3,7 / 2,2 | 16,3 / 30,8 | 1,0 (l/3973) |
| OG1-F13 | x 15,0–20,5, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W E:W(80 %) S:W N:W | 17,7 | 25,3 / 35,4 | 3,7 / 3,4 | 22,4 / 30,8 | 2,8 (l/1998) |
| OG1-F14 | x 20,5–26,0, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W(80 %) E:W S:W N:U | 16,5 | 30,1 / 33,1 | 3,7 / 3,2 | 22,4 / 26,7 | 3,5 (l/1581) |

Terrassenstreifen: q_d 19,6 kN/m² gegenüber 15,2 kN/m² Wohnen (Schneeverwehung am Höhensprung); im Feld flächengewichtet gerechnet, Spitzenwert lokal höher (Zulagebewehrung am Rand y 0–2,2).

### 5.3 Dachdecke über PH
| Feld | Lage [m] | Tragart | l [m] | Ränder W E S N | q_d [kN/m²] | M Feld / Stütz [kNm/m] | As Feld / Stütz [cm²/m] | l/d vorh. / Grenze | w_qp [mm] |
|---|---|---|---|---|---|---|---|---|---|
| PH-F1 | x 0,0–11,0, y 2,2–6,5 | einachsig y | l = 4,3 (einachsig) | W:U E:W S:U N:W | 15,0 | 25,2 / 27,8 | 3,7 / 2,6 | 17,6 / 26,7 | 1,8 (l/2385) |
| PH-F2 | x 11,0–13,0, y 2,2–6,5 | einachsig x | l = 2,0 (einachsig) | W:W E:W S:W N:W | 15,0 | 4,3 / 6,0 | 3,7 / 0,6 | 8,2 / 30,8 | 0,1 (l/36604) |
| PH-F3 | x 13,0–15,0, y 2,2–4,0 | zweiachsig | 2,0 × 1,8 | W:W E:W S:W N:W | 15,0 | 2,7 / 2,9 | 3,7 / 0,3 | 7,3 / 26,7 | 0,0 (l/78050) |
| PH-F4 | x 15,0–26,0, y 2,2–6,5 | einachsig y | l = 4,3 (einachsig) | W:W E:U S:W N:W | 15,0 | 25,2 / 27,8 | 3,7 / 2,6 | 17,6 / 26,7 | 1,8 (l/2385) |
| PH-F5 | x 13,0–15,0, y 4,0–6,5 | zweiachsig | 2,0 × 2,5 | W:W E:W S:W N:W | 15,0 | 3,0 / 4,3 | 3,7 / 0,4 | 8,2 / 30,8 | 0,0 (l/74233) |
| PH-F6 | x 0,0–5,5, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:U E:W(61 %) S:W N:U | 15,0 | 27,3 / 30,0 | 3,7 / 2,9 | 22,4 / 26,7 | 3,1 (l/1796) |
| PH-F7 | x 5,5–11,0, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W(61 %) E:W S:W N:U | 15,0 | 21,5 / 30,0 | 3,7 / 2,9 | 22,4 / 30,8 | 2,2 (l/2458) |
| PH-F8 | x 11,0–15,0, y 6,5–13,0 | zweiachsig | 4,0 × 6,5 | W:W E:W S:W N:W | 15,0 | 15,0 / 21,0 | 3,7 / 2,0 | 16,3 / 30,8 | 1,0 (l/4174) |
| PH-F9 | x 15,0–20,5, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W E:W(80 %) S:W N:W | 15,0 | 21,5 / 30,0 | 3,7 / 2,9 | 22,4 / 30,8 | 2,2 (l/2458) |
| PH-F10 | x 20,5–26,0, y 6,5–13,0 | zweiachsig | 5,5 × 6,5 | W:W(80 %) E:W S:W N:U | 15,0 | 27,3 / 30,0 | 3,7 / 2,9 | 22,4 / 26,7 | 3,1 (l/1796) |

**Ergebnis:** Spannweiten 5,5 × 6,5 m (zweiachsig), 4,3 m (PH-Süd, einachsig in y), 4,0 × 6,5 m Kern. 28 cm reichen überall (l/d-Dicke ≤ 24 cm bei ρ = 0,5 %); Reserve ≈ 14 %. Bei höherer Nutzlast oder Trennwänden parallel zur Spannrichtung Einzelnachweis. Liftschacht = Deckenaussparung (EG/OG1). Installationsschacht (2,0 × 1,5 m) mit Schotts [A].

## 6 Wandnachweise (Auswahl, EG-Fuß, unbewehrt)

Summe Deckenreaktionen + Wandeigengewichte aller Geschosse an der ungünstigsten Stelle; N_Rd nach EN 1992-1-1 12.6.5 (Φ, α_cc,pl = 0,8, β = 0,85, e₀ = max(t/30; 2 cm)) [A].

| Wand | Typ | Achse | Stelle [m] | N_Ed [kN/m] | N_Rd [kN/m] | Φ | Ausnutzung |
|---|---|---|---|---|---|---|---|
| W-EG-06 | TIW | y=6,5 (0,0–11,0) | 5,50 | 315 | 1947 | 0,61 | 16 % |
| W-EG-07 | TIW | y=6,5 (15,0–26,0) | 20,50 | 319 | 1947 | 0,61 | 16 % |
| W-EG-19 | WTW/KW | x=11 (0,0–13,0) | 6,50 | 416 | 2859 | 0,71 | 15 % |
| W-EG-15 | TIW | x=5,5 (7,8–13,0) | 9,36 | 273 | 1947 | 0,61 | 14 % |
| W-EG-26 | TIW | x=20,5 (7,8–13,0) | 8,32 | 276 | 1947 | 0,61 | 14 % |
| W-EG-21 | WTW/KW | x=15 (0,0–13,0) | 6,50 | 371 | 2859 | 0,71 | 13 % |

Außenwand-Pfeiler (Tragschale 20 cm, Lasteinzug mit halber Öffnungsbreite, höchstbelastete):

| Gesch. | Wand | Pfeiler x/y [m] | Breite [m] | Einzug [m] | N_Ed [kN] | N_Rd [kN] | Ausnutzung | Hinweis |
|---|---|---|---|---|---|---|---|---|
| EG | W-EG-28 | 0,00–0,40 | 0,40 | 3,15 | 309 | 633 | 49 % | Breite < 4t: als Stütze bewehren |
| EG | W-EG-12 | 0,00–0,40 | 0,40 | 3,15 | 305 | 633 | 48 % | Breite < 4t: als Stütze bewehren |
| EG | W-EG-11 | 10,60–11,40 | 0,80 | 2,85 | 376 | 1266 | 30 % |  |
| OG1 | W-OG1-28 | 0,00–0,40 | 0,40 | 3,15 | 161 | 627 | 26 % | Breite < 4t: als Stütze bewehren |
| EG | W-EG-01 | 22,50–23,00 | 0,50 | 2,60 | 195 | 791 | 25 % | Breite < 4t: als Stütze bewehren |
| OG1 | W-OG1-12 | 0,00–0,40 | 0,40 | 3,15 | 157 | 627 | 25 % | Breite < 4t: als Stütze bewehren |

## 7 Öffnungen in tragenden Wänden (Türen, Fenster)

Türhöhe 2,10 m ab OKFF [A] (nicht in raumliste) → Sturz über Türen = Wand 0,52 m (EG) bzw. 0,72 m + Decke 0,28 m, Auflager 0,2 m je Seite; Sturz monolithisch mit Wand und Decke (wandartiger Träger, z ≤ 0,6 l). Insgesamt **90 Öffnungen** in tragenden Wänden berechnet (alle in `tragwerk.json`), davon 30 Türen/Öffnungen.

**Türen/Durchgänge:** alle 29 Türen (0,8–1,2 m, inkl. Wohnungstüren, Lifttüren, Haustür) mit Sturz As ≤ 0,7 cm² und Querkraft < V_Rd,c: **konstruktive Sturzbewehrung genügt**. Ausnahme:

| Öffnung | Gesch. | Wand | b [m] | h Sturz+Decke [m] | w_Ed [kN/m] | M_Ed [kNm] | V_Ed [kN] | V_Rd,c [kN] | As [cm²] | Bügel [cm²/m] |
|---|---|---|---|---|---|---|---|---|---|---|
| T-PH-06 | PH | W-PH-03 (y=6,5) | 2,4 | 0,80 | 64 | 63 | 90 | 54 | 2,1 | 3,1 |

→ PH-Öffnung 2,4 m (Wohnen/Küche, Wand y = 6,5, x 3,0–5,4): Sturz 20/80 cm (Wand + Decke) mit Bügeln; Lastsammlung aus Dachfeldern F1/F6. Raumliste-Annahme „Sturz/Unterzug vom Statiker zu bestätigen“ ist damit **grundsätzlich machbar**.

**Fenster/Eckverglasungen in der 20-cm-Tragschale (Sturz 0,50 m + Decke, kritische):**

| Öffnung | Gesch. | Wand | b [m] | h Sturz+Decke [m] | w_Ed [kN/m] | M_Ed [kNm] | V_Ed [kN] | V_Rd,c [kN] | As [cm²] | Bügel [cm²/m] |
|---|---|---|---|---|---|---|---|---|---|---|
| F-OG1-14 | OG1 | W-OG1-28 (x=26) | 5,5 | 0,50 | 35 | 152 | 103 | 55 | 8,6 | 5,9 |
| F-OG1-04 | OG1 | W-OG1-12 (x=0) | 5,5 | 0,50 | 34 | 146 | 99 | 54 | 8,3 | 5,6 |
| F-EG-04 | EG | W-EG-12 (x=0) | 5,5 | 0,50 | 31 | 135 | 91 | 53 | 7,7 | 5,2 |
| F-EG-14 | EG | W-EG-28 (x=26) | 5,5 | 0,50 | 31 | 135 | 91 | 53 | 7,7 | 5,2 |
| F-PH-03 | PH | W-PH-01 (y=2,2) | 5,6 | 0,70 | 37 | 167 | 111 | 60 | 6,6 | 4,4 |
| F-EG-08 | EG | W-EG-12 (x=0) | 3,0 | 0,50 | 34 | 48 | 57 | 38 | 2,7 | 3,2 |
| F-EG-18 | EG | W-EG-28 (x=26) | 3,0 | 0,50 | 34 | 48 | 57 | 38 | 2,7 | 3,2 |
| F-OG1-08 | OG1 | W-OG1-12 (x=0) | 3,0 | 0,50 | 33 | 47 | 55 | 37 | 2,7 | 3,1 |
| F-OG1-18 | OG1 | W-OG1-28 (x=26) | 3,0 | 0,50 | 34 | 48 | 57 | 38 | 2,7 | 3,2 |
| F-PH-11 | PH | W-PH-01 (y=2,2) | 2,8 | 0,50 | 36 | 46 | 57 | 37 | 2,6 | 3,2 |

Insgesamt 37 Fenster/Fenstertüren mit Sturzbemessung (b ≥ 2,0 m, As > 3 cm² oder V_Ed > V_Rd,c); Schub ohne Bügel bei Eckverglasung (5,5 m) und Fenstern ab ca. 2,8 m nicht erfüllt → **Bügelsturz/Randunterzug im Deckenrand** vorsehen (Plan: violett). Für die Glasfront PH siehe Abschnitt 8.

**Schmale Wandpfeiler (< 0,5 m) an Wandecken** (neben Lift-/Wohnungstüren): EG W-EG-08 0,30 m, OG1 W-OG1-08 0,30 m, PH W-PH-05 0,30 m, PH W-PH-13 0,15 m – an Wandkreuzung, daher als Wandecke konstruktiv bewehren.

## 8 Lastversatz, Auflagerlücken, Überzug, Wandträger

**Lastversatz (automatisch aus raumliste):** PH W-PH-01 (AW) y = 2,2, x 0,0–26,0 – alle anderen tragenden Wände liegen deckungsgleich übereinander (x = 5,5/20,5 in PH ab y = 9 auf OG1-Wand ab y = 7,8).

**PH-Südfront West (Glasfront, 0,4–10,4 m offen):** PH Dachrand y=2,2, x 0 bis 11 (Glasfront). Randüberzug im Attikaquerschnitt 25/78 cm (0,25 × [0,28 Decke + 0,50 Attika]), l = 10,8 m (Auflager Eckpfeiler x ≈ 0,2 und Kernwand x = 11): w_Ed = 38,5 kN/m, **M_Ed = 562 kNm, V_Ed = 208 kN** (V_Rd,c 106 kN → Bügel ≈ 7,4 cm²/m, V_Rd,max 727 kN ok), As ≈ 19,9 cm². l/d = 15,0 (Grenze 46,9), aber Durchbiegungsnäherung w_qp ≈ 44,8 mm = **l/241** (> l/250 nicht erfüllt, grenzwertig) → Überhöhung oder b/h 30/85 bzw. **Variante Stützen** in den Fassadenpfeilern x ≈ 2,0/8,0 (Spannweiten 1,8/6,0/3,0 m): M_Ed ≈ 111 kNm, Punktlasten R = 165/191 kN auf die Terrassendecke (Durchstanzen v_Ed ≈ 0,19 N/mm², Verstärkung, Wärmebrücke). Entscheidung Statiker/Planung (Glasfront-Durchbiegungsgrenze Hersteller).

**PH-Südwand Ost auf der Decke über OG1:** Decke über OG1, y=2,2, x 15 bis 26: Last der PH-Südwand (Lastversatz), Auflager OG1-Wände x=15/20,5/26. Wandscheibe (Wand 2,62 m + Decke, Fensteröffnungen F-PH-11/13/14) auf den OG1-Wänden x = 15 / 20,5 / 26; mindestens Wandträger 20/118 cm (Brüstung + Decke): w_Ed = 50,8 kN/m, M_Stütz = 192 kNm, M_Feld = 107 kNm, **V_Ed = 174 kN > V_Rd,c = 73 kN** (Bügel ≈ 3,9 cm²/m); As 4,3/2,4 cm² gering (Scheibenwirkung günstiger). Das Fenster F-PH-13 (x 19,3–20,7) liegt **über dem Auflager x = 20,5** → Stabwerkmodell. Im Kernbereich (x 11–15, y = 2,2) liegt die Wand 0,3 m neben der OG1-Kernwand y = 2,5 und spannt 2 m zwischen den Wänden x = 11/13/15 (geringe Last, Wandscheibe).

**Auflagerlücken** (Wand fehlt, Randstreifen b = 0,6 m, deckengleich, Last beider Felder):

| Gesch. | Achse | Lücke [m] | R_Ed [kN/m] | M_Ed [kNm] | V_Ed [kN] | As [cm²] | V_Rd,c (b=0,6) [kN] |
|---|---|---|---|---|---|---|---|
| EG | x=5,5 | 6,5–7,8 (1,3) | 75 | 27 | 64 | 2,8 | 74 |
| EG | x=20,5 | 6,5–7,8 (1,3) | 75 | 27 | 64 | 2,8 | 74 |
| OG1 | x=5,5 | 6,5–7,8 (1,3) | 71 | 26 | 61 | 2,7 | 74 |
| OG1 | x=20,5 | 6,5–7,8 (1,3) | 75 | 27 | 64 | 2,8 | 74 |
| PH | x=5,5 | 6,5–9,0 (2,5) | 66 | 69 | 95 | 7,2 | 82 |
| PH | x=20,5 | 6,5–7,8 (1,3) | 66 | 24 | 56 | 2,5 | 74 |

EG/OG1: Flurlücken 1,3 m (Querkraft ≈ V_Rd,c → Zulagebügel). **PH-Küche (x = 5,5, y 6,5–9, 2,5 m) V_Ed > V_Rd,c: Planung sollte die Wand x = 5,5 im PH bis y = 6,5 verlängern oder die NIW y = 9/Küche konstruktiv anpassen.**

## 9 Balkone OG1 (auskragend) – Isokorb, Rückverankerung

Kragplatte 20 cm, OK +2,90 (= OKRD OG1), Ausladung 2,2 m, Breite 11 m (2 Stück), Anschluss thermisch getrennt Isokorb Typ K *[A]* an der Wandachse y = 0 (Deckenrand der Decke über EG):

| Größe | Wert |
|---|---|
| Lasten | g_k 5,70 (Platte 5,0 + Belag/Aufbau 0,7 [A]), q_k 4,0, Schnee 1,60, Geländer 0,5 kN/m + Holm 0,5 kN/m [A]; q_d = 14,89 kN/m² |
| Einspannmoment / Querkraft (je m) | **m_Ed = 38,3 kNm/m, v_Ed = 33,4 kN/m** (Hersteller-Tabelle Isokorb K: m_Rd, v_Rd zu prüfen) |
| Zugkraft Isokorb-Stäbe | Z ≈ 273 kN/m (Hebelarm 0,14 m [A]) |
| Biegebewehrung Kragplatte (oben) | As ≈ 5,4 cm²/m |
| l/d Kragarm | 12,9 vorh. / 14,4 Grenze (K = 0,4) |
| Durchbiegung Kragende (quasi-ständig, Näherung) | 5,8 mm = l/380, **ohne** Verdrehung im Isokorb (Hersteller, ggf. Überhöhung) |
| Rückverankerung / Kippen (EQU) | Kippmoment 30,4 kNm/m (γ 1,1/1,5) gegen Rückhaltemoment aus dem 6,5 m tiefen Deckenfeld 171,5 kNm/m (γ 0,9) → Sicherheit 5,6; Zugstäbe in der 28-cm-Decke zu verankern (Verbundlänge im Feld y 0–6,5 vorhanden), Anschlussbewehrung der Decke (Stützmoment) mit dem Balkonmoment überlagern |
| Offen | Dehnfugenabstand (11 m Plattenbreite), Isokorb-Typ/Brandschutz, Geländerverankerung, ψ-Wert (Energieausweis), Entwässerung/Gefälle im Belag, Randüberhöhung |

Die Terrassen im EG (B-EG-1/-2) liegen auf Gelände (Belag −0,03) und sind nicht tragend.

## 10 Penthouse: Terrassendecke, Öffnungen, Schneeverwehung

* Terrasse PH 26 × 2,2 m auf der Decke über OG1 (OKRD +6,00, kein Deckenversprung, Belag-OK +6,168): ständige Last 0,77 kN/m² (leicht), **Nutzlast 4,0 + Schnee-Verwehung** am 3,8 m hohen Höhensprung (Mittel 3,17, Wandfuß 3,44 kN/m² mit sk-Platzhalter) → q_d = 19,6 kN/m². Entwässerungsrinne vor den Türen: Deckenrand/Schwelle, Abdichtungsanschluss (ÖNORM B 7220 zu prüfen).
* PH-Öffnung 2,4 m (T-PH-06) und Glasfront: Abschnitt 7/8. PH-Dachdecke spannt in y (Süd 4,3 m) bzw. zweiachsig 5,5 × 6,5 m; keine Unterzüge außer Randüberzug.
* PH-Wände x = 5,5/20,5 (y ≥ 9 bzw. ≥ 7,8) stehen auf den OG1-Wänden (kein Versatz).

## 11 Kern, Liftschacht, Treppe, Liftüberfahrt

* **Liftschacht:** Achsen 2,0 × 2,5 m, Wände 25 cm Stahlbeton → lichte **1,75 × 2,25 m** (Soll 1,75 × 2,25 m erfüllt). Schachtwände durchgehend von der Bodenplatte bis über das Dach; Lifttür 1,0 m in der Wand y = 6,5 (Pfeiler 0,3 m an der Wandecke).
* **Liftgrube** -1,50 m unter OKFF EG [A]: Grubenboden WU-Platte 40 cm, UK -1,90 m, d. h. 1,34 m unter der Plattenunterkante der Bodenplatte (−0,56): lokale Vertiefung, weiße Wanne, Grubenwände 25 cm. Pufferlasten Hersteller.
* **Liftüberfahrt über Dach:** Überfahrt 3,6 m ab OKFF PH [A] + Schachtdecke 20 cm → **Schachtkopf OK +10,00 m = 0,90 m über Dach-OKRD (+9,10), 0,55 m über OK Substrat, 0,05 m über OK Attika** (Raumliste/Prüfbericht B7: 0,6–1,0 m). Schachtwand-Höhe im PH 3,80 m (Dachdecke aussteifend); Anschluss Abdichtung/Attika und Gebäudehöhe klären; Lieferantendaten (Schienen-, Pufferlasten, Fangvorrichtung) fehlen.
* **Treppe** (Läufe nicht in raumliste, [A]): 18 Steigungen à 17,2 cm, Auftritt 28 cm, Läufe d = 20 cm: q_d 16,6 kN/m², M_Ed 20,4 kNm/m, As 2,9 cm²/m; Podeste in der 28-cm-Decke, schallentkoppelt gelagert (Tronsole). Deckenaussparung für Treppenläufe/Treppenauge festlegen.

## 12 Gründung

* **Plattengründung** WU-Stahlbeton 40 cm (OKRD -0,16, UK -0,56), Abmessung 27,4 × 14,4 m (Überstand 0,5 m [A]), Fläche 394 m²; darunter XPS 14 cm, Magerbeton 10 cm, Kies 20 cm (UK −1,00).
* **Frostschürze** (Randverdickung) bis -1,00 m (Frosttiefe 1,00 m [A], örtlich zu klären), 0,44 m unter der Plattenunterkante; durchbricht die XPS-Ebene (Wärmebrücke/ψ-Wert, Schürze seitlich dämmen).
* **Lasten:** G_k ≈ 20434 kN (inkl. Platte), Q_k (Nutzlast + 0,5 Schnee) ≈ 2051 kN → σ_k ≈ **57 kN/m²**, σ_d ≈ 78 kN/m² gegen Platzhalter σ_R,d = 250 kN/m² (Ausnutzung 31 %); Setzung grobe Größenordnung 13–34 mm (Es 50–20 MN/m² [A]) – **Baugrundgutachten, Grundwasser (Glantal), Radon**.
* **Bodenplatte als umgekehrte Decke** zwischen Wandlinien (5,5 m): p_net = 59,5 kN/m² → M_Ed ≈ 150 kNm/m, As ≈ 10,6 cm²/m (unten/oben), V_Ed 164 kN/m ≈ V_Rd,c 153 kN/m (konservativ, Statiker: Bettungsmodulverfahren, Fugenplan WU).
* **Auftrieb (Szenarien Grundwasser rel. OKFF EG [A]):**

| GW-Stand [m] | Wasserhöhe über UK Platte [m] | Auftrieb Platte [kN/m²] | Stabilisierung Gebäude [kN/m²] | Wasserhöhe über UK Grube [m] | Auftrieb Grube [kN/m²] | Stabilisierung Grube [kN/m²] | Ergebnis |
|---|---|---|---|---|---|---|---|
| -0,5 | 0,06 | 0,7 | 46,7 | 1,40 | 15,4 | 9,9 | Platte ok; **Grube nicht ok** |
| -1,0 | 0,00 | 0,0 | 46,7 | 0,90 | 9,9 | 9,9 | Platte ok; Grube ok |
| -2,0 | 0,00 | 0,0 | 46,7 | 0,00 | 0,0 | 9,9 | Platte ok; Grube ok |

## 13 Annahmenliste

* **A01 Allgemein:** Vorbemessung/Entwurf, keine Statik im rechtlichen Sinn; Tragwerksplanung, Nachweise und Haftung beim Ziviltechniker/Statiker. Normwerte (ÖNORM B 1990/1991/1992/1998) nicht am Normtext geprüft: Eurocode-Methodik mit Platzhaltern, "zu prüfen".
* **A02 Baustoffe:** Stahlbeton C30/37 (fck 30, fcd 17,0 N/mm²), B500B, γ = 25 kN/m³; WU-Beton Bodenplatte/Grube; XC1 innen, XC4/XF1 außen [A].
* **A03 Wände:** Außenwand 38 cm: nur die 20-cm-Stahlbeton-Tragschale wird angesetzt (WDVS 18 cm nicht tragend); Wandtypen/Dicken/tragend-Flag exakt aus raumliste.json (AW 38, WTW/KW 25, TIW 20, NIW 11,5 nicht tragend).
* **A04 Decke:** Geschossdecke 28 cm (raumliste/HOEHEN.md), wandgestützte Flachdecke ohne Unterzüge; d = h − 3,5 cm; Spannweite = Achsabstand; Kriechzahl φ = 2,5, Rissfaktor 1,8 für Durchbiegungsnäherung [A].
* **A05 Decken-Statik:** Zweiachsige Felder nach Streifenmethode (Marcus-Näherung, ohne Drillsteifigkeit), Feldmoment q·l²/8 | /11 | /14 (0 | 1 | 2 durchlaufende Ränder), Stützmoment q·l²/10, Auflagerreaktion 0,5 | 0,6 q·l; Lagerlinie = Wand mit ≥ 50 % Wandanteil, Randlinie mit ≥ 60 % Fensteranteil = Randunterzug/Sturzband [A].
* **A06 Öffnungen:** Türhöhe 2,10 m ab OKFF [A] (nicht in raumliste), Fensterhöhen/Brüstungen aus raumliste; Sturz = Wand über Öffnung + Decke 28 cm (monolithisch), Auflager 0,2 m je Seite; Türen < 1,5 m koppeln Wandscheiben (nicht abgezogen).
* **A07 Ständige Lasten:** Aufbauten aus aufbauten.json (GD 1,88 kN/m², BP 1,39, Gründach FD 1,91 + 0,3 Reserve [A], gesättigtes Substrat 1,4 und Drän 0,3 [A]); Terrasse PH nach raumliste v2 (0,77 kN/m²; aufbauten.json TD ist überholt); Deckenputz 0,14; leichte Trennwände 1,5 kN/m² Wandfläche [A], als Flächenlast je Feld aus der tatsächlichen Wandlage gerechnet.
* **A08 Nutzlasten:** Wohnen 2,0, Treppe/Podest 3,0, Technik 5,0 [A, Aufstellung zu klären], Balkon/Dachterrasse 4,0, Dach Kat. H 0,4 (nicht mit Schnee kombiniert) kN/m²; ψ0 = 0,7 / Schnee 0,5, ψ2 = 0,3 [A], ÖNORM B 1991-1-1 zu prüfen.
* **A09 Schnee:** PLATZHALTER sk = 2,0 kN/m² (Gelände, Seehöhe ca. 480 m): echter Wert aus ÖNORM B 1991-1-3 / Schneelastzone zu entnehmen; μ1 = 0,8; Verwehung am PH-Höhensprung nach EN-1991-1-3-Methodik: μw = 1,72 (h = 3,78 m), mittlere Terrassenlast 3,17 kN/m².
* **A10 Wind:** PLATZHALTER vb,0 = 25 m/s, ce = 1,9 (Gelände/Höhe), cpe,Σ = 1,3: Windzone/Geländekategorie nach ÖNORM B 1991-1-4 zu prüfen.
* **A11 Erdbeben:** PLATZHALTER agR = 1,0 m/s² für St. Veit an der Glan (Erdbebenzone/Baugrundklasse nach ÖNORM B 1998-1 zu entnehmen), S = 1,5, q = 1,5, γI = 1,0; Ersatzkraftverfahren, T1 = 0,05·H^0,75, λ = 0,85.
* **A12 Baugrund:** Gelände = OKFF EG (HOEHEN.md-Annahme); Sohlwiderstand-Platzhalter 250 kN/m², Es = 20–50 MN/m²; Frosttiefe 1,00 m; Grundwasserszenarien -0,5, -1,0, -2,0 m rel. OKFF EG - Baugrundgutachten zwingend (Glantal).
* **A13 Gründung:** Plattengründung WU-Stahlbeton 40 cm (OKRD -0,16), Überstand 0,5 m über AW-Außenkante, Frostschürze bis -1,00 m; Liftgrube UK -1,90 m (Grubenboden OK −1,50 + 40 cm WU-Platte).
* **A14 Balkon:** Kragplatte 20 cm, Ausladung 2,2 m, Isokorb Typ K (Hersteller offen), Belag 0,7 kN/m², Geländer 0,5 kN/m, Holmlast 0,5 kN/m [A]; Zugkraft Isokorb mit Hebelarm 0,14 m [A].
* **A15 Lift:** Schachtlichte 1,75 × 2,25 m (aus Wandachsen und 25-cm-Wänden), Überfahrt 3,6 m ab OKFF PH + Schachtdecke 20 cm [A, Hersteller]; Liftlasten (Schienen, Puffer, Fangvorrichtung) nicht angesetzt.
* **A16 Treppe:** Läufe/Podeste nicht in raumliste.json; zweiläufig gegenläufig, 18 Steigungen, d = 20 cm [A].
* **A17 Wandnachweis:** Unbewehrte Wand nach EN 1992-1-1 12.6.5 (αcc,pl = 0,8), β = 0,85, e0 = max(t/30; 2 cm); Pfeiler < 4t als Stütze zu bewehren.

## 14 Offene Punkte

Siehe **`fragen_an_statiker.md`** (19 Fragen, davon 7 kritisch). Nicht bearbeitet: Bewehrungsführung/Pläne, Brand-/Schallschutznachweise, Fundamentplan mit Setzungsberechnung, Lift-/Haustechnik-Lasten, Bauzustände.
