#!/usr/bin/env python3
"""Tragwerks-Vorbemessung v2 (Wohnanlage St. Veit) - ENTWURF fuer den Statiker, keine Statik im rechtlichen Sinn.

Liest AUSSCHLIESSLICH entwurf_final/raumliste.json (Waende, Tueren, Fenster, Raeume, Balkone/Terrassen, Hoehen) und
aufbauten/aufbauten.json (Schichten/Rohdichten). Schreibt nur nach tragwerk/: tragwerk.json, tragwerk_EG|OG1|PH.svg.
Annahmen sind im Code und in tragwerk.md mit [A] gekennzeichnet. Normwerte werden NICHT erfunden: Eurocode-Methodik
mit Platzhaltern (Schnee, Wind, Erdbeben, Baugrund) -> 'zu pruefen'.
Koordinaten: lokal in m, x West->Ost (0-26), y Sued->Nord (0-13), Wandachsen = Raumkanten."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
RL = json.load(open(os.path.join(HERE, '..', 'entwurf_final', 'raumliste.json')))
AUF = {a['id']: a for a in json.load(open(os.path.join(HERE, '..', 'aufbauten', 'aufbauten.json')))['aufbauten']}
FL = ['EG', 'OG1', 'PH']
HO = RL['meta']['hoehen']
EPS = 1e-6

# =============================================================== Annahmen / Platzhalter ([A])
GAM_B = 25.0                     # kN/m3 Stahlbeton (EN 1991-1-1 Anh. A)       [A]
RHO = 0.00981                    # kg/m3 -> kN/m3
fck, fyk = 30.0, 500.0          # C30/37, B500B                               [A]
fcd = 0.85 * fck / 1.5
fcd_pl = 0.8 * fck / 1.5         # unbewehrte Waende (alpha_cc,pl = 0,8)        [A]
fyd = fyk / 1.15
fctm, fctk05 = 2.9, 2.0          # N/mm2 C30/37 (EN 1992-1-1 Tab. 3.1)
Ecm = 33000.0                    # N/mm2
PHI_K = 2.5                      # Kriechzahl                                 [A]
CR = 1.8                         # Faktor Rissbildung auf Durchbiegung        [A]
D_OFF = 0.035                    # d = h - 3,5 cm (c_nom 25 mm + Eisen)        [A]
H_TUER = 2.10                    # Tuerhoehe ab OKFF                           [A]
NIW_AREA = 1.5                   # kN/m2 Wandflaeche leichte Trennwand 11,5 cm [A]
PUTZ_D = 0.137                   # kN/m2 Deckenputz 1 cm (aufbauten GD)
Q_WOHN, Q_TREPPE, Q_TECH, Q_BALKON, Q_DACH_H = 2.0, 3.0, 5.0, 4.0, 0.4   # kN/m2 (Kat. A / Treppe / Technik [A] / Balkon / Kat. H) [A]
PSI0_Q, PSI0_S, PSI2_Q = 0.7, 0.5, 0.3                                       # [A]
SK = 2.0                         # kN/m2 Schneelast Gelaende - PLATZHALTER, aus ONORM B 1991-1-3 (Zone/Seehoehe ca. 480 m) zu entnehmen
MU1 = 0.8
VB0 = 25.0                       # m/s Windgeschwindigkeit - PLATZHALTER
CE = 1.9                         # Expositionsbeiwert - PLATZHALTER
CPE_SUM = 1.3                    # Druck + Sog Hauptfassade                    [A]
AGR = 1.0                        # m/s2 Bemessungs-Bodenbeschleunigung - PLATZHALTER fuer Erdbebenzone St. Veit (ONORM B 1998-1 Karte)
S_EQ, Q_EQ, GAM_I = 1.5, 1.5, 1.0                                            # [A]
SIG_R = 250.0                    # kN/m2 Bemessungswert Sohlwiderstand - PLATZHALTER (Baugrundgutachten)
ES_RANGE = (20.0, 50.0)          # MN/m2 Steifemodul                           [A]
FROST_T = 1.00                   # m Frosttiefe unter Gelaende                 [A]
GELAENDE = 0.0                   # OKFF EG = Gelaende (Annahme aus HOEHEN.md)
GW_SZEN = (-0.5, -1.0, -2.0)     # Grundwasserstand rel. OKFF EG                [A, Szenarien]
BP_UEBERSTAND = 0.5              # m Bodenplattenueberstand ueber AW-Aussenkante [A]
UEBERFAHRT = 3.6                 # m Lift-Ueberfahrt ab OKFF PH bis UK Schachtdecke [A]
SCHACHTDECKE = 0.20              # m                                           [A]
KRAG_D, KRAG_L = 0.20, 2.2       # Kragplatte aus raumliste (kragplatte_cm, tiefe)
GELAENDER_G, GELAENDER_Q = 0.5, 0.5   # kN/m Eigengewicht / Holmlast Balkon    [A]
BALKON_G_BELAG = 0.7             # kN/m2 Belag/Stelzlager/Abdichtung (0,17 m)  [A]
TOL_BEAR = 0.5                   # Stuetzlinie gilt ab 50 % Wandanteil
GLAS_ANTEIL = 0.6                # ab 60 % Oeffnungsanteil = Glasfront (Ueberzug/Rahmen) [A]
NIW_H = None

def rho_of(a, key):
    for s in AUF[a]['schichten']:
        if key.lower() in s['material'].lower():
            return s['dicke_mm'] / 1000, s['rho']
    raise KeyError(key)

def sum_layers(aid, skip=('Stahlbeton', 'Spachtel', 'Deckenputz', 'WU-Beton'), extra=None):
    """Flaechengewicht [kN/m2] der Schichten mit Rohdichte (ohne Rohdecke/Putz); extra = {Schicht: kN/m2} fuer Schichten ohne Rohdichte."""
    g = 0.0; det = []
    for s in AUF[aid]['schichten']:
        if any(k.lower() in s['material'].lower() for k in skip): continue
        if s['rho']:
            v = s['dicke_mm'] / 1000 * s['rho'] * RHO
        else:
            v = (extra or {}).get(s['material'], 0.0)
        if v: det.append((s['material'], round(v, 3)))
        g += v
    return g, det

# Schichten ohne Rohdichte in aufbauten.json -> Annahmen
G_GD, G_GD_DET = sum_layers('GD')
G_BP, G_BP_DET = sum_layers('BP', skip=('Stahlbeton', 'WU-Beton', 'Perimeter', 'Sauberkeit', 'Rollierung'))
G_FD, G_FD_DET = sum_layers('FD', extra={'Extensive Begrünung (Substrat, Vegetation)': 1.4,
                                         'Filtervlies + Drän-/Speicherschicht': 0.3, 'Wurzelfeste Schutzlage': 0.02})
G_FD += 0.3                      # Attika-/Kiesstreifen, Installationen, PV-Reserve [A]
# Terrasse PH: Schichtfolge laut raumliste (v2, verbindlich) - Rohdichten aus aufbauten.json TD
_ter = RL['PH']['balkone_terrassen'][0]['schichten_aussen_innen']
_rho_td = {'Feinsteinzeug': 2300, 'Abdichtung': 1200, 'Dämmung': 32, 'Daemmung': 32, 'Dampfsperre': 1200}
G_TD = 0.0
for s in _ter:
    n = s['schicht']
    if 'Stahlbeton' in n or 'Deckenputz' in n: continue
    r = next((v for k, v in _rho_td.items() if k.lower() in n.lower()), None)
    if r: G_TD += s['dicke_mm'] / 1000 * r * RHO
    elif 'Stelzlager' in n: G_TD += 0.10      # [A]
    elif 'Drainage' in n: G_TD += 0.02        # [A]
G_AW_FACE = sum(s['dicke_mm'] / 1000 * s['rho'] * RHO for s in AUF['AW']['schichten'])   # kN/m2 Wandflaeche inkl. WDVS
G_AW_FACE_STB = G_AW_FACE
PUTZ_W = 0.4                     # kN/m2 Putz beidseitig Innenwand              [A]
G_GLAS = 0.5                     # kN/m2 Fenster/Verglasung                     [A]

# =============================================================== Geometrie aus raumliste.json
def load_walls():
    W = {}
    for f in FL:
        lst = []
        for w in RL[f]['waende']:
            (x0, y0), (x1, y1) = w['linienzug']
            if abs(y1 - y0) < EPS: o, c, a, b = 'h', y0, min(x0, x1), max(x0, x1)
            else: o, c, a, b = 'v', x0, min(y0, y1), max(y0, y1)
            lst.append(dict(id=w['id'], typ=w['typ'], t=w['dicke_cm'] / 100, tragend=bool(w['tragend']), o=o, c=c, a=a, b=b,
                            L=b - a, vs=bool(w['vorsatzschale']), z0=w['z_von_m'], z1=w['z_bis_m'], ops=[]))
        W[f] = lst
    return W
W = load_walls()

def find_wall(f, o, c, pos):
    cand = [w for w in W[f] if w['o'] == o and abs(w['c'] - c) < EPS and w['a'] - EPS <= pos <= w['b'] + EPS]
    if not cand: return None
    cand.sort(key=lambda w: (not w['tragend'], w['L']))
    return cand[0]

OPENINGS = {f: [] for f in FL}
for f in FL:
    okff = HO['okff_m'][f]
    for t in RL[f]['tueren']:
        o = 'h' if t['wand_richtung'].startswith('x') else 'v'
        pos = t['position_mitte'][0] if o == 'h' else t['position_mitte'][1]
        w = find_wall(f, o, t['wand_koordinate'], pos)
        op = dict(id=t['id'], art=t['art'], kind='Tür', f=f, o=o, c=t['wand_koordinate'], pos=pos, b=t['breite_m'],
                  sill=okff, head=okff + H_TUER, wand=w['id'] if w else None)
        OPENINGS[f].append(op)
        if w: w['ops'].append(op)
    for fe in RL[f]['fenster']:
        o = 'h' if fe['koordinate_laengs'] == 'x' else 'v'
        pos = (fe['position_von'] + fe['position_bis']) / 2
        w = find_wall(f, o, fe['achse_koordinate'], pos)
        op = dict(id=fe['id'], art=fe['art'], kind='Fenster', f=f, o=o, c=fe['achse_koordinate'], pos=pos, b=fe['breite_m'],
                  von=fe['position_von'], bis=fe['position_bis'], sill=okff + fe['bruestung_m'],
                  head=okff + fe['bruestung_m'] + fe['hoehe_m'], wand=w['id'] if w else None)
        OPENINGS[f].append(op)
        if w: w['ops'].append(op)
for f in FL:
    for w in W[f]:
        for op in w['ops']:
            if 'von' not in op: op['von'], op['bis'] = op['pos'] - op['b'] / 2, op['pos'] + op['b'] / 2

def footprint(f):
    aw = [w for w in W[f] if w['typ'] == 'AW']
    return (min(w['a'] if w['o'] == 'h' else w['c'] for w in aw), min(w['a'] if w['o'] == 'v' else w['c'] for w in aw),
            max(w['b'] if w['o'] == 'h' else w['c'] for w in aw), max(w['b'] if w['o'] == 'v' else w['c'] for w in aw))
FP = {f: footprint(f) for f in FL}
BW = FP['EG'][2] - FP['EG'][0]; BD = FP['EG'][3] - FP['EG'][1]
PH_Y0 = FP['PH'][1]

def hnet(f): return RL[f]['hoehen']['wand_z_bis_m'] - RL[f]['hoehen']['wand_z_von_m']
def union(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1] + EPS: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out
def cover(f, o, c, lo, hi, only_bearing=True):
    iv = []
    for w in W[f]:
        if only_bearing and not w['tragend']: continue
        if w['o'] == o and abs(w['c'] - c) < EPS and min(w['b'], hi) - max(w['a'], lo) > EPS:
            iv.append([max(w['a'], lo), min(w['b'], hi)])
    return sum(b - a for a, b in union(iv)) / (hi - lo)
def open_ratio(f, o, c, lo, hi):
    tot = 0.0
    for w in W[f]:
        if w['o'] == o and abs(w['c'] - c) < EPS and w['tragend']:
            for op in w['ops']:
                if op['kind'] == 'Fenster':
                    tot += max(0.0, min(op['bis'], hi) - max(op['von'], lo))
    return tot / (hi - lo)

# =============================================================== Lasten
def comb_zone(kind):
    """Rueckgabe: g_k, q_k (Nutzlast), s_k (Schnee), q_d, q_char, q_qp [kN/m2] fuer Decke 28 cm (ohne NIW)."""
    g = GAM_B * 0.28 + PUTZ_D
    q = s = 0.0
    if kind in ('wohnen', 'schacht'): g += G_GD; q = Q_WOHN
    elif kind == 'treppe': g += 1.0; q = Q_TREPPE                 # Belag Podest 1,0 [A]
    elif kind == 'technik': g += G_GD; q = Q_TECH
    elif kind == 'terrasse': g += G_TD; q = Q_BALKON; s = S_TERR_MEAN
    elif kind == 'dach': g += G_FD; s = MU1 * SK
    if kind == 'terrasse':
        qd = 1.35 * g + 1.5 * max(q + PSI0_S * s, s + PSI0_Q * q)
    elif kind == 'dach':
        qd = 1.35 * g + 1.5 * s
    else:
        qd = 1.35 * g + 1.5 * q
    return dict(g=g, q=q, s=s, qd=qd, qk=g + q + (PSI0_S * s if kind == 'terrasse' else s), qqp=g + PSI2_Q * q)

# Schneeverwehung auf der Terrasse am Hoehensprung PH-Wand (EN 1991-1-3 5.3.6 Methodik, Zahlenwerte [A])
H_STEP = HO['dach']['ok_attika_m'] - HO['terrasse_ph']['belag_ok_m']
B1 = FP['PH'][3] - FP['PH'][1]; B2 = PH_Y0 - FP['EG'][1]
MU_W = min(max((B1 + B2) / (2 * H_STEP), 0.8), 2.0 * H_STEP / SK, 4.0)
LS_DRIFT = min(max(2 * H_STEP, 5.0), 15.0)
MU_TERR_END = MU_W + (MU1 - MU_W) * min(B2 / LS_DRIFT, 1.0)
S_WAND = MU_W * SK
S_TERR_MEAN = (MU_W + MU_TERR_END) / 2 * SK
LOADS = {k: comb_zone(k) for k in ('wohnen', 'treppe', 'technik', 'schacht', 'terrasse', 'dach')}

def zones(f):
    z = []
    if f == 'PH':
        x0, y0, x1, y1 = FP['PH']; z.append(dict(rect=[x0, y0, x1, y1], kind='dach'))
    else:
        above = 'OG1' if f == 'EG' else 'PH'
        for r in RL[above]['raeume']:
            kind = {'Stiegenhaus': 'treppe', 'Lift': 'void', 'Technik': 'technik', 'Schacht': 'schacht'}.get(r['nutzung'], 'wohnen')
            z.append(dict(rect=r['rect'], kind=kind))
        if f == 'OG1':
            for b in RL['PH']['balkone_terrassen']: z.append(dict(rect=b['rect'], kind='terrasse'))
    return z
ZONES = {f: zones(f) for f in FL}

def inter(r1, r2):
    return max(0.0, min(r1[2], r2[2]) - max(r1[0], r2[0])) * max(0.0, min(r1[3], r2[3]) - max(r1[1], r2[1]))

def clip_len(w, rect):
    """Laenge der Wand w innerhalb Rechteck."""
    x0, y0, x1, y1 = rect
    if w['o'] == 'h':
        if not (y0 - EPS <= w['c'] <= y1 + EPS): return 0.0
        return max(0.0, min(w['b'], x1) - max(w['a'], x0))
    if not (x0 - EPS <= w['c'] <= x1 + EPS): return 0.0
    return max(0.0, min(w['b'], y1) - max(w['a'], y0))

# =============================================================== Deckenfelder aus tragenden Waenden
def panels(f):
    ws = [w for w in W[f] if w['tragend']]
    X0, Y0, X1, Y1 = FP[f]
    xs = sorted({X0, X1} | {w['c'] for w in ws if w['o'] == 'v'})
    ys = sorted({Y0, Y1} | {w['c'] for w in ws if w['o'] == 'h'})
    nx, ny = len(xs) - 1, len(ys) - 1
    par = {(i, j): (i, j) for i in range(nx) for j in range(ny)}
    def fnd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i in range(nx):
        for j in range(ny):
            if i + 1 < nx and cover(f, 'v', xs[i + 1], ys[j], ys[j + 1]) < TOL_BEAR: par[fnd((i, j))] = fnd((i + 1, j))
            if j + 1 < ny and cover(f, 'h', ys[j + 1], xs[i], xs[i + 1]) < TOL_BEAR: par[fnd((i, j))] = fnd((i, j + 1))
    groups = {}
    for (i, j) in par: groups.setdefault(fnd((i, j)), []).append((i, j))
    P = []
    for g in groups.values():
        x0 = xs[min(i for i, j in g)]; x1 = xs[max(i for i, j in g) + 1]
        y0 = ys[min(j for i, j in g)]; y1 = ys[max(j for i, j in g) + 1]
        area_cells = sum((xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j]) for i, j in g)
        P.append(dict(f=f, rect=[x0, y0, x1, y1], rechteckig=abs(area_cells - (x1 - x0) * (y1 - y0)) < 1e-6))
    P.sort(key=lambda p: (p['rect'][1], p['rect'][0]))
    return P

def side_info(f, p):
    x0, y0, x1, y1 = p['rect']; out = {}
    X0, Y0, X1, Y1 = FP[f]
    for s, (o, c, lo, hi) in dict(W=('v', x0, y0, y1), E=('v', x1, y0, y1), S=('h', y0, x0, x1), N=('h', y1, x0, x1)).items():
        cov = cover(f, o, c, lo, hi); orr = open_ratio(f, o, c, lo, hi)
        boundary = (s == 'W' and abs(c - X0) < EPS) or (s == 'E' and abs(c - X1) < EPS) or (s == 'S' and abs(c - Y0) < EPS) or (s == 'N' and abs(c - Y1) < EPS)
        if cov < TOL_BEAR: st = 'N'
        elif orr >= GLAS_ANTEIL: st = 'U'          # Glasfront -> Ueberzug / Randunterzug noetig
        else: st = 'W'
        out[s] = dict(status=st, cov=round(cov, 3), offen=round(orr, 3), rand=boundary, o=o, c=c, lo=lo, hi=hi,
                      luecke_m=round((1 - cov) * (hi - lo), 2) if st != 'N' and cov < 0.95 else 0.0)
    return out

ALPHA_SS = {1.0: .00406, 1.2: .00564, 1.4: .00705, 1.6: .00830, 2.0: .01013}   # Platte allseits gelenkig, w = a q l^4 / D (nu = 0,2)
def alpha_ss(r):
    ks = sorted(ALPHA_SS)
    for i in range(len(ks) - 1):
        if ks[i] <= r <= ks[i + 1]:
            return ALPHA_SS[ks[i]] + (ALPHA_SS[ks[i + 1]] - ALPHA_SS[ks[i]]) * (r - ks[i]) / (ks[i + 1] - ks[i])
    return ALPHA_SS[2.0]

def as_erf(M, d):          # M in kNm/m -> cm2/m
    mu = M / (1.0 * d * d * fcd * 1000)
    if mu > 0.37: return float('inf')
    om = 1 - math.sqrt(1 - 2 * mu)
    return om * d * fcd * 1000 / fyd / 1000 * 1e4
def vrdc(h_d, rho_l, b=1.0):          # kN fuer Breite b, EN 1992-1-1 (6.2.a) Methodik
    kk = min(1 + math.sqrt(0.2 / h_d), 2.0)
    v = max((0.18 / 1.5) * kk * (100 * min(rho_l, 0.02) * fck) ** (1 / 3), 0.035 * kk ** 1.5 * fck ** 0.5)
    return v * 1000 * h_d * b
def ld_limit(rho, K):
    rho0 = math.sqrt(fck) * 1e-3
    rho = max(rho, 1e-4)
    if rho <= rho0: return K * (11 + 1.5 * math.sqrt(fck) * rho0 / rho + 3.2 * math.sqrt(fck) * (rho0 / rho - 1) ** 1.5)
    return K * (11 + 1.5 * math.sqrt(fck) * rho0 / rho)
K_STAT = {0: 1.0, 1: 1.3, 2: 1.5}
M_FELD = {0: 8.0, 1: 11.0, 2: 14.0}          # Feldmoment q l^2 / m  (Streifen, [A] Naeherung)
W_COEF = {0: 5 / 384, 1: 1 / 185, 2: 0.0035}
D_EFF = 0.28 - D_OFF
EEFF = Ecm / (1 + PHI_K) * 1000             # kN/m2

def analyse(f, p):
    x0, y0, x1, y1 = p['rect']; lx, ly = x1 - x0, y1 - y0
    p['si'] = si = side_info(f, p)
    # Lasten (flaechengewichtet, Lift = Aussparung)
    area = lx * ly; a_void = 0.0; wsum = {k: 0.0 for k in ('g', 'q', 's', 'qd', 'qk', 'qqp')}; a_used = 0.0; qd_max = 0.0; kinds = {}
    for z in ZONES[f]:
        a = inter(p['rect'], z['rect'])
        if a <= EPS: continue
        if z['kind'] == 'void' and f != 'PH': a_void += a; continue
        if z['kind'] == 'void' and f == 'PH': pass
        kind = z['kind'] if z['kind'] != 'void' else 'dach'
        L = LOADS[kind]
        for k in wsum: wsum[k] += L[k] * a
        a_used += a; qd_max = max(qd_max, L['qd']); kinds[kind] = kinds.get(kind, 0) + a
    p['kind_flaechen'] = {k: round(v, 2) for k, v in kinds.items()}
    if a_used < EPS:
        p.update(typ='Aussparung', bemerkung='Liftschacht (keine Decke)'); return
    L = {k: v / a_used for k, v in wsum.items()}
    # Trennwandzuschlag aus Lage der nichttragenden Waende im Geschoss darueber (Rechnung statt Normpauschale)
    g_niw = 0.0
    if f != 'PH':
        above = 'OG1' if f == 'EG' else 'PH'
        for w in W[above]:
            if not w['tragend']: g_niw += clip_len(w, p['rect']) * hnet(above) * NIW_AREA
        g_niw /= a_used
    L['g'] += g_niw; L['qd'] += 1.35 * g_niw; L['qk'] += g_niw; L['qqp'] += g_niw
    p['last'] = {k: round(v, 3) for k, v in L.items()}; p['last']['g_niw'] = round(g_niw, 3); p['last']['qd_max_zone'] = round(qd_max, 2)
    if a_void: p['bemerkung_void'] = f'{a_void:.1f} m² Liftschacht ausgespart'
    sup_x = si['W']['status'] in 'WU' and si['E']['status'] in 'WU'
    sup_y = si['S']['status'] in 'WU' and si['N']['status'] in 'WU'
    ncx = sum(1 for s in 'WE' if not si[s]['rand'] and si[s]['status'] != 'N')
    ncy = sum(1 for s in 'SN' if not si[s]['rand'] and si[s]['status'] != 'N')
    if sup_x and sup_y:
        eps = max(lx, ly) / min(lx, ly)
        if eps > 2.0: rich = 'x' if lx < ly else 'y'
        else: rich = 'xy'
    elif sup_x: rich = 'x'
    elif sup_y: rich = 'y'
    else: rich = '?'
    p['richtung'] = rich; p['lx'] = lx; p['ly'] = ly
    qd, qk, qqp = L['qd'], L['qk'], L['qqp']
    res = {}
    if rich == 'xy':
        short = min(lx, ly); eps = max(lx, ly) / short
        al_short = eps ** 4 / (1 + eps ** 4)              # Lastanteil kurze Richtung (Marcus-Naeherung, [A])
        if lx <= ly: ax, ay = al_short, 1 - al_short
        else: ax, ay = 1 - al_short, al_short
        res['x'] = dict(l=lx, a=ax, nc=ncx); res['y'] = dict(l=ly, a=ay, nc=ncy)
    elif rich in ('x', 'y'):
        res[rich] = dict(l=lx if rich == 'x' else ly, a=1.0, nc=ncx if rich == 'x' else ncy)
    p['strips'] = {}
    for d, r in res.items():
        l, a, nc = r['l'], r['a'], r['nc']
        Mf = a * qd * l * l / M_FELD[nc]; Ms = a * qd * l * l / 10.0 if nc > 0 else 0.0
        Asf, Ass = as_erf(Mf, D_EFF), as_erf(Ms, D_EFF) if Ms else 0.0
        Vk = (0.6 if nc > 0 else 0.5) * a * qd * l
        rho = max(Asf, 3.7) * 1e-4 / D_EFF
        vr = vrdc(D_EFF, rho)
        K = K_STAT[nc]; lim = ld_limit(rho, K)
        if l > 7: lim *= 7 / l
        r2 = dict(l=round(l, 2), anteil=round(a, 3), n_durchl=nc, M_feld=round(Mf, 1), M_stuetz=round(Ms, 1), As_feld=round(Asf, 1), As_stuetz=round(Ass, 1),
                  V_Ed=round(Vk, 1), V_Rdc=round(vr, 1), ld=round(l / D_EFF, 1), ld_grenz=round(lim, 1),
                  h_erf=round(l / lim + D_OFF, 3))
        p['strips'][d] = r2
    # Durchbiegung (quasi-staendig) - Naeherung
    D = EEFF * 0.28 ** 3 / (12 * (1 - 0.2 ** 2))
    if rich == 'xy':
        short = min(lx, ly); ncs = ncx if lx <= ly else ncy; ncl = ncx if lx > ly else ncy
        ncs_ = ncx + ncy
        kappa = 1 - 0.175 * (ncs_ if ncs_ <= 4 else 4)
        w = kappa * alpha_ss(max(lx, ly) / short) * qqp * short ** 4 / D * CR
        l_w = short
    else:
        d = rich; l = lx if d == 'x' else ly; nc = res[d]['nc']
        w = W_COEF[nc] * qqp * l ** 4 / (EEFF * 0.28 ** 3 / 12) * CR; l_w = l
    p['w_qp_mm'] = round(w * 1000, 1); p['l_durch_w'] = round(l_w * 1000 / max(w * 1000, 0.01)); p['w_ref'] = round(l_w)
    p['typ'] = 'zweiachsig' if rich == 'xy' else ('einachsig ' + rich if rich in ('x', 'y') else 'unklar')
    # Auflagerreaktionen je Rand [kN/m]: Ed und k
    p['R'] = {}
    for s, (d, edge_len_dir) in dict(W=('x', 'x'), E=('x', 'x'), S=('y', 'y'), N=('y', 'y')).items():
        if d in res and si[s]['status'] != 'N':
            r = res[d]; nc_edge = 0 if si[s]['rand'] else 1
            kk = 0.5 if nc_edge == 0 else 0.6
            p['R'][s] = dict(Ed=round(kk * r['a'] * qd * r['l'], 1), k=round(kk * r['a'] * qk * r['l'], 1))
        else: p['R'][s] = dict(Ed=0.0, k=0.0)

PAN = {f: panels(f) for f in FL}
for f in FL:
    for i, p in enumerate(PAN[f]):
        p['name'] = f'{f}-F{i + 1}'
        analyse(f, p)

# =============================================================== Wandlasten
def wall_self(f, w, with_ops=True):
    """Eigengewicht Wand kN/m (char.), Wandhoehe netto zwischen den Rohdecken."""
    h = hnet(f)
    if w['typ'] == 'AW': return G_AW_FACE * h
    if not w['tragend']: return NIW_AREA * h
    return (w['t'] * GAM_B + PUTZ_W) * h

def reaction(f, o, c, pos):
    """Auflagerreaktion (Ed, k) der Decke ueber f auf Wandlinie (o,c) an Stelle pos [kN/m]."""
    ed = k = 0.0
    for p in PAN[f]:
        if 'R' not in p: continue
        for s, si in p['si'].items():
            if si['o'] == o and abs(si['c'] - c) < EPS and si['lo'] - EPS <= pos <= si['hi'] + EPS and si['status'] != 'N':
                ed += p['R'][s]['Ed']; k += p['R'][s]['k']
    return ed, k

def wall_at(f, o, c, pos):
    for w in W[f]:
        if w['tragend'] and w['o'] == o and abs(w['c'] - c) < EPS and w['a'] - EPS <= pos <= w['b'] + EPS: return w
    return None

def takedown(w0, pos):
    """N_Ed/N_k am Fuss der EG-Wand w0 bei pos: Summe aus Deckenreaktionen und Wandgewichten aller Geschosse."""
    ned = nk = 0.0; det = []
    for f in FL:
        w = wall_at(f, w0['o'], w0['c'], pos)
        if not w: continue
        rd, rk = reaction(f, w['o'], w['c'], pos)
        sw = wall_self(f, w)
        ned += rd + 1.35 * sw; nk += rk + sw; det.append(f)
    return ned, nk, det

def n_rd(t, e0, l0, N=None):
    ee = max(e0, 0.02) + l0 / 400
    phi = min(1.14 * (1 - 2 * ee / t) - 0.02 * l0 / t, 1 - 2 * ee / t)
    return phi * t * 1.0 * fcd_pl * 1000, phi

WANDPROBEN = []
L0_EG = 0.85 * hnet('EG')
for w in W['EG']:
    if not w['tragend']: continue
    if w['typ'] == 'AW':
        continue
    pts = [w['a'] + (k + 0.5) / 5 * w['L'] for k in range(5)]
    worst = max(((takedown(w, p) + (p,)) for p in pts), key=lambda r: r[0])
    ned, nk, det, p = worst
    nrd, phi = n_rd(w['t'], max(w['t'] / 30, 0.02), L0_EG)
    WANDPROBEN.append(dict(wand=w['id'], typ=w['typ'], achse=('x' if w['o'] == 'v' else 'y') + f"={w['c']:g}", von=w['a'], bis=w['b'], t_m=w['t'], stelle=round(p, 2),
                           N_Ed=round(ned), N_Rd=round(nrd), phi=round(phi, 2), ausn=round(ned / nrd, 2)))
# Pfeiler der Aussenwaende (Tragschale 20 cm), Lasteinzug mit halber Oeffnungsbreite
TA = 0.20
PFEILER = []
for f in ('EG', 'OG1', 'PH'):
    for w in W[f]:
        if w['typ'] != 'AW': continue
        ops = sorted([op for op in w['ops'] if op['kind'] == 'Fenster'], key=lambda o: o['von'])
        cur = w['a']; segs = []
        for op in ops:
            if op['von'] - cur > EPS: segs.append((cur, op['von'], cur - w['a'] < EPS, False, op))
            cur = op['bis']
        if w['b'] - cur > EPS: segs.append((cur, w['b'], False, True, None))
        for i, (a, b, first, last, nxt) in enumerate(segs):
            left = ops[i - 1]['bis'] - ops[i - 1]['von'] if (i > 0 and not first) else 0.0
            right = (nxt['bis'] - nxt['von']) if nxt else 0.0
            left = 0.0 if first else left
            # linke Oeffnung vor dem Pfeiler
            lo_ops = [op for op in ops if abs(op['bis'] - a) < EPS]
            left = (lo_ops[0]['bis'] - lo_ops[0]['von']) if lo_ops else 0.0
            pl = b - a; trib = pl + 0.5 * left + 0.5 * right
            pos = (a + b) / 2
            if f == 'PH': continue
            ned = 0.0; nk = 0.0
            for g in FL[FL.index(f):]:
                ww = wall_at(g, w['o'], w['c'], pos)
                if not ww: continue
                rd, rk = reaction(g, ww['o'], ww['c'], pos)
                sw = wall_self(g, ww); ned += rd + 1.35 * sw; nk += rk + sw
            Np = ned * trib
            slender_col = pl < 4 * TA
            nrd_m, phi = n_rd(TA, 0.03, 0.85 * hnet(f))
            PFEILER.append(dict(geschoss=f, wand=w['id'], von=round(a, 2), bis=round(b, 2), breite=round(pl, 2), einzug=round(trib, 2),
                                N_Ed=round(Np), N_Rd=round(nrd_m * pl), ausn=round(Np / (nrd_m * pl), 2), stuetze=slender_col))
PFEILER.sort(key=lambda r: -r['ausn'])

# =============================================================== Oeffnungen / Stuerze in tragenden Waenden
def sturz(op, w):
    f = op['f']; hs_w = RL[f]['hoehen']['wand_z_bis_m'] - op['head']
    h = hs_w + 0.28                            # Sturz + Deckenscheibe (monolithisch) [A]
    l = op['b'] + 0.4                          # Auflager 0,2 m je Seite [A]
    t = w['t'] if w['typ'] != 'AW' else TA
    rd, rk = reaction(f, w['o'], w['c'], op['pos'])
    sw = 1.35 * (t * h * GAM_B)
    wed = rd + sw
    M = wed * l * l / 8; V = wed * l / 2
    d = h - 0.05; z = min(0.9 * d, 0.6 * l)
    As = M / (z * fyd * 1000) * 1e4            # cm2
    rho = As * 1e-4 / (t * d)
    vr = vrdc(d, rho, t)
    return dict(id=op['id'], geschoss=f, art=op['art'], wand=w['id'], typ=w['typ'], achse=('x' if w['o'] == 'v' else 'y') + f"={w['c']:g}",
                lage=round(op['pos'], 2), b=round(op['b'], 2), kopf=round(op['head'] - HO['okff_m'][f], 2), h_sturz=round(h, 2), l_eff=round(l, 2),
                w_Ed=round(wed, 1), M_Ed=round(M, 1), V_Ed=round(V, 1), As_cm2=round(As, 1), V_Rdc=round(vr, 1), schub_ok=V <= vr, l_h=round(l / h, 2))
STUERZE = []
for f in FL:
    for w in W[f]:
        if not w['tragend']: continue
        for op in w['ops']:
            STUERZE.append(sturz(op, w))
STUERZE_KRIT = sorted([s for s in STUERZE if (not s['schub_ok']) or s['As_cm2'] > 3.0 or s['b'] >= 2.0], key=lambda s: (-s['As_cm2']))

# Oeffnungen in tragenden Waenden, Pfeiler < 0,5 m zwischen Oeffnung und Wandende/Kreuzung
SCHMAL = []
for f in FL:
    for w in W[f]:
        if not w['tragend'] or w['typ'] == 'AW': continue
        ops = sorted(w['ops'], key=lambda o: o['von'])
        edges = [w['a']] + [x for op in ops for x in (op['von'], op['bis'])] + [w['b']]
        for i in range(0, len(edges), 2):
            a, b = edges[i], edges[i + 1]
            if 0.05 < b - a < 0.5: SCHMAL.append(dict(geschoss=f, wand=w['id'], von=round(a, 2), bis=round(b, 2), breite=round(b - a, 2)))

# Auflagerluecken (Wand fehlt in der Stuetzlinie)
LUECKEN = []
for f in FL:
    seen = set()
    for p in PAN[f]:
        for s, si in p['si'].items():
            if si['status'] != 'N' and si['luecke_m'] > 0.05:
                key = (si['o'], si['c'], si['lo'], si['hi'])
                if key in seen: continue
                seen.add(key)
                # Luecke lokalisieren
                ivs = union([[max(w['a'], si['lo']), min(w['b'], si['hi'])] for w in W[f] if w['tragend'] and w['o'] == si['o'] and abs(w['c'] - si['c']) < EPS and min(w['b'], si['hi']) - max(w['a'], si['lo']) > EPS])
                gaps = []; cur = si['lo']
                for a, b in ivs:
                    if a - cur > 0.05: gaps.append((cur, a))
                    cur = b
                if si['hi'] - cur > 0.05: gaps.append((cur, si['hi']))
                for a, b in gaps:
                    # Randstreifen b_s = 0,6 m: Last aus beiden Feldern
                    rd = sum(q['R'][ss]['Ed'] for q in PAN[f] if 'R' in q for ss, sj in q['si'].items() if sj['o'] == si['o'] and abs(sj['c'] - si['c']) < EPS and sj['lo'] - EPS <= (a + b) / 2 <= sj['hi'] + EPS)
                    l = (b - a) + 0.4; M = rd * l * l / 8; V = rd * l / 2; bs = 0.6
                    As = M / (0.9 * D_EFF * fyd * 1000) * 1e4
                    vr = vrdc(D_EFF, As * 1e-4 / (bs * D_EFF), bs)
                    LUECKEN.append(dict(geschoss=f, achse=('x' if si['o'] == 'v' else 'y') + f"={si['c']:g}", von=round(a, 2), bis=round(b, 2), laenge=round(b - a, 2),
                                        R_Ed=round(rd, 1), M_Ed=round(M, 1), V_Ed=round(V, 1), As_cm2=round(As, 1), V_Rdc_06=round(vr, 1), bs=bs))

# Lastversatz: Waende im Geschoss darueber ohne tragende Wand darunter
LASTVERSATZ = []
for k in range(1, 3):
    up, lo_ = FL[k], FL[k - 1]
    for w in W[up]:
        if not w['tragend']: continue
        ivs = union([[max(v['a'], w['a']), min(v['b'], w['b'])] for v in W[lo_] if v['tragend'] and v['o'] == w['o'] and abs(v['c'] - w['c']) < EPS and min(v['b'], w['b']) - max(v['a'], w['a']) > EPS])
        cur = w['a']; gaps = []
        for a, b in ivs:
            if a - cur > 0.05: gaps.append((cur, a))
            cur = b
        if w['b'] - cur > 0.05: gaps.append((cur, w['b']))
        for a, b in gaps:
            LASTVERSATZ.append(dict(geschoss=up, wand=w['id'], typ=w['typ'], o=w['o'], c=w['c'], von=round(a, 2), bis=round(b, 2), laenge=round(b - a, 2)))

# =============================================================== Sonderbauteile
def beam_T(b, h, l, w_ed, w_qp, bf=1.0, hf=0.28, nc=0):
    d = h - 0.06
    M = w_ed * l * l / 8; V = w_ed * l / 2
    z = 0.9 * d; As = M / (z * fyd * 1000) * 1e4
    rho = As * 1e-4 / (b * d); vr = vrdc(d, rho, b)
    asw = (V - vr) / (z * fyd * 1000) * 1e4 * 100 if V > vr else 0.0     # cm2/m, cot(theta) = 1
    # Traegheitsmoment T-Querschnitt (brutto)
    A1, A2 = bf * hf, b * (h - hf); yc = (A1 * hf / 2 + A2 * (hf + (h - hf) / 2)) / (A1 + A2)
    I = bf * hf ** 3 / 12 + A1 * (yc - hf / 2) ** 2 + b * (h - hf) ** 3 / 12 + A2 * (hf + (h - hf) / 2 - yc) ** 2
    w = 5 / 384 * w_qp * l ** 4 / (EEFF * I) * CR
    lim = ld_limit(max(As * 1e-4 / (bf * d), 1e-4), K_STAT[nc])
    return dict(b=b, h=h, l=round(l, 2), w_Ed=round(w_ed, 1), M_Ed=round(M), V_Ed=round(V), As_cm2=round(As, 1), V_Rdc=round(vr), Bügel_cm2_m=round(asw, 1),
                w_qp_mm=round(w * 1000, 1), l_w=round(l * 1000 / (w * 1000)), ld=round(l / d, 1), ld_grenz=round(lim, 1))

def panel_by(f, x, y):
    for p in PAN[f]:
        if p['rect'][0] - EPS <= x <= p['rect'][2] + EPS and p['rect'][1] - EPS <= y <= p['rect'][3] + EPS and p['rect'][0] < x < p['rect'][2] and p['rect'][1] < y < p['rect'][3]:
            return p
    return None

# Ueberzug PH Glasfront West (Dachrand y = PH_Y0, x 0-11) - aus raumliste: Glasanteil >= 60 %
UEBERZUG = None
pw = panel_by('PH', 5.5, 4.0)
if pw and pw['si']['S']['status'] == 'U':
    x0, x1 = pw['rect'][0], pw['rect'][2]
    l = (x1 - x0) - 0.2            # Eckpfeiler Mitte x=0,2 bis Kernwand (Auflager Wandachse) [A]
    att_h = HO['dach']['attika_h_m']; att_d = HO['dach']['attika_dicke_m']
    h = 0.28 + att_h
    wk = pw['R']['S']['k']; wed = pw['R']['S']['Ed'] + 1.35 * (att_d * att_h * GAM_B) + 1.35 * 1.5     # + Fassade/Glas 1,5 kN/m [A]
    wqp = pw['last']['qqp'] * pw['ly'] / 2 + att_d * att_h * GAM_B + 1.5
    UEBERZUG = dict(id='UZ-PH-1', ort=f'PH Dachrand y={PH_Y0:g}, x {x0:g} bis {x1:g} (Glasfront)', **beam_T(att_d, h, l, wed, wqp, bf=1.2),
                    auflager_R=round(wed * l / 2), bemerkung='Randüberzug im Attikaquerschnitt (oben, Dachaufbau), Auflager Kernwand x=11 und Eckpfeiler x=0; Pfeiler x≈2,0/8,0 (0,4 m) nicht als Auflager angesetzt [A]')
# Wandtraeger PH-Suedwand Ost (Lastversatz auf Decke ueber OG1), Wandscheibe auf OG1-Waenden x=15 / 20,5 / 26
WANDTRAEGER = None
pe = panel_by('PH', 20.0, 4.0)
if pe:
    ph_w = [w for w in W['PH'] if w['typ'] == 'AW' and w['o'] == 'h' and abs(w['c'] - PH_Y0) < EPS][0]
    ops_e = [op for op in ph_w['ops'] if op['von'] >= 15 - EPS]
    open_area = sum(op['b'] * (op['head'] - op['sill']) for op in ops_e)
    lenE = 26 - 15; hh = hnet('PH')
    wall_w = (G_AW_FACE * (lenE * hh) - (G_AW_FACE - G_GLAS) * open_area) / lenE        # kN/m gemittelt
    Rd = pe['R']['S']['Ed']; Rk = pe['R']['S']['k']
    wed = Rd + 1.35 * wall_w + 1.35 * 0.2 * 0.5 * GAM_B * 0.0      # Attika-Gewicht s. u.
    wed += 1.35 * HO['dach']['attika_h_m'] * HO['dach']['attika_dicke_m'] * GAM_B
    hb = 0.9 + 0.28                                      # Bruestung + Decke als Mindest-Wandtraeger [A]
    # Zweifeldtraeger l = 5,5: M_Stuetz = w l^2/8, M_Feld = 0,07 w l^2
    l = 5.5; Ms = wed * l * l / 8; Mf = 0.07 * wed * l * l; V = 0.625 * wed * l
    d = hb - 0.05
    Asf = Mf / (min(0.9 * d, 0.6 * l) * fyd * 1000) * 1e4; Ass = Ms / (min(0.9 * d, 0.6 * l) * fyd * 1000) * 1e4
    vr = vrdc(d, Ass * 1e-4 / (0.2 * d), 0.2)
    ueber_stuetz = [op['id'] for op in ops_e if op['von'] < 20.5 < op['bis']]
    WANDTRAEGER = dict(id='WT-OG1-S', ort=f'Decke über OG1, y={PH_Y0:g}, x 15 bis 26: Last der PH-Südwand (Lastversatz), Auflager OG1-Wände x=15/20,5/26',
                       w_Ed=round(wed, 1), l=l, b=0.20, h_min=hb, M_Stuetz=round(Ms), M_Feld=round(Mf), V_Ed=round(V), As_Stuetz_cm2=round(Ass, 1), As_Feld_cm2=round(Asf, 1),
                       V_Rdc=round(vr), schub_ok=V <= vr, fenster_ueber_stuetzung=ueber_stuetz,
                       bemerkung='Wandscheibe PH-Südwand (Höhe 2,62 m + Decke) mit Fensteröffnungen; Mindest-Wandträger Brüstung+Decke gerechnet, Stabwerkmodell erforderlich [A]')

# Kragplatte Balkon OG1
def kragplatte():
    b = [x for x in RL['OG1']['balkone_terrassen'] if 'kragplatte_cm' in x][0]
    d_k = b['kragplatte_cm'] / 100; l = b['tiefe_m']
    gk = d_k * GAM_B + BALKON_G_BELAG; qk = Q_BALKON; sk_ = MU1 * SK
    qd = 1.35 * gk + 1.5 * max(qk + PSI0_S * sk_, sk_ + PSI0_Q * qk)
    qd = max(qd, 1.35 * gk + 1.5 * qk)
    M = qd * l * l / 2 + 1.35 * GELAENDER_G * l + 1.5 * GELAENDER_Q * 1.0     # Holmlast 0,5 kN/m x 1,0 m Hebelarm
    V = qd * l + 1.35 * GELAENDER_G
    d = d_k - 0.03; As = as_erf(M, d)
    rho = max(As, 3.0) * 1e-4 / d; lim = ld_limit(rho, 0.4)
    # Durchbiegung Kragarm (quasi-staendig), Einspannung starr; Isokorb-Verdrehung zusaetzlich (Hersteller)
    qqp = gk + PSI2_Q * qk
    w = qqp * l ** 4 / (8 * EEFF * d_k ** 3 / 12) * CR
    # Rueckverankerung: Kippen um Wandachse y=0 (EQU, gamma 1,1 / 0,9 / 1,5 [A]); Gegengewicht Feld y 0-6,5 auf Deckenstreifen
    pn = panel_by('EG', 2.75, 3.25)
    lback = pn['ly'] if pn else 6.5
    g_back = (pn['last']['g'] if pn else 9.0)
    M_dst = (1.1 * gk + 1.5 * qk) * l * l / 2 + 1.5 * GELAENDER_Q
    M_stb = 0.9 * g_back * lback * lback / 2
    T = M / 0.14 if True else 0           # Zugkraft Isokorb-Zugstaebe, Hebelarm ca. 0,14 m [A]
    return dict(id=b['id'], tiefe_m=l, d_m=d_k, breite_m=b['breite_m'], g_k=round(gk, 2), q_k=qk, schnee_k=round(sk_, 2), q_d=round(qd, 2),
                M_Ed_kNm_m=round(M, 1), V_Ed_kN_m=round(V, 1), As_cm2_m=round(As, 1), ld=round(l / d, 1), ld_grenz=round(lim, 1),
                w_qp_Kragende_mm=round(w * 1000, 1), l_w=round(l * 1000 / (w * 1000)), kipp_dst=round(M_dst, 1), kipp_stb=round(M_stb, 1),
                kipp_sicherheit=round(M_stb / M_dst, 1), Z_Isokorb_kN_m=round(T), lback=lback)
KRAG = kragplatte()

# Liftschacht / Kern / Ueberfahrt
def kern():
    li = [r for r in RL['EG']['raeume'] if r['nutzung'] == 'Lift'][0]
    x0, y0, x1, y1 = li['rect']
    tw = [w for w in W['EG'] if w['o'] == 'v' and w['tragend'] and w['c'] in (x0, x1) and w['a'] <= y0 and w['b'] >= y1]
    th = [w for w in W['EG'] if w['o'] == 'h' and w['tragend'] and w['c'] in (y0, y1) and w['a'] <= x0 and w['b'] >= x1]
    lb = (x1 - x0) - (tw[0]['t'] + tw[1]['t']) / 2; lt = (y1 - y0) - (th[0]['t'] + th[1]['t']) / 2
    okff_ph = HO['okff_m']['PH']; ok_schacht = okff_ph + UEBERFAHRT + SCHACHTDECKE
    over_roof = ok_schacht - HO['dach']['okrd_dach_m']
    grube = HO['bodenplatte']['liftgrube_uk_m']
    return dict(rect=[x0, y0, x1, y1], lichte_breite=round(lb, 3), lichte_tiefe=round(lt, 3), wandt=[w['t'] for w in tw + th],
                grube_ok=grube, grube_uk=round(grube - 0.40, 2), uk_bp=HO['bodenplatte']['bp_uk_m'], grube_unter_bp=round(HO['bodenplatte']['bp_uk_m'] - (grube - 0.40), 2),
                ok_schachtkopf=round(ok_schacht, 2), schachtkopf_ueber_dach=round(over_roof, 2), schachtkopf_ueber_attika=round(ok_schacht - HO['dach']['ok_attika_m'], 2),
                ok_substrat=HO['dach']['ok_substrat_m'], schachtwand_hoehe_ph=round(ok_schacht - SCHACHTDECKE - HO['okrd_m']['PH'], 2))
KERN = kern()

# Treppe (Annahme: gegenlaeufig, Steigung aus Geschosshoehe)
def treppe():
    H = HO['geschosshoehe_m']; n = math.ceil(H / 0.18); s = H / n; auf = 0.28
    l_lauf = (n / 2 - 1) * auf; alpha = math.atan(s / auf)
    d = 0.20; g = d * GAM_B / math.cos(alpha) + s / 2 * 24 * 0.5 / 1 * 0 + 0.5 * s * 24 * 0.5 + 1.0
    g = d * GAM_B / math.cos(alpha) + 0.5 * s * 24 + 1.0       # Platte + Stufen (Beton 24) + Belag [A]
    qd = 1.35 * g + 1.5 * Q_TREPPE
    lh = l_lauf + 1.0   # + halbe Podesttiefe als Auflager [A]
    M = qd * lh * lh / 8 if False else qd * (l_lauf + 0.9) ** 2 / 8
    As = as_erf(M, d - D_OFF)
    return dict(steigungen=n, steigung_m=round(s, 3), auftritt_m=auf, lauflaenge_m=round(l_lauf, 2), d_m=d, g_k=round(g, 2), q_d=round(qd, 2), M_Ed=round(M, 1), As_cm2_m=round(As, 1),
                bemerkung='Annahme: zweiläufig gegenläufig, Läufe auf Podesten gelagert; Maße aus raumliste nicht ableitbar -> [A]; schallentkoppelte Lagerung (Tronsole o. ä.)')
TREPPE = treppe()

# =============================================================== Gruendung
def gruendung():
    hb = HO['bodenplatte']
    x0, y0, x1, y1 = FP['EG']; a_o = 0.19 + BP_UEBERSTAND
    Bx, By = (x1 - x0) + 2 * a_o, (y1 - y0) + 2 * a_o; A = Bx * By
    G = Qn = S = 0.0
    for f in FL:
        # Decken
        for p in PAN[f]:
            if 'last' not in p: continue
            a = (p['rect'][2] - p['rect'][0]) * (p['rect'][3] - p['rect'][1])
            for z in ZONES[f]:
                aa = inter(p['rect'], z['rect'])
                if aa <= EPS or z['kind'] == 'void': continue
                Lz = LOADS[z['kind']]; G += Lz['g'] * aa; Qn += Lz['q'] * aa; S += Lz['s'] * aa
            G += p['last']['g_niw'] * a
        # Waende
        for w in W[f]:
            h = hnet(f)
            if w['typ'] == 'AW':
                open_a = sum((op['head'] - op['sill']) * op['b'] for op in w['ops'] if op['kind'] == 'Fenster')
                G += G_AW_FACE * h * w['L'] - (G_AW_FACE - G_GLAS) * open_a
            else:
                open_a = sum((op['head'] - op['sill']) * op['b'] for op in w['ops'])
                G += wall_self(f, w) * w['L'] - wall_self(f, w) / h * open_a
    # Balkone (Kragplatten), Attika, Bodenplatte
    nb = len([b for b in RL['OG1']['balkone_terrassen'] if 'kragplatte_cm' in b])
    area_b = sum(b['flaeche_m2'] for b in RL['OG1']['balkone_terrassen'] if 'kragplatte_cm' in b)
    G += area_b * (KRAG['g_k'] + 0.0) + nb * 11.0 * GELAENDER_G; Qn += area_b * Q_BALKON
    perim = 2 * ((FP['PH'][2] - FP['PH'][0]) + (FP['PH'][3] - FP['PH'][1]))
    G += perim * HO['dach']['attika_h_m'] * HO['dach']['attika_dicke_m'] * GAM_B
    area_eg = (x1 - x0) * (y1 - y0)
    G_bp = A * hb['bodenplatte_dicke_m'] * GAM_B + area_eg * G_BP
    Gk = G + G_bp; Nk = Gk + Qn + PSI0_S * S
    Nd = 1.35 * Gk + 1.5 * (Qn + PSI0_S * S)
    sig_k = Nk / A; sig_d = Nd / A
    setz = [sig_k * min(Bx, By) * (1 - 0.3 ** 2) * 0.9 / (e * 1000) * 1000 for e in ES_RANGE]
    # Bodenplatte als umgekehrte Decke zwischen den Wandlinien (Spannweite 5,5 m) - Naeherung
    g_floor = G_BP + 0.0
    p_net = sig_d - (1.35 * (hb['bodenplatte_dicke_m'] * GAM_B + G_BP) + 1.5 * Q_WOHN)
    l = 5.5; M = p_net * l * l / 12; d = hb['bodenplatte_dicke_m'] - 0.06
    As = as_erf(M, d); V = 0.5 * p_net * l; vr = vrdc(d, max(As, 5.0) * 1e-4 / d)
    # Auftrieb (Szenarien Grundwasser)
    auft = []
    for gw in GW_SZEN:
        h_pl = max(0.0, hb['bp_uk_m'] - gw) * -1 if False else max(0.0, gw - hb['bp_uk_m']) * -1 if False else max(0.0, (gw - hb['bp_uk_m']) * -1)
        # Wasserdruckhoehe ueber UK Platte: GW-Stand ueber UK Platte (gw > bp_uk) -> h = gw - bp_uk
        h_pl = max(0.0, gw - hb['bp_uk_m']); h_gr = max(0.0, gw - (KERN['grube_uk']))
        up_pl = 1.1 * 10.0 * h_pl; up_gr = 1.1 * 10.0 * h_gr
        stab_pl = 0.9 * (Gk / A)            # Mittel ueber Gebaeude
        stab_gr = 0.9 * (0.40 * GAM_B + 1.0)
        auft.append(dict(gw_m=gw, h_platte_m=round(h_pl, 2), auftrieb_platte_kN_m2=round(up_pl, 1), stab_gebaeude_kN_m2=round(stab_pl, 1),
                         h_grube_m=round(h_gr, 2), auftrieb_grube_kN_m2=round(up_gr, 1), stab_grube_kN_m2=round(stab_gr, 1),
                         platte_ok=up_pl <= stab_pl, grube_ok=up_gr <= stab_gr))
    return dict(art='Plattengründung (WU-Stahlbeton, „weiße Wanne“) mit Frostschürze', platte_dicke_m=hb['bodenplatte_dicke_m'], okrd=hb['okrd_m'], ok=hb['bp_ok_m'], uk=hb['bp_uk_m'],
                abmessung=[round(Bx, 2), round(By, 2)], flaeche_m2=round(A, 1), ueberstand_m=BP_UEBERSTAND, G_k_gesamt_kN=round(Gk), Q_k_kN=round(Qn + PSI0_S * S), N_k_kN=round(Nk),
                sig_k_kN_m2=round(sig_k), sig_d_kN_m2=round(sig_d), sig_Rd_platzhalter=SIG_R, ausn_sohle=round(sig_d / SIG_R, 2), setzung_mm=[round(s) for s in setz],
                frosttiefe_m=FROST_T, frostschuerze_uk_m=round(GELAENDE - FROST_T, 2), frostschuerze_h_ueber_plattenuk_m=round(hb['bp_uk_m'] - (GELAENDE - FROST_T), 2),
                platte_feld=dict(p_net_Ed=round(p_net, 1), l=l, M_Ed=round(M), As_cm2_m=round(As, 1), V_Ed=round(V), V_Rdc=round(vr), ld=round(l / d, 1)),
                auftrieb=auft, G_gesamt_ohne_BP_kN=round(G))
GRUEND = gruendung()

# =============================================================== Aussteifung, Wind, Erdbeben
def aussteifung():
    out = {}
    for f in FL:
        res = {}
        x0, y0, x1, y1 = FP[f]
        for d in ('x', 'y'):                    # d = Richtung der WAND (x: Wand parallel x-Achse)
            items = []
            for w in W[f]:
                if not w['tragend']: continue
                if ('x' if w['o'] == 'h' else 'y') != d: continue
                if w['typ'] == 'AW':
                    ops = sorted([op for op in w['ops'] if op['kind'] == 'Fenster'], key=lambda o: o['von'])
                    cur = w['a']
                    for op in ops + [None]:
                        end = op['von'] if op else w['b']
                        if end - cur > EPS: items.append((TA, end - cur, w['c']))
                        cur = op['bis'] if op else cur
                else:
                    ops = sorted([op for op in w['ops'] if op['b'] >= 1.5], key=lambda o: o['von'])   # Tueren < 1,5 m: Sturzkopplung angenommen
                    cur = w['a']
                    for op in ops + [None]:
                        end = op['von'] if op else w['b']
                        if end - cur > EPS: items.append((w['t'], end - cur, w['c']))
                        cur = op['bis'] if op else cur
            sl = sum(l for t, l, c in items); stl = sum(t * l for t, l, c in items); k = sum(t * l ** 3 for t, l, c in items)
            cen = sum(t * l ** 3 * c for t, l, c in items) / k
            res[d] = dict(summe_laenge_m=round(sl, 1), summe_t_l_m2=round(stl, 2), steifigkeitsmitte=round(cen, 2))
        # Massenmittelpunkt Rechteck-Footprint (Naeherung)
        res['masse_mitte'] = [round((x0 + x1) / 2, 2), round((y0 + y1) / 2, 2)]
        res['ex_m'] = round(res['y']['steifigkeitsmitte'] - res['masse_mitte'][0], 2)
        res['ey_m'] = round(res['x']['steifigkeitsmitte'] - res['masse_mitte'][1], 2)
        out[f] = res
    return out
AUS = aussteifung()

def horizontal():
    H = HO['gebaeudehoehe_m']; hg = HO['gebaeudehoehe_mit_attika_m']
    qb = 0.5 * 1.25 * VB0 ** 2 / 1000; qp = CE * qb
    Fy = CPE_SUM * qp * BW * hg           # Wind quer zur langen Fassade (Waende parallel x)
    Fx = CPE_SUM * qp * BD * hg
    # Gewichte je Geschoss (Eigengewicht + psi2*Nutzlast) aus Deckenfeldern und Waenden
    Wg = {}
    for f in FL:
        g = q = 0.0
        for p in PAN[f]:
            if 'last' not in p: continue
            for z in ZONES[f]:
                aa = inter(p['rect'], z['rect'])
                if aa <= EPS or z['kind'] == 'void': continue
                Lz = LOADS[z['kind']]; g += Lz['g'] * aa; q += Lz['q'] * aa
            g += p['last']['g_niw'] * (p['rect'][2] - p['rect'][0]) * (p['rect'][3] - p['rect'][1])
        for w in W[f]:
            h = hnet(f) / 2                   # halbe Wandhoehe ueber, halbe unter Decke
            if w['typ'] == 'AW': g += G_AW_FACE * h * w['L'] * 1.0
            else: g += wall_self(f, w) / hnet(f) * h * w['L']
        Wg[f] = g + PSI2_Q * q
    Wg['EG'] += 0.0
    # Wandhaelfte unter EG-Decke (obere Haelfte EG + untere Haelfte OG1) ist oben enthalten; Dach: + Attika
    perim = 2 * ((FP['PH'][2] - FP['PH'][0]) + (FP['PH'][3] - FP['PH'][1]))
    Wg['PH'] += perim * HO['dach']['attika_h_m'] * HO['dach']['attika_dicke_m'] * GAM_B
    Wtot = sum(Wg.values())
    zs = {'EG': HO['okrd_m']['OG1'], 'OG1': HO['okrd_m']['PH'], 'PH': HO['okrd_m']['PH'] + 3.10}
    Tn = 0.05 * H ** 0.75
    Sd = AGR * GAM_I * S_EQ * 2.5 / Q_EQ; Sdg = Sd / 9.81
    Fb = Sdg * Wtot * 0.85
    Fi = {f: Fb * Wg[f] * zs[f] / sum(Wg[g] * zs[g] for g in FL) for f in FL}
    Meq = sum(Fi[f] * zs[f] for f in FL)
    Mwx = Fx * hg / 2; Mwy = Fy * hg / 2
    N_stab = 0.9 * GRUEND['G_k_gesamt_kN']
    e_eq_x = Meq / N_stab; e_eq_y = Meq / N_stab
    EGx, EGy = AUS['EG']['x'], AUS['EG']['y']
    return dict(qb=round(qb, 3), qp=round(qp, 3), F_wind_y_kN=round(Fy), F_wind_x_kN=round(Fx), M_wind_y_kNm=round(Mwy), M_wind_x_kNm=round(Mwx),
                T1_s=round(Tn, 2), Sd_g=round(Sdg, 3), W_geschosse={f: round(v) for f, v in Wg.items()}, W_ges_kN=round(Wtot), Fb_kN=round(Fb), F_geschoss={f: round(v) for f, v in Fi.items()},
                M_EQ_kNm=round(Meq), N_stab_kN=round(N_stab), e_EQ_m=round(e_eq_x, 2), kern_B_6=round(min(BW, BD) / 6, 2),
                tau_EQ_x=round(Fb / EGx['summe_t_l_m2'] / 1000, 3), tau_EQ_y=round(Fb / EGy['summe_t_l_m2'] / 1000, 3),
                tau_wind_x=round(Fy / EGx['summe_t_l_m2'] / 1000, 3), tau_wind_y=round(Fx / EGy['summe_t_l_m2'] / 1000, 3),
                f_ctd=round(fctk05 / 1.5, 2), wind_domin=Fy * 1.5 > Fb)
HOR = horizontal()

# =============================================================== Zusammenfassung Felder / Fragen
def feld_rows():
    rows = []
    for f in FL:
        for p in PAN[f]:
            if 'strips' not in p: rows.append(dict(geschoss=f, name=p['name'], rect=p['rect'], typ=p.get('typ', 'Aussparung'), bemerkung=p.get('bemerkung', ''))); continue
            st = p['strips']; dm = max(st, key=lambda d: st[d]['l'] if p['richtung'] != 'xy' else st[d]['anteil'] * st[d]['M_feld'])
            maxM = max(st.values(), key=lambda s: s['M_feld'])
            rows.append(dict(geschoss=f, name=p['name'], rect=p['rect'], typ=p['typ'], lx=round(p['lx'], 2), ly=round(p['ly'], 2), last=p['last'], streifen=st,
                             seiten={s: dict(status=v['status'], cov=v['cov'], rand=v['rand']) for s, v in p['si'].items()}, R=p['R'], kind_flaechen=p['kind_flaechen'],
                             w_qp_mm=p['w_qp_mm'], l_durch_w=p['l_durch_w'], w_ref_mm=p['w_ref'] * 1000 if False else p['w_ref'],
                             h_erf_max=max(s['h_erf'] for s in st.values()), nicht_rechteckig=not p['rechteckig']))
    return rows
FELDER = feld_rows()
MAX_HERF = max(r['h_erf_max'] for r in FELDER if 'h_erf_max' in r)
MAX_L = max((r['l_durch_w'] and r['w_qp_mm']) for r in FELDER if 'w_qp_mm' in r)

if __name__ == '__main__':
    import tragwerk_out as OUT
    OUT.write_all(globals())
