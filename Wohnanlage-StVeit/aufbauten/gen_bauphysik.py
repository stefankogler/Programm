#!/usr/bin/env python3
"""Erzeugt bauphysik.md: Wärmebrücken-Liste (ψ nur Annahme), Glaser-Überschlag (Dampfdiffusion, Annahmen),
sommerlicher Wärmeschutz (offener Nachweis), Schallschutz-Überschlag (Massegesetz grob).
Eingaben: aufbauten.json, ../entwurf_final/raumliste.json (v3). Alle Werte ANNAHME [A], Ergebnisse 'zu prüfen'."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
AUF = {a['id']: a for a in json.load(open(P('aufbauten.json'), encoding='utf-8'))['aufbauten']}
RL = json.load(open(P('../entwurf_final/raumliste.json'), encoding='utf-8'))

def f(x, n=2): return f"{x:.{n}f}".replace('.', ',').replace('-', '−')

# ------------------------------------------------------------------ Glaser --------------------------------------------
def ps(t):   # Sättigungsdampfdruck [Pa] (Magnus, EN ISO 13788)
    return 610.5 * math.exp(17.269 * t / (237.3 + t)) if t >= 0 else 610.5 * math.exp(21.875 * t / (265.5 + t))

KL = {'tau': dict(ti=20.0, phii=0.50, te=-10.0, phie=0.80, tage=60),
      'verd': dict(ti=12.0, phii=0.70, te=12.0, phie=0.70, tage=90)}
D0 = 2.0e-10   # kg/(m s Pa) Wasserdampf-Diffusionsleitkoeffizient Luft (A, EN ISO 13788)

def glaser(layers, rsi, rse, name):
    """layers von INNEN nach AUSSEN: (Name, d_mm, lambda|None, mu|None, sd_fix|None). Liefert dict mit Knoten und Tauwasser."""
    k = KL['tau']
    R = [d / 1000 / lam for (_, d, lam, mu, sd) in layers if lam]
    RT = rsi + sum(R) + rse
    dth = k['ti'] - k['te']
    nodes = []; cumR = rsi; cumsd = 0.0
    th = k['ti'] - dth * cumR / RT
    nodes.append(dict(name='Innenoberfläche', th=th, sd=0.0))
    rows = []
    for (n, d, lam, mu, sd) in layers:
        s_d = sd if sd is not None else mu * d / 1000
        if lam: cumR += d / 1000 / lam
        cumsd += s_d
        th = k['ti'] - dth * cumR / RT
        nodes.append(dict(name=f"nach {n}", th=th, sd=cumsd, ps=ps(th)))
        rows.append((n, d, lam, mu, s_d, th, ps(th)))
    nodes[0]['ps'] = ps(nodes[0]['th'])
    pi, pe = k['phii'] * ps(k['ti']), k['phie'] * ps(k['te'])
    n = len(nodes) - 1
    # straffer Faden unter der Sättigungslinie (Glaser-Konstruktion)
    path = [(0, pi)]; cur = 0; pc = pi
    planes = []
    while True:
        best = None
        for j in range(cur + 1, n + 1):
            pj = pe if j == n else nodes[j]['ps']
            sl = (pj - pc) / (nodes[j]['sd'] - nodes[cur]['sd'])
            if best is None or sl < best[0] - 1e-12: best = (sl, j, pj)
        sl, j, pj = best
        path.append((j, pj))
        if j == n: break
        planes.append(j); cur, pc = j, pj
    # Tauwasser je Ebene
    res = []
    t_t = k['tage'] * 86400
    for idx, c in enumerate(planes):
        (jp, pp), (jc, pcn), (jn, pn) = path[idx], path[idx + 1], path[idx + 2]
        s_prev, s_c, s_next = nodes[jp]['sd'], nodes[jc]['sd'], nodes[jn]['sd']
        g_in = D0 * (pp - pcn) / (s_c - s_prev); g_out = D0 * (pcn - pn) / (s_next - s_c)
        m_t = max(0.0, (g_in - g_out) * t_t) * 1000    # g/m2
        # Verdunstung (12 °C, 70 %), Ebene mit ps(12 °C)
        kv = KL['verd']; pv = ps(kv['ti']); pvi = kv['phii'] * pv
        g_ev = D0 * (pv - pvi) / nodes[c]['sd'] + D0 * (pv - pvi) / (nodes[n]['sd'] - nodes[c]['sd'])
        m_v = g_ev * kv['tage'] * 86400 * 1000
        res.append(dict(ebene=nodes[c]['name'], sd_ebene=nodes[c]['sd'], th=nodes[c]['th'], ps=nodes[c]['ps'], p=pcn, tau_g=m_t, verd_g=m_v))
    return dict(name=name, RT=RT, U=1 / RT, rows=rows, pi=pi, pe=pe, nodes=nodes, planes=res, sd_ges=nodes[n]['sd'],
                path=path)

def mdtab(g):
    out = ['| Schicht (innen → außen) | d [mm] | λ [W/mK] | μ / sd [m] | sd [m] | θ nach Schicht [°C] | p_s [Pa] |', '|---|---:|---:|---:|---:|---:|---:|']
    out.append(f"| Innenoberfläche (θi 20, φ 50 %: p_i = {f(g['pi'],0)} Pa) | | | | 0,00 | {f(g['nodes'][0]['th'],1)} | {f(g['nodes'][0]['ps'],0)} |")
    for (n, d, lam, mu, sd, th, p_s) in g['rows']:
        mus = f"μ {mu:g}" if mu else 'sd fest'
        out.append(f"| {n} | {f(d,1).replace(',0','') if d>=1 else f(d,2)} | {f(lam,3) if lam else '-'} | {mus} | {f(sd,2)} | {f(th,1)} | {f(p_s,0)} |")
    out.append(f"| Außen (θe −10, φ 80 %: p_e = {f(g['pe'],0)} Pa) | | | | {f(g['sd_ges'],2)} | | |")
    return '\n'.join(out)

def res_txt(g, grenz=500.0):
    if not g['planes']:
        return f"Ergebnis: **kein Tauwasser** (Dampfdruckverlauf liegt überall unter der Sättigungslinie; sd gesamt {f(g['sd_ges'],1)} m). zu prüfen."
    s = []
    for pl in g['planes']:
        s.append(f"Tauebene „{pl['ebene']}“ (sd {f(pl['sd_ebene'],1)} m, θ {f(pl['th'],1)} °C, p_s {f(pl['ps'],0)} Pa): Tauwasser {f(pl['tau_g'],1)} g/m² in 60 Tagen; Verdunstung {f(pl['verd_g'],1)} g/m² in 90 Tagen")
    ok = all(pl['verd_g'] >= pl['tau_g'] for pl in g['planes']) and sum(pl['tau_g'] for pl in g['planes']) <= grenz
    return '; '.join(s) + f". Ergebnis: Verdunstung ≥ Tauwasser: **{'ja' if all(pl['verd_g'] >= pl['tau_g'] for pl in g['planes']) else 'NEIN'}**, Tauwasser ≤ {grenz:g} g/m² (A): **{'ja' if sum(pl['tau_g'] for pl in g['planes']) <= grenz else 'NEIN'}** – insgesamt „zu prüfen“."

AW = AUF['AW']; FD = AUF['FD']; TD = AUF['TD']
sdb = lambda s: (s, None, None, None, None)
# AW innen -> außen
g_aw = glaser([('Innenputz Kalk-Gips', 15, 0.7, 10, None), ('Stahlbeton', 200, 2.5, 100, None),
               ('Mineralwolle-WDVS', 160, 0.036, 1, None), ('Außenputz Silikonharz', 5, 0.8, 50, None)], 0.13, 0.04, 'Außenwand AW 38')
def dach(dpir, mu_pir, lam_pir, sd_ds, name):
    return glaser([('Deckenputz', 10, 0.7, 10, None), ('Stahlbeton', 280, 2.5, 100, None),
                   (f'Dampfsperre Bitumen (sd {sd_ds:g} m)', 5, 0.17, None, sd_ds),
                   (f'Dämmung {name} {dpir:g} mm', dpir, lam_pir, mu_pir, None),
                   ('Abdichtung Bitumen 2-lagig (sd 100 m)', 8, 0.17, None, 100.0)], 0.10, 0.04, name)
g_fd = dach(200, 50, 0.038, 100.0, 'EPS-W 25')
g_fd2 = dach(200, 50, 0.038, 1500.0, 'EPS-W 25')
g_td = dach(110, 60, 0.022, 100.0, 'PIR')
g_td2 = dach(110, 60, 0.022, 1500.0, 'PIR')
# AW-Variante mit höherem μ Mineralwolle / STB wäre nicht kritisch; Beton μ 150 als Sensitivität
g_aw2 = glaser([('Innenputz Kalk-Gips', 15, 0.7, 10, None), ('Stahlbeton', 200, 2.5, 70, None),
                ('Mineralwolle-WDVS', 160, 0.036, 1, None), ('Außenputz Silikonharz', 5, 0.8, 50, None)], 0.13, 0.04, 'AW STB μ 70')

# ------------------------------------------------------------------ Wärmebrücken ------------------------------------------
aw_len = {g: sum(w['laenge_m'] for w in RL[g]['waende'] if w['typ'] == 'AW') for g in ('EG', 'OG1', 'PH')}
win_per = sum(2 * (w['breite_m'] + w['hoehe_m']) for g in ('EG', 'OG1', 'PH') for w in RL[g]['fenster'])
win_area = sum(w['breite_m'] * w['hoehe_m'] for g in ('EG', 'OG1', 'PH') for w in RL[g]['fenster'])
n_win = sum(len(RL[g]['fenster']) for g in ('EG', 'OG1', 'PH'))
ft_ph = [w for w in RL['PH']['fenster'] if w['art'] in ('FT', 'EV') and w['wand'] == 'Süd']
ph_th_len = sum(w['breite_m'] for w in ft_ph)
aw_area = sum(w['laenge_m'] * (w['z_bis_m'] - w['z_von_m']) for g in ('EG', 'OG1', 'PH') for w in RL[g]['waende'] if w['typ'] == 'AW')
aw_net = aw_area - win_area
a_fd = 26.0 * (13 - 2.2); a_td = 26.0 * 2.2; a_bp = 26.0 * 13
dach_len = 26.0 + 2 * (13 - 2.2) + 26.0
# Geometrie v3 (raumliste.json): Gebäude 26 x 13, PH y 2,2 bis 13, Terrassenstreifen y 0 bis 2,2 (Dach über OG1), Balkone OG1 2 x 11 m
H = RL['meta']['hoehen']
ok_att = H['dach']['ok_attika_m']; okrd_ph = H['okrd_m']['PH']; okrd_og1 = H['okrd_m']['OG1']
perim = 2 * (26.0 + 13.0)
balk_len = 2 * 11.0
terr_rand = 26.0 + 2 * 2.2                                   # Südkante + Ost-/Westkante des Terrassenstreifens
def tuer_len(g, arten=('FT',)):
    return sum(w['breite_m'] for w in RL[g]['fenster'] if w['art'] in arten and w['wand'] == 'Süd')
tue_og1, tue_eg = tuer_len('OG1'), tuer_len('EG')
haustuer = [t for t in RL['EG']['tueren'] if t.get('art') == 'Haustür']
haustuer_len = sum(t['breite_m'] for t in haustuer)
lift = [r for r in RL['EG']['raeume'] if r['id'] == 'K:LI'][0]
lift_per = 2 * ((lift['rect'][2] - lift['rect'][0]) + (lift['rect'][3] - lift['rect'][1]))
# Außenecken: Nord-Ecken (2): Sockel 0,00 bis OK Attika; Südecken EG/OG1 (2): bis Terrassen-Rohdecke OK; Südecken PH (2): Rohdecke Terrasse bis OK Attika
ecken = 2 * (ok_att - 0.0) + 2 * (okrd_ph - 0.0) + 2 * (ok_att - okrd_ph)
W2_len = (perim - balk_len) + (26.0 + 2 * (13 - 2.2))
WB = [  # (Nr, Stelle, Länge/Anzahl, Einheit, ψ-Annahme, Bandbreite, Detail, Hinweis)
    ('W1', 'Sockel / Wandfuß EG: Gelände −0,30, Sockel bis ≥ 0,00 (Perimeter-/Sockeldämmung XPS im Spritzwasserbereich, bündig zum WDVS)', aw_len['EG'], 'm', 0.05, '0,00 bis 0,10', 'Sockel, Bodenplatte', 'v3: XPS-Sockel/Perimeter von −0,70 (UK Platte) bis ≥ 0,00 (30 cm über Gelände) durchgehend, darüber Mineralwolle-WDVS ab Sockelprofil; Unterbrechung am Plattenrand erhöht ψ deutlich; Türbereiche siehe W4, W10, W11'),
    ('W2', 'Geschossdecken-Einbindung in die Außenwand (WDVS durchlaufend): Decke über EG (Umfang ohne Balkone) und Decke über OG1 (PH-Nord, -Ost, -West)', W2_len, 'm', 0.02, '0,00 bis 0,05', 'Fenster, WTW', f'Decke über EG: {f(perim - balk_len,1)} m (Umfang {f(perim,0)} m minus Balkone {f(balk_len,0)} m, dort W5); Decke über OG1: {f(26.0 + 2 * (13 - 2.2),1)} m; Südseite siehe W12; durchlaufende Außendämmung (A)'),
    ('W3', 'Fensteranschluss (Einbau in der Dämmebene, Laibungsdämmung)', win_per, 'm Umfang', 0.03, '0,01 bis 0,05', 'Fenster', 'ψ_Einbau abhängig von Profil/Montage; bei Einbau in Wandebene 0,06 bis 0,10 (nicht gewählt)'),
    ('W4', 'Terrassentür-Schwelle mit Rinne (PH-Terrasse, Rohdecke 2 % geneigt, Knick an der Tür)', ph_th_len, 'm', 0.15, '0,10 bis 0,25', 'Schwelle', 'v3: PIR 110 mm konstant, unter der Rinne reduziert; Absatz 3,2 cm, Abdichtung nur mit Rinne + Überdachung (Ausnahme): kritisch'),
    ('W5', 'Balkon-Kragplatte OG1 mit Isokorb K (Platte 20 cm, 2 % geneigt)', balk_len, 'm', 0.15, '0,10 bis 0,25', 'Balkon-Isokorb', 'Herstellerwert Isokorb im Energieausweis; Neigung ändert den Isokorb-Anschluss nicht; ohne thermische Trennung ca. 0,6 bis 1,0'),
    ('W6', 'Attika PH-Dach (gedämmt, innen und außen)', dach_len, 'm', 0.10, '0,05 bis 0,20', 'Attika', 'Attika-Innendämmung 6 cm (A) vorausgesetzt'),
    ('W7', 'Wohnungstrenn-/Kernwand durch die Außenwand (WDVS durchlaufend)', 2 * 3 * 2.82, 'm', 0.02, '0,00 bis 0,05', 'WTW an AW', 'Annahme: 2 Wände x 3 Geschosse x 2,82 m (unverändert gegenüber v2)'),
    ('W8', 'Liftschachtkopf/Dachdurchdringung (Schachtkopf 0,90 über Dach, OK 10,35)', lift_per, 'm', 0.10, '0,05 bis 0,20', 'Dach/Lift', f'v3: Umfang Schacht {f(lift["rect"][2]-lift["rect"][0],1)} x {f(lift["rect"][3]-lift["rect"][1],1)} m (A) = {f(lift_per,1)} m (v2: 8,0 m); zusätzlich freie Schachtkopf-Hülle {f(lift_per * 0.9,1)} m² Mantel + Decke, Dämmaufbau der Schachtkopfdecke nicht festgelegt; Rohrdurchdringungen χ ≈ 0,02 bis 0,10 W/K'),
    ('W9', 'Außenecken (Außenmaß bezogen)', ecken, 'm', -0.05, '−0,08 bis −0,03', '-', f'geometrisch, günstig; je nach Bezugsmaß; 2 Nordecken bis OK Attika {f(ok_att,2)}, 2 Südecken EG/OG1 bis Terrassen-Rohdecke {f(okrd_ph,2)}, 2 PH-Südecken {f(okrd_ph,2)} bis {f(ok_att,2)}'),
    ('W10', 'Balkontür-/Terrassentür-Schwellen Süd (OG1 mit Rinne wie Terrasse; EG Stufe 0,20 offen), nur Fenstertüren FT', tue_og1 + tue_eg, 'm', 0.15, '0,10 bis 0,25', 'Schwelle, Balkon', f'v3 neu: OG1 {f(tue_og1,1)} m, EG {f(tue_eg,1)} m; ψ wie W4 (A); EV-Raumverglasungen nicht eingerechnet, Schwellenlösung EG offen'),
    ('W11', 'Eingangsschwelle Haustür Nord mit Rinne (Belag außen −0,02)', haustuer_len, 'm', 0.15, '0,10 bis 0,25', 'Eingang', 'v3 neu: Absatz 2 cm, Abdichtung nur ca. 2 cm über Belag; Garage/Zugang (E-2) im Nebengebäude nicht eingerechnet'),
    ('W12', 'Terrassenrand Südkante und Ost-/Westkante (Attika/Randanschluss der geneigten Terrassen-Rohdecke, Detail offen)', terr_rand, 'm', 0.10, '0,05 bis 0,20', 'Attika (ähnlich)', 'v3 neu: Randanschluss/Attika Südkante der Terrasse ist offen (HOEHEN.md); ψ wie Attika W6 (A); Rohdecke 5,956 am Südrand'),
]
sum_psil = sum(w[2] * w[4] for w in WB)
HT_FL = AUF['AW']['U'] * aw_net + AUF['FD']['U'] * a_fd + AUF['TD']['U'] * a_td + AUF['BP']['U'] * a_bp
dUWB = sum_psil / (aw_net + a_fd + a_td + a_bp)

# ------------------------------------------------------------------ Sommer -----------------------------------------------
# Fensterflächenanteile aus raumliste.json (Rohbauöffnungen, keine Glasflächen; Raumfläche bis Wandachse) - KEIN Nachweis
rooms = {r['id']: r for g in ('EG', 'OG1', 'PH') for r in RL[g]['raeume']}
def orient_of(w):   # Außenwand-Ausrichtung aus dem Linienzug: y = const -> Nord/Süd (y = 0 bzw. PH 2,2 = Süd), x = const -> West/Ost
    (x0, y0), (x1, y1) = w['linienzug']
    if abs(y0 - y1) < 1e-9: return 'Süd' if y0 < 6.5 else 'Nord'
    return 'West' if x0 < 13 else 'Ost'
ORI = ('Süd', 'West', 'Ost', 'Nord')
fass = {}      # (Geschoss, Ausrichtung) -> [AW-Fläche brutto, Fensterfläche]
for g in ('EG', 'OG1', 'PH'):
    for w in RL[g]['waende']:
        if w['typ'] != 'AW': continue
        o = orient_of(w); fass.setdefault((g, o), [0.0, 0.0])[0] += w['laenge_m'] * (w['z_bis_m'] - w['z_von_m'])
    for w in RL[g]['fenster']:
        fass.setdefault((g, w['wand']), [0.0, 0.0])[1] += w['breite_m'] * w['hoehe_m']
rows_s = []    # je Aufenthaltsraum (Wohnen/Schlafen) mit Fenstern
for g in ('EG', 'OG1', 'PH'):
    byroom = {}
    for w in RL[g]['fenster']:
        r = rooms.get(w['raum'])
        if not r or r['typ'] not in ('Wohnen', 'Schlafen'): continue
        d_ = byroom.setdefault(w['raum'], {o: 0.0 for o in ORI}); d_[w['wand']] += w['breite_m'] * w['hoehe_m']
    for rid, d_ in byroom.items():
        r = rooms[rid]; rows_s.append((g, rid, r['name'], r['flaeche_m2'], d_))
phi = 46.77   # geografische Breite St. Veit an der Glan, ca. (A)
dekl = 23.44
h_som, h_eq, h_win = 90 - phi + dekl, 90 - phi, 90 - phi - dekl
def schatten(a, d, h, hoehe):   # Überstand a [m], Abstand Fenster-OK bis Plattenunterkante d [m], Sonnenhöhe h [°], Fensterhöhe [m] -> verschatteter Anteil (Südfassade, Sonne senkrecht zur Wand)
    return max(0.0, min(1.0, (a * math.tan(math.radians(h)) - d) / hoehe))
kp_uk = RL['meta']['hoehen']['balkon_og1']['kragplatte_uk_m']     # UK Kragplatte am Anschluss 2,70 (am Rand 2,656)
kp_uk_r = RL['meta']['hoehen']['balkon_og1']['kragplatte_uk_rand_m']
# EG-Südfenster unter den Balkonen (x 0-11, 15-26): FT 2,2 m, EV 2,4 m, Brüstung 0
eg_ft = {w['art']: w['hoehe_m'] for w in RL['EG']['fenster'] if w['wand'] == 'Süd' and w['art'] in ('FT', 'EV')}

# ------------------------------------------------------------------ Schall -----------------------------------------------
def rw_berger(m): return 32.4 * math.log10(m) - 26
def rw_din(m): return 28 * math.log10(m) - 18
def rw_mass(m, fq=500): return 20 * math.log10(m * fq) - 47
def f0_vs(m1, m2, d_m): return 60 * math.sqrt((1 / m1 + 1 / m2) / d_m)
m_wtw = 0.25 * 2400; m_gd = 0.28 * 2400
m_gk = 0.025 * 850             # GK 2 x 12,5 mm, ρ ≈ 850 (A): kg/m²
f0 = f0_vs(m_wtw, m_gk, 0.05)
ln_eq = 164 - 35 * math.log10(m_gd)
m_est = 0.065 * 2000
f0_est = 160 * math.sqrt(10 / m_est)   # s' 10 MN/m³ (A)
dLw = 30 * math.log10(500 / f0_est)

now = '2026-11-29'
md = []
A = md.append
A('# Bauphysik – Überschlag (Entwurfsstand ' + now + ')\n')
A('Projekt: Mehrparteienhaus St. Veit an der Glan (480 m, Kärnten). Grundlage: `aufbauten.json` (U-Werte nach EN ISO 6946), `../entwurf_final/raumliste.json` (Geometrie, Höhensystem v3), `DETAILS.md` (Anschlussdetails). Erzeugt mit `gen_bauphysik.py` (Python).\n')
A('> **Alle Werte sind Annahmen [A] bzw. grobe Überschläge und ersetzen keinen Nachweis.** ψ-Werte sind Annahmen aus der Erinnerung (typische Größenordnungen), keine Herstellerwerte und keine Wärmebrückenberechnung. Stoffwerte (μ, λ, ρ) und die Normbezüge (ÖNORM B 8110-2/-3, EN ISO 13788, EN ISO 10211, ÖNORM B 8115, OIB-RL 5/6) sind nicht am Normtext verifiziert: **zu prüfen** durch Bauphysiker.\n')

A('## 1. U-Werte (neu gerechnet, EN ISO 6946)\n')
A('| Bauteil | U [W/m²K] | R_T [m²K/W] | Anmerkung |\n|---|---:|---:|---|')
for i in ('AW', 'WTW', 'STW', 'GD', 'FD', 'TD', 'BP'):
    a = AUF[i]
    an = {'GD': 'Wärmestrom nach oben, Rsi = Rse = 0,10 (vorher 0,17/0,17: 0,36)', 'BP': 'ohne Erdreichwirkung (EN ISO 13370 zu prüfen)',
          'FD': 'mittlere Dämmdicke 20 cm; Tiefpunkt 14 cm: U ≈ 0,25 (lokal)'}.get(i, '')
    if i == 'TD':
        an = (f"PIR 110 mm konstant, daher U überall gleich (v2: Mittel 0,157, dünnste Stelle 0,187); mit λ 0,023 {f(a['U_varianten']['pir_110mm_lambda_0023'],3)}; "
              f"Grenze 0,20 wird bei λ > {f(a['U_varianten']['lambda_grenze_u_020_bei_110mm'],4)} W/mK überschritten (Reserve gering)")
    A(f"| {i} {a['name']} | {f(a['U'],3)} | {f(a['R_T'],2)} | {an} |")
A('| BA Balkon OG1 (Kragplatte, Isokorb K [A]) | nicht erforderlich | - | Anschluss siehe DETAILS.md |\n')

A('## 2. Wärmebrücken-Liste (ψ nur Annahme)\n')
A('Längen aus `raumliste.json` bzw. Annahme. ψ-Werte sind **Annahmen [A]** (Größenordnung, keine Berechnung nach EN ISO 10211); im Energieausweis sind die Werte der Wärmebrückenberechnung/Herstellerangaben anzusetzen. Reihung nach erwarteter Relevanz in der Liste nicht festgelegt.\n')
A('| Nr | Wärmebrücke | Länge | ψ [W/mK] (A) | Bandbreite (A) | Detail | Hinweis |\n|---|---|---:|---:|---|---|---|')
for (nr, st, l, u, psi, bb, det, hin) in WB:
    A(f"| {nr} | {st} | {f(l,1)} {u} | {f(psi,2)} | {bb} | {det} | {hin} |")
A(f"\nÜberschlag Σψ·l = **{f(sum_psil,1)} W/K** (Annahmen). Zum Vergleich der Flächen-Leitwert U·A der opaken Hülle (AW netto {f(aw_net,0)} m² abzüglich Fenster {f(win_area,0)} m², Dach FD {f(a_fd,0)} m², Terrasse TD {f(a_td,0)} m², Bodenplatte {f(a_bp,0)} m², Fenster ohne Uw nicht enthalten, Fensterfläche aus Rohbauöffnungen): {f(HT_FL,1)} W/K. Bezogen auf {f(aw_net + a_fd + a_td + a_bp,0)} m² Hüllfläche entspricht Σψ·l einem Zuschlag ΔU_WB ≈ **{f(dUWB,3)} W/m²K** (Annahme; nur Orientierung, kein Nachweis, zu prüfen). Die größten Posten sind erwartungsgemäß Balkon-Isokorb, Fensteranschlüsse und Attika; hier liegt auch der Optimierungshebel.\n")
A('Konstruktive Hinweise: Fenster in der Dämmebene (Einbau-ψ gering), Perimeterdämmung bündig zum WDVS, thermisch getrennte Balkonplatten, gedämmte Attika, Rinnen/Schwellen (Terrasse, Balkon, Haustür) als kritische Punkte; Terrassenrand Südkante ist noch nicht detailliert. Nicht berechnet und **zu prüfen**: Liftgrube (Bodenplatte lokal tiefer), Rollladenkästen/Raffstorekästen (nicht festgelegt), Geländerbefestigungen, PV-Aufständerung, Dämmaufbau Schachtkopfdecke, Garage/Zugang Nebengebäude (E-2).\n')

A('## 3. Tauwasser-/Glaser-Überschlag\n')
A('Verfahren: stationäres Glaser-Verfahren, Python (`gen_bauphysik.py`), Sättigungsdampfdruck nach Magnus-Formel, Diffusionsleitkoeffizient Luft δ₀ = 2,0·10⁻¹⁰ kg/(m·s·Pa). Straffer Faden unter der Sättigungslinie, Tauwasser je Tauebene aus Dampfstromdifferenz.\n')
A('**Annahmen [A] (nicht verifiziert):**\n')
A('- Tauperiode 60 Tage: innen θ 20 °C / φ 50 %, außen θ −10 °C / φ 80 % (klassische Glaser-Randbedingung; ÖNORM B 8110-2 und die Klimadaten St. Veit/Kärnten (kalte Beckenlage, Auslegung evtl. −15 °C) sind **zu prüfen**).\n- Verdunstungsperiode 90 Tage: innen und außen 12 °C / 70 %, Tauebene gesättigt (p_s 12 °C = ' + f(ps(12), 0) + ' Pa).\n- Dampfdiffusionswiderstandszahlen μ typische Werte: Stahlbeton 100 (70/150), Kalk-Gips-Innenputz 10, Silikonharzputz 50, Mineralwolle 1, EPS-W 25 μ 50, PIR μ 60, Abdichtung Bitumen 2-lagig sd 100 m, Dampfsperre Bitumen sd 100 m (Variante 1500 m mit Alu-Einlage). Alle μ/sd sind Annahmen, Herstellerwerte **zu prüfen**.\n- Grenzwert Tauwasser (aus Erinnerung, DIN 4108-3-Praxis): Verdunstung ≥ Tauwasser, Tauwasser ≤ 500 g/m² bei Anreicherung an kapillar nicht aufnahmefähigen Schichten (hier als Anhalt, **zu prüfen**).\n- Nicht erfasst: Baufeuchte (Stahlbeton, Estrich), Konvektion (Luftdichtheit), Strahlungsgewinne, Feuchtespeicherung, kapillare Vorgänge, Gründach-Wasserhaushalt.\n')
A('### 3.1 Außenwand AW 38 (Stahlbeton + WDVS Mineralwolle)\n')
A(mdtab(g_aw)); A('')
A(res_txt(g_aw) + f" Sensitivität μ Stahlbeton 70 (sd gesamt {f(g_aw2['sd_ges'],1)} m): {'ebenfalls kein Tauwasser' if not g_aw2['planes'] else 'Tauwasser, siehe Zusammenfassung'}.\n")
A('Bewertung: Die diffusionsdichte Schicht (Stahlbeton, sd 20 m) liegt innen, die Dämmung außen und diffusionsoffen: erwartungsgemäß unkritisch. Offen: Sockelbereich (XPS, Spritzwasser), Anschluss Fenster, Luftdichtheit der Betonschale und der Fugen.\n')
A('### 3.2 Flachdach FD (Warmdach, Gründach) – Bauteil von innen nach außen\n')
A(mdtab(g_fd)); A('')
A('Variante Dampfsperre sd 100 m (Annahme Standard): ' + res_txt(g_fd) + '\n')
A('Variante Dampfsperre sd 1500 m (Alu-Einlage, Annahme): ' + res_txt(g_fd2) + '\n')
A('Bewertung: Beim Warmdach ist die äußere Abdichtung diffusionsdicht, das Tauwasser fällt an der Unterseite der Abdichtung an und kann nur nach innen verdunsten. Ob der Aufbau funktioniert, hängt vom Verhältnis der sd-Werte (Dampfsperre ≫ Abdichtung), der Einbaufeuchte der Dämmung und der Austrocknung der Stahlbeton-Rohdecke (Baufeuchte) ab. Ergebnis des Glaser-Überschlags: siehe oben, **zu prüfen**; ein hygrothermischer Nachweis nach EN 15026/WUFI ist empfohlen (Prüfbericht B7).\n')
A('### 3.3 Terrasse TD (Warmdach, PIR λ 0,022 [A], konstant 110 mm, Rohdecke 2 % geneigt)\n')
A(mdtab(g_td)); A('')
A('Variante Dampfsperre sd 100 m: ' + res_txt(g_td) + '\n')
A('Variante Dampfsperre sd 1500 m (Alu-Einlage): ' + res_txt(g_td2) + '\n')
A('Die Neigung der Rohdecke (2 % nach Süden, v3) ändert den eindimensionalen Schichtaufbau nicht: PIR überall 110 mm, daher gilt das Ergebnis für die ganze Terrassenfläche (v2: Dämmung 110 bis 154 mm, zusätzlich Variante Mittelwert 132 mm; entfällt). Belag und Stelzlager (Luftraum, Splitt-/Drainschicht) sind nicht angesetzt.\n')
A('Bewertung: wie FD; PIR mit Alukaschierung ist praktisch dampfdicht, die Terrasse mit Rinne, Stelzlagern und Belag verdunstet nach außen kaum. Die Rinne (Rinnenkörper mit reduzierter Dämmung) ist eine konstruktive Schwachstelle für Tauwasser und Wärmebrücke. Am geneigten Südrand liegt der Aufbau tiefer (Rohdecke 5,956), die Wärmedämmschicht bleibt gleich dick; Wasseransammlung auf der Dampfsperre am Tiefpunkt (Baufeuchte) ist bei der Ausführung zu vermeiden. **zu prüfen** (EN 15026, Herstellerangaben PIR).\n')
A('### 3.4 Zusammenfassung Glaser (alle Ergebnisse „zu prüfen“)\n')
A('| Bauteil | Variante | Tauebene(n) | Tauwasser [g/m²] | Verdunstung [g/m²] | Glaser-Ergebnis |\n|---|---|---|---:|---:|---|')
def line(bt, var, g):
    if not g['planes']:
        A(f"| {bt} | {var} | keine | 0 | - | kein Tauwasser |")
    for pl in g['planes']:
        ok = pl['verd_g'] >= pl['tau_g'] and pl['tau_g'] <= 500
        A(f"| {bt} | {var} | {pl['ebene']} | {f(pl['tau_g'],1)} | {f(pl['verd_g'],1)} | {'rechnerisch ok' if ok else 'NICHT erfüllt'}, zu prüfen |")
line('AW', 'μ Beton 100', g_aw); line('AW', 'μ Beton 70', g_aw2)
line('FD', 'Dampfsperre sd 100 m', g_fd); line('FD', 'Dampfsperre sd 1500 m', g_fd2)
line('TD', 'Dampfsperre sd 100 m, 110 mm', g_td); line('TD', 'Dampfsperre sd 1500 m, 110 mm', g_td2)
A('')

A('## 4. Sommerlicher Wärmeschutz – **offener Nachweis** (Fensterflächenanteile aus `raumliste.json` v3)\n')
A('Ein Nachweis nach ÖNORM B 8110-3 ist **nicht geführt**. Eingangsdaten fehlen (g-Wert/Uw, Sonnenschutz und dessen Steuerung, Rahmenanteil, Lüftungskonzept inkl. Nachtlüftung, Nutzerdaten, speicherwirksame Masse je Raum, Klimadaten Kärnten, Anforderungswert nach OIB-RL 6/Landesrecht). Unten stehen nur die aus der Raumliste ableitbaren Flächenanteile; sie sind **keine Bewertung gegen einen Grenzwert**.\n')
A('Fensterfläche = Rohbauöffnung (Breite x Höhe laut Raumliste, **nicht** Glasfläche), Bezugsfläche = Raumfläche bis Wandachse (größer als die Nettofläche: die Anteile sind eher unterschätzt). Gesamtfläche je Geschoss aller Fenster, auch Kern.\n')
A('**Fassaden** (AW brutto = Länge x Höhe aus den Außenwänden, Fensterfläche = alle Fenster der Ausrichtung):\n')
A('| Geschoss | Ausrichtung | AW brutto [m²] | Fensterfläche [m²] | Anteil |\n|---|---|---:|---:|---:|')
for g in ('EG', 'OG1', 'PH'):
    for o in ORI:
        if (g, o) not in fass: continue
        a_, w_ = fass[(g, o)]
        A(f"| {g} | {o} | {f(a_,1)} | {f(w_,1)} | {f(100*w_/a_,0) if a_ else '-'} % |")
tot_a = sum(v[0] for v in fass.values()); tot_w = sum(v[1] for v in fass.values())
A(f"| gesamt | alle | {f(tot_a,1)} | {f(tot_w,1)} | {f(100*tot_w/tot_a,0)} % |")
A('')
A('**Aufenthaltsräume** (Wohnen/Schlafen) mit Fenstern; Anteil = Fensterfläche / Raumfläche:\n')
A('| Geschoss | Raum | Raumfläche [m²] | Fenster S [m²] | W [m²] | O [m²] | N [m²] | Anteil Süd | Anteil gesamt |\n|---|---|---:|---:|---:|---:|---:|---:|---:|')
for g, rid, nm, af, d_ in rows_s:
    tot = sum(d_.values())
    A(f"| {g} | {rid} ({nm}) | {f(af,1)} | {f(d_['Süd'],1)} | {f(d_['West'],1)} | {f(d_['Ost'],1)} | {f(d_['Nord'],1)} | {f(100*d_['Süd']/af,0)} % | {f(100*tot/af,0)} % |")
A('')
mxs = max(rows_s, key=lambda r_: r_[4]['Süd'] / r_[3])
top = sorted(rows_s, key=lambda r_: -sum(r_[4].values()) / r_[3])[:4]
A('Höchste Gesamtanteile: ' + '; '.join(f"{r_[0]} {r_[1]} ({r_[2]}) {f(100*sum(r_[4].values())/r_[3],0)} %" for r_ in top) + f"; höchster Südanteil: {mxs[0]} {mxs[1]} ({mxs[2]}) mit {f(100*mxs[4]['Süd']/mxs[3],0)} %. Die Südfenster der PH-Räume haben keinen Überstand (Ausnahme: Überdachung an der Terrassentür, `ueberdachung_an_tuer`, Ausladung/Höhe noch nicht festgelegt); die Terrasse (Dach über OG1, 2,2 m tief) verschattet nicht.\n")
A('**Verschattung durch die Balkone (nur Überschlag [A], kein Nachweis):** Die auskragenden Balkone OG1 (Überstand 2,2 m, Kragplatte UK +2,70 am Anschluss bzw. +2,656 am Rand) überdecken die EG-Südfenster (EV 2,4 m bzw. FT 2,2 m hoch, Oberkante 2,4 bzw. 2,2 über OKFF). Geometrischer Überschlag für Sonne senkrecht zur Südwand, geografische Breite St. Veit ca. ' + f(phi,2) + ' ° N [A], Fenster-OK bis Plattenunterkante am Rand 2,656 − 2,4 = ' + f(kp_uk_r - 2.4,2) + ' m (EV) bzw. ' + f(kp_uk_r - 2.2,2) + ' m (FT):\n')
A('| Sonnenstand (Mittag) | Sonnenhöhe | verschatteter Fensteranteil EV 2,4 m | FT 2,2 m |\n|---|---:|---:|---:|')
for nm, h_ in (('Sommersonnenwende (21.6.)', h_som), ('Tag-und-Nacht-Gleiche', h_eq), ('Wintersonnenwende (21.12.)', h_win)):
    A(f"| {nm} | {f(h_,1)} ° | {f(100*schatten(2.2, kp_uk_r - 2.4, h_, 2.4),0)} % | {f(100*schatten(2.2, kp_uk_r - 2.2, h_, 2.2),0)} % |")
A('')
A('Der Überstand schützt die EG-Südfenster im Sommer um die Mittagszeit weitgehend, im Winter kaum (günstig); Vormittags-/Nachmittagssonne aus Südost/Südwest sowie die West-/Ost-Eckverglasungen sind damit **nicht** erfasst. Die OG1-Südfenster haben keinen Überstand (Terrassendecke schließt bündig an der Fassade ab, Balkone liegen auf Fensterebene), die PH-Südfenster ebenfalls nicht.\n')
A('Bewertung (qualitativ, A): **günstig** die hohe speicherwirksame Masse (Stahlbeton 20 bis 28 cm, Estrich schwimmend) und der Mittagsschutz der EG-Südfenster durch die Balkone; **ungünstig** raumhohe Verglasung (Eck-/West-/Südverglasung) ohne definierten Sonnenschutz in OG1 und PH. Ohne Nachweis ist die Einhaltung **nicht belegt**.\n')
A('**Offene Punkte:** (1) g-Wert/Uw der Verglasung und außenliegenden Sonnenschutz (Raffstore/Markise) festlegen; (2) Nachweis nach ÖNORM B 8110-3 je kritischem Raum (Wohnküche Süd, Eltern, PH Wohnen/Essen und Arbeiten, Eckräume West/Ost) mit Nettoflächen; (3) Nachtlüftung/Querlüftung (Fensteröffnung, Absturzsicherung) klären; (4) Anforderung Kärnten/OIB-RL 6 prüfen; (5) Kühlung nicht vorgesehen; (6) Überdachung an der PH-Tür (Ausladung/Höhe) festlegen und im Nachweis ansetzen.\n')

A('## 5. Schallschutz-Überschlag Wohnungstrennwand und Trenndecke (Massegesetz grob)\n')
A('Nur Orientierung. Formeln aus der Erinnerung (zu prüfen): Rw ≈ 32,4·lg m′ − 26 (nach Berger), Rw ≈ 28·lg m′ − 18 (Richtwert für schwere einschalige Bauteile, DIN-4109-Beiblatt-Art), Massegesetz Rw ≈ 20·lg(m′·f) − 47 bei 500 Hz. Rohdichte Stahlbeton 2400 kg/m³ (A). Anforderung laut Aufbauten-Dokumentation (nicht verifiziert): DnT,w ≥ 55 dB, L′nT,w ≤ 48 dB (OIB-RL 5, Ausgabe 2023, zu prüfen).\n')
A('| Bauteil | m′ [kg/m²] | Rw Berger | Rw 28·lg−18 | Massegesetz 500 Hz |\n|---|---:|---:|---:|---:|')
A(f"| Wohnungstrennwand Stahlbeton 25 | {m_wtw:.0f} | {f(rw_berger(m_wtw),0)} dB | {f(rw_din(m_wtw),0)} dB | {f(rw_mass(m_wtw),0)} dB |")
A(f"| Geschossdecke Stahlbeton 28 (ohne Aufbau) | {m_gd:.0f} | {f(rw_berger(m_gd),0)} dB | {f(rw_din(m_gd),0)} dB | {f(rw_mass(m_gd),0)} dB |")
A('')
A(f"Vorsatzschale (Mineralwolle 5 cm, GK 2 x 1,25 cm, m″ ≈ {m_gk:.0f} kg/m² [A]): Resonanzfrequenz f₀ ≈ 60·√((1/m₁ + 1/m₂)/d) ≈ **{f(f0,0)} Hz** (m₁ = {m_wtw:.0f}, d = 0,05 m): liegt unter dem bauakustischen Bereich (ab 100 Hz); die Schale verschlechtert die Schalldämmung der massiven Wand voraussichtlich nicht, bringt sie aber nur geringfügig (Wirkung ca. 0 bis +3 dB, Annahme). Schalltechnisch geeignete Federschiene/Entkopplung und umlaufend elastische Fugen (siehe DETAILS.md, Wohnungstrennwand) vorsehen.\n")
A(f"**Luftschall Trennwand:** Rw der Wand ca. 60 bis 64 dB (Orientierung). Flankenübertragung über die starr angebundene Außenwand und durchlaufende Decken verringert das Bau-Schalldämm-Maß typischerweise um 2 bis 6 dB (Annahme): DnT,w ≈ 55 bis 60 dB, **knapp um die Anforderung 55 dB**, Nachweis nach ÖNORM EN ISO 12354-1 mit Stoßstellendämm-Maßen **offen**. Schwachstellen: Elektro-/Schaltdosen, Installationsschlitze, Türen/Flurwand, Schachtanschlüsse.\n")
A(f"**Trittschall Decke:** äquivalenter Norm-Trittschallpegel der Rohdecke L′n,eq,0,w ≈ 164 − 35·lg m′ ≈ {f(ln_eq,0)} dB. Schwimmender Heizestrich (65 mm Zement, m″ ≈ {m_est:.0f} kg/m²) auf Trittschalldämmung s′ ≈ 10 MN/m³ (A): f₀ ≈ 160·√(s′/m″) ≈ {f(f0_est,0)} Hz, Trittschallverbesserung ΔLw ≈ 30·lg(500/f₀) ≈ {f(dLw,0)} dB (Näherung, Obergrenze ca. 30). Abschätzung L′nT,w ≈ {f(ln_eq - min(dLw,30) + 3, 0)} dB (inkl. 3 dB Flankenzuschlag, A), rechnerisch unter 48 dB. **Vorbehalt:** In der Schichtfolge sind Trittschalldämmung EPS-T 30 mm und Heizrohrdämmung EPS-W 20 40 mm in Reihe; EPS-W 20 ist keine Trittschalldämmung, s′ gesamt ist **nicht belegt**; Fußbodenheizung, Rohrdurchführungen und Randdämmstreifen sind trittschalltechnisch kritisch. Nachweis nach ÖNORM B 8115-4 oder Messung **offen**.\n")
A('Weitere Schallpunkte aus dem Prüfbericht: Lift/Technik grenzen an Schlafräume (B4), nur einseitige Vorsatzschale an Trennwänden (B9), Balkonplatten (Körperschall über Isokorb nicht relevant, aber Geländer/Anschlüsse), Terrasse über Wohnung (Trittschall TD). Alle Anforderungswerte **zu prüfen**.\n')

A('## 6. Offene Punkte (Zusammenfassung)\n')
A('1. Glaser-Ergebnisse (FD/TD) mit Herstellerwerten μ/sd, Baufeuchte und EN 15026 bestätigen; Dampfsperre sd festlegen.\n2. TD: PIR-Bemessungswert λ (Grenze ca. 0,0237 W/mK, bei 110 mm konstant nur geringe Reserve), Brandschutz PIR, Statik der geneigten Rohdecke, Stelzlager 20 bis 64 mm (siehe aufbauten.md Abschnitt TD).\n3. Wärmebrücken: ψ-Werte rechnen (EN ISO 10211) bzw. Herstellerwerte einsetzen, besonders Balkon, Fenster, Attika, Terrassenrand Südkante, Schwellen/Rinnen (Terrasse, Balkon, Haustür), Sockel im Spritzwasserbereich.\n4. Sommerlicher Wärmeschutz: Nachweis nach ÖNORM B 8110-3 offen (Fensterflächenanteile siehe Abschnitt 4; g-Wert, Sonnenschutz, Lüftung fehlen).\n5. Schallschutz: DnT,w/L′nT,w mit Flankenübertragung nachweisen (Trennwand, Trenndecke, Lift/Technik).\n6. Klimarandbedingungen St. Veit (Auslegungstemperatur), OIB-RL 6/5 Ausgabe und Landesrecht Kärnten bestätigen.\n7. Erdreichwirkung Bodenplatte (EN ISO 13370) und Liftgrube.\n')
open(P('bauphysik.md'), 'w', encoding='utf-8').write('\n'.join(md))
print('Σψl', round(sum_psil, 1), 'dUWB', round(dUWB, 3), 'HT_FL', round(HT_FL, 1), 'aw_net', round(aw_net, 1))
for g in (g_aw, g_aw2, g_fd, g_fd2, g_td, g_td2):
    print(g['name'], 'U', round(g['U'], 3), 'sd', round(g['sd_ges'], 1), [(p['ebene'], round(p['tau_g'], 1), round(p['verd_g'], 1)) for p in g['planes']])
print('f0', f0, 'ln_eq', ln_eq, 'dLw', dLw, 'f0_est', f0_est)
