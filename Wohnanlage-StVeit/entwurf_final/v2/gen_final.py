#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Variante A "Zentralkern optimiert" - FINAL v2 (Mehrparteienhaus St. Veit an der Glan).
v2: Hoehensystem 3,10 m, Kern schallentkoppelt (Eltern/Kind/Gast grenzen nicht an Lift/Technik/Schacht), Terrasse PH/Balkone OG1 festgelegt, Nebengebaeude+Lageplan.
v1 liegt unter v1/.
Koordinaten in m: x West->Ost, y Sued->Nord, y=0 Suedfassade (Raumkanten = Achslage, Konvention wie gen2.py / entwurf_A).
Aufruf: python3 gen_final.py   -> schreibt EG/OG1/PH .svg, raumliste.json, ../lageplan/lageplan.json, pruefung.md und gibt die Pruefung aus.
(Lageplan SVG: python3 ../lageplan/gen_lageplan.py; PNG: node render.js bzw. ../lageplan/render.js)
(PNG: node render.js)
Aenderungen gegenueber entwurf_A: siehe BESCHREIBUNG.md.
"""
import json, math, os, sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
BW, BD, PHS = 26.0, 13.0, 2.2
POCKET = 2.5                    # Tiefe der an die Wohnungen abgegebenen Kern-Taschen (Sued) in EG/OG1
EPS = 1e-6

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

# ------------------------------------------------------------------ Wohnung (lokal "West", x 0..11 + Tasche 11..13)
def apt_south_EG():
    """v2 Suedband (y 0-6,5): Wohnkueche (West, Giebel+Sued), Eltern (Mitte, Sued), Bad Eltern + Dusche/WC (Sued-Tasche), Ankleide an der Kernwand.
    Ankleide (Abstell) und Bad/Dusche puffern die Kernwand x=11: Technik/Schacht/Lift grenzen NICHT an Schlafraeume."""
    rooms = [('WK', 'Wohnküche', 'WK', (0, 0, 5.5, 6.5)),
             ('EL', 'Eltern', 'Schlaf', (5.5, 0, 9, 6.5)),
             ('BE', 'Bad Eltern', 'Bad', (9, 0, 11, 2.5)),
             ('DW', 'Dusche/WC', 'Bad', (11, 0, 13, 2.5)),
             ('AK', 'Ankleide', 'Abstell', (9, 2.5, 11, 6.5))]
    doors = [dict(a='@WK', b='@FL', o='h', c=6.5, mid=4.6, w=0.9, hinge='hi', sw=-1),
             dict(a='@EL', b='@FL', o='h', c=6.5, mid=7.25, w=0.9, hinge='lo', sw=-1),
             dict(a='@EL', b='@BE', o='v', c=9, mid=1.85, w=0.8, hinge='hi', sw=1),
             dict(a='@BE', b='@DW', o='v', c=11, mid=1.25, w=0.8, hinge='lo', sw=1),
             dict(a='@EL', b='@AK', o='v', c=9, mid=4.5, w=0.9, hinge='lo', sw=1)]
    wins = [dict(room='@WK', o='h', c=0, a=0.4, b=3.0, kind='EV'),
            dict(room='@WK', o='h', c=0, a=3.5, b=5.1, kind='FT'),
            dict(room='@WK', o='v', c=0, a=0.4, b=5.9, kind='EV'),
            dict(room='@EL', o='h', c=0, a=6.1, b=8.5, kind='F'),
            dict(room='@BE', o='h', c=0, a=9.4, b=10.6, kind='F'),
            dict(room='@DW', o='h', c=0, a=11.5, b=12.5, kind='F')]
    furn = [('Küche', 0.3, 5.85, 3.7, 6.42, '@WK'), ('Insel', 0.9, 3.9, 3.1, 4.7, '@WK'),
            ('Sofa', 0.5, 1.3, 3.1, 2.2, '@WK'), ('Couchtisch', 1.1, 0.45, 2.5, 0.95, '@WK'),
            ('Esstisch', 3.9, 1.3, 4.9, 3.7, '@WK'),
            ('Bett', 6.4, 2.2, 8.4, 4.0, '@EL'), ('Schrank', 5.62, 2.9, 6.22, 5.3, '@EL'),
            ('Kommode', 7.7, 5.7, 8.9, 6.3, '@EL'),
            ('Wanne', 9.2, 0.1, 10.9, 0.85, '@BE'), ('Waschtisch', 10.1, 1.75, 10.8, 2.35, '@BE'),
            ('Dusche', 12.0, 0.1, 12.88, 1.0, '@DW'), ('Waschtisch', 12.35, 1.5, 12.85, 2.3, '@DW'), ('WC', 11.25, 1.85, 11.85, 2.35, '@DW'),
            ('Regal', 10.35, 3.0, 10.85, 6.0, '@AK'), ('Regal', 9.2, 5.2, 9.7, 6.1, '@AK')]
    return rooms, doors, wins, furn

def apt_south_PH_east(y0=PHS):
    """PH Ost (lokal vom Giebel u=0): Eltern SO-Ecke (Sued + Giebel), Bad Eltern, Kind 2."""
    rooms = [('EL', 'Eltern', 'Schlaf', (0, y0, 4.5, 6.5)), ('BE', 'Bad Eltern', 'Bad', (4.5, y0, 7.5, 6.5)),
             ('K3', 'Ankleide', 'Abstell', (7.5, y0, 11, 6.5))]
    doors = [dict(a='@EL', b='@FL', o='h', c=6.5, mid=4.0, w=0.9, hinge='lo', sw=-1),
             dict(a='@EL', b='@BE', o='v', c=4.5, mid=5.6, w=0.8, hinge='hi', sw=1),
             dict(a='@K3', b='@FL', o='h', c=6.5, mid=9.6, w=0.9, hinge='hi', sw=-1)]
    wins = [dict(room='@EL', o='h', c=y0, a=0.8, b=3.6, kind='F'), dict(room='@EL', o='v', c=0, a=3.0, b=5.8, kind='F'),
            dict(room='@BE', o='h', c=y0, a=5.3, b=6.7, kind='F'), dict(room='@K3', o='h', c=y0, a=8.2, b=10.3, kind='F')]
    furn = [('Bett', 0.3, 3.0, 2.3, 4.8, '@EL'), ('Schrank', 3.8, 2.6, 4.4, 4.2, '@EL'), ('Kommode', 0.5, 5.5, 1.9, 6.1, '@EL'),
            ('Wanne', 5.0, 2.5, 6.8, 3.25, '@BE'), ('Dusche', 6.5, 3.5, 7.4, 4.4, '@BE'),
            ('Waschtisch', 5.0, 3.6, 5.5, 4.7, '@BE'), ('WC', 6.8, 5.5, 7.4, 6.05, '@BE'),
            ('Regal', 7.65, 2.6, 8.25, 6.0, '@K3'), ('Regal', 10.35, 2.6, 10.9, 5.0, '@K3')]
    return rooms, doors, wins, furn

def apt_north(k2name):
    """v2 Nordband (y 6.5-13) - identisch fuer Whg 1-4 und PH Ost: Kind 1 (NW/Giebel), Flur, Bad 2, HWR, Abstell, Kind 2/Gast.
    Tragende Innenwand x = 5,5 (Bad 2 | HWR)."""
    rooms = [('FL', 'Flur', 'Flur', (3.5, 6.5, 11, 7.8)),
             ('K1', 'Kind 1', 'Kind', (0, 6.5, 3.5, 13)),
             ('B2', 'Bad 2', 'Bad', (3.5, 7.8, 5.5, 13)),
             ('HW', 'HWR', 'HWR', (5.5, 7.8, 6.8, 13)),
             ('AB', 'Abstell', 'Abstell', (6.8, 7.8, 8.0, 13)),
             ('K2', k2name, 'Kind' if k2name.startswith('Kind') else 'Schlaf', (8.0, 7.8, 11, 13))]
    doors = [dict(a='@FL', b='@K1', o='v', c=3.5, mid=7.15, w=0.9, hinge='lo', sw=-1),
             dict(a='@B2', b='@FL', o='h', c=7.8, mid=4.5, w=0.8, hinge='lo', sw=1),
             dict(a='@HW', b='@FL', o='h', c=7.8, mid=6.15, w=0.9, hinge='lo', sw=1),
             dict(a='@AB', b='@FL', o='h', c=7.8, mid=7.4, w=0.9, hinge='hi', sw=1),
             dict(a='@K2', b='@FL', o='h', c=7.8, mid=9.6, w=0.9, hinge='hi', sw=1)]
    wins = [dict(room='@K1', o='v', c=0, a=8.5, b=11.5, kind='F'), dict(room='@K1', o='h', c=13, a=0.7, b=3.0, kind='F'),
            dict(room='@B2', o='h', c=13, a=4.0, b=5.0, kind='F'), dict(room='@K2', o='h', c=13, a=8.4, b=10.6, kind='F')]
    furn = [('Bett', 0.4, 10.9, 1.3, 12.9, '@K1'), ('Schreibtisch', 1.7, 12.3, 3.1, 12.9, '@K1'), ('Schrank', 2.85, 8.3, 3.4, 10.5, '@K1'),
            ('Waschtisch', 4.85, 8.9, 5.4, 9.7, '@B2'), ('WC', 4.8, 10.1, 5.4, 10.7, '@B2'),
            ('Wanne', 3.6, 9.6, 4.35, 11.3, '@B2'), ('Dusche', 3.6, 11.9, 4.5, 12.8, '@B2'),
            ('Waschmaschine', 5.65, 11.9, 6.25, 12.5, '@HW'), ('Trockner', 5.65, 11.25, 6.25, 11.85, '@HW'), ('Regal', 6.4, 8.9, 6.7, 11.0, '@HW'),
            ('Regal', 7.4, 9.0, 7.95, 12.8, '@AB'),
            ('Bett', 9.9, 10.4, 10.8, 12.4, '@K2'), ('Schreibtisch', 8.2, 12.3, 9.5, 12.9, '@K2'), ('Schrank', 8.15, 8.3, 8.75, 10.3, '@K2')]
    return rooms, doors, wins, furn

def res(s, pre):
    return pre + s[1:] if isinstance(s, str) and s.startswith('@') else s

def add_apt(fl, whg, pre, mirror, south, north):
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

# ------------------------------------------------------------------ Kern
def core_floor(fl):
    P = POCKET
    if fl != 'PH':
        R(fl, 'K:ST', 'Stiegenhaus', 'Stiegenhaus', (11, 6.5, 15, 13), 'core')
        R(fl, 'K:LI', 'Lift', 'Lift', (13, 4, 15, 6.5), 'core')
        R(fl, 'K:TE', 'Technik', 'Technik', (11, P, 13, 6.5), 'core')
        R(fl, 'K:SC', 'Schacht', 'Schacht', (13, P, 15, 4), 'core')
        DOORS[fl] += [dict(a='K:LI', b='K:ST', o='h', c=6.5, mid=14.2, w=1.0, hinge='lo', sw=1, kind='Lift'),
                      dict(a='K:TE', b='K:ST', o='h', c=6.5, mid=12.0, w=0.9, hinge='lo', sw=1),
                      dict(a='K:TE', b='K:SC', o='v', c=13, mid=3.25, w=0.9, hinge='lo', sw=-1)]
    else:
        R(fl, 'K:ST', 'Stiegenhaus', 'Stiegenhaus', (11, 8, 15, 13), 'core')
        R(fl, 'K:LI', 'Lift', 'Lift', (13, 4, 15, 6.5), 'core')
    WINS[fl].append(dict(room='K:ST', o='h', c=13, a=11.4, b=13.3, kind='F'))

for fl, (wn, en) in {'EG': ('Whg 1', 'Whg 2'), 'OG1': ('Whg 3', 'Whg 4')}.items():
    core_floor(fl)
    for whg, mir in ((wn, False), (en, True)):
        add_apt(fl, whg, whg + ':', mir, apt_south_EG(), apt_north('Kind 2'))
        DOORS[fl].append(dict(a='K:ST', b=whg + ':FL', o='v', c=15 if mir else 11, mid=7.15, w=1.0, hinge='lo',
                              sw=1 if mir else -1, kind='Wohnungstür'))
    if fl == 'EG':
        DOORS[fl].append(dict(a='K:ST', b='AUSSEN', o='h', c=13, mid=14.3, w=1.2, hinge='hi', sw=-1, kind='Haustür'))

# ------------------------------------------------------------------ Penthouse
core_floor('PH')
R('PH', 'K:TE', 'Technik PH', 'Technik', (11, PHS, 13, 6.5), 'core')
R('PH', 'K:SC', 'Schacht', 'Schacht', (13, PHS, 15, 4), 'core')
R('PH', 'PH:Diele', 'Diele (privat)', 'Diele', (11, 6.5, 15, 8), 'PH')
# West: Wohnen (Sued) / Kueche-Essen (Nord) durch tragende Wand y=6.5 mit Oeffnung getrennt; Arbeiten, Gaestebad, Bibliothek wie Entwurf A
R('PH', 'PH:W_WO', 'Wohnen / Essen', 'WK', (0, PHS, 11, 6.5), 'PH')
R('PH', 'PH:W_KU', 'Küche', 'WK', (0, 6.5, 11, 9), 'PH')
R('PH', 'PH:W_AR', 'Arbeiten', 'Arbeiten', (0, 9, 5.5, 13), 'PH')
R('PH', 'PH:W_GB', 'Gästebad', 'Bad', (5.5, 9, 8, 13), 'PH')
R('PH', 'PH:W_BI', 'Bibliothek', 'Aufenthalt', (8, 9, 11, 13), 'PH')
DOORS['PH'] += [
    dict(a='K:ST', b='PH:Diele', o='h', c=8, mid=12.5, w=1.0, hinge='lo', sw=-1, kind='Wohnungstür'),
    dict(a='K:LI', b='PH:Diele', o='h', c=6.5, mid=14.2, w=1.0, hinge='lo', sw=1, kind='Lift'),
    dict(a='K:TE', b='PH:Diele', o='h', c=6.5, mid=12.0, w=0.9, hinge='lo', sw=-1),
    dict(a='PH:Diele', b='PH:W_KU', o='v', c=11, mid=7.15, w=1.0, hinge='lo', sw=-1),
    dict(a='PH:Diele', b='PH:E_FL', o='v', c=15, mid=7.15, w=1.0, hinge='lo', sw=1),
    dict(a='PH:W_WO', b='PH:W_KU', o='h', c=6.5, mid=4.2, w=2.4, hinge='lo', sw=1, kind='Öffnung'),
    dict(a='PH:W_KU', b='PH:W_AR', o='h', c=9, mid=3.8, w=0.9, hinge='lo', sw=1),
    dict(a='PH:W_KU', b='PH:W_GB', o='h', c=9, mid=6.75, w=0.9, hinge='lo', sw=1),
    dict(a='PH:W_KU', b='PH:W_BI', o='h', c=9, mid=9.8, w=0.9, hinge='hi', sw=1)]
WINS['PH'] += [
    dict(room='PH:W_WO', o='h', c=PHS, a=0.4, b=1.8, kind='EV'), dict(room='PH:W_WO', o='h', c=PHS, a=2.2, b=7.8, kind='FT'),
    dict(room='PH:W_WO', o='h', c=PHS, a=8.2, b=10.4, kind='F'), dict(room='PH:W_WO', o='v', c=0, a=2.6, b=6.3, kind='EV'),
    dict(room='PH:W_KU', o='v', c=0, a=6.8, b=8.8, kind='EV'),
    dict(room='PH:W_AR', o='h', c=13, a=0.8, b=4.2, kind='F'), dict(room='PH:W_AR', o='v', c=0, a=9.8, b=12.2, kind='F'),
    dict(room='PH:W_GB', o='h', c=13, a=6.0, b=7.4, kind='F'), dict(room='PH:W_BI', o='h', c=13, a=8.4, b=10.6, kind='F')]
FURN['PH'] += [('Sofa', 0.8, 3.0, 3.5, 3.9, 'PH:W_WO'), ('Sofa', 0.8, 4.2, 1.7, 5.7, 'PH:W_WO'),
               ('Couchtisch', 1.9, 4.4, 3.2, 5.0, 'PH:W_WO'), ('Esstisch', 6.9, 3.2, 9.3, 4.3, 'PH:W_WO'),
               ('Küche', 0.4, 8.35, 3.2, 8.95, 'PH:W_KU'), ('Küche', 7.0, 8.35, 9.2, 8.95, 'PH:W_KU'), ('Insel', 3.9, 7.3, 6.5, 8.0, 'PH:W_KU'),
               ('Schreibtisch', 0.6, 12.3, 2.6, 12.9, 'PH:W_AR'), ('Regal', 0.25, 9.3, 0.8, 11.6, 'PH:W_AR'),
               ('Dusche', 6.9, 11.9, 7.8, 12.85, 'PH:W_GB'), ('Waschtisch', 5.7, 10.6, 6.2, 11.8, 'PH:W_GB'),
               ('WC', 5.7, 12.3, 6.3, 12.85, 'PH:W_GB'),
               ('Regal', 8.15, 9.3, 8.7, 12.7, 'PH:W_BI'), ('Sessel', 9.5, 11.6, 10.4, 12.5, 'PH:W_BI')]
COLS['PH'].append((7.5, 6.5))        # Stahlstuetze im Oeffnungsbereich? nein: nur Hinweis, siehe unten
COLS['PH'] = []
add_apt('PH', 'PH', 'PH:E_', True, apt_south_PH_east(), apt_north('Gast'))

for _f in DOORS:
    for _d in DOORS[_f]: _d.setdefault('kind', 'Tür')
FLOORS = ['EG', 'OG1', 'PH']
APT = {'EG': ['Whg 1', 'Whg 2'], 'OG1': ['Whg 3', 'Whg 4'], 'PH': ['PH']}
WIN_DEF = {'F': (0.90, 1.50), 'FT': (0.0, 2.20), 'EV': (0.0, 2.40)}     # (Bruestung, Hoehe) - Annahme
AUFENTH = ('WK', 'Schlaf', 'Kind', 'Arbeiten', 'Aufenthalt')
OPEN_MIN = 0.12
TECH = ('Technik', 'Schacht', 'Lift')
SCHALL_OK = ('Bad', 'HWR', 'Abstell', 'Flur', 'Diele', 'Stiegenhaus')
A_WNF = {'Whg': 143.0, 'PH': 243.6}                      # Entwurf A (Referenz fuer +-5 %)
TYP_OUT = {'WK': 'Wohnen', 'Arbeiten': 'Wohnen', 'Aufenthalt': 'Wohnen', 'Schlaf': 'Schlafen', 'Kind': 'Schlafen',
           'Bad': 'Bad', 'Flur': 'Flur', 'Diele': 'Flur', 'Abstell': 'Abstell', 'HWR': 'Abstell',
           'Technik': 'Technik', 'Schacht': 'Technik', 'Stiegenhaus': 'Kern', 'Lift': 'Kern'}

# ------------------------------------------------------------------ v2: Hoehensystem, Terrasse, Balkone, Nebengebaeude (alle Werte Entwurfsannahmen)
GH, AUF, AUF_EG, DECKE, PUTZ = 3.10, 0.20, 0.16, 0.28, 0.01
OKFF = {'EG': 0.0, 'OG1': GH, 'PH': 2 * GH}
OKRD = {'EG': -AUF_EG, 'OG1': GH - AUF, 'PH': 2 * GH - AUF}                       # OK Rohdecke / Bodenplatte-Rohbau
UKD = {fl: round(OKFF[fl] + GH - AUF - DECKE, 3) for fl in OKFF}                  # UK Rohdecke ueber dem Geschoss
LICHT = {fl: round(UKD[fl] - PUTZ - OKFF[fl], 3) for fl in OKFF}                  # lichte Raumhoehe
DACH_OKRD, DACH_AUFBAU, ATTIKA_H = 2 * GH + GH - AUF, 0.348, 0.50
LIFTGRUBE = -1.50

def u_wert(layers, rsi=0.10, rse=0.04):
    """EN ISO 6946: R = Rsi + Summe d/lambda (nur Schichten mit lambda) + Rse."""
    r = rsi + rse + sum(d / lam for _, d, lam in layers if lam)
    return r, 1 / r

# Terrasse Penthouse (Dach ueber 1.OG, Warmdach, Plattenbelag auf Stelzlagern), aussen -> innen: (Name, d [m], lambda)
def terrasse_layers(pir_d):
    return [('Feinsteinzeugplatte', 0.020, 1.3), ('Stelzlager niedrig, Luftschicht, hoehenverstellbar (nicht angerechnet)', 0.020, None),
            ('Schutz-/Drainagematte (nicht angerechnet)', 0.005, None), ('Abdichtung Bitumen 2-lagig', 0.008, 0.17),
            (f'Gefaelledaemmung PIR lambda 0,022 (Annahme Herstellerwert), d = {fm(pir_d*100,0)} cm', pir_d, 0.022),
            ('Dampfsperre Bitumen', 0.005, 0.17), ('Stahlbeton Rohdecke', DECKE, 2.5), ('Deckenputz', 0.01, 0.7)]
PIR_MIN, PIR_MAX = 0.110, 0.154                    # 2 % Gefaelle ueber 2,2 m Terrassentiefe = 4,4 cm
PIR_MEAN = (PIR_MIN + PIR_MAX) / 2
T_AUFBAU = 0.020 + 0.020 + 0.005 + 0.008 + PIR_MIN + 0.005                       # Belag-OK ueber Rohdecke am Hochpunkt (Tuer)
T_BELAG_OK = round(OKRD['PH'] + T_AUFBAU, 3)
T_U_MEAN = u_wert(terrasse_layers(PIR_MEAN))[1]
T_U_MIN = u_wert(terrasse_layers(PIR_MIN))[1]
T_U_MIN_L023 = u_wert([(n, d, (0.023 if lam == 0.022 else lam)) for n, d, lam in terrasse_layers(PIR_MIN)])[1]

BALKON = dict(kragplatte_cm=20, thermisch_getrennt=True, isokorb_typ='K (Annahme, Hersteller offen)', tiefe_m=2.2, breite_m=11.0,
              rohdecke_ok_m=round(OKRD['OG1'], 3), belag_aufbau_m=0.17, belag_ok_m=round(OKFF['OG1'] - 0.03, 3), gelaender_m=1.00)

# Grundstueck 50 x 40 m, Haus 26 x 13 bei x = 12, y = 8 (gen2.py). Annahme: oeffentlicher Weg an der Ostgrenze (Nord-Sued), x = 50-54.
PLOT = (0.0, 0.0, 50.0, 40.0); HX, HY = 12.0, 8.0
HAUS_ABS = (HX, HY, HX + BW, HY + BD)
G_W, G_D, MR_D = 2.8, 5.4, 2.2                       # Garagenplatz-Breite/-Tiefe, Tiefe Muell-/Fahrradraum
GAR_X1 = 47.0                                        # Annahme Garagenabstand zur Ostgrenze 3 m (Haus 5 m); zu pruefen
GARAGE = (GAR_X1 - 2 * G_W, 13.0 - G_D, GAR_X1, 13.0)                           # 2 Plaetze, Tore Nord
MUELL = (GAR_X1 - 2 * G_W, 13.0 - G_D - MR_D, GAR_X1, 13.0 - G_D)               # Muell-/Fahrradraum, Tuer West
NEBEN_GESCHLOSSEN = round(area(GARAGE) + area(MUELL), 2)
CARPORT = (34.5, 24.0, 39.5, 34.0)
ZUFAHRT = (45.0, 14.0, 50.0, 18.0)
VORPLATZ = (39.5, 13.0, 50.0, 22.0)
FAHRGASSE = (39.5, 22.0, 45.0, 39.0)
STELLPL = ([('SP-G1', 'Garage', (GARAGE[0], GARAGE[1], GARAGE[0] + G_W, GARAGE[3])), ('SP-G2', 'Garage', (GARAGE[0] + G_W, GARAGE[1], GARAGE[2], GARAGE[3]))] +
           [(f'SP-C{i+1}', 'Carport (offen)', (CARPORT[0], CARPORT[1] + 2.5 * i, CARPORT[2], CARPORT[1] + 2.5 * (i + 1))) for i in range(4)] +
           [(f'SP-V{i+1}', 'offen', (45.0, 24.0 + 2.5 * i, 50.0, 24.0 + 2.5 * (i + 1))) for i in range(6)])
HAUSTUER_ABS = (HX + 14.3, HY + BD)
FUSSWEG = [('FW-1 Haustür Nord', (25.55, 21.0, 27.05, 22.0)), ('FW-2 Hauptweg zum Weg (Tor Ostgrenze)', (25.55, 22.0, 50.0, 23.5)),
           ('FW-3 entlang Ostfassade zum Müll-/Fahrradraum', (38.2, 6.1, 39.4, 22.0)), ('FW-4 Zugang Müll-/Fahrradraum', (39.4, 6.1, 41.4, 7.3))]
WEG = (50.0, 0.0, 54.0, 40.0)
ABST_HAUS, ABST_GARAGE = 5.0, 3.0

# ------------------------------------------------------------------ Geometrie
def room(fl, rid): return next((r for r in ROOMS[fl] if r['id'] == rid), None)
def ymin(fl): return PHS if fl == 'PH' else 0.0

def shared_edge(r1, r2):
    a, b = r1['rect'], r2['rect']
    if abs(a[2] - b[0]) < EPS or abs(a[0] - b[2]) < EPS:
        c = a[2] if abs(a[2] - b[0]) < EPS else a[0]
        lo, hi = max(a[1], b[1]), min(a[3], b[3])
        if hi - lo > EPS: return ('v', c, lo, hi)
    if abs(a[3] - b[1]) < EPS or abs(a[1] - b[3]) < EPS:
        c = a[3] if abs(a[3] - b[1]) < EPS else a[1]
        lo, hi = max(a[0], b[0]), min(a[2], b[2])
        if hi - lo > EPS: return ('h', c, lo, hi)
    return None

def wall_t(o, c, adj):
    """(Dicke m, Typ-ID laut wandtypen.md, tragend). AW 38 / WTW/KW 25 / TIW 20 (tragend, v2: x = 5,5 / 20,5 und y = 6,5), NIW 11,5 (nichttragend)."""
    if len(adj) < 2: return 0.38, 'AW', True
    core = any(r['whg'] == 'core' for r in adj)
    if o == 'v' and (abs(c - 11) < EPS or abs(c - 15) < EPS): return 0.25, 'WTW/KW', True
    if core:
        if (o == 'h' and any(abs(c - v) < EPS for v in (POCKET, 4.0, 6.5))) or (o == 'v' and abs(c - 13) < EPS):
            return 0.25, 'WTW/KW', True              # Kernquerwaende, Liftschacht
        return 0.115, 'NIW', False                   # z. B. Diele|Stiegenhaus im PH (leichte Wand)
    if o == 'v' and abs(c - 13) < EPS: return 0.25, 'WTW/KW', True        # Wohnungstrennwand zwischen den Taschen-Baedern
    if o == 'v' and (abs(c - 5.5) < EPS or abs(c - 20.5) < EPS): return 0.20, 'TIW', True
    if o == 'h' and abs(c - 6.5) < EPS: return 0.20, 'TIW', True          # laengsgerichtete tragende Achse y = 6,5
    return 0.115, 'NIW', False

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
            adj = [r for lo, hi, r in L if lo - EPS <= p and hi + EPS >= q]
            if adj:
                t, typ, tr = wall_t(o, c, adj)
                vs = any(r['typ'] in TECH for r in adj) and any(r['typ'] == 'WK' for r in adj)
                segs.append(dict(o=o, c=c, a=p, b=q, t=t, typ=typ, tragend=tr, vs=vs, adj=[r['id'] for r in adj]))
    return segs

def merged_walls(fl):
    segs = sorted(wall_segments(fl), key=lambda s: (s['o'], s['c'], s['typ'], s['vs'], s['a']))
    out = []
    for s in segs:
        if out and out[-1]['o'] == s['o'] and abs(out[-1]['c'] - s['c']) < EPS and out[-1]['typ'] == s['typ'] and out[-1]['vs'] == s['vs'] and abs(out[-1]['b'] - s['a']) < EPS:
            out[-1]['b'] = s['b']
        else:
            out.append(dict(o=s['o'], c=s['c'], a=s['a'], b=s['b'], t=s['t'], typ=s['typ'], tragend=s['tragend'], vs=s['vs']))
    return out

def intervals_union(iv):
    iv = sorted(iv); out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 1e-6: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out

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
              if min(a['rect'][2], b['rect'][2]) - max(a['rect'][0], b['rect'][0]) > EPS and
              min(a['rect'][3], b['rect'][3]) - max(a['rect'][1], b['rect'][1]) > EPS]
        add('Geometrie: Räume lückenlos/überlappungsfrei', fl, abs(tot - foot) < 1e-6 and not ov,
            f'Summe Räume {fm(tot,2)} m² = BGF {fm(foot,2)} m²' + (f'; Überlappung {ov}' if ov else ''))
        bad = []
        for d in DOORS[fl]:
            ra = room(fl, d['a']); rb = room(fl, d['b']) if d['b'] != 'AUSSEN' else None
            lo, hi = d['mid'] - d['w'] / 2, d['mid'] + d['w'] / 2
            if rb is None:
                x0, y0, x1, y1 = ra['rect']; okd = d['o'] == 'h' and abs(d['c'] - y1) < EPS and x0 <= lo and hi <= x1
            else:
                e = shared_edge(ra, rb); okd = e and e[0] == d['o'] and abs(e[1] - d['c']) < EPS and e[2] - EPS <= lo and hi <= e[3] + EPS
            if not okd: bad.append((d['a'], d['b']))
        add('Türen/Öffnungen liegen auf gemeinsamer Wand', fl, not bad, f'{len(DOORS[fl])} Türen/Öffnungen' + (f'; Fehler {bad}' if bad else ''))
        wid = []
        for d in DOORS[fl]:
            if d['kind'] == 'Öffnung': continue
            ra = room(fl, d['a']); rb = room(fl, d['b']) if d['b'] != 'AUSSEN' else None
            bath = ra['typ'] == 'Bad' or (rb is not None and rb['typ'] == 'Bad')
            if d['w'] < (0.8 if bath else 0.9) - 1e-9: wid.append((d['a'], d['b'], d['w']))
        add('Türbreiten ≥ 0,90 m (Bad ≥ 0,80 m)', fl, not wid,
            f'min. {fm(min(d["w"] for d in DOORS[fl] if d["kind"] != "Öffnung"),2)} m' + (f'; zu schmal {wid}' if wid else ''))
        wbad = []
        for w in WINS[fl]:
            r = room(fl, w['room']); x0, y0, x1, y1 = r['rect']
            if w['o'] == 'h': oke = (abs(w['c'] - y1) < EPS and abs(y1 - BD) < EPS) or (abs(w['c'] - y0) < EPS and abs(y0 - ymin(fl)) < EPS); rng = (x0, x1)
            else: oke = (abs(w['c'] - x0) < EPS and x0 < EPS) or (abs(w['c'] - x1) < EPS and abs(x1 - BW) < EPS); rng = (y0, y1)
            if not (oke and rng[0] - EPS <= w['a'] and w['b'] <= rng[1] + EPS): wbad.append(w['room'])
        add('Fenster liegen in der Außenwand ihres Raums', fl, not wbad, f'{len(WINS[fl])} Fenster' + (f'; Fehler {wbad}' if wbad else ''))
        for whg in APT[fl]:
            rs = [r for r in Rs if r['whg'] == whg]
            ids = {r['id'] for r in rs}
            wnf = sum(area(r['rect']) for r in rs)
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
            lab = f'{whg} ({fl})'
            add('Genau eine Wohnungstür zum Stiegenhaus', lab, len(nweb) == 1 and len(targets) == 1,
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
            add('BFS: alle Räume ab Wohnungstür erreichbar', lab, seen == ids, f'{len(seen)}/{len(ids)} Räume' + ('' if seen == ids else f'; fehlt {ids - seen}'))
            typ = {r['id']: r['typ'] for r in rs}
            sens = {i for i in ids if typ[i] in AUFENTH}
            dg = []
            for i in ids:
                if typ[i] in ('Flur', 'Diele', 'WK') or i == start: continue
                if (sens - {i}) - reach(i): dg.append(room(fl, i)['name'])
            add('Keine Durchgangszimmer (außer Wohnküche)', lab, not dg, 'keine' if not dg else f'Durchgang: {dg}')
            sl = {i for i in ids if typ[i] in ('Schlaf', 'Kind')}
            wk = [i for i in ids if typ[i] == 'WK']
            nowk = all((sl - reach(w)) == set() for w in wk) if sl else True
            nob = all(not (sl - reach(i)) for i in ids if typ[i] == 'Bad')
            add('Schlafräume ohne Wohnküche/Bad erreichbar', lab, nowk and nob, 'alle Schlaf-/Kinderzimmer direkt vom Flur/Diele')
            miss = []; lich = []
            for r in rs:
                if r['typ'] in AUFENTH:
                    ws = [w for w in WINS[fl] if w['room'] == r['id']]
                    g = sum((w['b'] - w['a']) * WIN_DEF[w['kind']][1] for w in ws); q = g / area(r['rect'])
                    lich.append((r['name'], q))
                    if not ws or q < OPEN_MIN: miss.append((r['name'], fm(q * 100, 0) + ' %'))
            add('Aufenthaltsräume: Fenster in Außenwand (≥ 12 % Rohbauöffnung)', lab, not miss,
                'min. ' + fm(min(q for n, q in lich) * 100, 0) + ' % (' + min(lich, key=lambda t: t[1])[0] + ')' + (f'; zu klein: {miss}' if miss else ''))
            wkA = sum(area(r['rect']) for r in rs if r['typ'] == 'WK')
            fl_bad = [(r['name'], fm(area(r['rect']))) for r in rs if r['typ'] in ('Schlaf', 'Kind') and area(r['rect']) < 10]
            kinds = sorted(area(r['rect']) for r in rs if r['typ'] in ('Kind', 'Schlaf'))
            add('Mindestflächen Schlaf/Kind ≥ 10, Wohnküche ≥ 30 m²', lab, not fl_bad and wkA >= 30,
                f'Wohnküche(n) {fm(wkA)}; Schlaf/Kind min. {fm(kinds[0])} m²')
            fluA = sum(area(r['rect']) for r in rs if r['typ'] in ('Flur', 'Diele'))
            add('Flur+Diele ≤ 8 % der Wohnungsfläche', lab, fluA / wnf <= 0.08, f'{fm(fluA)} m² = {fm(fluA / wnf * 100)} %')
            ref = A_WNF['PH' if fl == 'PH' else 'Whg']
            add('Wohnnutzfläche ±5 % gegenüber Entwurf A', lab, ref * 0.95 <= wnf <= ref * 1.05,
                f'{fm(wnf)} m² (A: {fm(ref)}; Band {fm(ref*.95)}–{fm(ref*1.05)}; {fm((wnf/ref-1)*100)} %)')
            sums[(fl, whg)] = wnf
            # NEU: Abstellraum, Eltern-Fenster, Bad 2/HWR
            ab = [r for r in rs if r['typ'] == 'Abstell' and area(r['rect']) >= 3.0 and r['id'] in seen]
            add('Eigener Abstellraum ≥ 3 m² (innen, von Flur erreichbar)', lab, len(ab) >= 1,
                ', '.join(f'{r["name"]} {fm(area(r["rect"]))} m²' for r in ab) or 'fehlt')
            el = [r for r in rs if r['name'] == 'Eltern']
            ew = []
            for r in el:
                for w in WINS[fl]:
                    if w['room'] != r['id']: continue
                    if (w['o'] == 'h' and abs(w['c'] - ymin(fl)) < EPS) or (w['o'] == 'v' and (abs(w['c']) < EPS or abs(w['c'] - BW) < EPS)):
                        ew.append('Süd' if w['o'] == 'h' else ('West-Giebel' if w['c'] < 1 else 'Ost-Giebel'))
            add('Eltern-Schlafzimmer mit Süd- oder Giebelfenster', lab, len(set(ew)) >= 1, 'Fenster: ' + ', '.join(sorted(set(ew))))
            b2 = [r for r in rs if r['name'] == 'Bad 2']; hw = [r for r in rs if r['typ'] == 'HWR']
            add('Bad 2 vergrößert (> 6 m²) und HWR als eigener Raum', lab, b2 and hw and area(b2[0]['rect']) > 6,
                f'Bad 2 {fm(area(b2[0]["rect"]))} m² (A: 6,0 inkl. HWR); HWR {fm(area(hw[0]["rect"]))} m²')
            # Moebel
            fu = [f for f in FURN[fl] if f[5] in ids]; mb = []
            for i, f in enumerate(fu):
                rr = room(fl, f[5])['rect']
                if f[1] < rr[0] - 0.02 or f[3] > rr[2] + 0.02 or f[2] < rr[1] - 0.02 or f[4] > rr[3] + 0.02: mb.append(('außerhalb', f[0], f[5]))
                for g in fu[i + 1:]:
                    if g[5] == f[5] and min(f[3], g[3]) - max(f[1], g[1]) > 0.01 and min(f[4], g[4]) - max(f[2], g[2]) > 0.01: mb.append(('Überlappung', f[0], g[0], f[5]))
            for d in DOORS[fl]:
                if d['kind'] in ('Lift', 'Öffnung'): continue
                if d['a'] not in ids and d['b'] not in ids: continue
                cands = [room(fl, d['a']), room(fl, d['b'])] if d['b'] != 'AUSSEN' else [room(fl, d['a'])]
                lo, hi = d['mid'] - d['w'] / 2, d['mid'] + d['w'] / 2
                hp = lo if d['hinge'] == 'lo' else hi
                for rr in cands:
                    x0, y0, x1, y1 = rr['rect']
                    cx, cy = (d['c'], hp) if d['o'] == 'v' else (hp, d['c'])
                    side_ok = (d['o'] == 'v' and ((d['sw'] > 0 and x0 >= d['c'] - EPS) or (d['sw'] < 0 and x1 <= d['c'] + EPS))) or \
                              (d['o'] == 'h' and ((d['sw'] > 0 and y0 >= d['c'] - EPS) or (d['sw'] < 0 and y1 <= d['c'] + EPS)))
                    if not side_ok: continue
                    for f in FURN[fl]:
                        if f[5] != rr['id']: continue
                        nx, ny = min(max(cx, f[1]), f[3]), min(max(cy, f[2]), f[4])
                        in_half = ((nx - d['c']) * d['sw'] > 0.01) if d['o'] == 'v' else ((ny - d['c']) * d['sw'] > 0.01)
                        if in_half and math.hypot(nx - cx, ny - cy) < d['w'] - 0.02: mb.append(('Tür-Aufschlag', f[0], rr['id']))
            add('Möblierung: Lage, Überlappung, Türaufschlag frei', lab, not mb, f'{len(fu)} Möbel/Sanitärobjekte' + (f'; {mb}' if mb else ''))
    # ---- Kern
    for fl in ('EG', 'OG1'):
        facade = [r['name'] for r in ROOMS[fl] if r['whg'] == 'core' and r['typ'] in ('Technik', 'Schacht', 'Lift') and abs(r['rect'][1]) < EPS]
        tn = sum(area(r['rect']) for r in ROOMS[fl] if r['typ'] in ('Technik', 'Schacht'))
        add('Technik/Schacht/Lift nicht an der Südfassade (y = 0)', fl, not facade,
            f'Technik + Schacht {fm(tn)} m² (A: 21,0), Südkante des Kerns y = 0 bis {fm(POCKET)} m an Wohnungen' + (f'; Fassade belegt: {facade}' if facade else ''))
    stz = room('EG', 'K:ST'); lif = room('EG', 'K:LI')
    hd = [d for d in DOORS['EG'] if d['kind'] == 'Haustür' and abs(d['c'] - BD) < EPS]
    add('Haustür Nord, Stiegenhaus ≥ 24 m², Lift im Kern', 'Kern', bool(hd) and area(stz['rect']) >= 24 and lif['rect'][0] >= 11 and lif['rect'][2] <= 15,
        f'Haustür an Nordfassade; Stiegenhaus {fm(area(stz["rect"]))} m²; Lift {fm(area(lif["rect"]))} m² (x 13–15 / y 4–6,5); Treppe im Stiegenhaus unverändert')
    # ---- Tragwerk
    bear = {fl: [s for s in wall_segments(fl) if s['tragend'] and s['typ'] != 'AW'] for fl in FLOORS}
    def cover(fl, o, c):
        return intervals_union([(s['a'], s['b']) for s in bear[fl] if s['o'] == o and abs(s['c'] - c) < EPS])
    miss = []
    for upper, lower in (('PH', 'OG1'), ('OG1', 'EG')):
        for s in bear[upper]:
            if not any(a - 1e-6 <= s['a'] and b + 1e-6 >= s['b'] for a, b in cover(lower, s['o'], s['c'])):
                miss.append((upper, s['o'], s['c'], s['a'], s['b']))
    add('Tragende Innenwände laufen in allen Geschossen durch (Trennwand, Kernwände, TIW)', 'EG–PH', not miss,
        'Wohnungstrenn-/Kernwände x = 11, 13, 15 (+ Kernquerwände), TIW x = 5,5 / 20,5 und y = 6,5: jede tragende Wand im PH steht über einer im OG1, jede im OG1 über EG' + (f'; ohne Unterstützung: {miss}' if miss else ''))
    def axis(o, c, lo, hi):
        res_ = []
        for fl in FLOORS:
            l, h = (lo, hi) if o == 'h' else (ymin(fl), hi)
            cv = cover(fl, o, c)
            full = len(cv) == 1 and cv[0][0] <= l + 1e-6 and cv[0][1] >= h - 1e-6
            dw = sorted(d['w'] for d in DOORS[fl] if d['o'] == o and abs(d['c'] - c) < EPS)
            res_.append((fl, full, dw))
        return res_
    ax_y = axis('v', 11, 0, BD) and all(f and (not dw or max(dw) <= 1.3) for _, f, dw in axis('v', 11, 0, BD)) and \
           all(f and (not dw or max(dw) <= 1.3) for _, f, dw in axis('v', 15, 0, BD))
    add('Durchgehende tragende Innenwandachse in y-Richtung (Querwand x = 11 und x = 15)', 'EG–PH', ax_y,
        'x = 11 und x = 15: Wohnungstrenn-/Kernwand 25 cm über die volle Haustiefe, in EG, OG1 (y 0–13) und PH (y 2,2–13) ohne Lücke; nur Türöffnungen ≤ 1,0 m')
    axr = axis('h', 6.5, 0, BW)
    ax_x = all(f and (not dw or max(dw) <= 2.5) for _, f, dw in axr)
    add('Durchgehende tragende Innenwandachse in x-Richtung (Längsachse y = 6,5)', 'EG–PH', ax_x,
        'y = 6,5 über die volle Gebäudebreite 0–26 m in EG, OG1 und PH als tragende Wand (TIW 20 cm bzw. Kernquerwand 25 cm); Öffnungen: ' +
        '; '.join(f'{fl}: {", ".join(fm(w) for w in dw)} m' for fl, f, dw in axr) + ' (PH: Öffnung Wohnen/Küche 2,4 m mit Sturz, Annahme)')
    # ---- v2: Schallschutz Kern
    for fl in FLOORS:
        bad_n, vsl = [], []
        for a in ROOMS[fl]:
            if a['typ'] not in TECH: continue
            for b in ROOMS[fl]:
                if b is a or b['typ'] in TECH or not shared_edge(a, b): continue
                if b['typ'] in SCHALL_OK: continue
                if b['typ'] == 'WK': vsl.append(f'{a["name"]}|{b["name"]}'); continue
                bad_n.append(f'{a["name"]}|{b["name"]} ({b["typ"]})')
        nb = sorted({b['name'] for a in ROOMS[fl] if a['typ'] in TECH for b in ROOMS[fl] if b is not a and b['typ'] not in TECH and shared_edge(a, b)})
        add('Schall: Lift/Technik/Schacht grenzen nicht an Schlafräume (nur Bad, HWR, Abstell, Flur, Stiegenhaus; Wohnküche nur mit Vorsatzschale)', fl, not bad_n,
            'Nachbarn: ' + ', '.join(nb) + ('; Wohnküche mit Vorsatzschale: ' + ', '.join(vsl) if vsl else '') + (f'; VERLETZT: {bad_n}' if bad_n else ''))
        li = room(fl, 'K:LI')
        sides = {}
        for nm, o_, c_ in (('W', 'v', li['rect'][0]), ('E', 'v', li['rect'][2]), ('S', 'h', li['rect'][1]), ('N', 'h', li['rect'][3])):
            nbrs = [b for b in ROOMS[fl] if b is not li and shared_edge(li, b) and shared_edge(li, b)[:2] == (o_, c_)]
            sides[nm] = wall_t(o_, c_, [li] + nbrs[:1])[0] if nbrs else 0.38
        cw = (li['rect'][2] - li['rect'][0]) - (sides['W'] + sides['E']) / 2
        cd = (li['rect'][3] - li['rect'][1]) - (sides['S'] + sides['N']) / 2
        add('Liftschacht lichte Breite/Tiefe ≥ 1,60 × 2,10 m (Kabine 1,1 × 1,4)', fl, cw >= 1.60 - 1e-9 and cd >= 2.10 - 1e-9,
            f'Achsmaß {fm(li["rect"][2]-li["rect"][0],2)} × {fm(li["rect"][3]-li["rect"][1],2)} m, Wände 25 cm → lichte {fm(cw,2)} × {fm(cd,2)} m (Annahme Wandstärke Schacht 25 cm)')
    for fl in ('EG', 'OG1'):
        tn = sum(area(r['rect']) for r in ROOMS[fl] if r['typ'] in ('Technik', 'Schacht'))
        add('Technik-Zone (Technik + Schacht) ≥ 11 m²', fl, tn >= 11 - 1e-9, f'Technik {fm(area(room(fl,"K:TE")["rect"]))} + Schacht {fm(area(room(fl,"K:SC")["rect"]))} = {fm(tn)} m² (Hausanschluss, Verteiler, WP-Inneneinheit/Puffer; Steigzone)')
    # ---- v2: Hoehen
    lich_ok = all(LICHT[f] >= 2.50 for f in FLOORS) and all(abs(LICHT[f] - 2.61) < 1e-6 for f in FLOORS)
    add('Höhensystem: Geschosshöhe 3,10, OKFF 0 / 3,10 / 6,20, lichte Höhe 2,61 m', 'EG–PH', lich_ok,
        f'OKFF {", ".join(fm(OKFF[f],2) for f in FLOORS)}; UK Decke über EG {fm(UKD["EG"],2)}; lichte Höhe {", ".join(fm(LICHT[f],2) for f in FLOORS)} m (3,10 − 0,20 − 0,28 − 0,01)')
    bp_ok = abs((-AUF_EG - 0.40) - (-0.56)) < 1e-9 and abs(-0.56 - 0.14 - (-0.70)) < 1e-9 and abs(-0.70 - 0.10 - (-0.80)) < 1e-9 and abs(-0.80 - 0.20 - (-1.00)) < 1e-9 and abs(0.015 + 0.065 + 0.030 + 0.050 - AUF_EG) < 1e-9
    add('Bodenplatte: Fußbodenaufbau 0,16 (15+65+30+50), OKRD −0,16, BP −0,56, XPS −0,70, Magerbeton −0,80, Kies −1,00', 'EG', bp_ok,
        'Wände EG stehen auf OKRD Bodenplatte −0,16; Liftgrube 1,50 m unter OKFF EG (Annahme)')
    t_ok = (T_BELAG_OK - OKFF['PH'] <= 0.02 + 1e-9) and (-0.05 - 1e-9 <= T_BELAG_OK - OKFF['PH'] <= -0.03 + 1e-9) and T_U_MIN <= 0.20 and T_U_MEAN <= 0.20 and (UKD['OG1'] - PUTZ - OKFF['OG1']) >= 2.55
    add('Terrasse PH: Belag-OK 3–5 cm unter OKFF (max. +2 cm), U ≤ 0,20, lichte Höhe OG1 darunter ≥ 2,55', 'PH', t_ok,
        f'Rohdecke OKRD {fm(OKRD["PH"],2)} (kein Deckenversprung), Aufbau {fm(T_AUFBAU*100,1)} cm, Belag-OK {fm(T_BELAG_OK,3)} = {fm((OKFF["PH"]-T_BELAG_OK)*100,1)} cm unter OKFF; '
        f'U mittel {fm(T_U_MEAN,3)} / an dünnster Stelle {fm(T_U_MIN,3)} W/m²K (λ 0,023: {fm(T_U_MIN_L023,3)}); lichte Höhe OG1 darunter {fm(LICHT["OG1"],2)} m; Entwässerungsrinne vor den Türen')
    b_ok = BALKON['belag_ok_m'] <= OKFF['OG1'] and abs(OKFF['OG1'] - BALKON['belag_ok_m'] - 0.03) < 1e-9 and BALKON['kragplatte_cm'] == 20
    add('Balkone OG1: Kragplatte 20 cm thermisch getrennt, Belag-OK 3 cm unter OKFF, Geländer 1,00', 'OG1', b_ok,
        f'2 × {fm(BALKON["tiefe_m"])} × {fm(BALKON["breite_m"])} m, Belag-OK {fm(BALKON["belag_ok_m"],2)}, Kragplatte OK {fm(BALKON["rohdecke_ok_m"],2)}; Isokorb Typ K (Annahme)')
    # ---- v2: Lageplan / Nebengebaeude
    px0, py0, px1, py1 = PLOT
    inside = lambda r: r[0] >= px0 - EPS and r[1] >= py0 - EPS and r[2] <= px1 + EPS and r[3] <= py1 + EPS
    ovl = lambda a, b: min(a[2], b[2]) - max(a[0], b[0]) > EPS and min(a[3], b[3]) - max(a[1], b[1]) > EPS
    solids = [('Haus', HAUS_ABS), ('Garage', GARAGE), ('Müll/Fahrrad', MUELL), ('Carport', CARPORT)]
    flaechen = solids[1:] + [('Vorplatz', VORPLATZ), ('Fahrgasse', FAHRGASSE)] + [(n, r) for n, _, r in STELLPL if n.startswith('SP-V')]
    colls = [(a[0], b[0]) for i, a in enumerate(solids) for b in solids[i + 1:] if ovl(a[1], b[1])]
    colls += [(a[0], b[0]) for a in solids for b in flaechen if a[0] != b[0] and ovl(a[1], b[1])]
    colls += [(n, a[0]) for n, r in FUSSWEG for a in solids if ovl(r, a[1])]
    sp_over = [(a[0], b[0]) for i, a in enumerate(STELLPL) for b in STELLPL[i + 1:] if ovl(a[2], b[2])]
    add('Lageplan: alle Elemente im Grundstück, keine Überschneidungen (Haus, Garage, Carport, Stellplätze, Fußweg)', 'Lageplan',
        all(inside(r) for _, r in solids + flaechen) and not colls and not sp_over, f'Grundstück {fm(px1-px0,0)} × {fm(py1-py0,0)} m' + (f'; Konflikte {colls} {sp_over}' if colls or sp_over else ''))
    dh = min(HAUS_ABS[0] - px0, HAUS_ABS[1] - py0, px1 - HAUS_ABS[2], py1 - HAUS_ABS[3])
    dg = min(min(r[0] - px0, r[1] - py0, px1 - r[2], py1 - r[3]) for _, r in solids[1:] if _ != 'Carport') if True else 0
    dc = min(CARPORT[0] - px0, CARPORT[1] - py0, px1 - CARPORT[2], py1 - CARPORT[3])
    add('Lageplan: Abstand Haus ≥ 5 m (Annahme), Garage/Carport ≥ 3 m (Annahme, laut K-BV zu prüfen)', 'Lageplan', dh >= ABST_HAUS - EPS and dg >= ABST_GARAGE - EPS and dc >= ABST_GARAGE - EPS,
        f'Haus min. {fm(dh)} m (+ Balkone 2,2 m: {fm(HAUS_ABS[1]-PHS-py0)} m zur Südgrenze), Garage {fm(dg)} m, Carport {fm(dc)} m')
    n_g = sum(1 for _, t, _ in STELLPL if t == 'Garage'); n_o = len(STELLPL) - n_g
    st_ok = n_g >= 2 and n_o >= 6 and len(STELLPL) >= 12 and all((r[2] - r[0]) * (r[3] - r[1]) >= 12.0 - 1e-9 and min(r[2] - r[0], r[3] - r[1]) >= 2.5 - 1e-9 for _, _, r in STELLPL)
    add('Stellplätze: ≥ 2 Garage + ≥ 6 offen, gesamt 12 (je ≥ 2,5 × 5,0 m)', 'Lageplan', st_ok, f'{n_g} Garage + {sum(1 for _, t, _ in STELLPL if t.startswith("Carport"))} Carport + {sum(1 for _, t, _ in STELLPL if t == "offen")} offen = {len(STELLPL)}')
    zw = ZUFAHRT[3] - ZUFAHRT[1]
    add('Zufahrt 4 m an der Ostgrenze (Annahme Weg Ost), Fußweg zur Haustür Nord', 'Lageplan',
        abs(zw - 4.0) < EPS and abs(ZUFAHRT[2] - px1) < EPS and FUSSWEG[0][1][0] <= HAUSTUER_ABS[0] <= FUSSWEG[0][1][2] and abs(FUSSWEG[0][1][1] - HAUSTUER_ABS[1]) < EPS,
        f'Zufahrt {fm(zw)} m breit, Haustür abs. ({fm(HAUSTUER_ABS[0])} | {fm(HAUSTUER_ABS[1])}), Fußweg 1,5 / 1,2 m')
    gfz_ges = (956.8 + NEBEN_GESCHLOSSEN) / 2000
    add('GFZ inkl. geschlossenem Nebengebäude ≤ 0,5 (BGF Haus + Nebengebäude ≤ 1000 m²)', 'Gesamt', 956.8 + NEBEN_GESCHLOSSEN <= 1000 + 1e-9,
        f'Haus 956,8 + Garage {fm(area(GARAGE),2)} + Müll/Fahrrad {fm(area(MUELL),2)} = {fm(956.8+NEBEN_GESCHLOSSEN,2)} m² → GFZ {fm(gfz_ges,4)}; Carport/Vorplatz offen nicht angerechnet (Annahme)')
    bg = sum(BW * BD if f != 'PH' else BW * (BD - PHS) for f in FLOORS)
    add('BGF unverändert', 'Gesamt', abs(bg - 956.8) < 0.01, f'EG 338,0 + OG1 338,0 + PH 280,8 = {fm(bg)} m² (GFZ {fm(bg/2000,3)})')
    return rows, ok_all, sums

# ------------------------------------------------------------------ SVG
S = 38; MX = 70; MT = 150
def build_svg(fl, SUMS, LABEL_OFF):
    W = int(MX * 2 + BW * S); H = int(MT + (BD + PHS) * S + 150)
    X = lambda x: MX + x * S
    Y = lambda y: MT + (BD - y) * S
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
         '<rect width="100%" height="100%" fill="#fff"/>']
    titel = {'EG': 'Erdgeschoss', 'OG1': '1. Obergeschoss', 'PH': 'Penthouse'}[fl]
    o.append(f'<text x="{MX}" y="34" font-size="22" font-weight="bold">Variante A „Zentralkern optimiert“ FINAL v2 – {titel}  (M ≈ 1:100, Raster 1 m)</text>')
    sums = {k: v for k, v in SUMS.items() if k[0] == fl}
    o.append(f'<text x="{MX}" y="58" font-size="13" fill="#333">' + '   |   '.join(f'{w}: WNF {fm(v)} m²' for (f_, w), v in sums.items()) +
             f'   |   Geschoss-BGF {fm(BW * BD if fl != "PH" else BW * (BD - PHS))} m²   |   OKFF {"±0,00" if fl == "EG" else "+" + fm(OKFF[fl], 2)} m   |   Geschosshöhe 3,10 m, lichte Höhe 2,61 m</text>')
    o.append(f'<text x="{MX}" y="77" font-size="10" fill="#555">Wände: schwarz = Außenwand 38 cm · dunkelgrau = Kern-/Trennwand 25 cm · grau = tragende Innenwand 20 cm (x = 5,5 / 20,5 und Längsachse y = 6,5) · hellgrau = nichttragend 11,5 cm · blauer Strich = Vorsatzschale (Schall)</text>')
    colr = {'Whg 1': '#fff1c9', 'Whg 3': '#fff1c9', 'Whg 2': '#d8ebff', 'Whg 4': '#d8ebff', 'core': '#e4e4e4', 'PH': '#ffe3e3'}
    if fl == 'PH':
        o.append(f'<rect x="{X(0)}" y="{Y(PHS)}" width="{BW*S}" height="{PHS*S}" fill="#d4ecc9" stroke="#6a6" stroke-dasharray="6 4"/>')
        o.append(f'<text x="{X(13)}" y="{Y(PHS/2)+1}" text-anchor="middle" font-size="12" fill="#264">Dachterrasse Süd auf Dach 1.OG (tief 2,2 m, 57,2 m²): Belag-OK {fm(T_BELAG_OK,3)} = {fm((OKFF["PH"]-T_BELAG_OK)*100,1)} cm unter OKFF, U {fm(T_U_MEAN,2)} W/m²K</text>')
        o.append(f'<text x="{X(13)}" y="{Y(PHS/2)+16}" text-anchor="middle" font-size="10" fill="#264">Rohdecke OKRD {fm(OKRD["PH"],2)} (kein Versprung), PIR 11–15,4 cm, Entwässerungsrinne (blau) vor den Türen</text>')
        o.append(f'<line x1="{X(0.4)}" x2="{X(10.4)}" y1="{Y(PHS)+12}" y2="{Y(PHS)+12}" stroke="#1d74c8" stroke-width="4" stroke-dasharray="10 2"/>')
    else:
        lab = 'Terrasse auf Gelände 2,2 m (unter Balkon, lichte Höhe ca. 2,7 m)' if fl == 'EG' else 'Balkon 2,2 × 11 m, Kragplatte STB 20 cm'
        lab2 = '' if fl == 'EG' else 'therm. getrennt (Isokorb K) · Belag-OK +3,07 · Geländer 1,00'
        for x0, x1 in ((0, 11), (15, 26)):
            o.append(f'<rect x="{X(x0)}" y="{Y(0)}" width="{(x1-x0)*S}" height="{PHS*S}" fill="#d9eccf" stroke="#6a6" stroke-width="2"/>')
            o.append(f'<text x="{X((x0+x1)/2)}" y="{Y(0)+PHS*S/2+4}" text-anchor="middle" font-size="11" fill="#264">{lab}</text>')
            if lab2: o.append(f'<text x="{X((x0+x1)/2)}" y="{Y(0)+PHS*S/2+19}" text-anchor="middle" font-size="10" fill="#264">{lab2}</text>')
    for r in ROOMS[fl]:
        x0, y0, x1, y1 = r['rect']
        o.append(f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1-x0)*S}" height="{(y1-y0)*S}" fill="{colr[r["whg"]]}"/>')
    for gx in range(0, 27): o.append(f'<line x1="{X(gx)}" x2="{X(gx)}" y1="{Y(BD)}" y2="{Y(ymin(fl))}" stroke="#000" stroke-opacity=".05"/>')
    FS = {'Bett': '#e8dcc8', 'Sofa': '#cdd9a8', 'Esstisch': '#e4c9a0', 'Küche': '#b9c6d3', 'Insel': '#b9c6d3', 'Wanne': '#fff', 'Dusche': '#d7ecf7',
          'WC': '#fff', 'Waschtisch': '#fff', 'Waschmaschine': '#fff', 'Trockner': '#fff'}
    for k, x0, y0, x1, y1, rk in FURN[fl]:
        fw, fh = (x1 - x0) * S, (y1 - y0) * S
        o.append(f'<rect x="{X(x0)}" y="{Y(y1)}" width="{fw}" height="{fh}" rx="2" fill="{FS.get(k, "#ececec")}" stroke="#777" stroke-width="1"/>')
        if k == 'Bett':
            if fw > fh: o.append(f'<rect x="{X(x0)+2}" y="{Y(y1)+2}" width="{min(fw*.22,14)}" height="{fh-4}" fill="#fff" stroke="#999" stroke-width=".7"/>')
            else: o.append(f'<rect x="{X(x0)+2}" y="{Y(y1)+2}" width="{fw-4}" height="{min(fh*.2,14)}" fill="#fff" stroke="#999" stroke-width=".7"/>')
        if k == 'WC': o.append(f'<ellipse cx="{X((x0+x1)/2)}" cy="{Y((y0+y1)/2)}" rx="{fw*.32}" ry="{fh*.38}" fill="#fff" stroke="#777" stroke-width=".8"/>')
        if k == 'Wanne': o.append(f'<rect x="{X(x0)+3}" y="{Y(y1)+3}" width="{fw-6}" height="{fh-6}" rx="8" fill="#e9f5fb" stroke="#999" stroke-width=".8"/>')
        if k in ('Waschmaschine', 'Trockner'): o.append(f'<circle cx="{X((x0+x1)/2)}" cy="{Y((y0+y1)/2)}" r="{min(fw,fh)*.3}" fill="none" stroke="#999"/>')
        if k == 'Küche':
            for i in range(2): o.append(f'<circle cx="{X(x0)+fw*(.55 if fw<fh else .15+i*.12)}" cy="{Y(y1)+fh*(.15+i*.12 if fw<fh else .55)}" r="3" fill="none" stroke="#555"/>')
        if k == 'Esstisch':
            for i in range(3):
                for yy in (y0 - .22, y1 + .02): o.append(f'<rect x="{X(x0+.2+i*(x1-x0-.4)/3.0)}" y="{Y(yy+.2)}" width="{.45*S}" height="{.2*S}" fill="#fff" stroke="#999" stroke-width=".7"/>')
        lab = {'Waschmaschine': '', 'Trockner': '', 'Waschtisch': 'WT', 'Couchtisch': '', 'Schreibtisch': 'Schreibt.', 'Kommode': 'Komm.', 'Dusche': 'Du', 'Schrank': '', 'Regal': ''}.get(k, k)
        if fw > 22 and fh > 12 and lab and k not in ('WC', 'Wanne'):
            o.append(f'<text x="{X((x0+x1)/2)}" y="{Y((y0+y1)/2)+3}" text-anchor="middle" font-size="8.5" fill="#444">{lab}</text>')
        elif fh > 22 and fw > 12 and lab and k not in ('WC', 'Wanne') and len(lab) < 5:
            o.append(f'<text x="{X((x0+x1)/2)}" y="{Y((y0+y1)/2)+3}" text-anchor="middle" font-size="8.5" fill="#444" transform="rotate(-90 {X((x0+x1)/2)} {Y((y0+y1)/2)})">{lab}</text>')
    WC_ = {'AW': '#111', 'WTW/KW': '#3a3a3a', 'TIW': '#707070', 'NIW': '#a6a6a6'}
    for s in wall_segments(fl):
        t = s['t'] * S; h = s['t'] / 2
        if s['o'] == 'h':
            o.append(f'<rect x="{X(s["a"]-h)}" y="{Y(s["c"])-t/2}" width="{(s["b"]-s["a"]+2*h)*S}" height="{t}" fill="{WC_[s["typ"]]}"/>')
        else:
            o.append(f'<rect x="{X(s["c"])-t/2}" y="{Y(s["b"]+h)}" width="{t}" height="{(s["b"]-s["a"]+2*h)*S}" fill="{WC_[s["typ"]]}"/>')
    for s_ in wall_segments(fl):
        if s_['vs']:
            for r_ in ROOMS[fl]:
                if r_['id'] in s_['adj'] and r_['typ'] == 'WK':
                    x0_, y0_, x1_, y1_ = r_['rect']
                    if s_['o'] == 'v':
                        off = (s_['t'] / 2 + 0.03) * (1 if abs(s_['c'] - x0_) < EPS else -1)
                        o.append(f'<line x1="{X(s_["c"] + off)}" x2="{X(s_["c"] + off)}" y1="{Y(s_["a"])}" y2="{Y(s_["b"])}" stroke="#1d74c8" stroke-width="2.5"/>')
                    else:
                        off = (s_['t'] / 2 + 0.03) * (1 if abs(s_['c'] - y0_) < EPS else -1)
                        o.append(f'<line x1="{X(s_["a"])}" x2="{X(s_["b"])}" y1="{Y(s_["c"] + off)}" y2="{Y(s_["c"] + off)}" stroke="#1d74c8" stroke-width="2.5"/>')
    # Treppe
    sy0 = 9.4
    for xa, xb in ((11.15, 12.3), (12.4, 13.55)):
        o.append(f'<rect x="{X(xa)}" y="{Y(12.2)}" width="{(xb-xa)*S}" height="{(12.2-sy0)*S}" fill="#fafafa" stroke="#555" stroke-width="1"/>')
        for i in range(1, 10):
            yy = sy0 + i * (12.2 - sy0) / 10
            o.append(f'<line x1="{X(xa)}" x2="{X(xb)}" y1="{Y(yy)}" y2="{Y(yy)}" stroke="#777" stroke-width=".8"/>')
    o.append(f'<rect x="{X(11.15)}" y="{Y(13)+.19*S}" width="{2.4*S}" height="{(13-12.2-.19)*S}" fill="#d7d7d7" stroke="#555" stroke-width="1"/>')
    o.append(f'<path d="M{X(11.72)} {Y(9.6)} V{Y(12.0)} M{X(11.72)} {Y(12.0)} l-4 6 m4 -6 l4 6" stroke="#222" fill="none" stroke-width="1.2"/>')
    o.append(f'<text x="{X(12.35)}" y="{Y(9.4)+13}" text-anchor="middle" font-size="9" fill="#333">Treppe auf</text>')
    o.append(f'<rect x="{X(13.45)}" y="{Y(6.1)}" width="{1.1*S}" height="{1.4*S}" fill="#fff" stroke="#333" stroke-width="1.3"/><line x1="{X(13.45)}" y1="{Y(6.1)}" x2="{X(14.55)}" y2="{Y(4.7)}" stroke="#333" stroke-width=".8"/><line x1="{X(14.55)}" y1="{Y(6.1)}" x2="{X(13.45)}" y2="{Y(4.7)}" stroke="#333" stroke-width=".8"/>')
    # Fenster
    for w in WINS[fl]:
        t = 0.38 * S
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
        adjr = [ra] + ([rb] if rb else [])
        tt, _, _ = wall_t(d['o'], d['c'], adjr); tpx = tt * S
        lo, hi = d['mid'] - d['w'] / 2, d['mid'] + d['w'] / 2
        hp = lo if d['hinge'] == 'lo' else hi; op = hi if d['hinge'] == 'lo' else lo
        if d['o'] == 'v':
            o.append(f'<rect x="{X(d["c"])-tpx/2-.5}" y="{Y(hi)}" width="{tpx+1}" height="{d["w"]*S}" fill="#fff"/>')
            H_ = (X(d['c']), Y(hp)); L_ = (X(d['c'] + d['sw'] * d['w']), Y(hp)); C_ = (X(d['c']), Y(op))
        else:
            o.append(f'<rect x="{X(lo)}" y="{Y(d["c"])-tpx/2-.5}" width="{d["w"]*S}" height="{tpx+1}" fill="#fff"/>')
            H_ = (X(hp), Y(d['c'])); L_ = (X(hp), Y(d['c'] + d['sw'] * d['w'])); C_ = (X(op), Y(d['c']))
        if d['kind'] == 'Öffnung':
            for P_ in (H_, C_):
                if d['o'] == 'h': o.append(f'<line x1="{P_[0]}" x2="{P_[0]}" y1="{P_[1]-tpx/2-2}" y2="{P_[1]+tpx/2+2}" stroke="#444" stroke-width="2"/>')
                else: o.append(f'<line y1="{P_[1]}" y2="{P_[1]}" x1="{P_[0]-tpx/2-2}" x2="{P_[0]+tpx/2+2}" stroke="#444" stroke-width="2"/>')
            continue
        if d['kind'] == 'Lift':
            o.append(f'<line x1="{C_[0]}" y1="{C_[1]}" x2="{H_[0]}" y2="{H_[1]}" stroke="#111" stroke-width="2.5"/>'); continue
        cr = (L_[0] - H_[0]) * (C_[1] - H_[1]) - (L_[1] - H_[1]) * (C_[0] - H_[0])
        sw = 1 if cr > 0 else 0
        rad = d['w'] * S
        o.append(f'<path d="M{L_[0]:.1f} {L_[1]:.1f} A{rad:.1f} {rad:.1f} 0 0 {sw} {C_[0]:.1f} {C_[1]:.1f}" fill="none" stroke="#444" stroke-width="1"/>')
        o.append(f'<line x1="{H_[0]:.1f}" y1="{H_[1]:.1f}" x2="{L_[0]:.1f}" y2="{L_[1]:.1f}" stroke="#111" stroke-width="{3 if d["kind"] in ("Wohnungstür","Haustür") else 2.2}"/>')
        if d['kind'] == 'Haustür':
            o.append(f'<text x="{(H_[0]+L_[0])/2}" y="{(H_[1]+L_[1])/2}" font-size="9" fill="#a00" text-anchor="middle" font-weight="bold">Haustür</text>')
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
    for whg, (xx, yy) in {'Whg 1': (0.5, 13.5), 'Whg 3': (0.5, 13.5), 'Whg 2': (25.5, 13.5), 'Whg 4': (25.5, 13.5), 'PH': (0.5, 13.5)}.items():
        if whg in APT[fl]:
            nm = whg if whg != 'PH' else 'Penthouse (eine Wohnung, Eingang nur über private Diele)'
            o.append(f'<text x="{X(xx)}" y="{Y(yy)+2}" font-size="14" font-weight="bold" fill="#333" text-anchor="{"start" if xx<5 else "end" if xx>20 else "middle"}">{nm}</text>')
    o.append(f'<g font-size="11" fill="#333"><line x1="{X(0)}" x2="{X(26)}" y1="{Y(BD)-48}" y2="{Y(BD)-48}" stroke="#333"/><text x="{X(13)}" y="{Y(BD)-52}" text-anchor="middle">26,00 m</text>'
             f'<line x1="{X(11)}" x2="{X(11)}" y1="{Y(BD)-54}" y2="{Y(BD)-42}" stroke="#333"/><line x1="{X(15)}" x2="{X(15)}" y1="{Y(BD)-54}" y2="{Y(BD)-42}" stroke="#333"/>'
             f'<text x="{X(13)}" y="{Y(BD)-32}" text-anchor="middle" font-size="10">Kern 4,00 m</text></g>')
    o.append(f'<g transform="translate({X(26)+30},{Y(BD)+10})"><path d="M0 28 L0 0 M0 0 l-5 9 m5 -9 l5 9" stroke="#000" fill="none" stroke-width="2"/><text x="-4" y="44" font-size="13" font-weight="bold">N</text></g>')
    ly = Y(0 if fl == 'PH' else -PHS) + 28
    o.append(f'<text x="{MX}" y="{ly}" font-size="13" font-weight="bold">SÜD ↓ (Hauptorientierung)</text>')
    o.append(f'<g font-size="11" fill="#222" transform="translate({MX},{ly+14})">'
             f'<line x1="0" x2="30" y1="6" y2="6" stroke="#2a8cff" stroke-width="3"/><text x="36" y="10">Fenster (Brüstung 0,90 / H 1,50)</text>'
             f'<line x1="200" x2="230" y1="6" y2="6" stroke="#0b5fd0" stroke-width="3"/><text x="236" y="10">Fenstertür / Hebeschiebetür</text>'
             f'<line x1="400" x2="430" y1="6" y2="6" stroke="#00a6d6" stroke-width="4"/><text x="436" y="10">Eckverglasung / raumhoch</text>'
             f'<path d="M600 10 A12 12 0 0 1 612 -2" fill="none" stroke="#444"/><line x1="600" x2="600" y1="10" y2="-2" stroke="#111" stroke-width="2"/><text x="620" y="10">Tür mit Schwingbogen (Aufschlag)</text>'
             f'<text x="0" y="28">Möblierung schematisch. Flächen = Rechteckmaße bis Wandachse (Konvention wie gen2.py), keine Nettoflächen. Fensterhöhen/Brüstungen sind Annahmen.</text></g>')
    o.append('</svg>')
    return '\n'.join(o), W, H

LABEL_OFF = {}

# ------------------------------------------------------------------ JSON
def wall_name(typ): return {'AW': 'Außenwand', 'WTW/KW': 'Wohnungstrenn- bzw. Kernwand', 'TIW': 'Tragende Innenwand', 'NIW': 'Nichttragende Innenwand'}[typ]

def hoehen_meta():
    return {
        'einheit': 'm, bezogen auf OKFF EG = ±0,00',
        'geschosshoehe_m': GH, 'okff_m': {'EG': 0.0, 'OG1': GH, 'PH': 2 * GH},
        'okrd_m': {'EG': round(OKRD['EG'], 3), 'OG1': round(OKRD['OG1'], 3), 'PH': round(OKRD['PH'], 3)},
        'fussbodenaufbau_m': {'EG': AUF_EG, 'OG1': AUF, 'PH': AUF, 'anmerkung': 'EG: Aufbau auf Bodenplatte 15+65+30+50 mm (aufbauten.json BP); OG1/PH: 0,20 (aufbauten.json GD)'},
        'geschossdecke_rohbau_m': DECKE, 'deckenputz_m': PUTZ,
        'uk_rohdecke_m': {'ueber_EG': UKD['EG'], 'ueber_OG1': UKD['OG1'], 'ueber_PH_dach': UKD['PH']},
        'lichte_raumhoehe_m': LICHT['EG'], 'lichte_raumhoehe_rechnung': '3,10 - 0,20 - 0,28 - 0,01 = 2,61',
        'bodenplatte': {'okrd_m': -0.16, 'bodenplatte_dicke_m': 0.40, 'bp_ok_m': -0.16, 'bp_uk_m': -0.56, 'xps_dicke_m': 0.14, 'xps_uk_m': -0.70,
                        'magerbeton_dicke_m': 0.10, 'magerbeton_uk_m': -0.80, 'kies_dicke_m': 0.20, 'kies_uk_m': -1.00,
                        'eg_waende_stehen_auf_okrd_m': -0.16, 'liftgrube_uk_m': LIFTGRUBE, 'liftgrube_annahme': 'Grubentiefe 1,50 m unter OKFF EG (Annahme, Hersteller/Statik)'},
        'dach': {'okrd_dach_m': round(DACH_OKRD, 3), 'dachaufbau_m': DACH_AUFBAU, 'ok_substrat_m': round(DACH_OKRD + DACH_AUFBAU, 3),
                 'attika_h_m': ATTIKA_H, 'ok_attika_m': round(DACH_OKRD + DACH_AUFBAU + ATTIKA_H, 3), 'attika_dicke_m': 0.25},
        'gebaeudehoehe_m': round(DACH_OKRD + DACH_AUFBAU, 2), 'gebaeudehoehe_mit_attika_m': round(DACH_OKRD + DACH_AUFBAU + ATTIKA_H, 2),
        'gebaeudehoehe_bezug': 'OK Substrat bzw. OK Attika über OKFF EG ±0,00 (Gelände = OKFF EG Annahme; zu klären)',
        'terrasse_ph': {'rohdecke_okrd_m': round(OKRD['PH'], 3), 'aufbau_hoehe_m': round(T_AUFBAU, 3), 'belag_ok_m': T_BELAG_OK, 'belag_unter_okff_cm': round((OKFF['PH'] - T_BELAG_OK) * 100, 1),
                        'entwaesserungsrinne': True, 'deckenversprung': False, 'u_wert_mittel': round(T_U_MEAN, 3), 'u_wert_duennste_stelle': round(T_U_MIN, 3)},
        'balkon_og1': {'kragplatte_ok_m': BALKON['rohdecke_ok_m'], 'belag_ok_m': BALKON['belag_ok_m'], 'gelaender_ok_m': round(BALKON['belag_ok_m'] + 1.0, 2)},
    }

def site_json():
    ab = lambda r: [round(v, 3) for v in r]
    lok = lambda r: [round(r[0] - HX, 3), round(r[1] - HY, 3), round(r[2] - HX, 3), round(r[3] - HY, 3)]
    gfz = round((956.8 + NEBEN_GESCHLOSSEN) / 2000, 4)
    return {
        'meta': {'projekt': 'Wohnanlage St. Veit an der Glan - Lageplan v3 (Nebengebaeude/Zufahrt)', 'einheit': 'm, Grundstueckskoordinaten x West->Ost, y Sued->Nord, Ursprung SW-Ecke Grundstueck; Haus-lokal = abs - (12, 8)',
                 'massstab': '1:200 (SVG bei 96 dpi)',
                 'annahmen': ['ANNAHME: oeffentlicher Weg an der OSTGRENZE (Nord-Sued), Streifen x 50-54 m, Breite 4 m - der Auftraggeber muss die Lage des Weges bestaetigen',
                              'ANNAHME: Anfahrt aus Norden (Fahrtrichtung Sued): rechts abbiegen = nach Westen auf das Grundstueck, dann links (Sued) in die Garage',
                              'ANNAHME: Abstand Haus zu allen Grenzen 5 m; Garage/Carport 3 m (laut K-BV zu pruefen, sonst Garage nach Westen/Haus-Abstand 5 m einhalten); offene Stellplaetze/Wege in den Abstandsflaechen zulaessig (zu pruefen)',
                              'ANNAHME: Carport und Vorplatz sind offen und werden nicht auf die BGF angerechnet; geschlossen: Garage + Muell-/Fahrradraum',
                              'Zufahrt 4,0 m breit, Fahrgasse 5,5 m, Stellplaetze 2,5 x 5,0 m (Garage 2,8 x 5,4 m)']},
        'grundstueck': {'rect': ab(PLOT), 'flaeche_m2': 2000.0, 'gfz_grenze': 0.5, 'bgf_haus_m2': 956.8, 'bgf_nebengebaeude_geschlossen_m2': NEBEN_GESCHLOSSEN,
                        'bgf_gesamt_m2': round(956.8 + NEBEN_GESCHLOSSEN, 2), 'gfz_gesamt': gfz},
        'nebengebaeude': {
            'haus': {'rect': ab(HAUS_ABS), 'lokal_offset': [HX, HY], 'ph_rect': ab((HX, HY, HX + BW, HY + BD - PHS + PHS)) if False else ab((HX, HY + PHS, HX + BW, HY + BD)),
                     'haustuer_abs': [round(HAUSTUER_ABS[0], 3), round(HAUSTUER_ABS[1], 3)], 'haustuer_seite': 'Nord'},
            'weg': {'rect': ab(WEG), 'annahme': 'Lage OSTGRENZE ist Annahme - Bestaetigung durch Auftraggeber erforderlich', 'richtung': 'Nord-Sued'},
            'zufahrt': {'rect': ab(ZUFAHRT), 'breite_m': 4.0, 'anbindung': 'Ostgrenze x = 50, vom Weg nach Westen (rechts abbiegen bei Fahrt nach Sueden)'},
            'vorplatz': {'rect': ab(VORPLATZ), 'name': 'Vorplatz/Rangierflaeche vor der Garage (inkl. Zufahrtsbereich)'},
            'fahrgasse_nord': {'rect': ab(FAHRGASSE), 'breite_m': 5.5},
            'garage': {'rect': ab(GARAGE), 'rect_lokal': lok(GARAGE), 'flaeche_m2': round(area(GARAGE), 2), 'plaetze': 2, 'tore': 'Nord (zum Vorplatz)', 'geschlossen': True, 'in_bgf': True,
                       'platzmass_m': [G_W, G_D], 'abstand_ostgrenze_m': 3.0},
            'muell_fahrradraum': {'rect': ab(MUELL), 'rect_lokal': lok(MUELL), 'flaeche_m2': round(area(MUELL), 2), 'tuer': 'West (zum Fussweg FW-3/FW-4)', 'geschlossen': True, 'in_bgf': True},
            'carport': {'rect': ab(CARPORT), 'flaeche_m2': round(area(CARPORT), 2), 'plaetze': 4, 'offen': True, 'in_bgf': False},
            'stellplaetze': [{'id': i, 'typ': t, 'rect': ab(r)} for i, t, r in STELLPL],
            'stellplaetze_gesamt': len(STELLPL),
            'fussweg': [{'id': n, 'rect': ab(r)} for n, r in FUSSWEG], 'fussweg_tor_ostgrenze_abs': [50.0, 22.75],
            'abstandsflaechen': {'haus_m': ABST_HAUS, 'haus_rect': ab((PLOT[0] + ABST_HAUS, PLOT[1] + ABST_HAUS, PLOT[2] - ABST_HAUS, PLOT[3] - ABST_HAUS)),
                                 'garage_carport_m': ABST_GARAGE, 'garage_rect': ab((PLOT[0] + ABST_GARAGE, PLOT[1] + ABST_GARAGE, PLOT[2] - ABST_GARAGE, PLOT[3] - ABST_GARAGE)),
                                 'annahme': True},
        }}

def build_json(SUMS):
    out = {'meta': {
        'projekt': 'Mehrparteienhaus St. Veit an der Glan - Variante A "Zentralkern optimiert" FINAL v2',
        'version': 'v2',
        'vorgaenger': 'v1/ (Stand vor Freigabe Prüfbericht Bautechnik)',
        'stand': '2026-11-29',
        'quelle_der_wahrheit': 'Diese Datei wird von gen_final.py erzeugt; Pläne (SVG/PNG), pruefung.md und BESCHREIBUNG.md leiten sich daraus ab.',
        'koordinaten': 'Lokale Meter, x West->Ost (0-26), y Sued->Nord (0-13, PH ab 2,2), Raumkanten = Wandachsen; Flaechen = Rechteckmasse bis Achse (keine Nettoflaechen)',
        'typen_raum': ['Wohnen', 'Schlafen', 'Bad', 'Flur', 'Abstell', 'Technik', 'Kern', 'Balkon/Terrasse'],
        'wandtypen': {'AW': {'dicke_cm': 38, 'tragend': True}, 'WTW/KW': {'dicke_cm': 25, 'tragend': True},
                      'TIW': {'dicke_cm': 20, 'tragend': True}, 'NIW': {'dicke_cm': 11.5, 'tragend': False}, 'quelle': '../wandtypen.md'},
        'fenster_annahmen': {k: {'bruestung_m': v[0], 'hoehe_m': v[1]} for k, v in WIN_DEF.items()},
        'fensterarten': {'F': 'Fenster', 'FT': 'Fenstertür / Hebeschiebetür', 'EV': 'Eckverglasung / raumhoch'},
        'bgf': {'EG': 338.0, 'OG1': 338.0, 'PH': 280.8, 'summe': 956.8, 'gfz': round(956.8 / 2000, 4)},
        'wohnnutzflaeche': {f'{w} ({f})': round(v, 2) for (f, w), v in SUMS.items()},
        'tragende_achsen': {'y_richtung': 'x = 11 und x = 15 (Wohnungstrenn-/Kernwand, 25 cm, volle Tiefe) sowie x = 5,5 / 20,5 (TIW, 20 cm, v2: vorher 7,5 / 18,5) und x = 13 (y 0-2,5 Trennwand der Südtaschen, 25 cm)',
                            'x_richtung': 'y = 6,5 (volle Breite 0-26 m, TIW 20 cm bzw. Kernquerwand 25 cm) in EG, OG1, PH'},
        'hoehen': hoehen_meta(),
        'schall_kern': 'Lift, Technik und Schacht grenzen in allen Geschossen nur an Bad, HWR/Abstell (Ankleide), Flur/Diele, Stiegenhaus; im PH an die Wohnküche (Wohnen/Essen) mit Vorsatzschale (walls[].vorsatzschale = true). Lift/Technik koerperschallentkoppelt zu planen (Haustechnik/Hersteller).',
        'nebengebaeude_ref': 'Top-Level-Schluessel "grundstueck" und "nebengebaeude" (absolute Grundstueckskoordinaten); Haus-lokal = abs - (12, 8)',
        'annahmen': ['Fensterhoehen/Bruestungen, Tuerbreiten und Aufschlag sind Entwurfsannahmen',
                     'PH: Oeffnung 2,4 m in tragender Wand y = 6,5 (Wohnen/Kueche) mit Sturz/Unterzug, vom Statiker zu bestaetigen',
                     'Technik im Kern EG/OG1 nur noch 11 m2 (Technik 8 + Schacht 3); Haustechnik-/Muellflaeche 10 m2 entfaellt im Kern, Muell/Fahrrad jetzt im Nebengebaeude',
                     'v2: tragende Innenwandachse x = 7,5 / 18,5 -> x = 5,5 / 20,5 (Spannweiten 5,5 + 5,5 statt 7,5 + 3,5; Statiker zu bestaetigen); PH: Dachdecke spannt in y, TIW nur x = 5,5 / 20,5 (y 9-13) und y = 6,5',
                     'v2: Eltern liegen mittig im Suedband, Ankleide (Abstell) + Bad Eltern + Dusche/WC puffern die Kernwand; PH Ost: Kind 2 -> Ankleide (Kind 2 entfaellt, WNF unveraendert)',
                     'Terrasse PH: PIR lambda 0,022 ist Herstellerwert-Annahme (mit 0,023: U min 0,195); Gefaelle 2 % in der Daemmung, Belag auf Stelzlagern 20-64 mm; Abdichtungsanschluss an den Tueren ueber Entwaesserungsrinne (barrierefreie Ausnahme, ONORM B 7220 zu pruefen)',
                     'Balkone OG1: Kragplatte OK = OKRD OG1 (2,90), Belag-Aufbau 0,17 (Belag 2 + hoehenverstellbare Stelzlager 13 + Abdichtung/Gefaelle 2); Isokorb Typ K, Hersteller und Statik offen',
                     'Lichte Hoehe 2,61 m = 3,10 - 0,20 Fussbodenaufbau - 0,28 Decke - 0,01 Putz; EG: Fussbodenaufbau 0,16 auf Bodenplatte (aufbauten.json BP), Waende EG ab OKRD BP -0,16',
                     'Liftgrube 1,50 m unter OKFF EG (Annahme, Hersteller/Statik); Schachtkopf ragt ca. 0,6-1,0 m ueber das Dach (Pruefbericht B7, Annahme)',
                     'Lageplan: oeffentlicher Weg an der OSTGRENZE (Nord-Sued, x = 50-54) ist ANNAHME und vom Auftraggeber zu bestaetigen; Anfahrt aus Norden (rechts abbiegen = nach Westen); Garagenabstand 3 m statt 5 m Annahme (K-BV pruefen)']},
    }
    for fl in FLOORS:
        rl = []
        for r in ROOMS[fl]:
            rl.append({'id': r['id'], 'name': r['name'], 'wohnung': {'core': 'Kern'}.get(r['whg'], r['whg']),
                       'typ': TYP_OUT[r['typ']], 'nutzung': r['typ'], 'rect': [round(v, 3) for v in r['rect']], 'x0': r['rect'][0], 'y0': r['rect'][1],
                       'x1': r['rect'][2], 'y1': r['rect'][3], 'flaeche_m2': round(area(r['rect']), 2)})
        wl = []
        for i, w in enumerate(merged_walls(fl), 1):
            lz = [[w['a'], w['c']], [w['b'], w['c']]] if w['o'] == 'h' else [[w['c'], w['a']], [w['c'], w['b']]]
            wl.append({'id': f'W-{fl}-{i:02d}', 'typ': w['typ'], 'bezeichnung': wall_name(w['typ']), 'dicke_cm': round(w['t'] * 100, 1),
                       'tragend': w['tragend'], 'linienzug': lz, 'laenge_m': round(w['b'] - w['a'], 3),
                       'vorsatzschale': bool(w['vs']), 'z_von_m': round(OKRD[fl], 3), 'z_bis_m': UKD[fl]})
        tl = []
        for i, d in enumerate(DOORS[fl], 1):
            rb = room(fl, d['b']) if d['b'] != 'AUSSEN' else None
            ra = room(fl, d['a'])
            if d['o'] == 'h': pos = [d['mid'], d['c']]; seiten = ('Süd', 'Nord')
            else: pos = [d['c'], d['mid']]; seiten = ('West', 'Ost')
            ziel = None
            if d['kind'] not in ('Öffnung', 'Lift'):
                for rr in ([ra, rb] if rb else [ra]):
                    x0, y0, x1, y1 = rr['rect']
                    if (d['o'] == 'h' and ((d['sw'] > 0 and y0 >= d['c'] - EPS) or (d['sw'] < 0 and y1 <= d['c'] + EPS))) or \
                       (d['o'] == 'v' and ((d['sw'] > 0 and x0 >= d['c'] - EPS) or (d['sw'] < 0 and x1 <= d['c'] + EPS))):
                        ziel = rr['id']
            tl.append({'id': f'T-{fl}-{i:02d}', 'art': d['kind'], 'verbindung': [d['a'], d['b']], 'wand_richtung': 'x (waagrecht)' if d['o'] == 'h' else 'y (senkrecht)',
                       'wand_koordinate': d['c'], 'position_mitte': [round(pos[0], 3), round(pos[1], 3)], 'breite_m': d['w'],
                       'aufschlag': None if d['kind'] in ('Öffnung', 'Lift') else {
                           'angel': ('bei kleinerem ' + ('x (West)' if d['o'] == 'h' else 'y (Süd)')) if d['hinge'] == 'lo' else ('bei größerem ' + ('x (Ost)' if d['o'] == 'h' else 'y (Nord)')),
                           'schwenkt_nach': seiten[1] if d['sw'] > 0 else seiten[0], 'schwenkt_in_raum': ziel}})
        fe = []
        for i, w in enumerate(WINS[fl], 1):
            r = room(fl, w['room'])
            if w['o'] == 'h': seite = 'Süd' if abs(w['c'] - ymin(fl)) < EPS else 'Nord'
            else: seite = 'West' if abs(w['c']) < EPS else 'Ost'
            br, hh = WIN_DEF[w['kind']]
            fe.append({'id': f'F-{fl}-{i:02d}', 'raum': w['room'], 'wand': seite, 'art': w['kind'], 'position_von': w['a'], 'position_bis': w['b'],
                       'breite_m': round(w['b'] - w['a'], 3), 'bruestung_m': br, 'hoehe_m': hh,
                       'achse_koordinate': w['c'], 'koordinate_laengs': 'x' if w['o'] == 'h' else 'y'})
        bt = []
        if fl == 'PH':
            bt.append({'id': 'B-PH-01', 'name': 'Dachterrasse Süd (auf Dach 1.OG)', 'wohnung': 'PH', 'typ': 'Balkon/Terrasse', 'rect': [0, 0, 26, PHS], 'flaeche_m2': round(26 * PHS, 2), 'in_bgf': False,
                       'rohdecke_okrd_m': round(OKRD['PH'], 3), 'deckenversprung': False, 'aufbau_hoehe_m': round(T_AUFBAU, 3), 'belag_ok_m': T_BELAG_OK,
                       'belag_unter_okff_cm': round((OKFF['PH'] - T_BELAG_OK) * 100, 1), 'entwaesserungsrinne': True,
                       'rinne': 'Gitterrost-Rinne ca. 10 cm vor den Fenstertüren/Hebeschiebetüren (x 0,4-10,4 m), Rost-OK = Belag-OK; Abdichtung am Türanschluss über Rinne (Annahme, ÖNORM B 7220 zu prüfen)',
                       'gefaelle': '2 % nach Süd (Dämmung 11,0 cm an der Tür bis 15,4 cm am Südrand), Belag eben auf Stelzlagern 2,0-6,4 cm',
                       'u_wert_w_m2k': round(T_U_MEAN, 3), 'u_wert_duennste_stelle_w_m2k': round(T_U_MIN, 3), 'u_wert_lambda_023_w_m2k': round(T_U_MIN_L023, 3),
                       'u_wert_grenze_w_m2k': 0.20, 'u_wert_rechenweg': 'EN ISO 6946, Rsi 0,10 / Rse 0,04, nur Schichten mit lambda; mittlere PIR-Dicke 13,2 cm',
                       'lichte_hoehe_darunter_m': LICHT['OG1'],
                       'schichten_aussen_innen': [{'schicht': n, 'dicke_mm': round(d * 1000, 1), 'lambda': lam} for n, d, lam in terrasse_layers(PIR_MEAN)]})
        else:
            for k, (x0, x1) in enumerate(((0, 11), (15, 26))):
                w_ = APT[fl][k]
                e = {'id': f'B-{fl}-{k+1}', 'name': ('Terrasse auf Gelände' if fl == 'EG' else 'Balkon (auskragend)'), 'wohnung': w_, 'typ': 'Balkon/Terrasse',
                     'rect': [x0, -PHS, x1, 0], 'flaeche_m2': round((x1 - x0) * PHS, 2), 'in_bgf': False}
                if fl == 'OG1':
                    e.update({'kragplatte_cm': BALKON['kragplatte_cm'], 'thermisch_getrennt': True, 'isokorb_typ': BALKON['isokorb_typ'],
                              'kragplatte_ok_m': BALKON['rohdecke_ok_m'], 'kragplatte_uk_m': round(BALKON['rohdecke_ok_m'] - 0.20, 3),
                              'belag_aufbau_m': BALKON['belag_aufbau_m'], 'belag_ok_m': BALKON['belag_ok_m'], 'belag_unter_okff_cm': 3.0,
                              'gelaender_m': BALKON['gelaender_m'], 'gelaender_ok_m': round(BALKON['belag_ok_m'] + BALKON['gelaender_m'], 2),
                              'tiefe_m': BALKON['tiefe_m'], 'breite_m': BALKON['breite_m']})
                else:
                    e.update({'auf_gelaende': True, 'belag_ok_m': -0.03, 'unter_balkon_lichte_hoehe_m': round(BALKON['rohdecke_ok_m'] - 0.20 + 0.03, 2),
                              'hinweis': 'Belag-OK -0,03 (Annahme); Balkon darüber Kragplatte UK 2,70'})
                bt.append(e)
        out[fl] = {'hoehen': {'okff_m': OKFF[fl], 'okrd_m': round(OKRD[fl], 3), 'uk_rohdecke_darueber_m': UKD[fl], 'lichte_hoehe_m': LICHT[fl],
                              'wand_z_von_m': round(OKRD[fl], 3), 'wand_z_bis_m': UKD[fl], 'fussbodenaufbau_m': AUF_EG if fl == 'EG' else AUF},
                   'raeume': rl, 'waende': wl, 'tueren': tl, 'fenster': fe, 'balkone_terrassen': bt,
                   'moebel': [{'art': f[0], 'raum': f[5], 'rect': [f[1], f[2], f[3], f[4]]} for f in FURN[fl]]}
    out['grundstueck'] = site_json()['grundstueck']
    out['nebengebaeude'] = site_json()['nebengebaeude']
    return out

# ------------------------------------------------------------------ Hauptprogramm
if __name__ == '__main__':
    rows, ok, SUMS = pruefung()
    LABEL_OFF.update({('PH', 'PH:Diele'): (-0.9, -0.2), ('PH', 'PH:W_GB'): (0, 0.8), ('PH', 'PH:W_KU'): (-3.2, 0.3)})
    for fl in FLOORS:
        svg, W, H = build_svg(fl, SUMS, LABEL_OFF)
        open(os.path.join(HERE, f'{fl}.svg'), 'w', encoding='utf-8').write(svg)
    json.dump(build_json(SUMS), open(os.path.join(HERE, 'raumliste.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(HERE, '..', 'lageplan'), exist_ok=True)
    json.dump(site_json(), open(os.path.join(HERE, '..', 'lageplan', 'lageplan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    out = ['| Prüfung | Geschoss/Whg | Ergebnis | Detail |', '|---|---|---|---|'] + [f'| {a} | {b} | {c} | {d} |' for a, b, c, d in rows]
    tab = '\n'.join(out)
    print(tab)
    print('\nWohnnutzfläche je Wohnung (m²):', {f'{k[1]} ({k[0]})': round(v, 1) for k, v in SUMS.items()})
    print('GESAMT:', 'ALLE PRÜFUNGEN BESTANDEN' if ok else 'FEHLER VORHANDEN')
    open(os.path.join(HERE, 'pruefung.md'), 'w', encoding='utf-8').write(
        '# Prüfergebnisse Variante A FINAL v2\n\nErzeugt von `gen_final.py` (automatisch, aus `raumliste.json`-Daten). Flächen = Rechteckmaße bis Wandachse.\n\n' + tab +
        f'\n\nGesamt: {"alle bestanden" if ok else "FEHLER"}\n\n## Kennzahlen v2\n\n'
        f'* Lichte Raumhöhe {fm(LICHT["EG"],2)} m (3,10 − 0,20 − 0,28 − 0,01) in EG, OG1, PH; OKFF 0,00 / 3,10 / 6,20; Gebäudehöhe {fm(DACH_OKRD+DACH_AUFBAU,2)} m (mit Attika {fm(DACH_OKRD+DACH_AUFBAU+ATTIKA_H,2)} m)\n'
        f'* WNF: Whg 1–4 je 148,0 m² (Entwurf A 143,0; +3,5 %), Penthouse 243,6 m²; BGF 956,8 m² (EG/OG1 338,0, PH 280,8)\n'
        f'* Nebengebäude geschlossen {fm(NEBEN_GESCHLOSSEN,2)} m² (Garage {fm(area(GARAGE),2)} + Müll/Fahrrad {fm(area(MUELL),2)}); BGF gesamt {fm(956.8+NEBEN_GESCHLOSSEN,2)} m², GFZ {fm((956.8+NEBEN_GESCHLOSSEN)/2000,4)} ≤ 0,5\n'
        f'* Terrasse PH: Belag-OK {fm(T_BELAG_OK,3)} (3,2 cm unter OKFF), U {fm(T_U_MEAN,3)} (dünnste Stelle {fm(T_U_MIN,3)}) W/m²K\n'
        '* Änderungen gegenüber v1: siehe `BESCHREIBUNG.md` (Abschnitt Änderungsliste v1 → v2); alte Version unter `v1/`.\n')
    sys.exit(0 if ok else 1)
