#!/usr/bin/env python3
"""Schreibt tragwerk.md und fragen_an_statiker.md aus den Rechenwerten von gen_tragwerk.py (nur nach tragwerk/).
Ablauf: python3 gen_tragwerk.py && python3 gen_md.py && node render.js"""
import io, contextlib, os
with contextlib.redirect_stdout(io.StringIO()):
    import gen_tragwerk as g
HERE = g.HERE
fz = g.fz
def n(v, d=1): return fz(v, d)

def tab(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '|'.join('---' for _ in head) + '|']
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return '\n'.join(out)

def mass(p):
    st = p['streifen']
    m = [s for s in st.values() if s['massgebend']][0]
    return m

# ---------------------------------------------------------------- Wandstatistik
wrows = []
for f in g.FL:
    for typ, lab in (('AW', 'Außenwand 38'), ('WTW/KW', 'Trenn-/Kernwand 25'), ('TIW', 'tragende Innenwand 20'), ('NIW', 'nichttragend 11,5')):
        ws = [w for w in g.W[f] if w['typ'] == typ]
        wrows.append((f, lab, len(ws), n(sum(w['L'] for w in ws)), 'ja' if typ != 'NIW' else 'nein'))
n_open_t = len([s for s in g.STUERZE if s['art'] in ('Tür', 'Wohnungstür', 'Lift', 'Haustür', 'Öffnung')])
n_open_f = len([s for s in g.STUERZE if s['kind'] == 'Fenster']) if False else len([s for s in g.STUERZE if s['art'] in ('F', 'FT', 'EV')])

def felder_tab(f):
    rows = []
    for r in g.FELDER:
        if r['geschoss'] != f: continue
        x0, y0, x1, y1 = r['rect']; lage = f'x {n(x0)}–{n(x1)}, y {n(y0)}–{n(y1)}'
        if 'streifen' not in r:
            rows.append((r['name'], lage, r['typ'], '–', '–', '–', '–', r.get('bemerkung', ''), '–')); continue
        m = mass(r); st = r['streifen']
        spw = f'{n(r["lx"])} × {n(r["ly"])}' if r['typ'] == 'zweiachsig' else f'l = {n(m["l"])} (einachsig)'
        rand = ' '.join(f'{s}:{v["status"]}' + ('' if v['cov'] >= 0.95 else f'({int(v["cov"] * 100)} %)') for s, v in r['seiten'].items())
        mf = max(s['M_feld'] for s in st.values()); ms = max(s['M_stuetz'] for s in st.values())
        asf = max(s['As_feld'] for s in st.values()); ass = max(s['As_stuetz'] for s in st.values())
        rows.append((r['name'], lage, r['typ'], spw, rand, n(r['last']['qd']), f'{n(mf)} / {n(ms)}', f'{n(max(asf, g.AS_MIN))} / {n(ass)}',
                     f'{n(m["ld"])} / {n(m["ld_grenz"])}', f'{n(r["w_qp_mm"])} (l/{r["l_durch_w"]})'))
    return tab(['Feld', 'Lage [m]', 'Tragart', 'l [m]', 'Ränder W E S N', 'q_d [kN/m²]', 'M Feld / Stütz [kNm/m]', 'As Feld / Stütz [cm²/m]', 'l/d vorh. / Grenze', 'w_qp [mm]'],
               [r if len(r) == 10 else r + ('–',) * (10 - len(r)) for r in rows])

st_krit = g.STUERZE_KRIT
def sturz_tab(lst):
    rows = [(s['id'], s['geschoss'], s['wand'] + ' (' + s['achse'].replace('.', ',') + ')', n(s['b']), n(s['h_sturz'], 2), n(s['w_Ed'], 0), n(s['M_Ed'], 0), n(s['V_Ed'], 0), n(s['V_Rdc'], 0),
             n(s['As_cm2']), (n(s['Buegel_cm2_m']) if s['Buegel_cm2_m'] else '–')) for s in lst]
    return tab(['Öffnung', 'Gesch.', 'Wand', 'b [m]', 'h Sturz+Decke [m]', 'w_Ed [kN/m]', 'M_Ed [kNm]', 'V_Ed [kN]', 'V_Rd,c [kN]', 'As [cm²]', 'Bügel [cm²/m]'], rows)

ev = [s for s in g.STUERZE if s['art'] == 'EV']
tueren = [s for s in g.STUERZE if s['art'] in ('Tür', 'Wohnungstür', 'Lift', 'Haustür', 'Öffnung')]
tueren_krit = [s for s in tueren if not s['schub_ok'] or s['As_cm2'] > 1.5]
fenster_krit = [s for s in st_krit if s['art'] in ('F', 'FT', 'EV')]
uz = g.UEBERZUG; wt = g.WANDTRAEGER; K = g.KRAG; KE = g.KERN; GR = g.GRUEND; HR = g.HOR; T = g.TREPPE
lue_ph = [l for l in g.LUECKEN if l['geschoss'] == 'PH']
lue_eg = [l for l in g.LUECKEN if l['geschoss'] == 'EG'][0]
all_w = max(r['w_qp_mm'] for r in g.FELDER if 'w_qp_mm' in r)
wpmax = sorted(g.WANDPROBEN, key=lambda r: -r['ausn'])
pf = g.PFEILER[:6]
aus = g.AUS
gdet = lambda L: ', '.join(f'{a} {b:.2f}'.replace('.', ',') for a, b in L)

md = f"""# Tragwerkskonzept – Vorbemessung (ENTWURF für den Statiker)

> **Status:** Vorbemessung/Tragwerkskonzept im Entwurfsstadium, **keine Statik im rechtlichen Sinn**. Alle Annahmen sind mit **[A]** gekennzeichnet; Schnee, Wind, Erdbeben (Zone St. Veit a. d. Glan), Baugrund und alle ÖNORM-Normwerte sind **Platzhalter bzw. „zu prüfen“** (nicht am Normtext verifiziert). Bemessung, Nachweise und Haftung liegen beim Ziviltechniker/Statiker. Stand 2026-11-29.
>
> **Quelle der Wahrheit:** `entwurf_final/raumliste.json` (v2: Wände mit Typ/tragend/Linienzug/z_von/z_bis/Vorsatzschale, Türen, Fenster, Räume, Kern, Balkone/Terrassen, Höhen) und `aufbauten/aufbauten.json`. Die Skripte `gen_tragwerk.py` und `gen_md.py` lesen diese Dateien direkt (keine duplizierten Raumlisten); der alte Stand (Achsen 7,5/18,5, Geschosshöhe 3,00) wurde vollständig ersetzt. Reproduzieren: `python3 gen_tragwerk.py && python3 gen_md.py && node render.js`.
>
> Zugehörig: `tragwerk.json` (alle Zahlen), `tragwerk_EG|OG1|PH.svg/png` (Pläne), **`fragen_an_statiker.md`** (Fragenliste).

## 1 Kurzfassung

* **Tragsystem:** Stahlbeton-Scheibenbau, wandgestützte Flachdecken 28 cm **ohne Unterzüge im Regelfall**. Tragende Wandachsen: x = 0 / **5,5** / 11 / 13 / 15 / **20,5** / 26 und y = 0 / **6,5** / 13 (Felder 5,5 × 6,5 m; Kern 4,0 × 6,5 m). Kern x = 11/15 + Kernquerwände y = 2,5/4/6,5 + Liftschacht (25 cm) steift aus.
* **Decken 28 cm genügen** rechnerisch in allen {sum(1 for r in g.FELDER if 'streifen' in r)} Feldern: maßgebende l/d-Dicke ≤ {n(g.MAX_HERF * 100, 0)} cm, Durchbiegungsnäherung max. {n(all_w)} mm. Mindestbewehrung ({n(g.AS_MIN)} cm²/m) und Stützmomente bestimmen die Bewehrung; keine Aufdickung nötig.
* **Wände sind gering ausgelastet** (unbewehrt gerechnet: Innenwände ≤ {int(round(max(r['ausn'] for r in g.WANDPROBEN) * 100))} %, schlanke Außenwandpfeiler 0,4 m bis {int(round(g.PFEILER[0]['ausn'] * 100))} % – als Stützen zu bewehren). **Maßgebend sind nicht die Wände, sondern Öffnungen, Lastversatz und Gründung.**
* **Kritische Punkte (siehe Abschnitt 7–11):**
  1. **PH-Glasfront West** (Öffnungsanteil 84 %, 10,8 m Spannweite): Randüberzug {n(uz['b'] * 100, 0)}/{n(uz['h'] * 100, 0)} cm im Attikaquerschnitt, M_Ed {uz['M_Ed']} kNm, Durchbiegungsnäherung l/{uz['l_w']} (grenzwertig) – Alternative Fassadenpfeiler als Stützen.
  2. **Lastversatz PH-Südwand Ost** (y = 2,2 steht auf der Terrassendecke): Wandscheibe auf OG1-Wänden x = 15/20,5/26, w_Ed ≈ {n(wt['w_Ed'], 0)} kN/m, Querkraft > V_Rd,c (Bügel/Stabwerkmodell).
  3. **Auflagerlücke PH-Küche:** Wand x = 5,5 beginnt im PH erst bei y = 9 → 2,5 m Lücke, deckengleicher Unterzug M_Ed {n(lue_ph[0]['M_Ed'], 0)} kNm, V_Ed {n(lue_ph[0]['V_Ed'], 0)} kN (> V_Rd,c {n(lue_ph[0]['V_Rdc_06'], 0)} kN) – Planung prüfen (Wand bis y = 6,5 verlängern). EG/OG1: 1,3 m Flurlücken x = 5,5/20,5 (Randstreifen).
  4. **Balkone OG1:** Kragplatte 20 cm, l = 2,2 m: m_Ed {n(K['M_Ed_kNm_m'])} kNm/m, v_Ed {n(K['V_Ed_kN_m'])} kN/m; Kippsicherheit {n(K['kipp_sicherheit'])} (Rückverankerung durch Eigengewicht des 6,5-m-Feldes); Isokorb K Hersteller-Nachweis, Dehnfugen bei 11 m Breite.
  5. **Gründung:** Plattengründung 40 cm, σ_k ≈ {GR['sig_k_kN_m2']} kN/m² (σ_d {GR['sig_d_kN_m2']}), Setzung {GR['setzung_mm'][1]}–{GR['setzung_mm'][0]} mm *[A]*; **Liftgrube −1,50 m als weiße Wanne: Auftriebssicherung bei Grundwasser ≥ −0,5 m nicht erfüllt** (Szenario, Baugrundgutachten).
  6. **Erdbeben/Aussteifung (Platzhalter agR = {n(g.AGR)} m/s²):** F_b ≈ {HR['Fb_kN']} kN ≫ Wind ({HR['F_wind_y_kN']} kN); PH-Torsion (e_x {n(aus['PH']['ex_m'], 2)} m, e_y {n(aus['PH']['ey_m'], 2)} m).
  7. **Stürze:** {len(ev)} Eckverglasungen/raumhohe Öffnungen (bis {n(max(s['b'] for s in ev))} m) und weitere Fenster ≥ 2,8 m mit nur 0,5 m Sturzhöhe (inkl. Decke): Querkraft > V_Rd,c → Bügelsturz/Randunterzug; {len(tueren) - 1} von {len(tueren)} Türöffnungen in tragenden Wänden sind unkritisch, Ausnahme **T-PH-06 (Öffnung 2,4 m)**.

## 2 Eingangsdaten (aus raumliste.json)

{tab(['Größe', 'Wert'], [
 ('Baukörper', f'{n(g.BW)} × {n(g.BD)} m (EG/OG1), PH {n(g.BW)} × {n(g.BD - g.PH_Y0)} m (Rücksprung Süd {n(g.PH_Y0)} m)'),
 ('Höhen (OKFF)', f'EG ±0,00 · OG1 {n(g.HO["okff_m"]["OG1"], 2)} · PH {n(g.HO["okff_m"]["PH"], 2)} (Geschosshöhe {n(g.HO["geschosshoehe_m"], 2)} m)'),
 ('OKRD / UK Rohdecke', f'Bodenplatte {n(g.HO["bodenplatte"]["okrd_m"], 2)} · OG1 {n(g.HO["okrd_m"]["OG1"], 2)} · PH {n(g.HO["okrd_m"]["PH"], 2)} · Dach {n(g.HO["dach"]["okrd_dach_m"], 2)}; UK Decke {n(g.HO["uk_rohdecke_m"]["ueber_EG"], 2)} / {n(g.HO["uk_rohdecke_m"]["ueber_OG1"], 2)} / {n(g.HO["uk_rohdecke_m"]["ueber_PH_dach"], 2)}'),
 ('Decke', f'Stahlbeton {n(g.HO["geschossdecke_rohbau_m"] * 100, 0)} cm; lichte Höhe {n(g.HO["lichte_raumhoehe_m"], 2)} m; Wandhöhe netto EG {n(g.hnet("EG"), 2)} / OG1 {n(g.hnet("OG1"), 2)} / PH {n(g.hnet("PH"), 2)} m'),
 ('Dach', f'Gründach-Warmdach, Aufbau {n(g.HO["dach"]["dachaufbau_m"] * 100, 1)} cm, Attika H {n(g.HO["dach"]["attika_h_m"], 2)} / d {n(g.HO["dach"]["attika_dicke_m"], 2)} m (Annahme der Planung)'),
 ('Öffnungen in tragenden Wänden', f'{n_open_t} Türen/Öffnungen, {n_open_f} Fenster/Fenstertüren/Eckverglasungen'),
 ('Kern', f'Stiegenhaus x 11–15, Liftschacht lichte {n(KE["lichte_breite"], 2)} × {n(KE["lichte_tiefe"], 2)} m (Achsen 2,0 × 2,5 m, Wände 25 cm), Technik/Schacht, Liftgrube {n(KE["grube_ok"], 2)} m'),
 ('Balkone / Terrassen', 'Balkone OG1 2 × 2,2 × 11 m (Kragplatte 20 cm, Isokorb K [A]); Terrasse PH 26 × 2,2 m auf der Decke über OG1; Terrassen EG auf Gelände'),
])}

### Wände je Geschoss (Typ, Länge)

{tab(['Geschoss', 'Typ', 'Anzahl', 'Länge [m]', 'tragend'], wrows)}

Tragende Achsen laut raumliste: {g.RL['meta']['tragende_achsen']['y_richtung']}; x-Richtung: {g.RL['meta']['tragende_achsen']['x_richtung']}. Die Deckenfelder wurden **automatisch aus den als tragend markierten Wänden** gebildet (Rasterzellen, Stützlinie = Wandanteil ≥ 50 %, Randlinie mit Fensteranteil ≥ 60 % = Randunterzug/Sturzband „U“), nicht per Hand angelegt.

## 3 Lastannahmen

{tab(['Einwirkung', 'Wert [kN/m²]', 'Herleitung'], [
 ('Decke 28 cm + Deckenputz', f'{n(g.GAM_B * 0.28 + g.PUTZ_D, 2)}', '0,28 × 25 + 0,14 [A γ = 25 kN/m³]'),
 ('Fußbodenaufbau GD (Wohnen/Technik)', f'{n(g.G_GD, 2)}', 'aufbauten.json GD: ' + gdet(g.G_GD_DET)),
 ('Gründach FD (Warmdach) inkl. Reserve', f'{n(g.G_FD, 2)}', 'aufbauten.json FD: ' + gdet(g.G_FD_DET) + '; Substrat gesättigt 1,4 und Drän 0,3 [A], +0,3 Reserve (Attikakies/PV) [A]'),
 ('Terrasse PH', f'{n(g.G_TD, 2)}', 'Schichten nach raumliste v2 (Feinsteinzeug, Stelzlager 0,1 [A], Abdichtung, PIR 132 mm, Dampfsperre); aufbauten.json TD ist überholt'),
 ('Fußboden auf Bodenplatte', f'{n(g.G_BP, 2)}', 'aufbauten.json BP: Parkett, Heizestrich, Trittschall, Dämmung'),
 ('Außenwand (Wandfläche)', f'{n(g.G_AW_FACE, 2)}', 'aufbauten.json AW (Putz, WDVS 160, STB 200, Innenputz); statisch nur Tragschale 20 cm'),
 ('Leichte Trennwände 11,5 cm', f'{n(g.NIW_AREA, 1)} je m² Wandfläche', '[A]; je Feld aus der tatsächlichen Wandlage der darüberliegenden Geschossebene als Flächenlast (Σ Länge × Höhe × 1,5 / Feldfläche)'),
 ('Nutzlast Wohnen / Treppe / Technik', f'{n(g.Q_WOHN)} / {n(g.Q_TREPPE)} / {n(g.Q_TECH)}', 'EN 1991-1-1 Kat. A, Treppe, Technik [A]; ÖNORM B 1991-1-1 zu prüfen'),
 ('Balkon / Dachterrasse', f'{n(g.Q_BALKON)}', '[A]'),
 ('Schnee Gelände sk (PLATZHALTER)', f'{n(g.SK)}', 'aus ÖNORM B 1991-1-3 (Zone, Seehöhe ca. 480 m) zu entnehmen; Dach s = 0,8·sk = ' + n(g.MU1 * g.SK, 2)),
 ('Schneeverwehung Terrasse PH', f'Mittel {n(g.S_TERR_MEAN, 2)}', f'Methodik EN 1991-1-3 5.3.6: h = {n(g.H_STEP, 2)} m (OK Attika − Belag), μw = {n(g.MU_W, 2)}, Länge {n(g.LS_DRIFT, 2)} m; am Wandfuß {n(g.S_WAND, 2)} [A]'),
 ('Wind (PLATZHALTER)', f'q_p = {n(HR["qp"], 2)}', f'vb,0 = {n(g.VB0, 0)} m/s, ce = {n(g.CE)} [A], Windzone/Geländekategorie zu prüfen'),
])}

Bemessungslasten je Zone (ULS 1,35 G + 1,5 Q, Terrasse: maßgebende Leitaktion Nutzlast/Schnee, ψ0 [A]):

{tab(['Zone', 'g_k', 'q_k', 's_k', 'q_d [kN/m²]', 'q_qp [kN/m²]'], [(k, n(v['g'], 2), n(v['q']), n(v['s'], 2), n(v['qd'], 2), n(v['qqp'], 2)) for k, v in g.LOADS.items()])}

## 4 Tragsystem und Aussteifung

* Vertikal: Decke → Wandscheiben (AW-Tragschale 20 cm, TIW 20 cm, Kern/Trennwand 25 cm) → Bodenplatte 40 cm. Die tragenden Wände liegen in allen Geschossen übereinander; **einzige Ausnahme ist die PH-Südwand y = 2,2** (Lastversatz, Abschnitt 8).
* Horizontal: Wandscheiben in beiden Richtungen; Kern (Stiegenhaus + Lift + Kernquerwände) als Aussteifungskern. Starre Deckenscheiben (28 cm).

{tab(['Geschoss', 'Wände ∥ x: Σl / Σt·l', 'Wände ∥ y: Σl / Σt·l', 'Steifigkeitsmitte (x, y)', 'Massenmitte', 'Exzentrizität e_x / e_y'], [
 (f, f'{n(aus[f]["x"]["summe_laenge_m"])} m / {n(aus[f]["x"]["summe_t_l_m2"], 2)} m²', f'{n(aus[f]["y"]["summe_laenge_m"])} m / {n(aus[f]["y"]["summe_t_l_m2"], 2)} m²', f'{n(aus[f]["y"]["steifigkeitsmitte"], 2)} / {n(aus[f]["x"]["steifigkeitsmitte"], 2)}', f'{n(aus[f]["masse_mitte"][0], 2)} / {n(aus[f]["masse_mitte"][1], 2)}', f'{n(aus[f]["ex_m"], 2)} / {n(aus[f]["ey_m"], 2)} m') for f in g.FL])}

(Wände ∥ y: aussteifend gegen Wind/Erdbeben in x-Richtung. Fenster/Türen ≥ 1,5 m aus den Wandscheiben abgezogen, kleinere Türen koppelt der Sturz.) EG/OG1 sind symmetrisch (e ≈ 0). Im **PH** liegt die Steifigkeitsmitte um ≈ 1,3 m versetzt (Westseite ohne Wand x = 5,5 für y < 9, Glasfront): Torsion berücksichtigen.

**Wind** (Platzhalter): F_y = {HR['F_wind_y_kN']} kN (lange Fassade), F_x = {HR['F_wind_x_kN']} kN; M_y = {HR['M_wind_y_kNm']} kNm. **Erdbeben** (Platzhalter agR = {n(g.AGR)} m/s², S = {n(g.S_EQ)}, q = {n(g.Q_EQ)}): T₁ = {n(HR['T1_s'], 2)} s, S_d = {n(HR['Sd_g'], 3)} g, Gewicht W = {HR['W_ges_kN']} kN → **F_b = {HR['Fb_kN']} kN** (EG/OG1/PH: {HR['F_geschoss']['EG']}/{HR['F_geschoss']['OG1']}/{HR['F_geschoss']['PH']} kN), M = {HR['M_EQ_kNm']} kNm. Mittlere Wandschubspannung EG: τ_EQ = {n(HR['tau_EQ_x'], 2)} (x) / {n(HR['tau_EQ_y'], 2)} (y) N/mm² (Vergleich f_ctd,unbew. = {n(HR['f_ctd'], 2)} N/mm²); Wind nur {n(HR['tau_wind_x'], 3)} N/mm². Exzentrizität der Aufstandskraft {n(HR['e_EQ_m'], 2)} m < B/6 = {n(HR['kern_B_6'], 2)} m (keine klaffende Fuge). **Erdbeben ist maßgebend und hängt vollständig vom Platzhalter ab.**

## 5 Decken – Spannfelder je Geschoss

Verfahren (alle [A]): Streifenmethode/Marcus-Näherung, Auflagerlinie = tragende Wand, d = 24,5 cm, C30/37, B500B; Feldmoment q·l²/8 | /11 | /14 je nach durchlaufenden Rändern, Stützmoment q·l²/10; Querkraft V_Ed mit 0,5/0,6 q·l ≤ V_Rd,c (alle Felder erfüllt); **l/d** nach EN 1992-1-1 (7.16) mit ρ = 0,5 % und K = 1,0/1,3/1,5 (zweiachsig: kürzere Spannweite); Durchbiegung (quasi-ständig) mit Kriechzahl 2,5 und Rissfaktor 1,8 als grobe Näherung. Ränder: W = tragende Wand, U = Randunterzug/Sturzband (Öffnungsanteil ≥ 60 %), N = keine Auflagerung (Prozent = Wandanteil bei Lücke).

### 5.1 Decke über EG (Boden OG1, Balkon-Kragplatten s. 9)
{felder_tab('EG')}

### 5.2 Decke über OG1 (Boden Penthouse + Terrasse y 0–2,2)
{felder_tab('OG1')}

Terrassenstreifen: q_d {n(g.LOADS['terrasse']['qd'], 1)} kN/m² gegenüber {n(g.LOADS['wohnen']['qd'], 1)} kN/m² Wohnen (Schneeverwehung am Höhensprung); im Feld flächengewichtet gerechnet, Spitzenwert lokal höher (Zulagebewehrung am Rand y 0–2,2).

### 5.3 Dachdecke über PH
{felder_tab('PH')}

**Ergebnis:** Spannweiten 5,5 × 6,5 m (zweiachsig), 4,3 m (PH-Süd, einachsig in y), 4,0 × 6,5 m Kern. 28 cm reichen überall (l/d-Dicke ≤ {n(g.MAX_HERF * 100, 0)} cm bei ρ = 0,5 %); Reserve ≈ {n((0.28 - g.MAX_HERF) / 0.28 * 100, 0)} %. Bei höherer Nutzlast oder Trennwänden parallel zur Spannrichtung Einzelnachweis. Liftschacht = Deckenaussparung (EG/OG1). Installationsschacht (2,0 × 1,5 m) mit Schotts [A].

## 6 Wandnachweise (Auswahl, EG-Fuß, unbewehrt)

Summe Deckenreaktionen + Wandeigengewichte aller Geschosse an der ungünstigsten Stelle; N_Rd nach EN 1992-1-1 12.6.5 (Φ, α_cc,pl = 0,8, β = 0,85, e₀ = max(t/30; 2 cm)) [A].

{tab(['Wand', 'Typ', 'Achse', 'Stelle [m]', 'N_Ed [kN/m]', 'N_Rd [kN/m]', 'Φ', 'Ausnutzung'], [
 (r['wand'], r['typ'], r['achse'].replace('.', ',') + f' ({n(r["von"])}–{n(r["bis"])})', n(r['stelle'], 2), r['N_Ed'], r['N_Rd'], n(r['phi'], 2), f'{int(round(r["ausn"] * 100))} %') for r in wpmax[:6]])}

Außenwand-Pfeiler (Tragschale 20 cm, Lasteinzug mit halber Öffnungsbreite, höchstbelastete):

{tab(['Gesch.', 'Wand', 'Pfeiler x/y [m]', 'Breite [m]', 'Einzug [m]', 'N_Ed [kN]', 'N_Rd [kN]', 'Ausnutzung', 'Hinweis'], [
 (r['geschoss'], r['wand'], f'{n(r["von"], 2)}–{n(r["bis"], 2)}', n(r['breite'], 2), n(r['einzug'], 2), r['N_Ed'], r['N_Rd'], f'{int(round(r["ausn"] * 100))} %', 'Breite < 4t: als Stütze bewehren' if r['stuetze'] else '') for r in pf])}

## 7 Öffnungen in tragenden Wänden (Türen, Fenster)

Türhöhe 2,10 m ab OKFF [A] (nicht in raumliste) → Sturz über Türen = Wand 0,52 m (EG) bzw. 0,72 m + Decke 0,28 m, Auflager 0,2 m je Seite; Sturz monolithisch mit Wand und Decke (wandartiger Träger, z ≤ 0,6 l). Insgesamt **{len(g.STUERZE)} Öffnungen** in tragenden Wänden berechnet (alle in `tragwerk.json`), davon {len(tueren)} Türen/Öffnungen.

**Türen/Durchgänge:** alle {len(tueren) - 1} Türen (0,8–1,2 m, inkl. Wohnungstüren, Lifttüren, Haustür) mit Sturz As ≤ {n(max(s['As_cm2'] for s in tueren if s['id'] != 'T-PH-06'))} cm² und Querkraft < V_Rd,c: **konstruktive Sturzbewehrung genügt**. Ausnahme:

{sturz_tab([s for s in tueren if s['id'] == 'T-PH-06'])}

→ PH-Öffnung 2,4 m (Wohnen/Küche, Wand y = 6,5, x 3,0–5,4): Sturz 20/80 cm (Wand + Decke) mit Bügeln; Lastsammlung aus Dachfeldern F1/F6. Raumliste-Annahme „Sturz/Unterzug vom Statiker zu bestätigen“ ist damit **grundsätzlich machbar**.

**Fenster/Eckverglasungen in der 20-cm-Tragschale (Sturz 0,50 m + Decke, kritische):**

{sturz_tab(fenster_krit[:10])}

Insgesamt {len(fenster_krit)} Fenster/Fenstertüren mit Sturzbemessung (b ≥ 2,0 m, As > 3 cm² oder V_Ed > V_Rd,c); Schub ohne Bügel bei Eckverglasung (5,5 m) und Fenstern ab ca. 2,8 m nicht erfüllt → **Bügelsturz/Randunterzug im Deckenrand** vorsehen (Plan: violett). Für die Glasfront PH siehe Abschnitt 8.

**Schmale Wandpfeiler (< 0,5 m) an Wandecken** (neben Lift-/Wohnungstüren): {', '.join(f"{s['geschoss']} {s['wand']} {n(s['breite'], 2)} m" for s in g.SCHMAL)} – an Wandkreuzung, daher als Wandecke konstruktiv bewehren.

## 8 Lastversatz, Auflagerlücken, Überzug, Wandträger

**Lastversatz (automatisch aus raumliste):** {', '.join(f"{l['geschoss']} {l['wand']} ({l['typ']}) y = {n(l['c'])}, x {n(l['von'])}–{n(l['bis'])}" for l in g.LASTVERSATZ)} – alle anderen tragenden Wände liegen deckungsgleich übereinander (x = 5,5/20,5 in PH ab y = 9 auf OG1-Wand ab y = 7,8).

**PH-Südfront West (Glasfront, 0,4–10,4 m offen):** {uz['ort'].replace('.', ',')}. Randüberzug im Attikaquerschnitt {n(uz['b'] * 100, 0)}/{n(uz['h'] * 100, 0)} cm (0,25 × [0,28 Decke + 0,50 Attika]), l = {n(uz['l'])} m (Auflager Eckpfeiler x ≈ 0,2 und Kernwand x = 11): w_Ed = {n(uz['w_Ed'])} kN/m, **M_Ed = {uz['M_Ed']} kNm, V_Ed = {uz['V_Ed']} kN** (V_Rd,c {uz['V_Rdc']} kN → Bügel ≈ {n(uz['Buegel_cm2_m'])} cm²/m, V_Rd,max {uz['V_Rdmax']} kN ok), As ≈ {n(uz['As_cm2'])} cm². l/d = {n(uz['ld'])} (Grenze {n(uz['ld_grenz'])}), aber Durchbiegungsnäherung w_qp ≈ {n(uz['w_qp_mm'])} mm = **l/{uz['l_w']}** (> l/250 nicht erfüllt, grenzwertig) → Überhöhung oder b/h 30/85 bzw. **Variante Stützen** in den Fassadenpfeilern x ≈ 2,0/8,0 (Spannweiten 1,8/6,0/3,0 m): M_Ed ≈ {uz['variante_stuetzen']['M_Ed']} kNm, Punktlasten R = {uz['variante_stuetzen']['R_x2']}/{uz['variante_stuetzen']['R_x8']} kN auf die Terrassendecke (Durchstanzen v_Ed ≈ {n(uz['variante_stuetzen']['durchstanz_v_Ed_N_mm2'], 2)} N/mm², Verstärkung, Wärmebrücke). Entscheidung Statiker/Planung (Glasfront-Durchbiegungsgrenze Hersteller).

**PH-Südwand Ost auf der Decke über OG1:** {wt['ort'].replace('.', ',')}. Wandscheibe (Wand 2,62 m + Decke, Fensteröffnungen F-PH-11/13/14) auf den OG1-Wänden x = 15 / 20,5 / 26; mindestens Wandträger 20/{n(wt['h_min'] * 100, 0)} cm (Brüstung + Decke): w_Ed = {n(wt['w_Ed'])} kN/m, M_Stütz = {wt['M_Stuetz']} kNm, M_Feld = {wt['M_Feld']} kNm, **V_Ed = {wt['V_Ed']} kN > V_Rd,c = {wt['V_Rdc']} kN** (Bügel ≈ {n(wt['Buegel_cm2_m'])} cm²/m); As {n(wt['As_Stuetz_cm2'])}/{n(wt['As_Feld_cm2'])} cm² gering (Scheibenwirkung günstiger). Das Fenster {', '.join(wt['fenster_ueber_stuetzung'])} (x 19,3–20,7) liegt **über dem Auflager x = 20,5** → Stabwerkmodell. Im Kernbereich (x 11–15, y = 2,2) liegt die Wand 0,3 m neben der OG1-Kernwand y = 2,5 und spannt 2 m zwischen den Wänden x = 11/13/15 (geringe Last, Wandscheibe).

**Auflagerlücken** (Wand fehlt, Randstreifen b = 0,6 m, deckengleich, Last beider Felder):

{tab(['Gesch.', 'Achse', 'Lücke [m]', 'R_Ed [kN/m]', 'M_Ed [kNm]', 'V_Ed [kN]', 'As [cm²]', 'V_Rd,c (b=0,6) [kN]'], [(l['geschoss'], l['achse'].replace('.', ','), f"{n(l['von'])}–{n(l['bis'])} ({n(l['laenge'])})", n(l['R_Ed'], 0), n(l['M_Ed'], 0), n(l['V_Ed'], 0), n(l['As_cm2']), n(l['V_Rdc_06'], 0)) for l in g.LUECKEN])}

EG/OG1: Flurlücken 1,3 m (Querkraft ≈ V_Rd,c → Zulagebügel). **PH-Küche (x = 5,5, y 6,5–9, 2,5 m) V_Ed > V_Rd,c: Planung sollte die Wand x = 5,5 im PH bis y = 6,5 verlängern oder die NIW y = 9/Küche konstruktiv anpassen.**

## 9 Balkone OG1 (auskragend) – Isokorb, Rückverankerung

Kragplatte {n(K['d_m'] * 100, 0)} cm, OK +2,90 (= OKRD OG1), Ausladung {n(K['tiefe_m'])} m, Breite {n(K['breite_m'], 0)} m (2 Stück), Anschluss thermisch getrennt Isokorb Typ K *[A]* an der Wandachse y = 0 (Deckenrand der Decke über EG):

{tab(['Größe', 'Wert'], [
 ('Lasten', f'g_k {n(K["g_k"], 2)} (Platte 5,0 + Belag/Aufbau 0,7 [A]), q_k {n(K["q_k"])}, Schnee {n(K["schnee_k"], 2)}, Geländer 0,5 kN/m + Holm 0,5 kN/m [A]; q_d = {n(K["q_d"], 2)} kN/m²'),
 ('Einspannmoment / Querkraft (je m)', f'**m_Ed = {n(K["M_Ed_kNm_m"])} kNm/m, v_Ed = {n(K["V_Ed_kN_m"])} kN/m** (Hersteller-Tabelle Isokorb K: m_Rd, v_Rd zu prüfen)'),
 ('Zugkraft Isokorb-Stäbe', f'Z ≈ {K["Z_Isokorb_kN_m"]} kN/m (Hebelarm 0,14 m [A])'),
 ('Biegebewehrung Kragplatte (oben)', f'As ≈ {n(K["As_cm2_m"])} cm²/m'),
 ('l/d Kragarm', f'{n(K["ld"])} vorh. / {n(K["ld_grenz"])} Grenze (K = 0,4)'),
 ('Durchbiegung Kragende (quasi-ständig, Näherung)', f'{n(K["w_qp_Kragende_mm"])} mm = l/{K["l_w"]}, **ohne** Verdrehung im Isokorb (Hersteller, ggf. Überhöhung)'),
 ('Rückverankerung / Kippen (EQU)', f'Kippmoment {n(K["kipp_dst"])} kNm/m (γ 1,1/1,5) gegen Rückhaltemoment aus dem {n(K["lback"])} m tiefen Deckenfeld {n(K["kipp_stb"])} kNm/m (γ 0,9) → Sicherheit {n(K["kipp_sicherheit"])}; Zugstäbe in der 28-cm-Decke zu verankern (Verbundlänge im Feld y 0–6,5 vorhanden), Anschlussbewehrung der Decke (Stützmoment) mit dem Balkonmoment überlagern'),
 ('Offen', 'Dehnfugenabstand (11 m Plattenbreite), Isokorb-Typ/Brandschutz, Geländerverankerung, ψ-Wert (Energieausweis), Entwässerung/Gefälle im Belag, Randüberhöhung'),
])}

Die Terrassen im EG (B-EG-1/-2) liegen auf Gelände (Belag −0,03) und sind nicht tragend.

## 10 Penthouse: Terrassendecke, Öffnungen, Schneeverwehung

* Terrasse PH 26 × 2,2 m auf der Decke über OG1 (OKRD +6,00, kein Deckenversprung, Belag-OK +6,168): ständige Last {n(g.G_TD, 2)} kN/m² (leicht), **Nutzlast 4,0 + Schnee-Verwehung** am 3,8 m hohen Höhensprung (Mittel {n(g.S_TERR_MEAN, 2)}, Wandfuß {n(g.S_WAND, 2)} kN/m² mit sk-Platzhalter) → q_d = {n(g.LOADS['terrasse']['qd'], 1)} kN/m². Entwässerungsrinne vor den Türen: Deckenrand/Schwelle, Abdichtungsanschluss (ÖNORM B 7220 zu prüfen).
* PH-Öffnung 2,4 m (T-PH-06) und Glasfront: Abschnitt 7/8. PH-Dachdecke spannt in y (Süd 4,3 m) bzw. zweiachsig 5,5 × 6,5 m; keine Unterzüge außer Randüberzug.
* PH-Wände x = 5,5/20,5 (y ≥ 9 bzw. ≥ 7,8) stehen auf den OG1-Wänden (kein Versatz).

## 11 Kern, Liftschacht, Treppe, Liftüberfahrt

* **Liftschacht:** Achsen 2,0 × 2,5 m, Wände 25 cm Stahlbeton → lichte **{n(KE['lichte_breite'], 2)} × {n(KE['lichte_tiefe'], 2)} m** (Soll 1,75 × 2,25 m erfüllt). Schachtwände durchgehend von der Bodenplatte bis über das Dach; Lifttür 1,0 m in der Wand y = 6,5 (Pfeiler 0,3 m an der Wandecke).
* **Liftgrube** {n(KE['grube_ok'], 2)} m unter OKFF EG [A]: Grubenboden WU-Platte 40 cm, UK {n(KE['grube_uk'], 2)} m, d. h. {n(KE['grube_unter_bp'], 2)} m unter der Plattenunterkante der Bodenplatte (−0,56): lokale Vertiefung, weiße Wanne, Grubenwände 25 cm. Pufferlasten Hersteller.
* **Liftüberfahrt über Dach:** Überfahrt {n(g.UEBERFAHRT)} m ab OKFF PH [A] + Schachtdecke 20 cm → **Schachtkopf OK +{n(KE['ok_schachtkopf'], 2)} m = {n(KE['schachtkopf_ueber_dach'], 2)} m über Dach-OKRD (+9,10), {n(KE['schachtkopf_ueber_dach'] - (g.HO['dach']['ok_substrat_m'] - g.HO['dach']['okrd_dach_m']), 2)} m über OK Substrat, {n(KE['schachtkopf_ueber_attika'], 2)} m über OK Attika** (Raumliste/Prüfbericht B7: 0,6–1,0 m). Schachtwand-Höhe im PH {n(KE['schachtwand_hoehe_ph'], 2)} m (Dachdecke aussteifend); Anschluss Abdichtung/Attika und Gebäudehöhe klären; Lieferantendaten (Schienen-, Pufferlasten, Fangvorrichtung) fehlen.
* **Treppe** (Läufe nicht in raumliste, [A]): {T['steigungen']} Steigungen à {n(T['steigung_m'] * 100)} cm, Auftritt 28 cm, Läufe d = 20 cm: q_d {n(T['q_d'])} kN/m², M_Ed {n(T['M_Ed'])} kNm/m, As {n(T['As_cm2_m'])} cm²/m; Podeste in der 28-cm-Decke, schallentkoppelt gelagert (Tronsole). Deckenaussparung für Treppenläufe/Treppenauge festlegen.

## 12 Gründung

* **Plattengründung** WU-Stahlbeton 40 cm (OKRD {n(g.HO['bodenplatte']['okrd_m'], 2)}, UK {n(g.HO['bodenplatte']['bp_uk_m'], 2)}), Abmessung {n(GR['abmessung'][0])} × {n(GR['abmessung'][1])} m (Überstand 0,5 m [A]), Fläche {n(GR['flaeche_m2'], 0)} m²; darunter XPS 14 cm, Magerbeton 10 cm, Kies 20 cm (UK −1,00).
* **Frostschürze** (Randverdickung) bis {n(GR['frostschuerze_uk_m'], 2)} m (Frosttiefe {n(g.FROST_T, 2)} m [A], örtlich zu klären), {n(GR['frostschuerze_h_ueber_plattenuk_m'], 2)} m unter der Plattenunterkante; durchbricht die XPS-Ebene (Wärmebrücke/ψ-Wert, Schürze seitlich dämmen).
* **Lasten:** G_k ≈ {GR['G_k_gesamt_kN']} kN (inkl. Platte), Q_k (Nutzlast + 0,5 Schnee) ≈ {GR['Q_k_kN']} kN → σ_k ≈ **{GR['sig_k_kN_m2']} kN/m²**, σ_d ≈ {GR['sig_d_kN_m2']} kN/m² gegen Platzhalter σ_R,d = {n(GR['sig_Rd_platzhalter'], 0)} kN/m² (Ausnutzung {int(round(GR['ausn_sohle'] * 100))} %); Setzung grobe Größenordnung {GR['setzung_mm'][1]}–{GR['setzung_mm'][0]} mm (Es 50–20 MN/m² [A]) – **Baugrundgutachten, Grundwasser (Glantal), Radon**.
* **Bodenplatte als umgekehrte Decke** zwischen Wandlinien (5,5 m): p_net = {n(GR['platte_feld']['p_net_Ed'])} kN/m² → M_Ed ≈ {GR['platte_feld']['M_Ed']} kNm/m, As ≈ {n(GR['platte_feld']['As_cm2_m'])} cm²/m (unten/oben), V_Ed {GR['platte_feld']['V_Ed']} kN/m ≈ V_Rd,c {GR['platte_feld']['V_Rdc']} kN/m (konservativ, Statiker: Bettungsmodulverfahren, Fugenplan WU).
* **Auftrieb (Szenarien Grundwasser rel. OKFF EG [A]):**

{tab(['GW-Stand [m]', 'Wasserhöhe über UK Platte [m]', 'Auftrieb Platte [kN/m²]', 'Stabilisierung Gebäude [kN/m²]', 'Wasserhöhe über UK Grube [m]', 'Auftrieb Grube [kN/m²]', 'Stabilisierung Grube [kN/m²]', 'Ergebnis'], [
 (n(a['gw_m'], 1), n(a['h_platte_m'], 2), n(a['auftrieb_platte_kN_m2']), n(a['stab_gebaeude_kN_m2']), n(a['h_grube_m'], 2), n(a['auftrieb_grube_kN_m2']), n(a['stab_grube_kN_m2']), 'Platte ok' + ('; Grube ok' if a['grube_ok'] else '; **Grube nicht ok**')) for a in GR['auftrieb']])}

## 13 Annahmenliste

{chr(10).join(f'* **{i} {b}:** {t}' for i, b, t in g.ANNAHMEN)}

## 14 Offene Punkte

Siehe **`fragen_an_statiker.md`** ({len(g.FRAGEN)} Fragen, davon {len([x for x in g.FRAGEN if x['prio'] == 'K'])} kritisch). Nicht bearbeitet: Bewehrungsführung/Pläne, Brand-/Schallschutznachweise, Fundamentplan mit Setzungsberechnung, Lift-/Haustechnik-Lasten, Bauzustände.
"""
open(os.path.join(HERE, 'tragwerk.md'), 'w').write(md)

# ---------------------------------------------------------------- Fragen
prio = {'K': 'kritisch (Entwurf/Planung hängt davon ab)', 'W': 'wichtig', 'N': 'normal'}
fm = ['# Fragen an den Statiker (Tragwerksplaner)', '',
      'Vorbemessung St. Veit an der Glan – Entwurfsstand v2, 2026-11-29. Rechnerische Basis jeweils aus `tragwerk.md` / `tragwerk.json` (Näherungen, Annahmen [A], Platzhalter). Prio: K = kritisch, W = wichtig, N = normal.', '']
for pk in ('K', 'W', 'N'):
    fm += [f'## {prio[pk]}', '', tab(['Nr.', 'Bezug', 'Frage', 'Rechnerische Basis (Vorbemessung)'], [(x['nr'], x['bezug'], x['frage'], x['basis']) for x in g.FRAGEN if x['prio'] == pk]), '']
fm += ['## Nötige Eingangsdaten (von Planung/Bauherr/Gutachter)', '',
       '* Baugrundgutachten: Bodenschichten, Grundwasser (HQ-Bereich Glan), Frosttiefe, Sohlwiderstand/Steifemodul, Radon.',
       '* Lastannahmen: Schneelastzone, Windzone, Erdbebenzone/Baugrundklasse (St. Veit an der Glan), Nutzlasten Technikräume, PV/Gründach-Auflast.',
       '* Hersteller: Aufzug (Überfahrt, Grube, Schienen-/Pufferlasten), Isokorb-Typ, Glasfront (zulässige Durchbiegung), Treppenlager (Tronsole).',
       '* Planung: Türhöhe (angesetzt 2,10 m), Treppen-/Deckenaussparungen, Position PH-Wand x = 5,5 (Lücke y 6,5–9), Wandversatz PH-Südwand, Attika-/Dachranddetail.', '']
open(os.path.join(HERE, 'fragen_an_statiker.md'), 'w').write('\n'.join(fm))
print('tragwerk.md, fragen_an_statiker.md geschrieben')
