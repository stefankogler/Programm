#!/usr/bin/env python3
"""Tragwerks-Vorbemessung v3 (Wohnanlage St. Veit) - ENTWURF fuer den Statiker, keine Statik im rechtlichen Sinn.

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
def fz(v, d=1): return f'{v:.{d}f}'.replace('.', ',')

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
GELAENDE = RL['meta']['gelaende']['ok_an_fassade_m']   # v3: Gelaende-OK an der Fassade -0,30 (Spritzwasserzone), Entscheidung Planung
GW_SZEN = (-0.5, -1.0, -2.0)     # Grundwasserstand rel. OKFF EG                [A, Szenarien]
BP_UEBERSTAND = 0.5              # m Bodenplattenueberstand ueber AW-Aussenkante [A]
SCHACHTDECKE = 0.20              # m                                           [A]
UEBERFAHRT = round(HO['dach']['liftschachtkopf']['ok_m'] - SCHACHTDECKE - HO['okff_m']['PH'], 2)   # m ab OKFF PH bis UK Schachtdecke: aus Schachtkopf OK 10,35 (v3, Annahme Planung) abgeleitet; Hersteller offen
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
                            L=b - a, vs=bool(w['vorsatzschale']), z0=w['z_von_m'], z1=w['z_bis_m'], z1_y0=w.get('z_bis_bei_y0_m'), ops=[]))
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
Y_KNICK = RL['PH']['balkone_terrassen'][0]['rect'][3]      # 2,2: Knick der geneigten Terrassen-Rohdecke (v3)
def wh(f, w):
    """Wandhoehe netto [m] der Wand w: z_bis - z_von; v3: Waende unter der geneigten Terrassen-Rohdecke (UK 5,72 ab y = 2,2, 5,676 bei y = 0)
    werden ueber den Neigungsbereich gemittelt (z_bis_bei_y0_m bzw. z_bis der Suedwand)."""
    h = w['z1'] - w['z0']
    if w.get('z1_y0') is not None and w['o'] == 'v':
        dz = w['z1'] - w['z1_y0']; part = max(0.0, min(Y_KNICK, w['b']) - max(w['a'], 0.0))
        h -= 0.5 * dz * part / w['L']
    return h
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
RHO_LD = 0.005
K_STAT = {0: 1.0, 1: 1.3, 2: 1.5}
M_FELD = {0: 8.0, 1: 11.0, 2: 14.0}          # Feldmoment q l^2 / m  (Streifen, [A] Naeherung)
W_COEF = {0: 5 / 384, 1: 1 / 185, 2: 0.0035}
D_EFF = 0.28 - D_OFF
AS_MIN = max(0.26 * fctm / fyk, 0.0013) * 1000 * D_EFF * 1000 / 100       # cm2/m (EN 1992-1-1 9.2.1.1 Methodik)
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
            if not w['tragend']: g_niw += clip_len(w, p['rect']) * wh(above, w) * NIW_AREA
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
        rho = max(Asf * 1e-4 / D_EFF, RHO_LD)               # l/d-Grenze mit typischem Bewehrungsgrad (0,5 %) [A], hoeherer Grad -> hoeherer Grenzwert
        vr = vrdc(D_EFF, max(Asf, 3.7) * 1e-4 / D_EFF)
        K = K_STAT[nc]; lim = ld_limit(rho, K)
        if l > 7: lim *= 7 / l
        mass = (rich != 'xy') or abs(l - min(lx, ly)) < EPS
        r2 = dict(l=round(l, 2), anteil=round(a, 3), n_durchl=nc, M_feld=round(Mf, 1), M_stuetz=round(Ms, 1), As_feld=round(Asf, 1), As_stuetz=round(Ass, 1),
                  V_Ed=round(Vk, 1), V_Rdc=round(vr, 1), ld=round(l / D_EFF, 1), ld_grenz=round(lim, 1),
                  h_erf=round(l / lim + D_OFF, 3), massgebend=mass)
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
    h = wh(f, w)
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
    f = op['f']; hs_w = w['z1'] - op['head']      # v3: Wandkopf je Wand (OG1-Suedwand unter der geneigten Rohdecke 5,676)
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
    asw = V / (z * fyd * 1000) * 1e4 if V > vr else 0.0
    return dict(id=op['id'], geschoss=f, art=op['art'], wand=w['id'], typ=w['typ'], achse=('x' if w['o'] == 'v' else 'y') + f"={w['c']:g}",
                lage=round(op['pos'], 2), b=round(op['b'], 2), kopf=round(op['head'] - HO['okff_m'][f], 2), h_sturz=round(h, 2), l_eff=round(l, 2),
                w_Ed=round(wed, 1), M_Ed=round(M, 1), V_Ed=round(V, 1), As_cm2=round(As, 1), V_Rdc=round(vr, 1), schub_ok=V <= vr, Buegel_cm2_m=round(asw, 1), l_h=round(l / h, 2))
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
    asw = V / (z * fyd * 1000) * 1e4 if V > vr else 0.0                  # cm2/m (2-schnittig gesamt), cot(theta) = 1, Betonanteil vernachlaessigt
    vmax = 0.6 * (1 - fck / 250) * fcd * 1000 * b * z / 2
    # Traegheitsmoment T-Querschnitt (brutto)
    A1, A2 = bf * hf, b * (h - hf); yc = (A1 * hf / 2 + A2 * (hf + (h - hf) / 2)) / (A1 + A2)
    I = bf * hf ** 3 / 12 + A1 * (yc - hf / 2) ** 2 + b * (h - hf) ** 3 / 12 + A2 * (hf + (h - hf) / 2 - yc) ** 2
    w = 5 / 384 * w_qp * l ** 4 / (EEFF * I) * CR
    lim = ld_limit(max(As * 1e-4 / (bf * d), 1e-4), K_STAT[nc]) * (0.8 if bf / b > 3 else 1.0)   # Plattenbalken b_eff/b_w > 3: x 0,8
    return dict(b=b, h=h, l=round(l, 2), w_Ed=round(w_ed, 1), M_Ed=round(M), V_Ed=round(V), As_cm2=round(As, 1), V_Rdc=round(vr), V_Rdmax=round(vmax), Buegel_cm2_m=round(asw, 1),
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
if UEBERZUG:
    wv = UEBERZUG['w_Ed']; sp = [1.8, 6.0, 3.0]            # Stuetzen bei x = 2,0 und 8,0 (Fassadenpfeiler 0,4 m) [A]
    R2 = wv * (sp[0] + sp[1]) / 2 * 1.1; R8 = wv * (sp[1] + sp[2]) / 2 * 1.1
    d = 0.28 - D_OFF; u = 2 * (0.4 + 0.38) + 2 * math.pi * 2 * d
    UEBERZUG['variante_stuetzen'] = dict(spannweiten=sp, w_Ed=wv, M_Ed=round(0.08 * wv * sp[1] ** 2), R_x2=round(R2), R_x8=round(R8),
                                         durchstanz_v_Ed_N_mm2=round(1.15 * max(R2, R8) / (u * d) / 1000, 2),
                                         bemerkung='Punktlasten auf Decke über OG1 (Terrassendecke) - Durchstanzen/Verstärkung, Wärmebrücke Stütze, Fassadenpfeiler 0,4 m statisch heranziehen [A]')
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
    asw = V / (min(0.9 * d, 0.6 * l) * fyd * 1000) * 1e4 if V > vr else 0.0
    ueber_stuetz = [op['id'] for op in ops_e if op['von'] < 20.5 < op['bis']]
    WANDTRAEGER = dict(id='WT-OG1-S', ort=f'Decke über OG1, y={PH_Y0:g}, x 15 bis 26: Last der PH-Südwand (Lastversatz), Auflager OG1-Wände x=15/20,5/26',
                       w_Ed=round(wed, 1), l=l, b=0.20, h_min=hb, M_Stuetz=round(Ms), M_Feld=round(Mf), V_Ed=round(V), As_Stuetz_cm2=round(Ass, 1), As_Feld_cm2=round(Asf, 1),
                       V_Rdc=round(vr), schub_ok=V <= vr, Buegel_cm2_m=round(asw, 1), fenster_ueber_stuetzung=ueber_stuetz,
                       bemerkung='Wandscheibe PH-Südwand (Höhe 2,62 m + Decke) mit Fensteröffnungen; Mindest-Wandträger Brüstung+Decke gerechnet, Stabwerkmodell erforderlich [A]')

# v3: Ueberzug/Wandscheibe unter der PH-Wand ueber dem OG1-Flur (Wand x = 5,5 im PH durchgehend y 6,5-13, im OG1 Flurluecke y 6,5-7,8)
def ueberzuege_flur():
    out = []
    for lv in LASTVERSATZ:
        if lv['typ'] != 'TIW' or lv['geschoss'] != 'PH': continue
        pos = (lv['von'] + lv['bis']) / 2
        w = wall_at('PH', lv['o'], lv['c'], pos)
        rd, rk = reaction('PH', lv['o'], lv['c'], pos)
        sw = wall_self('PH', w)
        ach = ('x' if lv['o'] == 'v' else 'y') + f"={lv['c']:g}"
        sl = [l for l in LUECKEN if l['geschoss'] == 'OG1' and l['achse'] == ach and abs(l['von'] - lv['von']) < 0.06 and abs(l['bis'] - lv['bis']) < 0.06]
        r_slab = sl[0]['R_Ed'] if sl else 0.0
        wed = rd + 1.35 * sw + r_slab                                    # Dachdecke PH + Wand PH (Gesamthoehe, Durchgang nicht abgezogen) + Decke ueber OG1 (Randstreifen)
        wqp = rk + sw + r_slab / 1.4                                     # charakteristisch als Naeherung fuer quasi-staendig (konservativ) [A]
        hs = w['z1'] - (HO['okff_m']['PH'] + H_TUER)
        h = hs + 0.28                                                    # Sturzhoehe + Decke [A]
        l = lv['laenge'] + 0.4                                           # Auflager 0,2 m je Seite [A]
        durch = [op for op in w['ops'] if lv['von'] - EPS <= op['pos'] <= lv['bis'] + 0.6 and op['kind'] == 'Tür']
        st = [x for x in STUERZE if x['wand'] == w['id'] and any(abs(x['lage'] - op['pos']) < 0.01 for op in durch)]
        bt = beam_T(w['t'], h, l, wed, wqp, bf=w['t'] + 0.6)
        out.append(dict(id='UZ-OG1-FLUR', ort=f"Decke über OG1, {ach.replace('.', ',')}, y {fz(lv['von'])} bis {fz(lv['bis'])} (PH-Wand {w['id']} über OG1-Flur)", wand_ph=w['id'], von=lv['von'], bis=lv['bis'],
                        R_PH_dach_Ed=round(rd, 1), wand_Ed=round(1.35 * sw, 1), R_decke_Ed=round(r_slab, 1), **bt, l_h_scheibe=round(l / (wh('PH', w) + 0.28), 2),
                        durchgang=[dict(id=x['id'], b=x['b'], V_Ed=x['V_Ed'], V_Rdc=x['V_Rdc'], schub_ok=x['schub_ok'], As_cm2=x['As_cm2']) for x in st],
                        bemerkung='PH-Wand 20 cm (Durchgang 1,3 m mit Sturz) steht im Abschnitt y 6,5–7,8 über der Flurlücke der OG1-Wand; Mindest-Überzug b/h = Wanddicke/(Sturz + Decke), reine Balkenrechnung ohne Scheibenwirkung (konservativ): '
                                  'tatsächlich Wandscheibe/Stabwerkmodell mit Auflager auf der Querwand y = 6,5 und der OG1-Wand ab y = 7,8; Pfeiler 0,4 m zwischen y = 6,5 und Durchgang [A]'))
    return out
UEBERZUG_FLUR = ueberzuege_flur()

# v3: Vermerk V-01 'Ueberzug/Unterzug unter PH-Suedwand' (y = 2,2, x 0-26) - abschnittsweise
def unterzug_v01():
    v = [m for m in RL['meta']['vermerke'] if m['id'] == 'V-01'][0]
    segs = []
    if UEBERZUG:
        vs = UEBERZUG['variante_stuetzen']
        # Variante Stuetzen x = 2,0 / 8,0: Einzellasten auf die Decke ueber OG1, Zwischenauflager OG1-Wand x = 5,5
        ma = vs['R_x2'] * 2.0 * 3.5 / 5.5; mb = vs['R_x8'] * 2.5 * 3.0 / 5.5
        segs.append(dict(abschnitt='x 0–11 (Glasfront West)', variante_A='Randüberzug im Dach (UZ-PH-1): Auflager x = 0 (Eckpfeiler) und x = 11 liegen über OG1-Wänden → kein Unterzug unter der PH-Südwand nötig',
                         auflager_R_kN=UEBERZUG['auflager_R'], variante_B_stuetzen=dict(R_x2_kN=vs['R_x2'], R_x8_kN=vs['R_x8'], l_felder=[5.5, 5.5], M_Ed_x2=round(ma), M_Ed_x8=round(mb),
                         V_Ed_x2=round(vs['R_x2'] * 3.5 / 5.5), V_Ed_x8=round(vs['R_x8'] * 3.0 / 5.5), bemerkung='Unterzug/Überzug in der Decke über OG1 mit Zwischenauflager OG1-Wand x = 5,5 (Einzellasten, Einfeldträger-Näherung [A])')))
    kern = []
    for p in PAN['PH']:
        if 'R' in p and abs(p['rect'][1] - Y_KNICK) < EPS and p['rect'][0] >= 11 - EPS and p['rect'][2] <= 15 + EPS and p['si']['S']['status'] != 'N':
            ww = [x for x in W['PH'] if x['id'] == 'W-PH-01'][0]
            wed = p['R']['S']['Ed'] + 1.35 * (G_AW_FACE * wh('PH', ww) + HO['dach']['attika_h_m'] * HO['dach']['attika_dicke_m'] * GAM_B)
            l = p['rect'][2] - p['rect'][0]
            kern.append(dict(feld=p['name'], x=[p['rect'][0], p['rect'][2]], l=l, w_Ed=round(wed, 1), V_Ed=round(wed * l / 2), l_h=round((l + 0.4) / (wh('PH', ww) + 0.28), 2)))
    segs.append(dict(abschnitt='x 11–15 (Kern, Technik/Schacht PH)', felder=kern, bemerkung='geschlossene Wandscheibe l/h < 1 zwischen OG1-Wänden x = 11/13/15 (Scheiben-/Bogenwirkung); Kernwand OG1 liegt bei y = 2,5 (0,3 m versetzt): Exzentrizität/Randstreifen prüfen'))
    if WANDTRAEGER:
        segs.append(dict(abschnitt='x 15–26 (Ost)', massnahme=WANDTRAEGER['id'], w_Ed=WANDTRAEGER['w_Ed'], l=WANDTRAEGER['l'], M_Stuetz=WANDTRAEGER['M_Stuetz'], V_Ed=WANDTRAEGER['V_Ed'], V_Rdc=WANDTRAEGER['V_Rdc'], fenster_ueber_auflager=WANDTRAEGER['fenster_ueber_stuetzung']))
    return dict(vermerk=v['id'], text=v['text'], bereich=v['bereich'], abschnitte=segs, bemerkung='Überzug/Unterzug-Dimension und Bewehrung legt der Statiker fest; hier nur Mindestgrößen (Vorbemessung, [A]); die Rohdecke knickt bei y = 2,2 (siehe DECKE_GENEIGT), die PH-Wand steht genau auf dem Knick')

# v3: geneigte Terrassen-Rohdecke (Decke ueber OG1, Streifen y 0-2,2, 2 % nach Sueden, Knick bei y = 2,2, Dicke 28 cm konstant)
def decke_geneigt():
    th = HO['terrasse_ph']
    dz = th['rohdecke_ok_tuer_m'] - th['rohdecke_ok_suedrand_m']
    sl = dz / Y_KNICK
    south = [p for p in PAN['OG1'] if 'strips' in p and abs(p['rect'][1] - FP['OG1'][1]) < EPS and p['rect'][3] - p['rect'][1] > Y_KNICK]
    wmax = max(p['w_qp_mm'] for p in south)
    ly = south[0]['ly']
    Z = max(max(st['M_feld'], st['M_stuetz']) for p in south for st in p['strips'].values()) / (0.9 * D_EFF)   # kN/m, groesste Zugkraft der Biegebewehrung [A]
    return dict(bereich=f"Decke über OG1, y {FP['OG1'][1]:g}–{Y_KNICK:g}, x {FP['OG1'][0]:g}–{FP['OG1'][2]:g}", gefaelle_prozent=round(sl * 100, 2), gefaelle_mm=round(dz * 1000), dicke_m=th['rohdecke_dicke_m'],
                ok_tuer=th['rohdecke_ok_tuer_m'], ok_suedrand=th['rohdecke_ok_suedrand_m'], uk_tuer=th['rohdecke_uk_tuer_m'], uk_suedrand=th['rohdecke_uk_suedrand_m'], knick_y=Y_KNICK,
                winkel_grad=round(math.degrees(math.atan(sl)), 2), cos=round(1 / math.sqrt(1 + sl ** 2), 5), zuwachs_eigengewicht_prozent=round((math.sqrt(1 + sl ** 2) - 1) * 100, 3),
                Z_max_kN_m=round(Z), umlenkkraft_knick_kN_m=round(Z * sl, 1), felder=[p['name'] for p in south], w_qp_max_mm=wmax, l_y=ly,
                delta_gefaelle_prozent=round(4 * wmax / 1000 / ly * 100, 2), gefaelle_nach_verformung_prozent=round((sl - 4 * wmax / 1000 / ly) * 100, 2),
                lichte_hoehe_tuer=th['lichte_hoehe_og1_darunter_tuer_m'], lichte_hoehe_suedrand=th['lichte_hoehe_og1_darunter_suedrand_m'],
                bemerkung='Rechenmodell: ebene Platte (Neigung 1,15° → Eigengewicht +0,02 %, vernachlässigt); Umlenkkraft am Knick = Z·Neigungsänderung (Bewehrung/Bügel/Zulagen); Gefälleverlust aus Plattendurchbiegung ≈ 4·w/l (Parabelnäherung) – Überhöhung/Vorverformung prüfen [A]')
DECKE_GENEIGT = decke_geneigt()
UNTERZUG_V01 = unterzug_v01()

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
    gef_mm = round((b['kragplatte_ok_m'] - b['kragplatte_ok_rand_m']) * 1000)         # v3: 2 % nach aussen, Dicke konstant
    cosa = 1 / math.sqrt(1 + (gef_mm / 1000 / l) ** 2)
    return dict(id=b['id'], tiefe_m=l, d_m=d_k, breite_m=b['breite_m'], g_k=round(gk, 2), q_k=qk, schnee_k=round(sk_, 2), q_d=round(qd, 2),
                M_Ed_kNm_m=round(M, 1), V_Ed_kN_m=round(V, 1), As_cm2_m=round(As, 1), ld=round(l / d, 1), ld_grenz=round(lim, 1),
                w_qp_Kragende_mm=round(w * 1000, 1), l_w=round(l * 1000 / (w * 1000)), kipp_dst=round(M_dst, 1), kipp_stb=round(M_stb, 1),
                kipp_sicherheit=round(M_stb / M_dst, 1), Z_Isokorb_kN_m=round(T), lback=lback,
                gefaelle_mm=gef_mm, gefaelle_prozent=round(gef_mm / 1000 / l * 100, 2), ok_anschluss=b['kragplatte_ok_m'], ok_rand=b['kragplatte_ok_rand_m'], uk_anschluss=b['kragplatte_uk_m'], uk_rand=b['kragplatte_uk_rand_m'],
                aufbau_anschluss_mm=round(b['belag_aufbau_m'] * 1000), aufbau_rand_mm=round(b['belag_aufbau_rand_m'] * 1000), stelzlager_mm=[b['aufbau_schichten_mm']['stelzlager_anschluss'], b['aufbau_schichten_mm']['stelzlager_rand']],
                gefaelle_nach_durchbiegung_mm=round(gef_mm + w * 1000, 1), cos_neigung=round(cosa, 5))
KRAG = kragplatte()

# Liftschacht / Kern / Ueberfahrt
def kern():
    li = [r for r in RL['EG']['raeume'] if r['nutzung'] == 'Lift'][0]
    x0, y0, x1, y1 = li['rect']
    tw = [w for w in W['EG'] if w['o'] == 'v' and w['tragend'] and w['c'] in (x0, x1) and w['a'] <= y0 and w['b'] >= y1]
    th = [w for w in W['EG'] if w['o'] == 'h' and w['tragend'] and w['c'] in (y0, y1) and w['a'] <= x0 and w['b'] >= x1]
    lb = (x1 - x0) - (tw[0]['t'] + tw[1]['t']) / 2; lt = (y1 - y0) - (th[0]['t'] + th[1]['t']) / 2
    okff_ph = HO['okff_m']['PH']; ok_schacht = okff_ph + UEBERFAHRT + SCHACHTDECKE
    over_roof_okrd = ok_schacht - HO['dach']['okrd_dach_m']
    over_roof = ok_schacht - HO['dach']['ok_substrat_m']      # v3: Schachtkopf 0,90 ueber Dach OK 9,45 (Substrat)
    grube = HO['bodenplatte']['liftgrube_uk_m']
    return dict(rect=[x0, y0, x1, y1], lichte_breite=round(lb, 3), lichte_tiefe=round(lt, 3), wandt=[w['t'] for w in tw + th],
                grube_ok=grube, grube_uk=round(grube - 0.40, 2), uk_bp=HO['bodenplatte']['bp_uk_m'], grube_unter_bp=round(HO['bodenplatte']['bp_uk_m'] - (grube - 0.40), 2),
                ok_schachtkopf=round(ok_schacht, 2), schachtkopf_ueber_dach=round(over_roof, 2), schachtkopf_ueber_okrd_dach=round(over_roof_okrd, 2), ueberfahrt_m=UEBERFAHRT, schachtdecke_m=SCHACHTDECKE,
                schachtwand_ueber_dachdecke_m=round(ok_schacht - SCHACHTDECKE - HO['dach']['okrd_dach_m'], 2), schachtkopf_ueber_gelaende=round(ok_schacht - GELAENDE, 2), schachtkopf_ueber_attika=round(ok_schacht - HO['dach']['ok_attika_m'], 2),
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
            h = wh(f, w)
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
                gelaende=dict(ok_fassade_m=GELAENDE, bp_ok_ueber_gelaende_m=round(hb['bp_ok_m'] - GELAENDE, 2), sockel_abdichtung_ab_m=RL['meta']['gelaende']['sockel']['abdichtung_ok_min_m'],
                              xps_uk_m=hb['xps_uk_m'], xps_unter_gelaende_m=round(GELAENDE - hb['xps_uk_m'], 2), gefaelle_prozent=RL['meta']['gelaende']['gefaelle_von_fassade_weg']['annahme_prozent'],
                              gelaende_grenze=RL['meta']['gelaende']['gefaelle_von_fassade_weg']['gelaende_ok_an_grundstuecksgrenze_m'], terrasse_eg_belag_ok_m=RL['meta']['gelaende']['terrassen_eg']['belag_ok_an_fassade_m'],
                              terrasse_eg_stufe_m=RL['meta']['gelaende']['terrassen_eg']['stufe_zur_terrassentuer_m']),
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
    H = HO['gebaeudehoehe_m'] - GELAENDE; hg = HO['gebaeudehoehe_mit_attika_m'] - GELAENDE      # v3: Hoehen ab Gelaende an der Fassade (-0,30) [A: Windbezugshoehe]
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
            h = wh(f, w) / 2                  # halbe Wandhoehe ueber, halbe unter Decke
            if w['typ'] == 'AW': g += G_AW_FACE * h * w['L'] * 1.0
            else: g += wall_self(f, w) / wh(f, w) * h * w['L']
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
                             h_erf_max=max(s['h_erf'] for s in st.values() if s['massgebend']), nicht_rechteckig=not p['rechteckig']))
    return rows
FELDER = feld_rows()
MAX_HERF = max(r['h_erf_max'] for r in FELDER if 'h_erf_max' in r)


# =============================================================== Annahmen (Liste fuer JSON/MD)
ANNAHMEN = [
 ('A01', 'Allgemein', 'Vorbemessung/Entwurf, keine Statik im rechtlichen Sinn; Tragwerksplanung, Nachweise und Haftung beim Ziviltechniker/Statiker. Normwerte (ÖNORM B 1990/1991/1992/1998) nicht am Normtext geprüft: Eurocode-Methodik mit Platzhaltern, "zu prüfen".'),
 ('A02', 'Baustoffe', 'Stahlbeton C30/37 (fck 30, fcd 17,0 N/mm²), B500B, γ = 25 kN/m³; WU-Beton Bodenplatte/Grube; XC1 innen, XC4/XF1 außen [A].'),
 ('A03', 'Wände', 'Außenwand 38 cm: nur die 20-cm-Stahlbeton-Tragschale wird angesetzt (WDVS 18 cm nicht tragend); Wandtypen/Dicken/tragend-Flag exakt aus raumliste.json (AW 38, WTW/KW 25, TIW 20, NIW 11,5 nicht tragend).'),
 ('A04', 'Decke', 'Geschossdecke 28 cm (raumliste/HOEHEN.md), wandgestützte Flachdecke ohne Unterzüge; d = h − 3,5 cm; Spannweite = Achsabstand; Kriechzahl φ = 2,5, Rissfaktor 1,8 für Durchbiegungsnäherung [A].'),
 ('A05', 'Decken-Statik', 'Zweiachsige Felder nach Streifenmethode (Marcus-Näherung, ohne Drillsteifigkeit), Feldmoment q·l²/8 | /11 | /14 (0 | 1 | 2 durchlaufende Ränder), Stützmoment q·l²/10, Auflagerreaktion 0,5 | 0,6 q·l; Lagerlinie = Wand mit ≥ 50 % Wandanteil, Randlinie mit ≥ 60 % Fensteranteil = Randunterzug/Sturzband [A].'),
 ('A06', 'Öffnungen', 'Türhöhe 2,10 m ab OKFF [A] (nicht in raumliste), Fensterhöhen/Brüstungen aus raumliste; Sturz = Wand über Öffnung + Decke 28 cm (monolithisch), Auflager 0,2 m je Seite; Türen < 1,5 m koppeln Wandscheiben (nicht abgezogen).'),
 ('A07', 'Ständige Lasten', 'Aufbauten aus aufbauten.json (GD 1,88 kN/m², BP 1,39, Gründach FD 1,91 + 0,3 Reserve [A], gesättigtes Substrat 1,4 und Drän 0,3 [A]); Terrasse PH nach raumliste v3 (PIR 110 mm konstant auf geneigter Rohdecke, Belag eben auf Stelzlagern 20–64 mm mit 0,10 kN/m² [A]; aufbauten.json TD ist überholt); Deckenputz 0,14; leichte Trennwände 1,5 kN/m² Wandfläche [A], als Flächenlast je Feld aus der tatsächlichen Wandlage gerechnet.'),
 ('A08', 'Nutzlasten', 'Wohnen 2,0, Treppe/Podest 3,0, Technik 5,0 [A, Aufstellung zu klären], Balkon/Dachterrasse 4,0, Dach Kat. H 0,4 (nicht mit Schnee kombiniert) kN/m²; ψ0 = 0,7 / Schnee 0,5, ψ2 = 0,3 [A], ÖNORM B 1991-1-1 zu prüfen.'),
 ('A09', 'Schnee', f'PLATZHALTER sk = {fz(SK)} kN/m² (Gelände, Seehöhe ca. 480 m): echter Wert aus ÖNORM B 1991-1-3 / Schneelastzone zu entnehmen; μ1 = 0,8; Verwehung am PH-Höhensprung nach EN-1991-1-3-Methodik: μw = {fz(MU_W, 2)} (h = {fz(H_STEP, 2)} m), mittlere Terrassenlast {fz(S_TERR_MEAN, 2)} kN/m².'),
 ('A10', 'Wind', f'PLATZHALTER vb,0 = {fz(VB0, 0)} m/s, ce = {fz(CE)} (Gelände/Höhe), cpe,Σ = {fz(CPE_SUM)}: Windzone/Geländekategorie nach ÖNORM B 1991-1-4 zu prüfen.'),
 ('A11', 'Erdbeben', f'PLATZHALTER agR = {fz(AGR)} m/s² für St. Veit an der Glan (Erdbebenzone/Baugrundklasse nach ÖNORM B 1998-1 zu entnehmen), S = {fz(S_EQ)}, q = {fz(Q_EQ)}, γI = {fz(GAM_I)}; Ersatzkraftverfahren, T1 = 0,05·H^0,75, λ = 0,85.'),
 ('A12', 'Baugrund', f'Gelände-OK an der Fassade {fz(GELAENDE, 2)} m (v3, Entscheidung Planung; Gefälle 2 % weg von der Fassade [A], Vermessung offen); Sohlwiderstand-Platzhalter {fz(SIG_R, 0)} kN/m², Es = {fz(ES_RANGE[0], 0)}–{fz(ES_RANGE[1], 0)} MN/m²; Frosttiefe {fz(FROST_T, 2)} m; Grundwasserszenarien {", ".join(fz(g, 1) for g in GW_SZEN)} m rel. OKFF EG - Baugrundgutachten zwingend (Glantal).'),
 ('A13', 'Gründung', f'Plattengründung WU-Stahlbeton 40 cm (OKRD {fz(HO["bodenplatte"]["okrd_m"], 2)}), Überstand {fz(BP_UEBERSTAND)} m über AW-Außenkante, Frostschürze bis {fz(GELAENDE - FROST_T, 2)} m; Liftgrube UK {fz(KERN["grube_uk"], 2)} m (Grubenboden OK −1,50 + 40 cm WU-Platte).'),
 ('A14', 'Balkon', f'Kragplatte {fz(KRAG_D * 100, 0)} cm konstant, 2 % (44 mm) nach außen geneigt (OK 2,90 → 2,856), Ausladung {fz(KRAG_L)} m, Isokorb Typ K (Hersteller offen), Belag/Stelzlager/Abdichtung 0,7 kN/m² (Aufbau 170–214 mm, Feinsteinzeug 0,45 + Rest [A]), Geländer 0,5 kN/m, Holmlast 0,5 kN/m [A]; Zugkraft Isokorb mit Hebelarm 0,14 m [A]; Neigung statisch vernachlässigt (cos = 0,9998).'),
 ('A15', 'Lift', f'Schachtlichte {fz(KERN["lichte_breite"], 2)} × {fz(KERN["lichte_tiefe"], 2)} m (aus Wandachsen und 25-cm-Wänden), Überfahrt {fz(UEBERFAHRT)} m ab OKFF PH (aus Schachtkopf OK 10,35 abgeleitet, Planungsannahme v3) + Schachtdecke {fz(SCHACHTDECKE * 100, 0)} cm [A, Hersteller]; Liftlasten (Schienen, Puffer, Fangvorrichtung) nicht angesetzt.'),
 ('A16', 'Treppe', 'Läufe/Podeste nicht in raumliste.json; zweiläufig gegenläufig, 18 Steigungen, d = 20 cm [A].'),
 ('A17', 'Wandnachweis', 'Unbewehrte Wand nach EN 1992-1-1 12.6.5 (αcc,pl = 0,8), β = 0,85, e0 = max(t/30; 2 cm); Pfeiler < 4t als Stütze zu bewehren.'),
 ('A18', 'Geneigte Terrassen-Rohdecke', f'Rohdecke 28 cm im Streifen y 0–{fz(Y_KNICK)} mit 2 % nach Süden (Dicke konstant, Knick bei y = {fz(Y_KNICK)}); Rechenmodell: ebene Platte, Spannweite 6,5 m in Projektion; Eigengewicht +0,02 % vernachlässigt; Umlenkkraft am Knick = Z·Neigung; Gefälleverlust aus Durchbiegung ≈ 4·w/l (Parabel) [A]. OG1-Wandhöhen unter der Neigung gemittelt (UK 5,72 → 5,676).'),
 ('A19', 'Überzug/Unterzug', 'Mindest-Überzug unter PH-Wand über dem OG1-Flur (b = Wanddicke, h = Sturz 0,52 + Decke 0,28 [A]), Balkenmodell ohne Scheibenwirkung (konservativ); Unterzug PH-Südwand (Vermerk V-01) abschnittsweise: West Variante Stützen (Einfeldträger-Näherung), Kern Wandscheibe, Ost Wandträger WT-OG1-S; Dimension/Bewehrung Statiker.'),
 ('A20', 'Höhen über Gelände', f'Gebäudehöhe für Wind/T1 ab Gelände an der Fassade ({fz(GELAENDE, 2)}): +{fz(-GELAENDE, 2)} m gegenüber OKFF EG [A, Windbezugshöhe zu prüfen].'),
]

# =============================================================== Fragen an den Statiker
def fragen():
    """Numbering stable vs. v2 (1-19, Status in Spalte 'Status v3'); neue Fragen ab 20."""
    import re
    uz = UEBERZUG or {}; wt = WANDTRAEGER or {}
    uf = UEBERZUG_FLUR[0] if UEBERZUG_FLUR else {}
    vs = (UNTERZUG_V01['abschnitte'][0].get('variante_B_stuetzen') if UNTERZUG_V01 else {}) or {}
    t06 = [x for x in STUERZE if x['id'] == 'T-PH-06'][0]; t07 = [x for x in STUERZE if x['id'] == 'T-PH-07'][0]
    dg = DECKE_GENEIGT
    f = []
    def add(prio, bezug, frage, basis, status='offen', hinweis=''):
        f.append(dict(nr=len(f) + 1, prio=prio, bezug=bezug, frage=frage, basis=re.sub(r'(?<=\d)\.(?=\d)', ',', basis), status=status, hinweis=hinweis))
    add('K', 'PH Südfront West (Glasfront)', f'Wie wird die {fz(uz.get("l", 0))} m weit gespannte Glasfront (Öffnungsanteil ≥ 84 %) getragen: Randüberzug im Attikaquerschnitt {fz(uz.get("b", 0) * 100, 0)}/{fz(uz.get("h", 0) * 100, 0)} cm oder Stützen in den 0,4-m-Pfeilern x ≈ 2,0/8,0 (Punktlast auf die Terrassen-Rohdecke, dann Unterzug laut Planungsvermerk V-01)? Welche Durchbiegungsgrenze gilt für die Verglasung?',
        f'M_Ed {uz.get("M_Ed")} kNm, V_Ed {uz.get("V_Ed")} kN, Näherung w_qp = {uz.get("w_qp_mm")} mm (l/{uz.get("l_w")}); Variante Stützen: R = {uz.get("variante_stuetzen", {}).get("R_x2")}/{uz.get("variante_stuetzen", {}).get("R_x8")} kN, Unterzug über OG1-Wand x = 5,5: M_Ed ≈ {vs.get("M_Ed_x2")}/{vs.get("M_Ed_x8")} kNm',
        'offen (ergänzt v3)', 'v3: Vermerk V-01 der Planung „Überzug/Unterzug unter PH-Südwand (Statiker)“; Variante Stützen jetzt mit Unterzug-Vorbemessung')
    add('K', 'OG1/PH Lastversatz Südwand Ost', f'Die PH-Südwand (y = 2,2, x 15–26, Fenster bis 2,8 m) steht 2,2 m innerhalb der OG1-Südwand auf der Terrassen-Rohdecke, genau auf dem Knick der geneigten Decke. Planung hat die Wand beibehalten und den Überzug/Unterzug dem Statiker überlassen (V-01). Bitte Wandträger/Wandscheibe auf OG1-Wänden x = 15/20,5/26 (Stabwerkmodell) festlegen. Fenster F-PH-13 liegt über dem Auflager x = 20,5.',
        f'w_Ed ≈ {wt.get("w_Ed")} kN/m; Mindest-Wandträger 20/{fz(wt.get("h_min", 0) * 100, 0)} cm: M_Stütz {wt.get("M_Stuetz")} kNm, V_Ed {wt.get("V_Ed")} kN > V_Rd,c {wt.get("V_Rdc")} kN (Bügel)',
        'teilweise erledigt (v3)', 'Entscheid Planung v3: Wand bleibt (kein Wandversatz), Überzug/Unterzug beim Statiker; offen: Dimension/Bewehrung')
    add('K', 'PH Küche/Arbeiten', 'Tragende Wand x = 5,5 begann im PH erst bei y = 9 (OG1/EG: ab y = 7,8). Lücke in der Auflagerlinie über der Küche: deckengleicher Unterzug oder Wand verlängern?',
        'v2: Lücke 2,5 m: M_Ed 69,0 kNm, V_Ed 95,1 kN > V_Rd,c 82,2 kN; v3: keine Lücke mehr im PH (Auflagerlinie y 6,5–13 durchgehend)',
        'erledigt (v3)', 'Planung v3: Wand x = 5,5 bis y = 6,5 verlängert (TIW 20 cm, Durchgang 1,3 m mit Sturz). Folgefrage Nr. 20 (Wandstück über dem OG1-Flur)')
    add('K', 'Balkone OG1', 'Isokorb Typ K für die jetzt 2 % (44 mm) nach außen geneigte Kragplatte (20 cm konstant, OK 2,90 → 2,856): Tragfähigkeit (m_Rd, v_Rd), Anschluss bei geneigter Platte (Typ/Sonderlösung?), Dehnfugenabstand bei 11 m Breite, Überhöhung/Verdrehung, Rückverankerung der Zugstäbe in der 28-cm-Decke, Geländeranschluss und Brandschutz? Belag eben auf Stelzlagern 130–174 mm: Auflast 0,7 kN/m² [A] ok?',
        f'm_Ed {KRAG["M_Ed_kNm_m"]} kNm/m, v_Ed {KRAG["V_Ed_kN_m"]} kN/m, Zug {KRAG["Z_Isokorb_kN_m"]} kN/m; Kippsicherheit {KRAG["kipp_sicherheit"]}; w Kragende {KRAG["w_qp_Kragende_mm"]} mm (l/{KRAG["l_w"]}) ohne Isokorb-Verdrehung (Gefälle wächst dadurch von {KRAG["gefaelle_mm"]} auf ≈ {KRAG["gefaelle_nach_durchbiegung_mm"]} mm, kein Gegengefälle)',
        'geändert (v3)', 'v3: Kragplatte geneigt (v2: waagrecht, Gefälle im Aufbau); Lastannahme Belag 0,7 kN/m² bleibt')
    add('K', 'Gründung/Baugrund', 'Welche Bodenkennwerte, welcher Grundwasserstand (Glantal, HQ-Bereich) und welche Gründungsart (Platte ohne/mit Bodenverbesserung) sind nach Baugrundgutachten anzusetzen? Frostschürze (jetzt ab Gelände −0,30 an der Fassade) unterbricht die XPS-Dämmung (Wärmebrücke).',
        f'σ_k {GRUEND["sig_k_kN_m2"]} kN/m² (σ_d {GRUEND["sig_d_kN_m2"]}), Setzung {GRUEND["setzung_mm"][1]}–{GRUEND["setzung_mm"][0]} mm (Es 50–20 MN/m²), Platzhalter σ_R,d {GRUEND["sig_Rd_platzhalter"]:.0f}; Frostschürze UK {fz(GRUEND["frostschuerze_uk_m"], 2)} m',
        'geändert (v3)', 'v3: Gelände-OK an der Fassade −0,30 (v2: ±0,00) → Frostschürze UK −1,30; Auflasten/Setzung unverändert')
    add('K', 'Liftgrube', f'Liftgrube {fz(KERN["grube_ok"], 2)} m (UK {fz(KERN["grube_uk"], 2)}): weiße Wanne mit Auftriebssicherung? Pufferlasten, Schachtgrubenwände und Anschluss an Bodenplatte (Grube {fz(KERN["grube_unter_bp"], 2)} m unter Plattenunterkante).',
        'Auftrieb Grube bei GW −0,5 m: ' + ('nicht ' if not GRUEND['auftrieb'][0]['grube_ok'] else '') + f'erfüllt ({GRUEND["auftrieb"][0]["auftrieb_grube_kN_m2"]} > {GRUEND["auftrieb"][0]["stab_grube_kN_m2"]} kN/m²)')
    add('K', 'Aussteifung/Erdbeben', 'Erdbebenzone, Baugrundklasse, Verhaltensbeiwert und Duktilitätsklasse für St. Veit a. d. Glan? Reicht die Aussteifung durch Wandscheiben/Kern (Wände überwiegend unbewehrt gerechnet) und ist die Torsion im PH (Steifigkeitsmitte versetzt) zu berücksichtigen?',
        f'Platzhalter agR {fz(AGR)} m/s²: F_b ≈ {HOR["Fb_kN"]} kN (Wind nur {HOR["F_wind_y_kN"]} kN); PH e_x {AUS["PH"]["ex_m"]} m (v2: 1,33 m, jetzt Wand x = 5,5 ab y = 6,5), e_y {AUS["PH"]["ey_m"]} m; τ_EQ {fz(HOR["tau_EQ_x"], 2)} N/mm²',
        'offen (aktualisiert v3)', 'v3: PH-Exzentrizität e_x kleiner durch verlängerte Wand x = 5,5')
    add('W', 'Außenwände EG/OG1/PH', 'Wird die 20-cm-Tragschale mit Öffnungsanteil bis 86 % (Eckverglasung 5,5 m) als tragend akzeptiert? Sturzhöhe 0,5 m inkl. Decke reicht rechnerisch nicht für Querkraft: Bügelsturz, höheres Sturzband oder Stahlbetonstützen/Eckpfeiler? OG1-Südwand: Sturzoberkante folgt der geneigten Rohdecke (5,676 am Südrand, Sturzhöhe 0,044 m geringer).',
        f'{len([s for s in STUERZE if s["art"] == "EV"])} Eckverglasungen: M_Ed bis {max(s["M_Ed"] for s in STUERZE if s["art"] == "EV")} kNm, V_Ed > V_Rd,c; Eckpfeiler 0,4 m: Ausnutzung bis {int(round(max(p["ausn"] for p in PFEILER) * 100))} % (unbewehrt)',
        'offen (ergänzt v3)')
    add('W', 'Türen in tragenden Wänden', f'Sturz über Türen = Wand über Öffnung (0,52 m) + Decke; Öffnung {fz(t06["b"])} m im PH (T-PH-06, Wand y = 6,5, x {fz(t06["lage"] - t06["b"] / 2)}–{fz(t06["lage"] + t06["b"] / 2)}) mit Sturz 20/80 cm und Bügel ok? Neu: Durchgang {fz(t07["b"])} m in der Wandscheibe x = 5,5 (T-PH-07) mit Sturz. Pfeiler 0,15–0,30 m neben Lifttüren/Wohnungstüren (Wandecken) konstruktiv?',
        f'{len([s for s in STUERZE if s["art"] in ("Tür", "Wohnungstür", "Lift", "Haustür")])} Türöffnungen in tragenden Wänden, alle ≤ 0,7 cm²/Sturz außer T-PH-06 ({t06["As_cm2"]} cm², V_Ed {t06["V_Ed"]} kN > {t06["V_Rdc"]} kN) und T-PH-07 ({t07["As_cm2"]} cm², V_Ed {t07["V_Ed"]} kN > {t07["V_Rdc"]} kN)',
        'geändert (v3)', f'v3: Öffnung T-PH-06 verkleinert 2,4 → {fz(t06["b"])} m (Pfeiler an der Wand); neu T-PH-07')
    add('W', 'Deckenstärke 28 cm', 'Ist 28 cm (mit Trennwänden und Gründach) ausreichend, oder 30 cm im 5,5 × 6,5-m-Feld? Feldmomente werden von der Mindestbewehrung bestimmt, Stützmomente und Durchbiegung maßgebend. Gilt auch für die geneigte Rohdecke (Dicke 28 cm konstant, keine Aufdickung am Knick geplant).',
        f'max. h_erf nach l/d {fz(MAX_HERF * 100, 0)} cm (ρ = 0,5 %); größte Näherung w_qp {max(r["w_qp_mm"] for r in FELDER if "w_qp_mm" in r)} mm; Mindest-As {fz(AS_MIN)} cm²/m')
    add('W', 'Lastannahmen', f'Schneelast (Platzhalter sk = {fz(SK)} kN/m²), Verwehung auf der PH-Terrasse (mittel {fz(S_TERR_MEAN, 1)} kN/m²), Wind, PV-Auflast und Nutzlast Technik (5,0 kN/m²) bitte bestätigen. Trennwandzuschlag aus Wandlage (1,5 kN/m² Wandfläche) ok?',
        f'q_d Terrasse {fz(LOADS["terrasse"]["qd"])}, Wohnen {fz(LOADS["wohnen"]["qd"])}, Dach {fz(LOADS["dach"]["qd"])} kN/m²')
    add('W', 'Stiegenhaus/Kern', 'Treppenläufe/Podeste (in raumliste nicht definiert): Treppenauge, Lagerung, Tronsole; Deckenaussparungen Installationsschacht (2,0 × 1,5 m) und Technik (Aufstellflächen)?',
        f'Lauf d = 20 cm, M_Ed {TREPPE["M_Ed"]} kNm/m, As {TREPPE["As_cm2_m"]} cm²/m [A]')
    add('W', 'Liftüberfahrt / Schachtkopf', f'Planung hat den Schachtkopf auf OK {fz(KERN["ok_schachtkopf"], 2)} festgelegt ({fz(KERN["schachtkopf_ueber_dach"], 2)} m über Dach-OK 9,45 [Annahme], {fz(KERN["schachtkopf_ueber_attika"], 2)} m über Attika). Bitte: Lieferantendaten (Überfahrtshöhe – abgeleitet {fz(KERN["ueberfahrt_m"], 2)} m –, Schienenlasten, Aufhängung, Schachtkopf-Decke), Schachtwand {fz(KERN["schachtwand_ueber_dachdecke_m"], 2)} m frei über der Dachdecke (Aussteifung, Wind auf den freistehenden Kopf, Dachdurchdringung/Wärmebrücke), Höhenbeschränkung laut Bebauungsplan (über Gelände {fz(KERN["schachtkopf_ueber_gelaende"], 2)} m).',
        f'Schachtwand PH-Boden bis UK Schachtdecke {fz(KERN["schachtwand_hoehe_ph"], 2)} m (v2: 3,80 m), Aussteifung durch Dachdecke {fz(HO["dach"]["okrd_dach_m"], 2)}',
        'teilweise erledigt (v3)', 'Entscheid Planung v3: Schachtkopf OK 10,35 (v2: 10,00); offen: Hersteller, Statik des freien Schachtkopfs, Bebauungsplan')
    add('W', 'Bodenplatte', 'Plattendicke 40 cm bei 5,5 m Wandabstand: Schub an den Wandlinien, Bettungsmodul, Fugenplan WU-Konzept, Rissbreitenbegrenzung.',
        f'p_net {GRUEND["platte_feld"]["p_net_Ed"]} kN/m², M_Ed {GRUEND["platte_feld"]["M_Ed"]} kNm/m, As {GRUEND["platte_feld"]["As_cm2_m"]} cm²/m, V_Ed {GRUEND["platte_feld"]["V_Ed"]} kN/m vs V_Rd,c {GRUEND["platte_feld"]["V_Rdc"]} kN/m')
    add('W', 'Auflagerlücken Flur', 'Auflagerlinien x = 5,5 / 20,5 sind im Flurbereich (y 6,5–7,8, 1,3 m) in EG und OG1 (x = 20,5 auch PH) unterbrochen: deckengleicher Randstreifen 60 cm mit Zulagen ok?',
        f'EG: M_Ed {[l for l in LUECKEN if l["geschoss"] == "EG"][0]["M_Ed"]} kNm, V_Ed {[l for l in LUECKEN if l["geschoss"] == "EG"][0]["V_Ed"]} kN ≈ V_Rd,c {[l for l in LUECKEN if l["geschoss"] == "EG"][0]["V_Rdc_06"]} kN',
        'offen', 'v3: Lücke x = 5,5 im PH entfällt, im OG1/EG bleibt sie (Frage 20 für die PH-Wand darüber)')
    add('N', 'Brand-/Schallschutz', 'Betondeckung/Achsabstand für R 60/R 90 (Gebäudeklasse offen), Isokorb-Brandschutz, Körperschallentkopplung Aufzug/Treppe, Kernwände 25 cm.', 'Wanddicken 20/25 cm Stahlbeton')
    add('N', 'Dach/Attika', 'Gründach-/PV-Auflast, Windsog Dach, Attika d = 25 cm (H 0,50) im Überzug, Notüberläufe, Absturzsicherung, Anschlusshöhe ≥ 15 cm.', f'g_Dach {fz(LOADS["dach"]["g"])} kN/m²')
    add('N', 'EG-Terrasse auf Gelände', f'Terrassen B-EG-1/-2 liegen auf Gelände (Belag −0,20 = Gelände −0,30 + Aufbau 0,10 [A], Gefälle 2 % von der Fassade weg) und sind nicht tragend: Frostschutz/Fundierung unter der Balkonstütze entfällt? Setzungsverträglichkeit zur Frostschürze. Zugang Terrassentür: Stufe 0,20 m (offen, Rampe/Podest/Stelzenterrasse −0,03 als Alternative) – Fundierung/Anschluss der Stufe an Fassade und Perimeterdämmung?',
        'raumliste: auf_gelaende, belag_ok −0,20, Stufe 0,20 m (offene Annahme der Planung)', 'geändert (v3)', 'v3: Belag −0,20 (v2: −0,03), Stufe zur Tür neu und offen')
    add('N', 'Ausführung', 'Ortbeton oder Elementdecken/Halbfertigteile? Bauphasen-Aussteifung, Sichtbeton/Schallschutz an Wohnungstrennwänden. Geneigte Rohdecke (2 %) und geneigte Kragplatte: Fertigteil/Elementdecke möglich oder Ortbeton mit Gefällebeton?', 'offen', 'offen (ergänzt v3)')
    # ---- neu in v3
    add('K', 'PH-Wand x = 5,5 über OG1-Flur (y 6,5–7,8)', f'Neu v3: Die PH-Wand x = 5,5 (jetzt y 6,5–13, TIW 20 cm) steht im Abschnitt y 6,5–7,8 über der Flurlücke der OG1-Wand. Überzug/Wandscheibe in der Decke über OG1 (Auflager Querwand y = 6,5 und OG1-Wand ab y = 7,8) mit dem Durchgang 1,3 m (T-PH-07, Sturz)? Reine Balkenrechnung hier konservativ, Scheibenwirkung (l/h = {fz(uf.get("l_h_scheibe", 0), 2)}) bitte ansetzen; Pfeiler 0,4 m zwischen y = 6,5 und Durchgang.',
        f'w_Ed ≈ {fz(uf.get("w_Ed", 0), 0)} kN/m (PH-Dach {fz(uf.get("R_PH_dach_Ed", 0), 0)} + Wand {fz(uf.get("wand_Ed", 0), 0)} + Decke {fz(uf.get("R_decke_Ed", 0), 0)}); Mindest-Überzug {fz(uf.get("b", 0) * 100, 0)}/{fz(uf.get("h", 0) * 100, 0)} cm, l = {fz(uf.get("l", 0))} m: M_Ed {uf.get("M_Ed")} kNm, V_Ed {uf.get("V_Ed")} kN > V_Rd,c {uf.get("V_Rdc")} kN (Bügel ≈ {fz(uf.get("Buegel_cm2_m", 0))} cm²/m); Sturz T-PH-07: V_Ed {t07["V_Ed"]} kN > {t07["V_Rdc"]} kN',
        'neu (v3)', 'Folge der Planungsänderung PH-Wand x = 5,5 (Frage 3 erledigt)')
    add('K', 'Geneigte Terrassen-Rohdecke (Decke über OG1, y 0–2,2)', f'Neu v3: Rohdecke 28 cm im Streifen y 0–2,2 selbst 2 % nach Süden geneigt (OK 6,000 → 5,956, UK 5,72 → 5,676), Knick bei y = 2,2 genau unter der PH-Südwand. Bewehrungsführung/Umlenkkräfte am Knick, Überhöhung/Vorverformung (Gefälle der Abdichtung bleibt ≥ Soll?), Auflager auf der geneigten OG1-Südwand (Wandkopf 5,676), Entwässerungsrinne vor den Türen und Überdachung (Befestigung/Lasten an der PH-Wand), lichte Höhe OG1 am Südrand 2,566 m. Ist die Neigung mit Elementdecken machbar?',
        f'Neigung {fz(dg["winkel_grad"], 2)}° ({fz(dg["gefaelle_mm"], 0)} mm auf 2,2 m); Z_max ≈ {dg["Z_max_kN_m"]} kN/m → Umlenkkraft am Knick ≈ {fz(dg["umlenkkraft_knick_kN_m"])} kN/m; Durchbiegung w_qp ≤ {fz(dg["w_qp_max_mm"])} mm → Gefälleverlust ≈ {fz(dg["delta_gefaelle_prozent"], 1)} %-Punkte (Gefälle ≈ {fz(dg["gefaelle_nach_verformung_prozent"], 1)} %)',
        'neu (v3)', 'Entscheid Planung v3: Gefälle in der Rohdecke statt in der Dämmung (v2: PIR 110–154 mm)')
    add('W', 'Gelände −0,30 / Sockel / Bodenplattenrand', f'Neu v3: Gelände-OK an der Fassade −0,30; die Bodenplatte (OK −0,16) steht {fz(GRUEND["gelaende"]["bp_ok_ueber_gelaende_m"], 2)} m über Gelände, Perimeter-XPS bis −0,70 ({fz(GRUEND["gelaende"]["xps_unter_gelaende_m"], 2)} m unter Gelände), Sockelabdichtung/WDVS-Sockel bis ≥ 0,00. Plattenrand/Sockel (Wärmebrücke, Spritzwasser, Randverdickung), Frostschürze UK {fz(GRUEND["frostschuerze_uk_m"], 2)} m (Frosttiefe 1,0 m [A]), Geländegefälle 2 % weg von der Fassade (max. 5 %) – Anschüttung, Drainage, Abdichtung WU?',
        f'Frostschürze {fz(GRUEND["frostschuerze_h_ueber_plattenuk_m"], 2)} m unter Plattenunterkante; Gelände an den Grenzen Süd {fz(GRUEND["gelaende"]["gelaende_grenze"]["Sued"], 2)} / West, Ost {fz(GRUEND["gelaende"]["gelaende_grenze"]["West"], 2)} (Vermessung offen)',
        'neu (v3)', 'Entscheid Planung v3: Gelände −0,30, Sockel +0,30 über Gelände')
    return f
FRAGEN = fragen()

# =============================================================== JSON
def write_json():
    sturz_ok = len([s for s in STUERZE if s['schub_ok']])
    out = dict(
        _hinweis='ENTWURF / Vorbemessung für den Statiker - keine Statik im rechtlichen Sinn. Annahmen mit [A], Platzhalter (Schnee, Wind, Erdbeben, Baugrund) zu prüfen.',
        quelle=dict(geometrie='entwurf_final/raumliste.json v3 (Wände, Öffnungen, Räume, Balkone/Terrassen, Höhen)', aufbauten='aufbauten/aufbauten.json', skript='gen_tragwerk.py'),
        koordinaten='lokal in m, x West→Ost (0–26), y Süd→Nord (0–13, PH ab 2,2), Wandachsen = Raumkanten',
        achsen=dict(tragend_y_richtung=sorted({w['c'] for w in W['EG'] if w['tragend'] and w['o'] == 'v'}), tragend_x_richtung=sorted({w['c'] for w in W['EG'] if w['tragend'] and w['o'] == 'h'}),
                    meta=RL['meta']['tragende_achsen']),
        hoehen=dict(geschosshoehe=HO['geschosshoehe_m'], okff=HO['okff_m'], okrd=HO['okrd_m'], uk_rohdecke=HO['uk_rohdecke_m'], decke_rohbau=HO['geschossdecke_rohbau_m'],
                    lichte_hoehe=HO['lichte_raumhoehe_m'], dach_okrd=HO['dach']['okrd_dach_m'], ok_attika=HO['dach']['ok_attika_m']),
        baustoffe=dict(beton='C30/37 [A]', stahl='B500B [A]', fcd=round(fcd, 2), fyd=round(fyd, 1)),
        annahmen=[dict(id=i, bereich=b, text=t) for i, b, t in ANNAHMEN],
        lasten=dict(einheit='kN/m²', ständig=dict(decke_28cm=round(GAM_B * 0.28, 2), deckenputz=PUTZ_D, aufbau_GD=round(G_GD, 2), aufbau_GD_details=G_GD_DET, aufbau_FD_gruendach=round(G_FD, 2),
                                                  aufbau_FD_details=G_FD_DET, aufbau_Terrasse_PH=round(G_TD, 2), aufbau_BP=round(G_BP, 2), aussenwand_flaeche=round(G_AW_FACE, 2), trennwand_niw_flaeche=NIW_AREA),
                    veraenderlich=dict(wohnen=Q_WOHN, treppe=Q_TREPPE, technik=Q_TECH, balkon_terrasse=Q_BALKON, dach_H=Q_DACH_H, schnee_sk_platzhalter=SK, schnee_dach=round(MU1 * SK, 2),
                                       schnee_wand_peak=round(S_WAND, 2), schnee_terrasse_mittel=round(S_TERR_MEAN, 2), mu_w=round(MU_W, 2), h_sprung=round(H_STEP, 2), l_verwehung=round(LS_DRIFT, 2)),
                    bemessung_zonen={k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in LOADS.items()}),
        waende={f: [dict(id=w['id'], typ=w['typ'], t=w['t'], tragend=w['tragend'], achse=('x' if w['o'] == 'v' else 'y') + f"={w['c']:g}", von=w['a'], bis=w['b'], vorsatzschale=w['vs'],
                         z_von=w['z0'], z_bis=w['z1'], oeffnungen=[dict(id=o['id'], art=o['art'], b=o['b'], von=round(o['von'], 2), bis=round(o['bis'], 2)) for o in w['ops']]) for w in W[f]] for f in FL},
        deckenfelder=FELDER,
        auflagerluecken=LUECKEN, lastversatz=LASTVERSATZ, schmale_pfeiler_an_waenden=SCHMAL,
        stuerze_oeffnungen_tragende_waende=dict(anzahl=len(STUERZE), schub_ohne_buegel_ok=sturz_ok, kritisch=STUERZE_KRIT, alle=STUERZE),
        pfeiler_aussenwand=PFEILER, wandproben_EG=sorted(WANDPROBEN, key=lambda r: -r['ausn']),
        ueberzuege_unterzuege=[x for x in [UEBERZUG, WANDTRAEGER] + list(UEBERZUG_FLUR) if x], unterzug_ph_suedwand_V01=UNTERZUG_V01, decke_terrasse_geneigt=DECKE_GENEIGT, balkon_kragplatte=KRAG,
        kern=dict(liftschacht=KERN, treppe=TREPPE), gruendung=GRUEND, aussteifung=AUS, horizontal=HOR,
        fragen_statiker=FRAGEN)
    json.dump(out, open(os.path.join(HERE, 'tragwerk.json'), 'w'), indent=1, ensure_ascii=False)
    return out

# =============================================================== SVG
S = 34; MX = 70; MT = 118
YMAX = 13.45; YMIN = -2.75
def gx(x): return MX + x * S
def gy(y): return MT + (YMAX - y) * S
COL = dict(aw='#111', kw='#1f3a4d', tiw='#3d3d3d', niw='#d4d4d4', pfeil='#1f6fb2', ueberzug='#e8710a', sturz='#7b1fa2', luecke='#d81b60', lv='#c2185b', terrasse='#d6ecd2', balkon='#c9d9ee')
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def txt(x, y, s_, size=10, fill='#222', anchor='middle', weight='normal', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{esc(s_)}</text>'
def arrow(x0, y0, x1, y1, col=COL['pfeil'], w=2.0, both=True):
    ms = 'marker-start="url(#ah)" ' if both else ''
    return f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="{w}" {ms}marker-end="url(#ah)"/>'

def wall_rect(w):
    t = w['t']; h = t / 2
    if w['o'] == 'h': return gx(w['a'] - h), gy(w['c'] + h), (w['b'] - w['a'] + t) * S, t * S
    return gx(w['c'] - h), gy(w['b'] + h), t * S, (w['b'] - w['a'] + t) * S
def wcol(w):
    if not w['tragend']: return COL['niw']
    return {'AW': COL['aw'], 'WTW/KW': COL['kw']}.get(w['typ'], COL['tiw'])

def plan(f):
    X0, Y0, X1, Y1 = FP[f]
    YMIN_ = -2.75 if f == 'EG' else -0.5
    Wd = int(MX * 2 + 26 * S); LEG = 280 if f == 'EG' else 235; Hd = int(gy(YMIN_) + LEG)
    titel = {'EG': 'Tragwerk EG – Wände EG, Decke über EG (Boden OG1) mit Balkon-Kragplatten, Gründung',
             'OG1': 'Tragwerk 1.OG – Wände OG1, Decke über OG1 (Boden Penthouse + Terrasse, Rohdecke Süd 2 % geneigt)',
             'PH': 'Tragwerk Penthouse – Wände PH, Dachdecke, Liftüberfahrt, Glasfront-Überzug'}[f]
    s_ = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}" font-family="Arial, Helvetica, sans-serif">',
          f'<defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{COL["pfeil"]}"/></marker>'
          '<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="#6d8fb8" stroke-width="2"/></pattern>'
          '<pattern id="hatch2" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#8a8a8a" stroke-width="1.5"/></pattern></defs>',
          '<rect width="100%" height="100%" fill="#fff"/>',
          txt(MX, 28, titel, 18, '#111', 'start', 'bold'),
          txt(MX, 48, 'VORBEMESSUNG – ENTWURF FÜR DEN STATIKER. Keine Statik im rechtlichen Sinn; Annahmen [A], Platzhalter (Schnee/Wind/Erdbeben/Baugrund) sind zu prüfen.', 11, '#b00020', 'start', 'bold'),
          txt(MX, 66, 'Konvention: Plan zeigt die Wände des Geschosses (z_von … z_bis laut raumliste.json) und die darüberliegende Decke. Quelle: entwurf_final/raumliste.json v3 · Koordinaten lokal in m (x Ost, y Nord), Wandachsen.', 10, '#555', 'start'),
          txt(MX, 82, f'Decke 28 cm (Spannfelder aus tragenden Wänden berechnet) · Geschosshöhe 3,10 m · lichte Höhe 2,61 m · Raster 1 m · Stand v3 2026-11-29' + (f' · Gelände an der Fassade {fz(GELAENDE, 2)} · Sockel/Abdichtung ab ≥ 0,00' if f == 'EG' else ''), 10, '#555', 'start')]
    # Raster
    for x in range(0, 27):
        s_.append(f'<line x1="{gx(x)}" y1="{gy(Y1)}" x2="{gx(x)}" y2="{gy(Y0)}" stroke="#eee" stroke-width="{1.2 if x % 5 == 0 else .6}"/>')
        if x % 5 == 0: s_.append(txt(gx(x), gy(Y1) - 5, str(x), 9, '#888'))
    # Deckenfelder
    for p in PAN[f]:
        x0, y0, x1, y1 = p['rect']
        fill = 'url(#hatch2)' if p.get('typ') == 'Aussparung' else '#f2f7fc'
        s_.append(f'<rect x="{gx(x0)}" y="{gy(y1)}" width="{(x1 - x0) * S}" height="{(y1 - y0) * S}" fill="{fill}" stroke="#9db4cc" stroke-width=".8" stroke-dasharray="4 3" opacity=".9"/>')
    # Zonen: Terrasse / Balkone
    if f == 'OG1':
        for b in RL['PH']['balkone_terrassen']:
            bx0, by0, bx1, by1 = b['rect']
            s_.append(f'<rect x="{gx(bx0)}" y="{gy(by1)}" width="{(bx1 - bx0) * S}" height="{(by1 - by0) * S}" fill="{COL["terrasse"]}" opacity=".75"/>')
            for xa in (15.7, 25.3, 3.0, 8.0):
                s_.append(f'<line x1="{gx(xa)}" y1="{gy(1.2)}" x2="{gx(xa)}" y2="{gy(0.25)}" stroke="#2e6b2e" stroke-width="2" marker-end="url(#ah)"/>')
    if f == 'PH':
        b = RL['PH']['balkone_terrassen'][0]; bx0, by0, bx1, by1 = b['rect']
        s_.append(f'<rect x="{gx(bx0)}" y="{gy(by1)}" width="{(bx1 - bx0) * S}" height="{(by1 - by0) * S}" fill="{COL["terrasse"]}" opacity=".45"/>')
        s_.append(txt(gx(13), gy(by0 + 0.95), 'Dachterrasse auf Decke über OG1 (Rohdecke 2 % nach Süd, Lastabtrag siehe Plan OG1)', 10, '#2e6b2e'))
    if f == 'EG':
        for b in RL['OG1']['balkone_terrassen']:
            if 'kragplatte_cm' not in b: continue
            bx0, by0, bx1, by1 = b['rect']
            s_.append(f'<rect x="{gx(bx0)}" y="{gy(by1)}" width="{(bx1 - bx0) * S}" height="{(by1 - by0) * S}" fill="url(#hatch)" opacity=".55" stroke="#3b6aa6" stroke-width="1.5"/>')
            yc = gy((by0 + by1) / 2)
            s_.append(f'<rect x="{gx((bx0 + bx1) / 2) - 200}" y="{yc - 16}" width="400" height="38" fill="#fff" opacity=".88"/>')
            s_.append(txt(gx((bx0 + bx1) / 2), yc - 1, f'Balkon OG1: Kragplatte d = 20 cm konstant, 2 % geneigt, l = {fz(b["tiefe_m"])} m, Isokorb K [A]', 10.5, '#1a3f73', 'middle', 'bold'))
            s_.append(txt(gx((bx0 + bx1) / 2), yc + 14, f'OK {fz(KRAG["ok_anschluss"], 3)} → {fz(KRAG["ok_rand"], 3)} · m_Ed {fz(KRAG["M_Ed_kNm_m"])} kNm/m · v_Ed {fz(KRAG["V_Ed_kN_m"])} kN/m · Kippsicherheit {fz(KRAG["kipp_sicherheit"])}', 10, '#1a3f73'))
        ov = BP_UEBERSTAND + 0.19
        s_.append(f'<rect x="{gx(X0 - ov)}" y="{gy(Y1 + ov)}" width="{(X1 - X0 + 2 * ov) * S}" height="{(Y1 - Y0 + 2 * ov) * S}" fill="none" stroke="#8a5a00" stroke-width="1.6" stroke-dasharray="9 4"/>')
    # Raumnamen (schwach)
    for r in RL[f]['raeume']:
        x0, y0, x1, y1 = r['rect']
        s_.append(txt(gx(x0) + 3, gy(y1) + 10, r['name'], 8, '#b0b0b0', 'start'))
    # Waende: nichttragend, dann tragend
    for w in sorted(W[f], key=lambda w: (w['tragend'], w['typ'] == 'AW')):
        x, y, wd, ht = wall_rect(w)
        s_.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{wd:.1f}" height="{ht:.1f}" fill="{wcol(w)}"/>')
    # Oeffnungen
    krit = {st['id'] for st in STUERZE_KRIT}
    for w in W[f]:
        if not w['tragend'] and w['typ'] != 'NIW': continue
        for op in w['ops']:
            if not w['tragend']: continue
            if w['o'] == 'h': x, y, wd, ht = gx(op['von']), gy(w['c'] + w['t'] / 2), (op['bis'] - op['von']) * S, w['t'] * S
            else: x, y, wd, ht = gx(w['c'] - w['t'] / 2), gy(op['bis']), w['t'] * S, (op['bis'] - op['von']) * S
            s_.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{wd:.1f}" height="{ht:.1f}" fill="#fff" stroke="#888" stroke-width=".6"/>')
            if op['kind'] == 'Fenster':
                if w['o'] == 'h': s_.append(f'<line x1="{x:.1f}" x2="{x + wd:.1f}" y1="{y + ht / 2:.1f}" y2="{y + ht / 2:.1f}" stroke="#39f" stroke-width="1.6"/>')
                else: s_.append(f'<line y1="{y:.1f}" y2="{y + ht:.1f}" x1="{x + wd / 2:.1f}" x2="{x + wd / 2:.1f}" stroke="#39f" stroke-width="1.6"/>')
            if op['id'] in krit:
                a, b = op['von'] - 0.2, op['bis'] + 0.2
                if w['o'] == 'h': s_.append(f'<line x1="{gx(a):.1f}" x2="{gx(b):.1f}" y1="{gy(w["c"]):.1f}" y2="{gy(w["c"]):.1f}" stroke="{COL["sturz"]}" stroke-width="3.2" stroke-dasharray="7 2"/>')
                else: s_.append(f'<line y1="{gy(a):.1f}" y2="{gy(b):.1f}" x1="{gx(w["c"]):.1f}" x2="{gx(w["c"]):.1f}" stroke="{COL["sturz"]}" stroke-width="3.2" stroke-dasharray="7 2"/>')
    # Liftschacht
    lx0, ly0, lx1, ly1 = KERN['rect']
    s_.append(f'<rect x="{gx(lx0) + 4}" y="{gy(ly1) + 4}" width="{(lx1 - lx0) * S - 8}" height="{(ly1 - ly0) * S - 8}" fill="none" stroke="#555" stroke-width="1"/>')
    s_.append(f'<line x1="{gx(lx0) + 4}" y1="{gy(ly1) + 4}" x2="{gx(lx1) - 4}" y2="{gy(ly0) - 4}" stroke="#777" stroke-width=".8"/><line x1="{gx(lx1) - 4}" y1="{gy(ly1) + 4}" x2="{gx(lx0) + 4}" y2="{gy(ly0) - 4}" stroke="#777" stroke-width=".8"/>')
    if f == 'EG':
        s_.append(f'<rect x="{gx(lx0) + 6}" y="{gy(ly1) + 6}" width="{(lx1 - lx0) * S - 12}" height="{(ly1 - ly0) * S - 12}" fill="url(#hatch)" opacity=".7"/>')
        s_.append(f'<rect x="{gx(lx0) + 8}" y="{gy(ly1) + 8}" width="{(lx1 - lx0) * S - 16}" height="14" fill="#fff" opacity=".85"/>')
        s_.append(txt(gx((lx0 + lx1) / 2), gy(ly1) + 19, f'Grube {fz(KERN["grube_ok"], 2)}', 9, '#1a3f73', 'middle', 'bold'))
    if f == 'PH':
        s_.append(f'<rect x="{gx(lx0) + 6}" y="{gy(ly1) + 6}" width="{(lx1 - lx0) * S - 12}" height="{(ly1 - ly0) * S - 12}" fill="url(#hatch)" opacity=".7"/>')
        s_.append(f'<rect x="{gx(lx0) + 8}" y="{gy(ly1) + 8}" width="{(lx1 - lx0) * S - 16}" height="26" fill="#fff" opacity=".85"/>')
        s_.append(txt(gx((lx0 + lx1) / 2), gy(ly1) + 19, 'Schachtkopf', 8.5, '#1a3f73', 'middle', 'bold'))
        s_.append(txt(gx((lx0 + lx1) / 2), gy(ly1) + 31, f'OK +{fz(KERN["ok_schachtkopf"], 2)}', 8.5, '#1a3f73'))
    # Spannrichtungen + Beschriftung
    for p in PAN[f]:
        if 'strips' not in p: 
            continue
        x0, y0, x1, y1 = p['rect']; cx, cy = gx((x0 + x1) / 2), gy((y0 + y1) / 2)
        lx, ly = x1 - x0, y1 - y0
        small = min(lx, ly) < 2.6
        if f == 'PH' and KERN['rect'][0] - EPS <= (x0 + x1) / 2 <= KERN['rect'][2] and KERN['rect'][1] - EPS <= (y0 + y1) / 2 <= KERN['rect'][3]: continue
        if min(lx, ly) < 2.2:
            lbl = f'{fz(lx)}×{fz(ly)}'
            s_.append(txt(cx, cy + 3, lbl, 8.5, COL['pfeil'], 'middle', 'bold'))
            continue
        if p['richtung'] in ('x', 'xy'):
            half = max(0.3, min(lx / 2 - 0.45, 1.9)) * S
            s_.append(arrow(cx - half, cy + 9, cx + half, cy + 9, w=(2.6 if p['richtung'] == 'x' or lx <= ly else 1.3)))
        if p['richtung'] in ('y', 'xy'):
            half = max(0.3, min(ly / 2 - 0.55, 1.9)) * S
            off = 16 if p['richtung'] == 'xy' else 0
            s_.append(arrow(cx + off, cy - half + 8, cx + off, cy + half + 8, w=(2.6 if p['richtung'] == 'y' or ly < lx else 1.3)))
        lbl = f'{fz(lx)} × {fz(ly)} m 2-achsig' if p['richtung'] == 'xy' else f'l = {fz(ly if p["richtung"] == "y" else lx)} m'
        if small: lbl = f'{fz(lx)}×{fz(ly)}'
        s_.append(f'<rect x="{cx - len(lbl) * 3.1:.1f}" y="{cy - 17:.1f}" width="{len(lbl) * 6.2:.1f}" height="13" fill="#fff" opacity=".8"/>')
        s_.append(txt(cx, cy - 7, lbl, 9.5 if not small else 8.5, COL['pfeil'], 'middle', 'bold'))
    # Auflagerluecken
    for l in LUECKEN:
        if l['geschoss'] != f: continue
        o = l['achse'][0]; c = float(l['achse'][2:])
        if o == 'x': s_.append(f'<line x1="{gx(c)}" x2="{gx(c)}" y1="{gy(l["bis"])}" y2="{gy(l["von"])}" stroke="{COL["luecke"]}" stroke-width="4" stroke-dasharray="6 3"/>')
        else: s_.append(f'<line y1="{gy(c)}" y2="{gy(c)}" x1="{gx(l["von"])}" x2="{gx(l["bis"])}" stroke="{COL["luecke"]}" stroke-width="4" stroke-dasharray="6 3"/>')
        tx = gx(c) + 5 if o == 'x' else gx((l['von'] + l['bis']) / 2)
        ty = gy((l['von'] + l['bis']) / 2) + 3 if o == 'x' else gy(c) - 6
        s_.append(f'<rect x="{tx - 2:.1f}" y="{ty - 10:.1f}" width="86" height="12" fill="#fff" opacity=".85"/>')
        s_.append(txt(tx, ty, f'Lücke {fz(l["laenge"])} m (Randstreifen)', 8.5, COL['luecke'], 'start', 'bold'))
    # Sonderbauteile
    if f == 'PH' and UEBERZUG:
        s_.append(f'<line x1="{gx(0)}" y1="{gy(PH_Y0) - 7}" x2="{gx(11)}" y2="{gy(PH_Y0) - 7}" stroke="{COL["ueberzug"]}" stroke-width="7"/>')
        s_.append(f'<rect x="{gx(2.2)}" y="{gy(PH_Y0) - 36}" width="{6.6 * S}" height="26" fill="#fff" opacity=".85"/>')
        s_.append(txt(gx(5.5), gy(PH_Y0) - 24, f'Randüberzug {fz(UEBERZUG["b"] * 100, 0)}/{fz(UEBERZUG["h"] * 100, 0)} cm, l = {fz(UEBERZUG["l"])} m (Glasfront)', 10, COL['ueberzug'], 'middle', 'bold'))
        s_.append(txt(gx(5.5), gy(PH_Y0) - 12, f'M_Ed {UEBERZUG["M_Ed"]} kNm · w ≈ l/{UEBERZUG["l_w"]} (Näherung)', 9.5, COL['ueberzug']))
        s_.append(f'<rect x="{gx(0) - 4}" y="{gy(PH_Y0) - 4}" width="{4 * 0 + 8}" height="8" fill="none"/>')
        # Fassadenpfeiler als moegliche Stuetzen
        for xp in (2.0, 8.0):
            s_.append(f'<circle cx="{gx(xp)}" cy="{gy(PH_Y0)}" r="4.5" fill="none" stroke="{COL["ueberzug"]}" stroke-width="1.6"/>')
    if f == 'PH':
        att = HO['dach']['attika_dicke_m']
        for st in STUERZE:
            if st['id'] == 'T-PH-06':
                s_.append(txt(gx(st['lage']), gy(6.5) + 15, f'Öffnung {fz(st["b"])} m: Sturz 20/80 + Bügel', 9, COL['sturz'], 'middle', 'bold'))
            if st['id'] == 'T-PH-07':
                s_.append(f'<rect x="{gx(5.5) + 8:.1f}" y="{gy(st["lage"]) - 12:.1f}" width="148" height="24" fill="#fff" opacity=".88"/>')
                s_.append(txt(gx(5.5) + 12, gy(st['lage']) - 1, f'Durchgang {fz(st["b"])} m, Wandscheibe x = 5,5:', 9, COL['sturz'], 'start', 'bold'))
                s_.append(txt(gx(5.5) + 12, gy(st['lage']) + 9, f'Sturz + Bügel (V_Ed {fz(st["V_Ed"], 0)} > {fz(st["V_Rdc"], 0)} kN)', 9, COL['sturz'], 'start', 'bold'))
        for uf in UEBERZUG_FLUR:
            s_.append(f'<line x1="{gx(5.5) - 7}" y1="{gy(uf["von"])}" x2="{gx(5.5) - 7}" y2="{gy(uf["bis"])}" stroke="{COL["ueberzug"]}" stroke-width="6"/>')
            s_.append(f'<rect x="{gx(5.5) - 150:.1f}" y="{gy((uf["von"] + uf["bis"]) / 2) - 16:.1f}" width="138" height="30" fill="#fff" opacity=".88"/>')
            s_.append(txt(gx(5.5) - 143, gy((uf['von'] + uf['bis']) / 2) - 5, 'Wandstück über OG1-Flur:', 9, COL['ueberzug'], 'start', 'bold'))
            s_.append(txt(gx(5.5) - 143, gy((uf['von'] + uf['bis']) / 2) + 6, 'Überzug in Decke über OG1', 9, COL['ueberzug'], 'start', 'bold'))
        s_.append(f'<rect x="{gx(lx0)}" y="{gy(ly1)}" width="{(lx1 - lx0) * S}" height="{(ly1 - ly0) * S}" fill="none" stroke="{COL["ueberzug"]}" stroke-width="2" stroke-dasharray="5 3"/>')
    if f == 'OG1':
        yl = gy(PH_Y0)
        s_.append(f'<line x1="{gx(0)}" x2="{gx(26)}" y1="{yl}" y2="{yl}" stroke="{COL["lv"]}" stroke-width="3.5" stroke-dasharray="12 5"/>')
        def lab(x, y, t, col, bold=True):
            s_.append(f'<rect x="{gx(x) - len(t) * 2.7:.1f}" y="{y - 10:.1f}" width="{len(t) * 5.4:.1f}" height="13" fill="#fff" opacity=".88"/>')
            s_.append(txt(gx(x), y, t, 9.5, col, 'middle', 'bold' if bold else 'normal'))
        lab(20.5, gy(0.3), f'Terrasse PH auf Decke über OG1 (Verwehung s ≈ {fz(S_TERR_MEAN)} kN/m²)', '#2e6b2e', False)
        lab(20.5, gy(0.85), f'Rohdecke {fz(DECKE_GENEIGT["gefaelle_prozent"], 0)} % nach Süd: OK {fz(DECKE_GENEIGT["ok_tuer"], 3)} → {fz(DECKE_GENEIGT["ok_suedrand"], 3)}, Knick y = {fz(Y_KNICK)}', '#2e6b2e')
        lab(5.5, yl - 6, 'Lastversatz: PH-Südwand y = 2,2 steht auf der Decke (Knick, Überzug/Unterzug V-01)', COL['lv'])
        if UEBERZUG:
            lab(5.5, yl + 17, 'Glasfront West: Randüberzug im Dach, Auflager Kernwand x = 11', COL['lv'], False)
        for uf in UEBERZUG_FLUR:
            s_.append(f'<line x1="{gx(5.5)}" y1="{gy(uf["von"])}" x2="{gx(5.5)}" y2="{gy(uf["bis"])}" stroke="{COL["ueberzug"]}" stroke-width="8"/>')
            yb = gy(8.9)
            s_.append(f'<line x1="{gx(5.5)}" y1="{gy(uf["bis"])}" x2="{gx(5.5) + 14}" y2="{yb + 14:.1f}" stroke="{COL["ueberzug"]}" stroke-width="1.2"/>')
            s_.append(f'<rect x="{gx(5.5) + 10:.1f}" y="{yb - 14:.1f}" width="210" height="46" fill="#fff" stroke="{COL["ueberzug"]}" stroke-width=".8" opacity=".95"/>')
            s_.append(txt(gx(5.5) + 14, yb - 2, 'Überzug unter PH-Wand x = 5,5 (über Flur)', 9.5, COL['ueberzug'], 'start', 'bold'))
            s_.append(txt(gx(5.5) + 14, yb + 10, f'l = {fz(uf["l"])} m · w_Ed ≈ {fz(uf["w_Ed"], 0)} kN/m · M_Ed {uf["M_Ed"]} kNm', 9, COL['ueberzug'], 'start'))
            s_.append(txt(gx(5.5) + 14, yb + 22, f'V_Ed {uf["V_Ed"]} > V_Rd,c {uf["V_Rdc"]} kN (Bügel/Scheibe)', 9, COL['ueberzug'], 'start'))
        if WANDTRAEGER:
            s_.append(f'<line x1="{gx(15)}" y1="{yl + 8}" x2="{gx(26)}" y2="{yl + 8}" stroke="{COL["ueberzug"]}" stroke-width="7"/>')
            lab(20.5, yl - 6, f'Wandscheibe/Wandträger l = 5,5 m: w_Ed ≈ {fz(WANDTRAEGER["w_Ed"], 0)} kN/m', COL['ueberzug'])
            lab(20.5, yl + 24, f'V_Ed {WANDTRAEGER["V_Ed"]} kN > V_Rd,c {WANDTRAEGER["V_Rdc"]} kN (Bügel/Stabwerk)', COL['ueberzug'])
    # Nordpfeil + Massstab
    s_.append(f'<g transform="translate({gx(26) + 8},{gy(12.2)})"><line x1="0" y1="26" x2="0" y2="0" stroke="#000" stroke-width="2" marker-end="url(#ah)"/><text x="0" y="40" font-size="12" text-anchor="middle" font-weight="bold">N</text></g>')
    s_.append(f'<line x1="{gx(21)}" y1="100" x2="{gx(26)}" y2="100" stroke="#000" stroke-width="3"/>' + txt(gx(23.5), 94, '5 m', 10))
    # Legende
    ly = gy(YMIN_) + 28; lx = MX
    items = [(COL['aw'], 'tragende Außenwand 38 cm (Tragschale 20 cm statisch angesetzt)'), (COL['kw'], 'Wohnungstrenn-/Kernwand, Liftschacht 25 cm Stahlbeton'),
             (COL['tiw'], 'tragende Innenwand 20 cm (x = 5,5 / 20,5; y = 6,5)'), (COL['niw'], 'nichttragende Wand 11,5 cm (nur Last)')]
    for i, (c, t) in enumerate(items):
        s_.append(f'<rect x="{lx}" y="{ly + i * 18 - 9}" width="34" height="10" fill="{c}" stroke="#999" stroke-width=".4"/>' + txt(lx + 42, ly + i * 18, t, 10, '#222', 'start'))
    x2 = lx + 440
    s_.append(arrow(x2, ly - 4, x2 + 40, ly - 4, both=True, w=2.6) + txt(x2 + 48, ly, 'Spannrichtung (dick = maßgebende kurze Richtung, 2 Pfeile = zweiachsig)', 10, '#222', 'start'))
    s_.append(f'<line x1="{x2}" y1="{ly + 14}" x2="{x2 + 40}" y2="{ly + 14}" stroke="{COL["sturz"]}" stroke-width="3.2" stroke-dasharray="7 2"/>' + txt(x2 + 48, ly + 18, 'Sturz/Randunterzug zu bemessen (Querkraft/Moment, Tabelle in tragwerk.md)', 10, '#222', 'start'))
    s_.append(f'<line x1="{x2}" y1="{ly + 32}" x2="{x2 + 40}" y2="{ly + 32}" stroke="{COL["luecke"]}" stroke-width="4" stroke-dasharray="6 3"/>' + txt(x2 + 48, ly + 36, 'Lücke in der Auflagerlinie (Wand fehlt): deckengleicher Randstreifen', 10, '#222', 'start'))
    s_.append(f'<line x1="{x2}" y1="{ly + 50}" x2="{x2 + 40}" y2="{ly + 50}" stroke="{COL["ueberzug"]}" stroke-width="7"/>' + txt(x2 + 48, ly + 54, 'Überzug / Wandträger', 10, '#222', 'start'))
    s_.append(f'<rect x="{lx}" y="{ly + 64}" width="34" height="10" fill="#fff" stroke="#888"/>' + txt(lx + 42, ly + 73, 'Öffnung in tragender Wand (blau = Fenster)', 10, '#222', 'start'))
    s_.append(f'<rect x="{lx}" y="{ly + 82}" width="34" height="10" fill="url(#hatch)" stroke="#3b6aa6"/>' + txt(lx + 42, ly + 91, {'EG': 'Kragplatte Balkon OG1 / Liftgrube', 'OG1': 'Liftschacht (Deckenaussparung)', 'PH': 'Schachtkopf Lift'}[f], 10, '#222', 'start'))
    if f == 'EG':
        s_.append(f'<line x1="{x2}" y1="{ly + 68}" x2="{x2 + 40}" y2="{ly + 68}" stroke="#8a5a00" stroke-width="1.8" stroke-dasharray="9 4"/>' + txt(x2 + 48, ly + 72, f'Bodenplatte WU 40 cm (OKRD {fz(HO["bodenplatte"]["okrd_m"], 2)}), Überstand 0,5 m, Frostschürze UK {fz(GELAENDE - FROST_T, 2)} m [A]', 10, '#222', 'start'))
    if f == 'PH':
        s_.append(f'<line x1="{x2}" y1="{ly + 68}" x2="{x2 + 40}" y2="{ly + 68}" stroke="{COL["ueberzug"]}" stroke-width="2" stroke-dasharray="5 3"/>' + txt(x2 + 48, ly + 72, f'Liftschacht-Kopf OK +{fz(KERN["ok_schachtkopf"], 2)} ({fz(KERN["schachtkopf_ueber_dach"], 2)} m über Dach-OK {fz(HO["dach"]["ok_substrat_m"], 2)}; {fz(KERN["schachtkopf_ueber_attika"], 2)} m über Attika)', 10, '#222', 'start'))
    nfe = [r for r in FELDER if r['geschoss'] == f and 'h_erf_max' in r]
    qd_rng = (min(r['last']['qd'] for r in nfe), max(r['last']['qd'] for r in nfe))
    s_.append(txt(lx, ly + 116, f'Felder {f}: q_d = {fz(qd_rng[0])}–{fz(qd_rng[1])} kN/m² · maßgebende l/d-Dicke h_erf ≤ {fz(max(r["h_erf_max"] for r in nfe) * 100, 0)} cm (< 28 cm) · max. Durchbiegung (Näherung) {fz(max(r["w_qp_mm"] for r in nfe))} mm', 10, '#333', 'start', 'bold'))
    s_.append(txt(lx, ly + 132, 'Wände sind rechnerisch gering ausgelastet (unbewehrt, ≤ 16 % Innenwand); maßgebend sind Öffnungen, Auflagerlücken, Lastversatz PH und Gründung/Erdbeben (Platzhalter).', 10, '#333', 'start'))
    if f == 'EG':
        s_.append(txt(lx, ly + 148, f'Gelände an der Fassade {fz(GELAENDE, 2)} (Sockel/Abdichtung ab ≥ 0,00) · Bodenplatte OK {fz(HO["bodenplatte"]["okrd_m"], 2)} = {fz(GRUEND["gelaende"]["bp_ok_ueber_gelaende_m"], 2)} m über Gelände · Frostschürze UK {fz(GRUEND["frostschuerze_uk_m"], 2)} [A]', 10, '#333', 'start'))
        s_.append(txt(lx, ly + 164, f'EG-Terrassen unter den Balkonen auf Gelände: Belag {fz(GRUEND["gelaende"]["terrasse_eg_belag_ok_m"], 2)}, Stufe zur Terrassentür 0,20 m (offene Annahme der Planung)', 10, '#333', 'start'))
    s_.append('</svg>')
    return '\n'.join(s_)

def write_svgs():
    for f in FL:
        open(os.path.join(HERE, f'tragwerk_{f}.svg'), 'w').write(plan(f))

if __name__ == '__main__':
    write_json(); write_svgs()
    print('tragwerk.json + SVGs geschrieben')
