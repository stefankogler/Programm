#!/usr/bin/env python3
"""Schreibt tragwerk.md aus den Rechenwerten von gen_tragwerk.py (nur nach tragwerk/)."""
import io, contextlib, os
with contextlib.redirect_stdout(io.StringIO()):
    import gen_tragwerk as g
R = g.R
def n(v, d=1): return f'{v:.{d}f}'.replace('.', ',')
F = g.FELDER
def frow(d):
    l2 = f' × {n(d["spannweite2_m"])}' if d['spannweite2_m'] else ''
    return (f'| {d["name"]} | {"zweiachsig" if d["richtung"]=="xy" else "einachsig "+d["richtung"]} | {n(d["spannweite_m"])}{l2} | '
            f'{n(d["ld_grenz"])} | {n(d["h_erf_einachsig_m"]*100,0)} | {n(d["w_qp_mm"])} (l/{d["l_durch_w"]}) |')
felder = [F['EG'][0], F['EG'][1], F['EG'][2], F['EG'][6]] + F['PH']
tab_felder = '\n'.join(frow(d) for d in felder)
A = g.AUS
q_terr_s = 1.35*(g.L['g_decke']+g.L['g2_dach'])+1.5*g.s_wand
wp = g.wall_samples
tab_wand = '\n'.join(f'| {w["wand"]} | {n(w["N_Ed_kN_m"],0)} | {n(w["N_Rd_kN_m"],0)} | {n(w["phi"],2)} | {n(w["ausn"]*100,0)} % |' for w in wp)
OPEN_PH = [o for o in g.OPEN['PH'] if o[2]-o[1] > 2.5]
md = f"""# Tragwerkskonzept – Vorbemessung (ENTWURF)

> **Wichtiger Hinweis:** Dieses Dokument ist eine **Vorbemessung / ein Tragwerkskonzept im Entwurfsstadium** und **keine Statik im rechtlichen Sinn**. Alle Zahlen sind **Annahmen** (mit *[A]* gekennzeichnet), nach Eurocode-Prinzipien überschlägig gerechnet (`gen_tragwerk.py`, reproduzierbar) und **durch einen Ziviltechniker / Statiker (Tragwerksplaner) zu prüfen, zu bemessen und zu verantworten**. Normwerte nationaler Festlegungen (ÖNORM B 199x/B 1998-1) wurden nicht am Normtext verifiziert. Der Entwurf basiert auf den freigegebenen Grundrissen; `geruest.json` und `gen2.py` wurden **nicht** verändert.

Projekt: Mehrparteienhaus St. Veit an der Glan (Kärnten), Seehöhe ca. 480 m *[A]*. Stand: 2026-11-29.

## 1 Eingangsdaten (aus `geruest.json` / `gen2.py`)

| Größe | Wert |
|---|---|
| Baukörper | {n(g.BW)} × {n(g.BD)} m, 3 Geschosse (EG, 1.OG, Penthouse), Flachdach |
| Geschosshöhe | {n(g.H)} m (Rohbau OK–OK), lichte Höhe ca. 2,6 m nach Aufbau |
| Außenwand (gesamt) | {n(g.T_AW,2)} m |
| Decke | {n(g.T_DECKE,2)} m |
| Penthouse | Rücksprung Süd {n(g.PHS)} m, Terrasse auf Dach 1.OG; BGF PH 280,8 m² |
| Kern / Stiegenhaus | x 11–15, y 0–13 (mittig, durchgehend), Technik/Müll – Lift/Windfang – Stiegenhaus |
| Wohnungen | EG: Whg 1 (West) / Whg 2 (Ost); 1.OG: Whg 3 / Whg 4 (spiegelsymmetrisch um den Kern); PH: Penthouse (West- und Ostteil) |

Koordinaten lokal in m: x West→Ost, y Süd→Nord, Haus-Südwest = 0/0.

## 2 Bauweise

* **Stahlbeton-Massivbau** in Scheibenbauweise: tragende Außenwände, Wohnungstrennwände, tragende Innenwände und **Stahlbeton-Kern** (Stiegenhaus, Liftschacht); **wandgestützte Flachdecken** (Stahlbetonplatten, vierseitig oder zweiseitig gelagert), **keine Unterzüge** im Regelfall (nur Überzug über der PH-Glasfront).
* Baustoffe *[A]*: Beton C30/37 (Wände/Decken, XC1 innen, XC4/XF1 außen), Bodenplatte C30/37 XC2 (wasserundurchlässig/„weiße Wanne“ falls Grundwasser, s. 8), Betonstahl B500B. fcd = {n(g.fcd)} N/mm², fyd = {n(g.fyd,0)} N/mm².
* **Außenwand 0,38 m [A]:** 20 cm Stahlbeton-Tragschale + 18 cm WDVS/Putz (U ≈ 0,17 W/m²K). Statisch angesetzt wird nur die Tragschale (20 cm). Die geplanten 38 cm bleiben so unverändert gültig.
* **Wohnungstrennwände** (x = 11 und x = 15) und Kernwände: 25 cm Stahlbeton *[A]* (Schallschutz Wohnungstrennwand, OIB-RL 5; tragend und aussteifend).
* **Tragende Innenwände** 20 cm: x = 7,5 (und spiegelbildlich x = 18,5) über die gesamte Haustiefe, y = 7,5 (x 0–7,5 bzw. 18,5–26) zur vierseitigen Lagerung des Wohnbereichs. Alle übrigen Innenwände nichttragend (Trockenbau/Ziegel 11,5 cm, siehe wandtypen.md).
* Brandschutz (OIB-RL 2, Gebäudeklasse im Zuge der Planung festlegen, voraussichtlich GK 4): Stahlbeton 20–25 cm erfüllt R 60/R 90 im Regelfall; Bewehrungsachsabstände prüfen.

## 3 Lastannahmen (Eurocode 1 / ÖNORM B 1991)

| Einwirkung | Wert | Quelle / Annahme |
|---|---|---|
| Eigengewicht Decke 28 cm | 0,28 × 25 = **{n(g.L['g_decke'])} kN/m²** | EN 1991-1-1, Wichte Stahlbeton 25 kN/m³ |
| Ausbau Wohnen g₂ | Estrich/Belag/Trittschall 1,8 + Trennwandzuschlag 1,2 + Installation 0,2 = **{n(g.L['g2_wohn'])} kN/m²** | *[A]*, Trennwandzuschlag EN 1991-1-1 6.3.1.2(8) für Wände ≤ 2 kN/m Wandlänge |
| Ständige Last Wohndecke g | **{n(g.L['g_wohn'])} kN/m²** | Summe |
| Dachaufbau/Terrassenaufbau g₂ | **{n(g.L['g2_dach'])} kN/m²** (Gefälledämmung, Abdichtung, Kies/extensives Gründach bzw. Plattenbelag) | *[A]* |
| Nutzlast Kat. A (Wohnen) | **{n(g.L['q_wohn'])} kN/m²** | EN 1991-1-1 Tab. 6.2 / ÖNORM B 1991-1-1 *(nationalen Wert prüfen)* |
| Treppen/Podeste Kat. A | {n(g.L['q_treppe'])} kN/m² | dto. |
| Dachterrasse (wie Balkon) | {n(g.L['q_terrasse'])} kN/m² | dto. *[A]* |
| Nicht begehbares Dach Kat. H | {n(g.L['q_dachH'])} kN/m² | dto. (nicht mit Schnee kombiniert) |
| Schneelast sₖ | **{n(g.sk)} kN/m²** *[A]* | EN 1991-1-3 / ÖNORM B 1991-1-3, Anhang C (Alpen): sₖ = (0,642·Z+0,009)·(1+(A/728)²), A = 480 m: Z=2 → {n(R['sk_Z2'],2)}, Z=3 → {n(R['sk_Z3'],2)} kN/m². **Schneelastzone Z aus ÖNORM-Karte für St. Veit prüfen**; gewählt 2,0 (Reserve zu Z=2). |
| Schnee Flachdach | s = 0,8·sₖ = **{n(g.s_dach)} kN/m²** | μ₁ = 0,8, Cₑ = Cₜ = 1,0 |
| Schneeverwehung Terrasse | μw = min((b₁+b₂)/2h; γh/sₖ) = **{n(g.mu_w)}** → s = {n(g.s_wand)} kN/m² am Wandfuß (PH-Südwand, h = 3,0 m, γ = 2 kN/m³), linear auf {n(g.s_terr_ende)} kN/m² an der Terrassenkante (lₛ = 5 m) | EN 1991-1-3, 5.3.6. **Terrassendecke wird dadurch bemessungsrelevant** |
| Basis-Staudruck | q_b = ½·ρ·v_b² = ½·1,25·25² = **{n(g.qb,2)} kN/m²** *[A]* (v_b,0 = 25 m/s) | EN 1991-1-4 / ÖNORM B 1991-1-4 (Karte prüfen) |
| Spitzengeschwindigkeitsdruck | q_p(z≈9,6 m) = cₑ·q_b = 1,9·{n(g.qb,2)} = **{n(g.qp,2)} kN/m²** *[A]* (Geländekategorie III) | dto. |
| Windresultierende | (c_pe,D+c_pe,E) = 0,8+0,5 = 1,3: quer zur Längsseite **{n(R['F_wind_y'],0)} kN**, quer zum Giebel **{n(R['F_wind_x'],0)} kN** | Gesamtkraft = 1,3·q_p·B·h, h = {n(g.hg)} m |
| Sicherheitsbeiwerte | γG = 1,35, γQ = 1,5 | EN 1990 |

Bemessungslasten (Rechenweg): Wohndecke q_Ed = 1,35·{n(g.L['g_wohn'])} + 1,5·{n(g.L['q_wohn'])} = **{n(R['q_d_wohn'],2)} kN/m²**; Dach PH q_Ed = 1,35·{n(g.L['g_dach'])} + 1,5·{n(g.s_dach)} (Schnee) = **{n(R['q_d_dach'],2)} kN/m²**; Terrassendecke (Nutzlast 4,0) = {n(R['q_d_terr'],2)} kN/m², mit Schneeverwehung am Wandfuß {n(q_terr_s,1)} kN/m² (+{n((q_terr_s/R['q_d_wohn']-1)*100,0)} % gegenüber Wohndecke). Quasi-ständig für Durchbiegung: g + 0,3·q = **{n(R['q_qp'],1)} kN/m²**.

## 4 Vorbemessung Decke

**Spannweiten aus dem Grundriss** (Achsmaße, l_eff ≈ c/c): Die Wände x = 7,5 / x = 11 / x = 15 und y = 7,5 spannen die Felder auf:

* Wohn-/Essbereich je Wohnung 7,5 × 7,5 m und Kind/Abstell/Arbeiten 7,5 × 5,5 m: **vierseitig gelagert** (zweiachsig). Maßgebende Feldweite 7,5 m.
* Streifen Schlafen/Bad/Flur zwischen x = 7,5 und x = 11: **einachsig x, 3,5 m**; Kern 4,0 m.
* PH Dach: West einachsig x (7,5 m und 3,5 m), Ost einachsig y (6,8 m über Wohnen, 4,0 m über Bad/Arbeiten).

**Nachweisweg** (EN 1992-1-1, 7.4.2 „l/d-Richtwert“, C30/37, ρ = 0,5 %): l/d ≤ K·[11 + 1,5·√fck·ρ₀/ρ + 3,2·√fck·(ρ₀/ρ−1)^1,5], ρ₀ = √fck·10⁻³ → Basis 20,5; Endfeld K = 1,3 → **{n(F['EG'][0]['ld_grenz']/ (7/7.5),1)}**, für l > 7 m ×7/l (Trennwände) → **{n(F['EG'][0]['ld_grenz'])}**. Erforderliche Gesamthöhe h = l/(l/d) + 3,5 cm (Deckung/Bewehrungslage).

Zusätzlich Durchbiegungsabschätzung (Plattenformel, Eckfeld, Ecm = 33 000 N/mm², Kriechzahl φ = 2,5, Rissfaktor 1,8 *[A]*): w = κ·α·q·l⁴/D, quasi-ständige Last {n(R['q_qp'],1)} kN/m².

| Feld | Tragwirkung | Spannweite l [m] | l/d-Grenze | h erf. (l/d, einachsig-konservativ) [cm] | w (quasi-ständig) |
|---|---|---|---|---|---|
{tab_felder}

**Beurteilung der geplanten Deckenstärke 28 cm:**

* Wohnbereich 7,5 × 7,5 m: Der konservative l/d-Richtwert (einachsig) würde **{n(F['EG'][0]['h_erf_einachsig_m']*100,0)} cm** verlangen; unter Ansatz der vierseitigen Lagerung ergibt die Durchbiegungsabschätzung w ≈ {n(F['EG'][0]['w_qp_mm'])} mm = l/{F['EG'][0]['l_durch_w']} (Grenzwert l/250 gesamt, ≈ l/500 für schadensanfällige Trennwände): **28 cm ausreichend, aber nur bei tatsächlich vierseitiger Lagerung** (Wand y = 7,5 und x = 7,5 müssen durchgehend tragend ausgeführt werden) und mit rechnerischem Durchbiegungsnachweis. Das Feld ist **grenzwertig** (7,5 m > 7 m, Faktor 7/l).
* PH Dach Ost (6,8 m einachsig) und PH West (7,5 m): l/d-Richtwert {n(F['PH'][3]['h_erf_einachsig_m']*100,0)} cm bzw. {n(F['PH'][0]['h_erf_einachsig_m']*100,0)} cm – **grenzwertig**; w = {n(F['PH'][3]['w_qp_mm'])} mm (l/{F['PH'][3]['l_durch_w']}) bzw. {n(F['PH'][0]['w_qp_mm'])} mm (l/{F['PH'][0]['l_durch_w']}), rechnerisch ok (l/250), kein Reserveplus; PH West nach der Wandverschiebung 7,5 m statt 6,5 m – Durchbiegungsnachweis mit Priorität.
* Alle übrigen Felder (3,5–4,5 m) mit 16–18 cm statisch ausreichend; 28 cm bleibt aus Schall-/Brandschutz-/Einheitlichkeitsgründen sinnvoll.
* Biegung (einachsig, konservative Obergrenze, 7,5 m, Randeinspannung): M_Ed,Stütz = q·l²/8 = **{n(R['M_sup'],0)} kNm/m**, M_Ed,Feld = q·l²/11 = {n(R['M_fld'],0)} kNm/m; d = 24,5 cm → A_s,Stütz ≈ **{n(R['as_sup'],1)} cm²/m** (≈ Ø16/17), A_s,Feld ≈ {n(R['as_fld'],1)} cm²/m (≈ Ø14/18). Zweiachsiger Abtrag liefert deutlich weniger. Querkraft V_Ed = 0,6·q·l = {n(R['V_ed'],0)} kN/m < V_Rd,c ≈ {n(R['v_rdc'],0)} kN/m: ohne Querkraftbewehrung ok. **Durchstanzen entfällt** (wandgestützt).
* Terrassenstreifen (Süd, 2,2 m, Decke über 1.OG): Schneeverwehung ({n(g.s_wand)} kN/m² am Wandfuß) und Nutzlast 4 kN/m² → Bewehrungszulage im Südstreifen; PH-Südwand (y = 2,2) liegt 2,2 m hinter der Auflagerwand y = 0 → Lasteinleitung nachweisen.

**Empfehlung:** Decke **28 cm beibehalten**. Für den Wohnbereich 7,5 m und das PH-Dach (7,5/6,8 m) optional **30 cm** vorsehen (+2 cm Rohbauhöhe, lichte Höhe ≈ 2,58 m), falls der Statiker die Durchbiegung mit 28 cm nicht freigibt. Alternative ohne Mehrdicke: Vorspannung/Überhöhung (nicht empfohlen im Wohnbau).

## 5 Wandlängen und Aussteifung

Aussteifende Wandlängen (ohne Türen; Außenwandpfeiler nach Abzug der Fensteröffnungen, Tragschale 20 cm):

| Geschoss | Wände ∥ x [m] | Σ t·l ∥ x [m²] | Wände ∥ y [m] | Σ t·l ∥ y [m²] | Exzentr. Steifigkeit/Masse e_x, e_y [m] |
|---|---|---|---|---|---|
| EG | {n(A['EG']['x']['summe_laenge_m'])} | {n(A['EG']['x']['summe_t_l_m2'],2)} | {n(A['EG']['y']['summe_laenge_m'])} | {n(A['EG']['y']['summe_t_l_m2'],2)} | {n(A['EG']['ex_m'],2)} / {n(A['EG']['ey_m'],2)} |
| 1.OG | {n(A['OG1']['x']['summe_laenge_m'])} | {n(A['OG1']['x']['summe_t_l_m2'],2)} | {n(A['OG1']['y']['summe_laenge_m'])} | {n(A['OG1']['y']['summe_t_l_m2'],2)} | {n(A['OG1']['ex_m'],2)} / {n(A['OG1']['ey_m'],2)} |
| PH | {n(A['PH']['x']['summe_laenge_m'])} | {n(A['PH']['x']['summe_t_l_m2'],2)} | {n(A['PH']['y']['summe_laenge_m'])} | {n(A['PH']['y']['summe_t_l_m2'],2)} | {n(A['PH']['ex_m'],2)} / {n(A['PH']['ey_m'],2)} |

* Querrichtung (Wind auf die lange Fassade, Wände ∥ x): Kernquerwände y = 3,5/6,5, Innenwände y = 7,5 und die geschlossenen Teile der Nord-/Südwand. **Längsrichtung (Wände ∥ y):** zwei durchgehende Kernwände x = 11 und x = 15 (je 13 m), tragende Innenwände x = 7,5/18,5 und Giebelwände – hohe Steifigkeit.
* Die Aussteifung ist **ausreichend dimensioniert**: mittlere Schubspannung aus Wind τ = {n(R['tau_wind_x'],3)} N/mm² (quer) bzw. {n(R['tau_wind_y'],3)} N/mm² (Giebel) – vernachlässigbar. **Maßgebend wird nicht Wind, sondern Erdbeben** (s. 9).
* Die Ost-West-Symmetrie des Grundrisses (Kern mittig bei x = 13) liefert im EG/1.OG e_x ≈ 0. Im **Penthouse** liegt der Steifigkeitsmittelpunkt wegen des offenen Ostteils (Glasfront, nur x = 15/26) um **{n(abs(A['PH']['ex_m']),1)} m nach Westen** verschoben → Torsionseffekte beim Erdbebennachweis berücksichtigen (< 30 % von rₛ, aber nicht vernachlässigbar). Außerdem unregelmäßiger Aufriss (Rücksprung Süd 2,2 m = 17 % der Tiefe, einseitig) → EN 1998-1, 4.2.3.3 prüfen.
* Vertikale Wandbeanspruchung (Beispiel, EG-Fuß, 3 Decken; N_Rd unbewehrt nach EN 1992-1-1 12.6.5, C30/37, β = 0,85):

| Wand | N_Ed [kN/m] | N_Rd [kN/m] | Φ | Ausnutzung |
|---|---|---|---|---|
{tab_wand}

  Die Wände sind vertikal gering ausgelastet (< 20 %); die Wandstärken 20/25 cm resultieren aus Schall-, Brand- und Aussteifungsanforderungen, nicht aus der Normalkraft.

## 6 Unterzüge, Überzüge und Wandöffnungen

* **Fensteröffnungen:** nach gen2-Logik je Raumkante ±0,8 m. Öffnungen > 2,5 m (Plan: violett) werden als **Sturz/Wandträger** (Höhe über Fenster ≈ 0,9 m inkl. Decke, l/h ≈ 6 → Wandscheibe) ausgebildet: EG/1.OG Süd-/Westwände Wohnen 5,9 m, Kind 3,9 m; PH Süd 4,9 m, Ost 5,2 m, West 4,7 m, Nord 4,9/5,4 m. Brüstungsfreie Fenstertüren gegebenenfalls als Rahmen/Randbalken.
* **Überzug PH-Glasfront (orange, Dach):** Die Dachdecke PH Ost spannt in y und liegt an der Südkante auf der Wand y = 2,2, die auf 9,4 m verglast ist. Der Überzug (nach oben, im Attika-/Dachaufbau verborgen) übernimmt: Auflager 0,4·q·l = {n(g.R_roof,1)} kN/m + Eigengewicht/Fassade → w_Ed ≈ **{n(R['w_uz'],0)} kN/m**, l_eff ≈ 9,9 m, M_Ed ≈ **{n(R['M_uz'],0)} kNm**, V_Ed ≈ {n(R['V_uz'],0)} kN. Vorbemessung **b/h = 40/50 cm über Platte (Gesamthöhe 78 cm)**, A_s ≈ {n(R['As_uz'],0)} cm² (≈ 5 Ø25), l/h ≈ 12,7. Auflagerpfeiler 0,8 m (x 15–15,8 und 25,2–26) leiten ca. {n(R['V_uz'],0)} kN in die Wände x = 15 / x = 26 darunter ein. Schneeverwehung/Windsog an der Attika zusätzlich prüfen.
* **Unterzüge:** keine vorgesehen (wandgestützte Flachdecke). Nur falls Sonderpunkt 2 nicht nachweisbar ist.
* **Sonderpunkt 1 – PH-Wand x = 7,5 (UMGESETZT):** Die PH-Innenwand (Eltern | Ankleide, Kind 1 | Bad, Kind 2) stand ursprünglich bei x = 6,5, **1,0 m neben der tragenden OG1-Wand x = 7,5** (Linienlast ca. {n(g.q_d_dach*(0.5*6.5+0.6*4.5)+1.35*0.20*(g.H-g.T_DECKE)*g.GAM,0)} kN/m ohne Wand darunter, Abfangung nötig). Auf Freigabe des Auftraggebers wurde die Wand auf **x = 7,5** verschoben (Eltern/Kind 1 7,5 m breit, Kind 2/Ankleide/Bad 3,5 m): Sie liegt jetzt **direkt über der OG1-Wand x = 7,5**, Linienlast ca. {n(g.q_d_dach*(0.5*7.5+0.6*3.5)+1.35*0.20*(g.H-g.T_DECKE)*g.GAM,0)} kN/m wird ohne Abfangung abgetragen; die Wand x = 7,5 ist im EG und 1.OG ebenfalls tragend (Wandprobe oben, 20 cm). Die Dachfelder Eltern/Kind 1 spannen nun 7,5 m (grenzwertig, siehe Kapitel 4). geruest.json bleibt unverändert.
* **Sonderpunkt 2 – PH-Wand y = 9 (x 15–26):** liegt über Whg 4 zwischen den Wänden y = 8,5 / 9,5 (keine tragende Wand darunter). Last ≈ {n(g.q_d_dach*(0.6*6.8+0.5*4.0)+1.35*0.20*(g.H-g.T_DECKE)*g.GAM,0)} kN/m. Als **Wandscheibe** (l/h ≈ 2,5) auf den Wänden x = 15 / 18,5 / 26 ausbilden; Türöffnungen darin begrenzen und mit Zugband/Bewehrung am Wandfuß. Alternativ Wand auf y = 8,5 bzw. 9,5 verschieben (nicht notwendig).
* **PH-Südwand (y = 2,2):** liegt 2,2 m hinter der Auflagerwand der Decke OG1; Pfeilerlasten (ca. 26–55 kN/m) in die Decke 1.OG einleiten → Zulagebewehrung/Nachweis.

## 7 Stiegenhaus und Lift

* Kern x 11–15 durchgehend von Bodenplatte bis Dach, **monolithisch aus Stahlbeton** (Wände 25 cm), steifster Teil des Gebäudes (mittig, zugleich Aussteifungskern in Quer- und Längsrichtung).
* **Liftschacht aus Stahlbeton (25 cm) [A, Vorschlag]:** im Bereich Lift/Windfang (y 3,5–6,5) mit Westwand bei x = {n(g.SH_X,3)}, lichte Maße {n(g.shaft['lichte_breite_m'],2)} × {n(g.shaft['lichte_tiefe_m'],2)} m (barrierefreie Kabine 1,1 × 2,1 m nach EN 81-20/-70 möglich; Lieferantendaten abwarten). **Schachtgrube ca. 1,5 m** unter EG-Boden (Bodenplatte lokal vertieft, abgedichtet); **Liftüberfahrt**: Schacht muss voraussichtlich ca. 0,6–1,0 m über die Dachfläche PH ragen (Annahme Überfahrt ≈ 3,6 m über PH-Fußboden) → mit Architektur/Liftlieferant klären (Sonderpunkt 3).
* **Treppe:** zweiläufig, {g.treppe['steigungen']} Steigungen à {n(g.treppe['steigung_m']*100,1)} cm je Geschoss (Lauflänge ≈ {n(g.treppe['lauflaenge_m'],2)} m + Podeste), Läufe/Podeste Stahlbeton ≈ 20 cm, **schallentkoppelt** gelagert (Tronsole/Elastomerlager), Nutzlast 3,0 kN/m².
* Öffnungen im Kern (Türen, Fenster Stiegenhaus) in der Ausführungsplanung auf ≤ 25 % der Wandlänge begrenzen, damit die Aussteifung erhalten bleibt.

## 8 Gründung

* **Empfehlung: Plattengründung** (Stahlbeton-Bodenplatte t = {n(g.t_bp*100,0)} cm *[A]*, Überstand 0,5 m, umlaufend gedämmte Frostschürze/Randverstärkung bis ≥ {n(g.frost,1)} m Frosttiefe *[A]*) – robust gegen Setzungsunterschiede (Kern + Lastversätze + Liftgrube). Alternative: Streifenfundamente unter den tragenden Wänden, falls der Baugrund tragfähig und homogen ist.
* Lasten (charakteristisch, Überschlag): Σ Eigengewicht Geschoss EG {n(g.GK['EG'],0)} + 1.OG {n(g.GK['OG1'],0)} + PH {n(g.GK['PH'],0)} kN, Nutzlast/Schnee, Bodenplatte → N_k ≈ **{n(R['Nk_total'],0)} kN** auf A = {n((g.BW+1)*(g.BD+1),0)} m² → mittlere Sohlpressung **σ_k ≈ {n(R['sig_mean'],0)} kN/m²** (σ_Ed ≈ {n(R['sig_d'],0)} kN/m²). Annahme Bemessungswiderstand ≥ {n(g.sigR_ann,0)} kN/m² *[A]* → rechnerisch erfüllbar bei mitteldichtem Kies/steifem bindigem Boden.
* Setzung grob (starre Platte, E_s = 20 bzw. 50 MN/m²): ≈ {n(R['setz'][0],0)} bzw. {n(R['setz'][1],0)} mm *[A]*, nur Größenordnung.
* **Baugrundgutachten ist zwingend** (Schichtung, Grundwasser, Frosttiefe, zulässiger Sohlwiderstand, Erdbebenbaugrundklasse). Lage im Glantal: Grundwasserstand und Hochwasserzone (HORA/Gefahrenzonenplan) prüfen; bei hohem Wasserstand wasserundurchlässige Wanne/Auftriebssicherung.

## 9 Hinweis Erdbeben (Kärnten)

* Kärnten liegt teilweise in erhöhten Erdbebenzonen der **ÖNORM B 1998-1** (Region Villach/Klagenfurt höher als Oberkärnten). **Zone/Bemessungs-Bodenbeschleunigung a_gR für die Gemeinde St. Veit an der Glan ist der ÖNORM-Zonenkarte bzw. Gemeindeliste (ZAMG/GeoSphere) zu entnehmen – hier nur Platzhalter:** a_gR = {n(g.agR,1)} m/s² (≈ 0,10 g, vermutlich konservativ).
* Vereinfachtes Ersatzkraftverfahren (EN 1998-1, 4.3.3.2), Bedeutungskategorie II (γ_I = 1,0), Baugrundklasse C *[A]* (S = {n(g.S_eq,1)}), Verhaltensbeiwert q = {n(g.q_eq,1)} (Stahlbetonwände, geringe Duktilität DCL) *[A]*: T₁ = 0,05·H^¾ = {n(R['T1'],2)} s (Plateau), S_d = a_g·S·2,5/q = {n(R['Sd'],2)} m/s² = **{n(R['Sd_g'],3)} g**; Gewicht W ≈ {n(R['W_tot'],0)} kN (g + 0,3·q) → **F_b = 0,85·S_d·W ≈ {n(R['Fb'],0)} kN**.
* Gegenüberstellung: Wind quer ≈ {n(R['F_wind_y'],0)} kN → **Erdbeben ist rund {n(R['Fb']/R['F_wind_y'],0)}-fach maßgebender**. Mittlere Schubspannung im EG: τ_x ≈ **{n(R['tau_EQ_x'],2)} N/mm²** (Wände ∥ x, schwächere Richtung), τ_y ≈ {n(R['tau_EQ_y'],2)} N/mm² – nur mit **duktiler Bewehrung (Randglieder, Mindestbewehrung, EN 1998-1 DCL)** und Nachweis der Wandscheiben (Schub, Kippen/Zug in Gründung) erreichbar. Die Gebäudegeometrie (kompakt, symmetrischer Kern) ist günstig; ungünstig: PH-Rücksprung, große Öffnungen in Südwand und Wänden ∥ x.
* Vereinfachter Verzicht auf den Nachweis ist ab a_g·S > ca. 0,04–0,08 g nicht möglich (hier a_g·S ≈ {n(g.agR*g.S_eq/9.81,2)} g) → **Erdbebennachweis erforderlich**.

## 10 Zusammenfassung der Empfehlungen

1. Decke **28 cm beibehalten**; Wohnfelder 7,5 × 7,5 m nur mit vierseitiger Lagerung (Wände x = 7,5 und y = 7,5 durchgehend tragend) – Option **30 cm** in diesen Feldern und im PH-Dach, falls der Nachweis es verlangt.
2. **PH-Wand x = 6,5 → x = 7,5 verschieben** (Lastabtrag auf OG1-Wand) – **umgesetzt** (Grundriss PH freigegeben und aktualisiert).
3. PH-Wand y = 9 als **Wandscheibe** nachweisen; Terrassenstreifen (Schneeverwehung {n(g.s_wand)} kN/m²) mit Zulagebewehrung.
4. **Überzug 40/50 cm** über PH-Glasfront (oder Stahlträger im Attika-Bereich).
5. Außenwand 38 cm = 20 cm STB + 18 cm WDVS; Wohnungstrennwände und Kernwände **25 cm** (Schall) – keine Änderung der geplanten Wandstärke nötig.
6. **Plattengründung** auf Frostschürze, Baugrundgutachten.
7. **Erdbeben** als maßgebende horizontale Einwirkung behandeln.

## 11 Offene Punkte für den Statiker / Ziviltechniker

* Schneelastzone und Windlast (v_b,0, Geländekategorie) für den Standort bestätigen; Nutzlasten nach ÖNORM B 1991-1-1.
* Erdbebenzone/a_gR, Baugrundklasse, Duktilitätsklasse, Regelmäßigkeit (PH-Rücksprung, Exzentrizität PH {n(abs(A['PH']['ex_m']),1)} m).
* Rechnerischer Durchbiegungs-/Rissnachweis 7,5 m-Felder (Kriechen, Schwinden, Bauablauf); Entscheid 28 cm vs. 30 cm.
* Wandscheibe y = 9 (Lastversatz PH x = 7,5 entfällt, Dachfeld 7,5 m prüfen), Lasteinleitung PH-Südwand in Decke 1.OG, Überzug 9,4 m.
* Aussteifungsnachweis (Türöffnungen, Kernöffnungen, Torsion), Wandschub und Randglieder.
* Baugrundgutachten: Sohlwiderstand, Setzungen, Grundwasser/Hochwasser, Frosttiefe; Gründungsart endgültig.
* Liftdaten (Schachtmaße, Grube, Überfahrt, Lasten), Stiegenhaus-Schallentkopplung, Brandschutzklasse.
* Dach-/Terrassenaufbau (Auflasten, Gefälle, Attika), Windsog auf dem Flachdach.

## 12 Dateien

`tragwerk.json` (maschinenlesbar: Wände tragend ja/nein, Deckenstärken, Felder, Öffnungen) · `tragwerk_EG|OG1|PH.svg/.png` (Pläne) · `gen_tragwerk.py`, `gen_md.py` (Rechnung/Generator, reproduzierbar) · `_rechenwerte.json` (Zwischenwerte).

**Normen/Quellen (zu verifizieren):** EN 1990, EN 1991-1-1/-1-3/-1-4 mit ÖNORM B 1991-1-1/-1-3/-1-4; EN 1992-1-1 mit ÖNORM B 1992-1-1; EN 1997-1 mit ÖNORM B 1997-1-1; EN 1998-1 mit ÖNORM B 1998-1; OIB-Richtlinien 2 und 5.
"""
open(os.path.join(g.HERE, 'tragwerk.md'), 'w').write(md)
