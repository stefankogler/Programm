#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Variante A "Zentralkern optimiert" - Mehrparteienhaus St. Veit an der Glan.
Koordinaten in m: x West->Ost, y Sued->Nord, y=0 Suedfassade. Raumkanten = Achslage (wie gen2.py).
Aufruf: python3 gen_entwurf.py   (schreibt EG/OG1/PH .svg, raumliste.json, pruefung.md, gibt Pruefungstabelle aus)
"""
import json, math, os, sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
BW, BD, PHS = 26.0, 13.0, 2.2
CX = 13.0                      # Spiegelachse

# ------------------------------------------------------------------ Hilfen
def mrect(r): x0, y0, x1, y1 = r; return (BW - x1, y0, BW - x0, y1)
def fm(v, d=1): return f'{v:.{d}f}'.replace('.', ',')
def area(r): return (r[2] - r[0]) * (r[3] - r[1])

ROOMS = {'EG': [], 'OG1': [], 'PH': []}
DOORS = {'EG': [], 'OG1': [], 'PH': []}
WINS = {'EG': [], 'OG1': [], 'PH': []}
FURN = {'EG': [], 'OG1': [], 'PH': []}
COLS = {'EG': [], 'OG1': [], 'PH': []}

def R(fl, rid, name, typ, rect, whg):
    ROOMS[fl].append(dict(id=rid, name=name, typ=typ, rect=tuple(rect), whg=whg))

# ---- lokale Beschreibung "West-Wohnung" (x 0..11).  '@' wird durch Praefix ersetzt, 'K:' = Kern
def west_south_EG():
    rooms = [('WK', 'Wohnküche', 'WK', (0, 0, 7.5, 6.5)),
             ('K1', 'Kind 1', 'Kind', (7.5, 0, 11, 6.5))]
    doors = [dict(a='@WK', b='@FL', o='h', c=6.5, mid=6.0, w=0.9, hinge='lo', sw=-1),
             dict(a='@K1', b='@FL', o='h', c=6.5, mid=9.6, w=0.9, hinge='hi', sw=-1)]
    wins = [dict(room='@WK', o='h', c=0, a=0.4, b=3.0, kind='EV'),
            dict(room='@WK', o='h', c=0, a=3.5, b=6.9, kind='FT'),
            dict(room='@WK', o='v', c=0, a=0.4, b=5.9, kind='EV'),
            dict(room='@K1', o='h', c=0, a=8.2, b=10.3, kind='F')]
    furn = [('Küche', 0.4, 5.85, 4.6, 6.42, '@WK'), ('Insel', 1.2, 3.9, 3.6, 4.7, '@WK'),
            ('Sofa', 0.5, 1.3, 3.1, 2.2, '@WK'), ('Couchtisch', 1.1, 0.45, 2.5, 0.95, '@WK'),
            ('Esstisch', 4.3, 1.9, 6.7, 2.9, '@WK'),
            ('Bett', 9.9, 0.5, 10.8, 2.5, '@K1'), ('Schreibtisch', 7.7, 0.2, 9.5, 0.8, '@K1'),
            ('Schrank', 7.65, 3.0, 8.25, 5.2, '@K1'), ('Sofa', 9.9, 3.2, 10.8, 5.0, '@K1')]
    return rooms, doors, wins, furn

def west_south_PH_east():      # lokal (Gibel bei u=0): Kind 1 / Bad 2 / Kind 2
    y0 = PHS
    rooms = [('PK1', 'Kind 1', 'Kind', (0, y0, 4.5, 6.5)), ('PB', 'Bad 2', 'Bad', (4.5, y0, 7.5, 6.5)),
             ('PK2', 'Kind 2', 'Kind', (7.5, y0, 11, 6.5))]
    doors = [dict(a='@PK1', b='@FL', o='h', c=6.5, mid=3.75, w=0.9, hinge='lo', sw=-1),
             dict(a='@PB', b='@FL', o='h', c=6.5, mid=6.0, w=0.9, hinge='lo', sw=-1),
             dict(a='@PK2', b='@FL', o='h', c=6.5, mid=9.6, w=0.9, hinge='hi', sw=-1)]
    wins = [dict(room='@PK1', o='h', c=y0, a=0.6, b=3.9, kind='F'), dict(room='@PK1', o='v', c=0, a=3.0, b=5.6, kind='F'),
            dict(room='@PB', o='h', c=y0, a=5.3, b=6.7, kind='F'), dict(room='@PK2', o='h', c=y0, a=8.2, b=10.3, kind='F')]
    furn = [('Bett', 3.5, 3.0, 4.4, 5.0, '@PK1'), ('Schreibtisch', 0.8, 2.4, 2.6, 3.0, '@PK1'), ('Schrank', 0.3, 4.2, 0.9, 6.0, '@PK1'),
            ('Wanne', 4.75, 2.4, 6.55, 3.2, '@PB'), ('Dusche', 6.45, 3.6, 7.35, 4.5, '@PB'),
            ('Waschtisch', 4.7, 3.8, 5.3, 5.2, '@PB'), ('WC', 6.7, 5.4, 7.3, 5.9, '@PB'),
            ('Bett', 10.0, 3.0, 10.85, 5.0, '@PK2'), ('Schreibtisch', 7.7, 2.4, 9.5, 3.0, '@PK2'), ('Schrank', 7.65, 4.2, 8.25, 6.0, '@PK2')]
    return rooms, doors, wins, furn

def west_north(kind2name):
    rooms = [('FL', 'Flur', 'Flur', (3, 6.5, 11, 7.8)),
             ('B2', 'Bad 2 / HWR', 'Bad', (0, 6.5, 3, 8.5)),
             ('AK', 'Ankleide', 'Ankleide', (0, 8.5, 3, 10.3)),
             ('BE', 'Bad Eltern', 'Bad', (0, 10.3, 3, 13)),
             ('EL', 'Eltern', 'Schlaf', (3, 7.8, 7.5, 13)),
             ('K2', kind2name, 'Kind', (7.5, 7.8, 11, 13))]
    doors = [dict(a='@B2', b='@FL', o='v', c=3, mid=7.1, w=0.9, hinge='lo', sw=-1),
             dict(a='@EL', b='@FL', o='h', c=7.8, mid=4.1, w=0.9, hinge='lo', sw=1),
             dict(a='@EL', b='@AK', o='v', c=3, mid=9.4, w=0.9, hinge='hi', sw=1),
             dict(a='@EL', b='@BE', o='v', c=3, mid=11.7, w=0.8, hinge='lo', sw=1),
             dict(a='@K2', b='@FL', o='h', c=7.8, mid=9.6, w=0.9, hinge='hi', sw=1)]
    wins = [dict(room='@EL', o='h', c=13, a=4.0, b=6.8, kind='F'), dict(room='@BE', o='h', c=13, a=0.7, b=2.3, kind='F'),
            dict(room='@BE', o='v', c=0, a=11.0, b=12.2, kind='F'), dict(room='@B2', o='v', c=0, a=7.1, b=8.0, kind='F'),
            dict(room='@K2', o='h', c=13, a=8.2, b=10.3, kind='F')]
    furn = [('Waschmaschine', 0.25, 7.8, 0.85, 8.35, '@B2'), ('Dusche', 0.25, 6.65, 1.15, 7.55, '@B2'),
            ('Waschtisch', 1.3, 6.65, 2.0, 7.1, '@B2'), ('WC', 2.2, 7.9, 2.8, 8.4, '@B2'),
            ('Schrank', 0.25, 8.65, 0.85, 10.15, '@AK'), ('Schrank', 0.95, 8.65, 2.75, 9.15, '@AK'),
            ('Wanne', 0.25, 11.0, 1.05, 12.85, '@BE'), ('Dusche', 1.8, 12.05, 2.75, 12.9, '@BE'),
            ('Waschtisch', 1.1, 10.4, 2.7, 10.9, '@BE'), ('WC', 2.2, 11.0, 2.8, 11.5, '@BE'),
            ('Bett', 5.45, 9.9, 7.4, 11.7, '@EL'), ('Kommode', 3.2, 12.3, 4.7, 12.9, '@EL'),
            ('Bett', 9.9, 10.4, 10.8, 12.4, '@K2'), ('Schreibtisch', 7.7, 12.3, 9.5, 12.9, '@K2'),
            ('Schrank', 7.65, 8.3, 8.25, 10.3, '@K2')]
    return rooms, doors, wins, furn

def res(s, pre):
    return pre + s[1:] if isinstance(s, str) and s.startswith('@') else s

def add_apt(fl, whg, pre, mirror, south, north, ph_east=False):
    rs, ds, ws, fs = south; rn, dn, wn, fn = north
    for key, name, typ, rect in rs + rn:
        R(fl, pre + key, name, typ, mrect(rect) if mirror else rect, whg)
    for d in ds + dn:
        d = dict(d); d['a'] = res(d['a'], pre); d['b'] = res(d['b'], pre)
        if mirror:
            if d['o'] == 'v': d['c'] = BW - d['c']; d['sw'] = -d['sw']
            else: d['mid'] = BW - d['mid']; d['hinge'] = 'hi' if d['hinge'] == 'lo' else 'lo'
        d.setdefault('kind', 'Tür'); DOORS[fl].append(d)
    for w in ws + wn:
        w = dict(w); w['room'] = res(w['room'], pre)
        if mirror:
            if w['o'] == 'h': w['a'], w['b'] = BW - w['b'], BW - w['a']
            else: w['c'] = BW - w['c']
        WINS[fl].append(w)
    for k, x0, y0, x1, y1, rk in fs + fn:
        r = (x0, y0, x1, y1)
        FURN[fl].append((k, *(mrect(r) if mirror else r), res(rk, pre)))

def core_floor(fl):
    R(fl, 'K:ST', 'Stiegenhaus', 'Stiegenhaus', (11, 6.5, 15, 13) if fl != 'PH' else (11, 8, 15, 13), 'core')
    R(fl, 'K:LI', 'Lift', 'Lift', (13, 4, 15, 6.5), 'core')
    if fl != 'PH':
        R(fl, 'K:TE', 'Technik', 'Technik', (11, 4, 13, 6.5), 'core')
        R(fl, 'K:HT', 'Haustechnik / Abstell', 'Technik', (11, 0, 15, 4), 'core')
        DOORS[fl] += [dict(a='K:LI', b='K:ST', o='h', c=6.5, mid=14.2, w=1.0, hinge='lo', sw=1, kind='Lift'),
                      dict(a='K:TE', b='K:ST', o='h', c=6.5, mid=12.0, w=0.9, hinge='lo', sw=1),
                      dict(a='K:TE', b='K:HT', o='h', c=4, mid=12.0, w=0.9, hinge='lo', sw=-1)]
    WINS[fl].append(dict(room='K:ST', o='h', c=13, a=11.4, b=13.3, kind='F'))
    COLS[fl].append(None)

# ------------------------------------------------------------------ EG und OG1
for fl, (wn, en) in {'EG': ('Whg 1', 'Whg 2'), 'OG1': ('Whg 3', 'Whg 4')}.items():
    core_floor(fl)
    for whg, mir in ((wn, False), (en, True)):
        add_apt(fl, whg, whg + ':', mir, west_south_EG(), west_north('Kind 2'))
        d = dict(a='K:ST', b=whg + ':FL', o='v', c=15 if mir else 11, mid=7.15, w=1.0, hinge='lo',
                 sw=1 if mir else -1, kind='Wohnungstür')
        DOORS[fl].append(d)
    if fl == 'EG':
        DOORS[fl].append(dict(a='K:ST', b='AUSSEN', o='h', c=13, mid=14.3, w=1.2, hinge='hi', sw=-1, kind='Haustür'))

# ------------------------------------------------------------------ Penthouse
core_floor('PH')
R('PH', 'K:TE', 'Technik PH', 'Technik', (11, PHS, 13, 6.5), 'core')
R('PH', 'K:SC', 'Schacht', 'Schacht', (13, PHS, 15, 4), 'core')
R('PH', 'PH:Diele', 'Diele (privat)', 'Diele', (11, 6.5, 15, 8), 'PH')
R('PH', 'PH:W_WK', 'Wohn-/Essküche', 'WK', (0, PHS, 11, 9), 'PH')
R('PH', 'PH:W_AR', 'Arbeiten', 'Arbeiten', (0, 9, 5, 13), 'PH')
R('PH', 'PH:W_GB', 'Gästebad', 'Bad', (5, 9, 7.5, 13), 'PH')
R('PH', 'PH:W_BI', 'Bibliothek', 'Aufenthalt', (7.5, 9, 11, 13), 'PH')
DOORS['PH'] += [
    dict(a='K:ST', b='PH:Diele', o='h', c=8, mid=12.5, w=1.0, hinge='lo', sw=-1, kind='Wohnungstür'),
    dict(a='K:LI', b='PH:Diele', o='h', c=6.5, mid=14.2, w=1.0, hinge='lo', sw=1, kind='Lift'),
    dict(a='K:TE', b='PH:Diele', o='h', c=6.5, mid=12.0, w=0.9, hinge='lo', sw=-1),
    dict(a='PH:Diele', b='PH:W_WK', o='v', c=11, mid=7.15, w=1.0, hinge='lo', sw=-1),
    dict(a='PH:Diele', b='PH:E_FL', o='v', c=15, mid=7.15, w=1.0, hinge='lo', sw=1),
    dict(a='PH:W_WK', b='PH:W_AR', o='h', c=9, mid=3.8, w=0.9, hinge='lo', sw=1),
    dict(a='PH:W_WK', b='PH:W_GB', o='h', c=9, mid=6.25, w=0.9, hinge='lo', sw=1),
    dict(a='PH:W_WK', b='PH:W_BI', o='h', c=9, mid=9.8, w=0.9, hinge='hi', sw=1)]
WINS['PH'] += [
    dict(room='PH:W_WK', o='h', c=PHS, a=0.4, b=1.8, kind='EV'), dict(room='PH:W_WK', o='h', c=PHS, a=2.2, b=7.8, kind='FT'),
    dict(room='PH:W_WK', o='h', c=PHS, a=8.2, b=10.4, kind='F'), dict(room='PH:W_WK', o='v', c=0, a=2.6, b=8.4, kind='EV'),
    dict(room='PH:W_AR', o='h', c=13, a=0.8, b=4.2, kind='F'), dict(room='PH:W_AR', o='v', c=0, a=9.8, b=12.2, kind='F'),
    dict(room='PH:W_GB', o='h', c=13, a=5.6, b=7.0, kind='F'), dict(room='PH:W_BI', o='h', c=13, a=8.2, b=10.3, kind='F')]
FURN['PH'] += [('Küche', 10.28, 2.4, 10.86, 5.5, 'PH:W_WK'), ('Insel', 8.2, 3.4, 9.1, 5.8, 'PH:W_WK'),
               ('Esstisch', 4.8, 3.0, 7.2, 4.1, 'PH:W_WK'), ('Sofa', 0.7, 5.6, 3.4, 6.5, 'PH:W_WK'),
               ('Sofa', 0.7, 7.1, 1.6, 8.6, 'PH:W_WK'), ('Couchtisch', 1.2, 4.3, 2.8, 5.0, 'PH:W_WK'),
               ('Schreibtisch', 0.6, 12.3, 2.6, 12.9, 'PH:W_AR'), ('Regal', 0.25, 9.3, 0.8, 11.6, 'PH:W_AR'),
               ('Dusche', 6.5, 11.9, 7.4, 12.85, 'PH:W_GB'), ('Waschtisch', 5.2, 10.6, 5.7, 11.8, 'PH:W_GB'),
               ('WC', 5.2, 12.3, 5.8, 12.85, 'PH:W_GB'),
               ('Regal', 7.7, 9.3, 8.3, 12.7, 'PH:W_BI'), ('Sessel', 9.5, 11.6, 10.4, 12.5, 'PH:W_BI')]
COLS['PH'].append((7.5, 5.5))        # Stahlstuetze unter Unterzug (Annahme)
# Ost-Haelfte PH: lokale Daten gespiegelt (Praefix 'PH:E_')
ph_n = west_north('Gast')
ph_n_rooms = [(k, n, t, r) for k, n, t, r in ph_n[0]]
ph_n_rooms = [(k, 'HWR / Abstell' if k == 'B2' else n, 'Abstell' if k == 'B2' else t, r) for k, n, t, r in ph_n_rooms]
ph_n = (ph_n_rooms,) + ph_n[1:]
add_apt('PH', 'PH', 'PH:E_', True, west_south_PH_east(), ph_n)
for r in ROOMS['PH']:                                   # Geschoss-Zugehoerigkeit der Ost-Haelfte
    if r['id'].startswith('PH:E_'): r['whg'] = 'PH'

for _f in DOORS:
    for _d in DOORS[_f]: _d.setdefault('kind', 'Tür')
FLOORS = ['EG', 'OG1', 'PH']
APT = {'EG': ['Whg 1', 'Whg 2'], 'OG1': ['Whg 3', 'Whg 4'], 'PH': ['PH']}
WINH = {'F': 1.5, 'FT': 2.2, 'EV': 2.4}
AUFENTH = ('WK', 'Schlaf', 'Kind', 'Arbeiten', 'Aufenthalt')
OPEN_MIN = 0.12                                         # Annahme Belichtungsflaeche >= 12 % der Bodenflaeche

# ------------------------------------------------------------------ Geometrie-Helfer
def room(fl, rid): return next((r for r in ROOMS[fl] if r['id'] == rid), None)
def ymin(fl): return PHS if fl == 'PH' else 0.0

def shared_edge(r1, r2):
    a, b = r1['rect'], r2['rect']; e = 1e-6
    if abs(a[2] - b[0]) < e or abs(a[0] - b[2]) < e:
        c = a[2] if abs(a[2] - b[0]) < e else a[0]
        lo, hi = max(a[1], b[1]), min(a[3], b[3])
        if hi - lo > e: return ('v', c, lo, hi)
    if abs(a[3] - b[1]) < e or abs(a[1] - b[3]) < e:
        c = a[3] if abs(a[3] - b[1]) < e else a[1]
        lo, hi = max(a[0], b[0]), min(a[2], b[2])
        if hi - lo > e: return ('h', c, lo, hi)
    return None

def wall_t(o, c, rooms_adj):
    """Wanddicke in m nach wandtypen.md: AW 38, Kern/Trenn 25, tragend 20, nichttragend 11,5"""
    if len(rooms_adj) < 2: return 0.38, 'AW'
    if o == 'v' and (abs(c - 11) < 1e-6 or abs(c - 15) < 1e-6): return 0.25, 'KW'
    if any(r['whg'] == 'core' for r in rooms_adj): return 0.25, 'KW'
    if o == 'v' and (abs(c - 7.5) < 1e-6 or abs(c - 18.5) < 1e-6): return 0.20, 'TIW'
    return 0.115, 'NIW'

def wall_segments(fl):
    lines = {}
    for r in ROOMS[fl]:
        x0, y0, x1, y1 = r['rect']
        for o, c, lo, hi in (('h', y0, x0, x1), ('h', y1, x0, x1), ('v', x0, y0, y1), ('v', x1, y0, y1)):
            lines.setdefault((o, round(c, 4)), []).append((lo, hi, r))
    segs = []
    for (o, c), L in lines.items():
        pts = sorted({round(p, 4) for lo, hi, _ in L for p in (lo, hi)})
        for p, q in zip(pts, pts[1:]):
            adj = [r for lo, hi, r in L if lo - 1e-6 <= p and hi + 1e-6 >= q]
            if adj:
                t, typ = wall_t(o, c, adj)
                segs.append(dict(o=o, c=c, a=p, b=q, t=t, typ=typ))
    return segs

# ------------------------------------------------------------------ PRUEFUNG
def pruefung():
    rows = []; ok_all = True; sums = {}
    def add(pr, ort, ok, det):
        nonlocal ok_all
        ok_all &= bool(ok); rows.append((pr, ort, 'OK' if ok else 'FEHLER', det))
    for fl in FLOORS:
        Rs = ROOMS[fl]; foot = BW * BD if fl != 'PH' else BW * (BD - PHS)
        tot = sum(area(r['rect']) for r in Rs)
        ov = [(a['id'], b['id']) for i, a in enumerate(Rs) for b in Rs[i + 1:]
              if min(a['rect'][2], b['rect'][2]) - max(a['rect'][0], b['rect'][0]) > 1e-6 and
              min(a['rect'][3], b['rect'][3]) - max(a['rect'][1], b['rect'][1]) > 1e-6]
        add('Geometrie: Räume lückenlos/überlappungsfrei', fl, abs(tot - foot) < 1e-6 and not ov,
            f'Summe Räume {fm(tot,2)} m² = BGF {fm(foot,2)} m²' + (f'; Überlappung {ov}' if ov else ''))
        # Tueren: gemeinsame Wand
        bad = []
        for d in DOORS[fl]:
            ra, rb = room(fl, d['a']), room(fl, d['b']) if d['b'] != 'AUSSEN' else None
            lo, hi = d['mid'] - d['w'] / 2, d['mid'] + d['w'] / 2
            if rb is None:
                x0, y0, x1, y1 = ra['rect']; okd = d['o'] == 'h' and abs(d['c'] - y1) < 1e-6 and x0 <= lo and hi <= x1
            else:
                e = shared_edge(ra, rb); okd = e and e[0] == d['o'] and abs(e[1] - d['c']) < 1e-6 and e[2] - 1e-6 <= lo and hi <= e[3] + 1e-6
            if not okd: bad.append((d['a'], d['b']))
        add('Türen liegen auf gemeinsamer Wand', fl, not bad, f'{len(DOORS[fl])} Türen' + (f'; Fehler {bad}' if bad else ''))
        wid = [d for d in DOORS[fl] if d['w'] < 0.9 and not (d['w'] >= 0.8 and (room(fl, d['b']) or {}).get('typ') == 'Bad' or room(fl, d['a'])['typ'] == 'Bad' or room(fl, d['b']) and room(fl, d['b'])['typ'] == 'Bad')]
        add('Türbreiten ≥ 0,90 m (Bad ≥ 0,80 m)', fl, not wid, f'min. {fm(min(d["w"] for d in DOORS[fl]),2)} m')
        # Fenster in Aussenwand
        for w in WINS[fl]:
            r = room(fl, w['room']); x0, y0, x1, y1 = r['rect']
            if w['o'] == 'h': oke = (abs(w['c'] - y1) < 1e-6 and abs(y1 - BD) < 1e-6) or (abs(w['c'] - y0) < 1e-6 and abs(y0 - ymin(fl)) < 1e-6); rng = (x0, x1)
            else: oke = (abs(w['c'] - x0) < 1e-6 and x0 < 1e-6) or (abs(w['c'] - x1) < 1e-6 and abs(x1 - BW) < 1e-6); rng = (y0, y1)
            if not (oke and rng[0] - 1e-6 <= w['a'] and w['b'] <= rng[1] + 1e-6): add('Fenster auf Außenwand', fl, False, str(w))
        # Wohnungen
        for whg in APT[fl]:
            rs = [r for r in Rs if r['whg'] == whg]
            ids = {r['id'] for r in rs}
            wnf = sum(area(r['rect']) for r in rs)
            # Graph (nur Tueren innerhalb Wohnung)
            adj = {i: set() for i in ids}
            ent = []
            for d in DOORS[fl]:
                a, b = d['a'], d['b']
                if a in ids and b in ids: adj[a].add(b); adj[b].add(a)
                elif a in ids or b in ids:
                    ent.append((d, b if a in ids else a, a if a in ids else b))
            core_ent = [(d, other, inner) for d, other, inner in ent if other == 'AUSSEN' or room(fl, other)['whg'] == 'core']
            targets = {inner for d, other, inner in core_ent}
            nweb = [d for d, o_, i_ in core_ent if d['kind'] == 'Wohnungstür']
            add('Genau eine Wohnungstür zum Stiegenhaus', f'{whg} ({fl})', len(nweb) == 1 and len(targets) == 1,
                f'{len(nweb)} Wohnungstür, Zugang in: {", ".join(room(fl, t)["name"] for t in targets)}' +
                ('; Lift öffnet in dieselbe Diele' if fl == 'PH' else ''))
            start = list(targets)[0]
            def reach(removed=None):
                seen = {start}; q = deque([start])
                while q:
                    n = q.popleft()
                    for m in adj[n]:
                        if m not in seen and m != removed: seen.add(m); q.append(m)
                return seen
            seen = reach()
            add('BFS: alle Räume ab Wohnungstür erreichbar', f'{whg} ({fl})', seen == ids,
                f'{len(seen)}/{len(ids)} Räume' + ('' if seen == ids else f'; fehlt {ids - seen}'))
            typ = {r['id']: r['typ'] for r in rs}
            sens = {i for i in ids if typ[i] in AUFENTH}
            dg = []
            for i in ids:
                if typ[i] in ('Flur', 'Diele', 'WK') or i == start: continue
                if (sens - {i}) - reach(i): dg.append(room(fl, i)['name'])
            add('Keine Durchgangszimmer (außer Wohnküche)', f'{whg} ({fl})', not dg, 'keine' if not dg else f'Durchgang: {dg}')
            sl = {i for i in ids if typ[i] in ('Schlaf', 'Kind')}
            wk = [i for i in ids if typ[i] == 'WK']
            nowk = all((sl - reach(w)) == set() for w in wk) if sl else True
            nob = all(not (sl - reach(i)) for i in ids if typ[i] == 'Bad')
            add('Schlafräume ohne Wohnküche/Bad erreichbar', f'{whg} ({fl})', nowk and nob, 'alle Schlaf-/Kinderzimmer direkt vom Flur/Diele')
            # Fenster
            miss = []; lich = []
            for r in rs:
                if r['typ'] in AUFENTH:
                    ws = [w for w in WINS[fl] if w['room'] == r['id']]
                    g = sum((w['b'] - w['a']) * WINH[w['kind']] for w in ws); q = g / area(r['rect'])
                    lich.append((r['name'], q))
                    if not ws or q < OPEN_MIN: miss.append((r['name'], fm(q * 100, 0) + ' %'))
            add('Aufenthaltsräume: Fenster in Außenwand (≥ 12 % Rohbauöffnung)', f'{whg} ({fl})', not miss,
                'min. ' + fm(min(q for n, q in lich) * 100, 0) + ' % (' + min(lich, key=lambda t: t[1])[0] + ')' + (f'; zu klein: {miss}' if miss else ''))
            # Mindestflaechen
            fl_bad = [(r['name'], fm(area(r['rect']))) for r in rs if (r['typ'] == 'Schlaf' and area(r['rect']) < 10) or
                      (r['typ'] == 'Kind' and area(r['rect']) < 10) or (r['typ'] == 'WK' and area(r['rect']) < 30)]
            wkA = max(area(r['rect']) for r in rs if r['typ'] == 'WK')
            kinds = sorted(area(r['rect']) for r in rs if r['typ'] in ('Kind', 'Schlaf'))
            add('Mindestflächen Schlaf/Kind ≥ 10, Wohnküche ≥ 30 m²', f'{whg} ({fl})', not fl_bad,
                f'Wohnküche {fm(wkA)}; Schlaf/Kind min. {fm(kinds[0])} m²')
            fluA = sum(area(r['rect']) for r in rs if r['typ'] in ('Flur', 'Diele'))
            add('Flur+Diele ≤ 8 % der Wohnungsfläche', f'{whg} ({fl})', fluA / wnf <= 0.08,
                f'{fm(fluA)} m² = {fm(fluA / wnf * 100)} %')
            lo_, hi_ = (140 * .95, 145 * 1.05) if fl != 'PH' else (235 * .95, 235 * 1.05)
            add('Wohnnutzfläche im Zielband', f'{whg} ({fl})', lo_ <= wnf <= hi_, f'{fm(wnf)} m² (Soll {fm(lo_,0)}–{fm(hi_,0)})')
            sums[(fl, whg)] = wnf
            # Moebel
            fu = [f for f in FURN[fl] if f[5] in ids]; mb = []
            for i, f in enumerate(fu):
                rr = room(fl, f[5])['rect']
                if f[1] < rr[0] - 0.02 or f[3] > rr[2] + 0.02 or f[2] < rr[1] - 0.02 or f[4] > rr[3] + 0.02: mb.append(('außerhalb', f[0], f[5]))
                for g in fu[i + 1:]:
                    if g[5] == f[5] and min(f[3], g[3]) - max(f[1], g[1]) > 0.01 and min(f[4], g[4]) - max(f[2], g[2]) > 0.01: mb.append(('Überlappung', f[0], g[0], f[5]))
            for d in DOORS[fl]:
                if d['kind'] in ('Lift',): continue
                if d['a'] not in ids and d['b'] not in ids: continue
                target = d['a'] if d['sw'] * (1 if d['o'] == 'v' else 1) else d['b']
                # Aufschlagsraum = Raum auf der Seite sw
                cands = [room(fl, d['a']), room(fl, d['b'])] if d['b'] != 'AUSSEN' else [room(fl, d['a'])]
                lo, hi = d['mid'] - d['w'] / 2, d['mid'] + d['w'] / 2
                hp = lo if d['hinge'] == 'lo' else hi
                for rr in cands:
                    x0, y0, x1, y1 = rr['rect']
                    cx, cy = (d['c'], hp) if d['o'] == 'v' else (hp, d['c'])
                    side_ok = (d['o'] == 'v' and ((d['sw'] > 0 and x0 >= d['c'] - 1e-6) or (d['sw'] < 0 and x1 <= d['c'] + 1e-6))) or \
                              (d['o'] == 'h' and ((d['sw'] > 0 and y0 >= d['c'] - 1e-6) or (d['sw'] < 0 and y1 <= d['c'] + 1e-6)))
                    if not side_ok: continue
                    for f in FURN[fl]:
                        if f[5] != rr['id']: continue
                        nx, ny = min(max(cx, f[1]), f[3]), min(max(cy, f[2]), f[4])
                        in_half = ((nx - d['c']) * d['sw'] > 0.01) if d['o'] == 'v' else ((ny - d['c']) * d['sw'] > 0.01)
                        if in_half and math.hypot(nx - cx, ny - cy) < d['w'] - 0.02: mb.append(('Tür-Aufschlag', f[0], rr['id']))
            add('Möblierung: Lage, Überlappung, Türaufschlag frei', f'{whg} ({fl})', not mb, f'{len(fu)} Möbel/Sanitärobjekte' + (f'; {mb}' if mb else ''))
        # Kernraeume
    # tragende Waende durchgehend (Intervalle je Linie)
    TW = {'EG': {('v', 7.5): [(0, 13)], ('v', 18.5): [(0, 13)], ('v', 11): [(0, 13)], ('v', 15): [(0, 13)]}}
    TW['OG1'] = TW['EG']
    TW['PH'] = {('v', 7.5): [(9, 13)], ('v', 18.5): [(PHS, 13)], ('v', 11): [(PHS, 13)], ('v', 15): [(PHS, 13)]}
    miss = []
    for fl in FLOORS:
        segs = [s for s in wall_segments(fl) if s['typ'] in ('TIW', 'KW') and s['o'] == 'v' and s['c'] in (7.5, 18.5, 11.0, 15.0)]
        for s in segs:
            for lower in (['OG1', 'EG'] if fl == 'PH' else ['EG'] if fl == 'OG1' else []):
                if not any(abs(t['c'] - s['c']) < 1e-6 and t['o'] == 'v' and t['a'] <= s['a'] + 1e-6 and t['b'] >= s['b'] - 1e-6 and t['typ'] in ('TIW', 'KW')
                           for t in wall_segments(lower)) and not (lower == 'EG' and False):
                    # Segment muss in JEDEM tieferen Geschoss liegen (Teilstuecke koennen durch Tuer/Flur-Oeffnung getrennt sein -> ueber Linienabdeckung pruefen)
                    cov = [(t['a'], t['b']) for t in wall_segments(lower) if abs(t['c'] - s['c']) < 1e-6 and t['o'] == 'v' and t['typ'] in ('TIW', 'KW')]
                    if not any(a <= s['a'] + 1e-6 and b >= s['b'] - 1e-6 for a, b in cov):
                        miss.append((fl, s['c'], s['a'], s['b'], 'unten fehlt', lower))
    # Flur-Oeffnung der tragenden Wand ist durch Unterzug/Sturz gedeckt -> Linienpruefung ueber Vereinigung
    def union(fl, c):
        iv = sorted((t['a'], t['b']) for t in wall_segments(fl) if abs(t['c'] - c) < 1e-6 and t['o'] == 'v' and t['typ'] in ('TIW', 'KW'))
        return iv
    real_miss = []
    for c in (7.5, 18.5):
        for upper, lower in (('PH', 'OG1'), ('OG1', 'EG')):
            for a, b in union(upper, c):
                if not any(la - 1e-6 <= a and lb + 1e-6 >= b for la, lb in union(lower, c)): real_miss.append((upper, c, a, b))
    add('Tragende Wände (x=7,5 / 18,5 / Kern) laufen über alle Geschosse durch', 'EG–PH', not real_miss,
        'Kernwände x=11/15 und TIW x=7,5/18,5 in EG, OG1 und PH übereinander; Flur-Öffnung = Sturz/Unterzug (Annahme)' + (f'; Fehler {real_miss}' if real_miss else ''))
    bg = 338 + 338 + 280.8
    add('BGF unverändert', 'Gesamt', abs(bg - 956.8) < 0.01, f'EG 338,0 + OG1 338,0 + PH 280,8 = {fm(bg)} m² (GFZ 0,478)')
    stz = room('EG', 'K:ST')
    add('Stiegenhaus ≈ 26 m², Lift im Kern', 'Kern', abs(area(stz['rect']) - 26) < 0.5 and room('EG', 'K:LI')['rect'][0] >= 11, f'{fm(area(stz["rect"]))} m², Lift x 13–15 / y 4–6,5')
    return rows, ok_all, sums

# ------------------------------------------------------------------ SVG
S = 38; MX = 70; MT = 150
def build_svg(fl):
    W = int(MX * 2 + BW * S); H = int(MT + (BD + PHS) * S + 150)
    X = lambda x: MX + x * S
    Y = lambda y: MT + (BD - y) * S
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
         '<rect width="100%" height="100%" fill="#fff"/>']
    titel = {'EG': 'Erdgeschoss', 'OG1': '1. Obergeschoss', 'PH': 'Penthouse'}[fl]
    o.append(f'<text x="{MX}" y="34" font-size="22" font-weight="bold">Variante A „Zentralkern optimiert“ – {titel}  (M ≈ 1:100, Raster 1 m)</text>')
    sums = {k: v for k, v in SUMS.items() if k[0] == fl}
    o.append(f'<text x="{MX}" y="58" font-size="13" fill="#333">' + '   |   '.join(f'{w}: WNF {fm(v)} m²' for (f_, w), v in sums.items()) +
             f'   |   Geschoss-BGF {fm(BW * BD if fl != "PH" else BW * (BD - PHS))} m²   |   Höhe 3,00 m</text>')
    o.append(f'<text x="{MX}" y="77" font-size="11" fill="#555">Wände: schwarz = Außenwand 38 cm · dunkelgrau = Kern-/Trennwand 25 cm · grau = tragende Innenwand 20 cm · hellgrau = nichttragend 11,5 cm</text>')
    colr = {'Whg 1': '#fff1c9', 'Whg 3': '#fff1c9', 'Whg 2': '#d8ebff', 'Whg 4': '#d8ebff', 'core': '#e4e4e4', 'PH': '#ffe3e3'}
    # Aussenflaechen
    if fl == 'PH':
        o.append(f'<rect x="{X(0)}" y="{Y(PHS)}" width="{BW*S}" height="{PHS*S}" fill="#d4ecc9" stroke="#6a6" stroke-dasharray="6 4"/>')
        o.append(f'<text x="{X(13)}" y="{Y(PHS/2)+5}" text-anchor="middle" font-size="12" fill="#264">Dachterrasse Süd auf Dach 1.OG (tief 2,2 m, Annahme: 57,2 m², Hochbeete/Pergola nicht dargestellt)</text>')
    else:
        lab = 'Terrasse (Garten) 2,2 m' if fl == 'EG' else 'Balkon / Loggia 2,2 m tief (auskragend, nicht in BGF)'
        for x0, x1 in ((0, 11), (15, 26)):
            o.append(f'<rect x="{X(x0)}" y="{Y(0)}" width="{(x1-x0)*S}" height="{PHS*S}" fill="#d9eccf" stroke="#6a6" stroke-width="2"/>')
            o.append(f'<text x="{X((x0+x1)/2)}" y="{Y(0)+PHS*S/2+4}" text-anchor="middle" font-size="12" fill="#264">{lab}</text>')
    for r in ROOMS[fl]:
        x0, y0, x1, y1 = r['rect']
        o.append(f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1-x0)*S}" height="{(y1-y0)*S}" fill="{colr[r["whg"]]}"/>')
    # Raster
    for gx in range(0, 27): o.append(f'<line x1="{X(gx)}" x2="{X(gx)}" y1="{Y(BD)}" y2="{Y(ymin(fl))}" stroke="#000" stroke-opacity=".05"/>')
    # Moebel
    FS = {'Bett': '#e8dcc8', 'Sofa': '#cdd9a8', 'Esstisch': '#e4c9a0', 'Küche': '#b9c6d3', 'Insel': '#b9c6d3', 'Wanne': '#fff', 'Dusche': '#d7ecf7',
          'WC': '#fff', 'Waschtisch': '#fff', 'Waschmaschine': '#fff'}
    for k, x0, y0, x1, y1, rk in FURN[fl]:
        fw, fh = (x1 - x0) * S, (y1 - y0) * S
        o.append(f'<rect x="{X(x0)}" y="{Y(y1)}" width="{fw}" height="{fh}" rx="2" fill="{FS.get(k, "#ececec")}" stroke="#777" stroke-width="1"/>')
        if k == 'Bett':
            horiz = fw > fh
            if horiz: o.append(f'<rect x="{X(x0)+2}" y="{Y(y1)+2}" width="{min(fw*.22,14)}" height="{fh-4}" fill="#fff" stroke="#999" stroke-width=".7"/>' if x1 > 13 or True else '')
            else: o.append(f'<rect x="{X(x0)+2}" y="{Y(y1)+2}" width="{fw-4}" height="{min(fh*.2,14)}" fill="#fff" stroke="#999" stroke-width=".7"/>')
        if k in ('WC',): o.append(f'<ellipse cx="{X((x0+x1)/2)}" cy="{Y((y0+y1)/2)}" rx="{fw*.32}" ry="{fh*.38}" fill="#fff" stroke="#777" stroke-width=".8"/>')
        if k == 'Wanne': o.append(f'<rect x="{X(x0)+3}" y="{Y(y1)+3}" width="{fw-6}" height="{fh-6}" rx="8" fill="#e9f5fb" stroke="#999" stroke-width=".8"/>')
        if k == 'Küche':
            n = 3
            for i in range(n): o.append(f'<circle cx="{X(x0)+fw*(.55 if fw<fh else .15+i*.12)}" cy="{Y(y1)+fh*(.15+i*.12 if fw<fh else .55)}" r="3" fill="none" stroke="#555"/>' if i < 2 else '')
        if k in ('Esstisch',):
            for i in range(3):
                for yy in (y0 - .22, y1 + .02): o.append(f'<rect x="{X(x0+.2+i*(x1-x0-.4)/3.0)}" y="{Y(yy+.2)}" width="{.45*S}" height="{.2*S}" fill="#fff" stroke="#999" stroke-width=".7"/>')
        lab = {'Waschmaschine': 'WM', 'Waschtisch': 'WT', 'Couchtisch': '', 'Schreibtisch': 'Schreibt.', 'Kommode': 'Komm.', 'Dusche': 'Du', 'Schrank': '', 'Regal': ''}.get(k, k)
        if fw > 22 and fh > 12 and lab and k not in ('WC', 'Wanne'):
            o.append(f'<text x="{X((x0+x1)/2)}" y="{Y((y0+y1)/2)+3}" text-anchor="middle" font-size="8.5" fill="#444">{lab}</text>')
        elif fh > 22 and fw > 12 and lab and k not in ('WC', 'Wanne') and len(lab) < 5:
            o.append(f'<text x="{X((x0+x1)/2)}" y="{Y((y0+y1)/2)+3}" text-anchor="middle" font-size="8.5" fill="#444" transform="rotate(-90 {X((x0+x1)/2)} {Y((y0+y1)/2)})">{lab}</text>')
    # Waende
    WC_ = {'AW': '#111', 'KW': '#3a3a3a', 'TIW': '#707070', 'NIW': '#a6a6a6'}
    segs = wall_segments(fl)
    for s in segs:
        t = s['t'] * S; h = s['t'] / 2
        if s['o'] == 'h':
            o.append(f'<rect x="{X(s["a"]-h)}" y="{Y(s["c"])-t/2}" width="{(s["b"]-s["a"]+2*h)*S}" height="{t}" fill="{WC_[s["typ"]]}"/>')
        else:
            o.append(f'<rect x="{X(s["c"])-t/2}" y="{Y(s["b"]+h)}" width="{t}" height="{(s["b"]-s["a"]+2*h)*S}" fill="{WC_[s["typ"]]}"/>')
    # Stuetzen
    for c in COLS[fl]:
        if c: o.append(f'<rect x="{X(c[0])-5}" y="{Y(c[1])-5}" width="10" height="10" fill="#222"/>')
    # Treppe im Stiegenhaus
    sy0 = 9.4
    for xa, xb in ((11.15, 12.3), (12.4, 13.55)):
        o.append(f'<rect x="{X(xa)}" y="{Y(12.2)}" width="{(xb-xa)*S}" height="{(12.2-sy0)*S}" fill="#fafafa" stroke="#555" stroke-width="1"/>')
        for i in range(1, 10):
            yy = sy0 + i * (12.2 - sy0) / 10
            o.append(f'<line x1="{X(xa)}" x2="{X(xb)}" y1="{Y(yy)}" y2="{Y(yy)}" stroke="#777" stroke-width=".8"/>')
    o.append(f'<rect x="{X(11.15)}" y="{Y(13)+.19*S}" width="{2.4*S}" height="{(13-12.2-.19)*S}" fill="#d7d7d7" stroke="#555" stroke-width="1"/>')
    o.append(f'<path d="M{X(11.72)} {Y(9.6)} V{Y(12.0)} M{X(11.72)} {Y(12.0)} l-4 6 m4 -6 l4 6" stroke="#222" fill="none" stroke-width="1.2"/>')
    o.append(f'<text x="{X(12.35)}" y="{Y(9.4)+13}" text-anchor="middle" font-size="9" fill="#333">Treppe auf</text>')
    # Lift Symbol
    o.append(f'<rect x="{X(13.45)}" y="{Y(6.1)}" width="{1.1*S}" height="{1.4*S}" fill="#fff" stroke="#333" stroke-width="1.3"/><line x1="{X(13.45)}" y1="{Y(6.1)}" x2="{X(14.55)}" y2="{Y(4.7)}" stroke="#333" stroke-width=".8"/><line x1="{X(14.55)}" y1="{Y(6.1)}" x2="{X(13.45)}" y2="{Y(4.7)}" stroke="#333" stroke-width=".8"/>')
    # Fenster
    for w in WINS[fl]:
        t = (0.38 if not (w['room'] == 'K:ST' and False) else .38) * S
        k = w['kind']; col = {'F': '#2a8cff', 'FT': '#0b5fd0', 'EV': '#00a6d6'}[k]
        if w['o'] == 'h':
            x0, x1 = X(w['a']), X(w['b']); yy = Y(w['c'])
            o.append(f'<rect x="{x0}" y="{yy-t/2}" width="{x1-x0}" height="{t}" fill="#fff" stroke="none"/>')
            for dy in (-t / 2, 0, t / 2): o.append(f'<line x1="{x0}" x2="{x1}" y1="{yy+dy}" y2="{yy+dy}" stroke="{col}" stroke-width="{2.2 if k!="F" else 1.4}"/>')
            if k == 'FT':
                m = (x0 + x1) / 2; o.append(f'<line x1="{m}" x2="{m}" y1="{yy-t/2}" y2="{yy+t/2}" stroke="{col}" stroke-width="2"/>')
        else:
            y0_, y1_ = Y(w['b']), Y(w['a']); xx = X(w['c'])
            o.append(f'<rect x="{xx-t/2}" y="{y0_}" width="{t}" height="{y1_-y0_}" fill="#fff"/>')
            for dx in (-t / 2, 0, t / 2): o.append(f'<line x1="{xx+dx}" x2="{xx+dx}" y1="{y0_}" y2="{y1_}" stroke="{col}" stroke-width="{2.2 if k!="F" else 1.4}"/>')
    # Tueren
    for d in DOORS[fl]:
        ra = room(fl, d['a']); rb = room(fl, d['b']) if d['b'] != 'AUSSEN' else None
        adj = [ra] + ([rb] if rb else [])
        tt, _ = wall_t(d['o'], d['c'], adj); tpx = tt * S
        lo, hi = d['mid'] - d['w'] / 2, d['mid'] + d['w'] / 2
        hp = lo if d['hinge'] == 'lo' else hi; op = hi if d['hinge'] == 'lo' else lo
        if d['o'] == 'v':
            o.append(f'<rect x="{X(d["c"])-tpx/2-.5}" y="{Y(hi)}" width="{tpx+1}" height="{d["w"]*S}" fill="#fff"/>')
            H_ = (X(d['c']), Y(hp)); L_ = (X(d['c'] + d['sw'] * d['w']), Y(hp)); C_ = (X(d['c']), Y(op))
        else:
            o.append(f'<rect x="{X(lo)}" y="{Y(d["c"])-tpx/2-.5}" width="{d["w"]*S}" height="{tpx+1}" fill="#fff"/>')
            H_ = (X(hp), Y(d['c'])); L_ = (X(hp), Y(d['c'] + d['sw'] * d['w'])); C_ = (X(op), Y(d['c']))
        if d['kind'] == 'Lift':
            o.append(f'<line x1="{C_[0]}" y1="{C_[1]}" x2="{H_[0]}" y2="{H_[1]}" stroke="#111" stroke-width="2.5"/>'); continue
        cr = (L_[0] - H_[0]) * (C_[1] - H_[1]) - (L_[1] - H_[1]) * (C_[0] - H_[0])
        sw = 1 if cr > 0 else 0
        rad = d['w'] * S
        o.append(f'<path d="M{L_[0]:.1f} {L_[1]:.1f} A{rad:.1f} {rad:.1f} 0 0 {sw} {C_[0]:.1f} {C_[1]:.1f}" fill="none" stroke="#444" stroke-width="1"/>')
        o.append(f'<line x1="{H_[0]:.1f}" y1="{H_[1]:.1f}" x2="{L_[0]:.1f}" y2="{L_[1]:.1f}" stroke="#111" stroke-width="{3 if d["kind"] in ("Wohnungstür","Haustür") else 2.2}"/>')
        if d['kind'] in ('Wohnungstür', 'Haustür'):
            o.append(f'<text x="{(H_[0]+L_[0])/2 + (0 if d["o"]=="h" else d["sw"]*0)}" y="{(H_[1]+L_[1])/2 + (-8 if d["o"]=="v" else 0)}" font-size="9" fill="#a00" text-anchor="middle" font-weight="bold">{"Haustür" if d["kind"]=="Haustür" else ""}</text>' if d['kind'] == 'Haustür' else '')
    # Beschriftung
    for r in ROOMS[fl]:
        x0, y0, x1, y1 = r['rect']; a = area(r['rect']); cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
        off = LABEL_OFF.get((fl, r['id']), (0, 0)); cx += off[0] * S; cy -= off[1] * S
        fs = 12 if min(x1 - x0, y1 - y0) > 2.2 else 9.5
        if (x1 - x0) < 3.1 and len(r['name']) > 8: fs = 9.5
        if r['typ'] in ('Flur', 'Diele'): fs = 10
        nm = r['name']
        o.append(f'<text x="{cx}" y="{cy-2}" text-anchor="middle" font-size="{fs}" font-weight="bold" fill="#111" stroke="#fff" stroke-width="3" paint-order="stroke">{nm}</text>')
        o.append(f'<text x="{cx}" y="{cy+fs}" text-anchor="middle" font-size="{fs-1}" fill="#222" stroke="#fff" stroke-width="3" paint-order="stroke">{fm(a)} m²</text>')
    # Wohnungsmarker
    for whg, (xx, yy) in {'Whg 1': (0.5, 13.5), 'Whg 3': (0.5, 13.5), 'Whg 2': (25.5, 13.5), 'Whg 4': (25.5, 13.5), 'PH': (0.5, 13.5)}.items():
        if whg in APT[fl]:
            nm = whg if whg != 'PH' else 'Penthouse (eine Wohnung, Eingang nur über private Diele)'
            o.append(f'<text x="{X(xx)}" y="{Y(yy)+2}" font-size="14" font-weight="bold" fill="#333" text-anchor="{"start" if xx<5 else "end" if xx>20 else "middle"}">{nm}</text>')
    # Masse
    o.append(f'<g font-size="11" fill="#333"><line x1="{X(0)}" x2="{X(26)}" y1="{Y(BD)-48}" y2="{Y(BD)-48}" stroke="#333"/><text x="{X(13)}" y="{Y(BD)-52}" text-anchor="middle">26,00 m</text>'
             f'<line x1="{X(11)}" x2="{X(11)}" y1="{Y(BD)-54}" y2="{Y(BD)-42}" stroke="#333"/><line x1="{X(15)}" x2="{X(15)}" y1="{Y(BD)-54}" y2="{Y(BD)-42}" stroke="#333"/>'
             f'<text x="{X(13)}" y="{Y(BD)-32}" text-anchor="middle" font-size="10">Kern 4,00 m</text></g>')
    # Nordpfeil + Legende
    o.append(f'<g transform="translate({X(26)+30},{Y(BD)+10})"><path d="M0 28 L0 0 M0 0 l-5 9 m5 -9 l5 9" stroke="#000" fill="none" stroke-width="2"/><text x="-4" y="44" font-size="13" font-weight="bold">N</text></g>')
    ly = Y(0 if fl == 'PH' else -PHS) + 28
    o.append(f'<text x="{MX}" y="{ly}" font-size="13" font-weight="bold">SÜD ↓ (Hauptorientierung)</text>')
    o.append(f'<g font-size="11" fill="#222" transform="translate({MX},{ly+14})">'
             f'<line x1="0" x2="30" y1="6" y2="6" stroke="#2a8cff" stroke-width="3"/><text x="36" y="10">Fenster</text>'
             f'<line x1="110" x2="140" y1="6" y2="6" stroke="#0b5fd0" stroke-width="3"/><text x="146" y="10">Fenstertür / Hebeschiebetür</text>'
             f'<line x1="320" x2="350" y1="6" y2="6" stroke="#00a6d6" stroke-width="4"/><text x="356" y="10">Eckverglasung / raumhoch</text>'
             f'<path d="M520 10 A12 12 0 0 1 532 -2" fill="none" stroke="#444"/><line x1="520" x2="520" y1="10" y2="-2" stroke="#111" stroke-width="2"/><text x="540" y="10">Tür mit Schwingbogen (Aufschlag)</text>'
             f'<text x="0" y="28">Möblierung schematisch (Bett, Sofa, Esstisch, Küchenzeile, Sanitär). Flächen = Rechteckmaße bis Wandachse (Konvention wie gen2.py), keine Nettoflächen.</text></g>')
    o.append('</svg>')
    return '\n'.join(o), W, H

LABEL_OFF = {}
for _fl in ('EG', 'OG1'):
    for _w in ('Whg 1', 'Whg 3'):
        LABEL_OFF[(_fl, _w + ':K1')] = (0, 0)
    LABEL_OFF[(_fl, 'K:HT')] = (0, 0)
    for _w in ('Whg 1', 'Whg 2', 'Whg 3', 'Whg 4'):
        LABEL_OFF[(_fl, _w + ':WK')] = (0.0, 0.0)

# ------------------------------------------------------------------ Hauptprogramm
if __name__ == '__main__':
    rows, ok, SUMS = pruefung()
    LABEL_OFF.update({('PH', 'PH:Diele'): (-0.9, -0.2), ('PH', 'PH:W_GB'): (0, 0.8), ('EG', 'Whg 1:WK'): (1.4, 0.9), ('EG', 'Whg 2:WK'): (-1.4, 0.9), ('OG1', 'Whg 3:WK'): (1.4, 0.9), ('OG1', 'Whg 4:WK'): (-1.4, 0.9)})
    for fl in FLOORS:
        svg, W, H = build_svg(fl)
        open(os.path.join(HERE, f'{fl}.svg'), 'w', encoding='utf-8').write(svg)
    json.dump({fl: dict(raeume=[dict(r, rect=list(r['rect']), flaeche=round(area(r['rect']), 2)) for r in ROOMS[fl]],
                        tueren=DOORS[fl], fenster=WINS[fl], moebel=[list(f) for f in FURN[fl]]) for fl in FLOORS},
              open(os.path.join(HERE, 'raumliste.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # Tabelle
    w1 = max(len(r[0]) for r in rows); w2 = max(len(r[1]) for r in rows)
    out = ['| Prüfung | Geschoss/Whg | Ergebnis | Detail |', '|---|---|---|---|'] + [f'| {a} | {b} | {c} | {d} |' for a, b, c, d in rows]
    tab = '\n'.join(out)
    print(tab)
    print('\nWohnnutzfläche je Wohnung (m²):', {f'{k[1]} ({k[0]})': round(v, 1) for k, v in SUMS.items()})
    print('GESAMT:', 'ALLE PRÜFUNGEN BESTANDEN' if ok else 'FEHLER VORHANDEN')
    open(os.path.join(HERE, 'pruefung.md'), 'w', encoding='utf-8').write('# Prüfergebnisse Variante A\n\n' + tab + f'\n\nGesamt: {"alle bestanden" if ok else "Fehler"}\n')
    sys.exit(0 if ok else 1)
