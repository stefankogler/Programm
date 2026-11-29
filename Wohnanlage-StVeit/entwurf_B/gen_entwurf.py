#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Variante B "Kern im Norden" - Mehrparteienhaus St. Veit an der Glan.
Koordinaten: x West->Ost, y Sued->Nord (y=0 Suedfassade), Meter, Achsmass (Wandachse = Raumkante).
Erzeugt Raum-/Tuer-/Fensterlisten, Pruefung (BFS etc.), SVG/PNG-Plaene. Aendert keine bestehenden Dateien.
ANNAHMEN sind im Text mit "Annahme" gekennzeichnet."""
import os, sys, math, html, json, subprocess
from collections import deque

OUT = os.path.dirname(os.path.abspath(__file__))
BW, BD, PHS = 26.0, 13.0, 2.2
T_AW, T_KW, T_TIW, T_NIW = 0.38, 0.25, 0.20, 0.115
AUF = {'wohn', 'schlaf', 'kind', 'arbeit'}          # Aufenthaltsraeume
WET = {'bad', 'wc'}
NONWNF = {'aussen', 'core'}
H_F, H_T = 1.4, 2.2                                  # Annahme: Fensterhoehe / Fenstertuer

# ---------------------------------------------------------------- Vorlage Wohnung links (EG/OG1)
# (Name, x0, y0, x1, y1, Typ)
L_ROOMS = [
    ('Wohnküche', 0, 0, 8.0, 6.6, 'wohn'),
    ('Arbeiten/Gast', 8.0, 0, 13, 4.2, 'arbeit'),
    ('Abstell', 8.0, 4.2, 10.5, 6.6, 'abstell'),
    ('Bad', 10.5, 4.2, 13, 7.8, 'bad'),
    ('Diele', 6.0, 6.6, 10.5, 8.9, 'flur'),
    ('Eltern', 0, 8.9, 4.5, 13, 'schlaf'),
    ('Kind 1', 4.5, 8.9, 7.4, 13, 'kind'),
    ('Kind 2', 7.4, 8.9, 10.5, 13, 'kind'),
    ('Ankleide', 3.0, 6.6, 6.0, 8.9, 'ankleide'),
    ('Bad en suite', 0, 6.6, 3.0, 8.9, 'bad'),
    ('@T', 0, -PHS, 13, 0, 'aussen'),
]


def D(a, b, o, c, s0, s1, hinge='lo', sw=1, kind='d'):
    return dict(a=a, b=b, o=o, c=c, s0=s0, s1=s1, hinge=hinge, sw=sw, kind=kind)


def Wn(room, o, c, s0, s1, k='F'):
    return dict(room=room, o=o, c=c, s0=s0, s1=s1, k=k)


L_DOORS = [
    D('Diele', 'K:Foyer', 'v', 10.5, 7.9, 8.8, 'lo', -1),
    D('Diele', 'Wohnküche', 'h', 6.6, 6.4, 7.3, 'lo', -1),
    D('Diele', 'Abstell', 'h', 6.6, 8.6, 9.5, 'hi', -1),
    D('Diele', 'Bad', 'v', 10.5, 6.8, 7.6, 'lo', 1),
    D('Diele', 'Ankleide', 'v', 6.0, 7.3, 8.2, 'lo', -1),
    D('Ankleide', 'Eltern', 'h', 8.9, 3.3, 4.2, 'lo', 1),
    D('Eltern', 'Bad en suite', 'h', 8.9, 0.8, 1.6, 'lo', 1),
    D('Diele', 'Kind 1', 'h', 8.9, 6.2, 7.1, 'hi', 1),
    D('Diele', 'Kind 2', 'h', 8.9, 8.4, 9.3, 'lo', 1),
    D('Wohnküche', 'Arbeiten/Gast', 'v', 8.0, 1.2, 2.1, 'lo', 1),
    D('Wohnküche', '@T', 'h', 0, 3.0, 5.0, 'lo', -1, 'slide'),
    D('Arbeiten/Gast', '@T', 'h', 0, 9.3, 10.5, 'lo', -1, 'slide'),
]
L_WINS = [
    Wn('Wohnküche', 'h', 0, 0.4, 3.0), Wn('Wohnküche', 'h', 0, 3.0, 5.0, 'T'), Wn('Wohnküche', 'h', 0, 5.0, 7.6),
    Wn('Wohnküche', 'v', 0, 0.4, 3.2), Wn('Wohnküche', 'v', 0, 3.8, 6.2),
    Wn('Arbeiten/Gast', 'h', 0, 8.5, 9.3), Wn('Arbeiten/Gast', 'h', 0, 9.3, 10.5, 'T'), Wn('Arbeiten/Gast', 'h', 0, 10.5, 12.5),
    Wn('Eltern', 'v', 0, 10.0, 12.2), Wn('Eltern', 'h', 13, 1.0, 3.8),
    Wn('Bad en suite', 'v', 0, 7.2, 8.2),
    Wn('Kind 1', 'h', 13, 5.3, 6.9), Wn('Kind 2', 'h', 13, 8.3, 9.9),
]
L_FURN = {
    'Wohnküche': [('Küchenzeile', 0.3, 5.95, 4.6, 6.5), ('Kochinsel', 1.0, 4.2, 3.4, 5.0), ('Esstisch', 5.0, 1.6, 7.4, 2.8),
                  ('Sofa', 0.8, 1.4, 3.6, 2.4), ('Couchtisch', 1.3, 2.7, 3.0, 3.5)],
    'Arbeiten/Gast': [('Schreibtisch', 9.4, 0.4, 11.4, 1.1), ('Schlafcouch', 8.3, 2.3, 9.3, 4.1), ('Regal', 11.6, 3.5, 12.8, 4.1)],
    'Abstell': [('Regal', 9.9, 4.4, 10.4, 6.4)],
    'Bad': [('Wanne', 11.0, 4.35, 12.85, 5.1), ('WC', 12.15, 5.5, 12.85, 6.3), ('Waschmaschine', 11.0, 5.4, 11.6, 6.0),
            ('Waschtisch', 11.7, 7.1, 12.85, 7.65)],
    'Eltern': [('Bett', 1.2, 10.6, 3.2, 12.8), ('Nachttisch', 0.7, 12.2, 1.15, 12.8), ('Nachttisch', 3.25, 12.2, 3.7, 12.8)],
    'Ankleide': [('Schrank', 3.15, 6.7, 5.9, 7.2), ('Schrank', 4.6, 8.35, 5.85, 8.85)],
    'Bad en suite': [('Waschtisch', 0.25, 7.0, 0.9, 8.2), ('Dusche', 1.9, 6.75, 2.9, 7.75), ('WC', 2.35, 8.0, 2.9, 8.8)],
    'Kind 1': [('Bett', 4.65, 10.9, 5.65, 12.9), ('Schreibtisch', 6.4, 12.2, 7.3, 12.9), ('Schrank', 4.65, 9.1, 5.25, 10.3)],
    'Kind 2': [('Bett', 9.4, 10.9, 10.4, 12.9), ('Schreibtisch', 7.6, 12.2, 8.7, 12.9), ('Schrank', 7.55, 9.1, 8.1, 10.5)],
}

# ---------------------------------------------------------------- Kern (EG/OG1)
CORE_ROOMS = [('Foyer', 10.5, 7.8, 15.5, 10.0, 'core'), ('Stiegenhaus', 10.5, 10.0, 14.2, 13.0, 'core'),
              ('Lift', 14.2, 10.0, 15.5, 11.7, 'core'), ('Technik', 14.2, 11.7, 15.5, 13.0, 'core')]
STAIRS = [('Treppe', 10.75, 10.1, 11.85, 12.2), ('Treppe', 11.95, 10.1, 13.05, 12.2)]
CORE_DOORS = [
    D('Foyer', 'Stiegenhaus', 'h', 10.0, 10.5, 14.2, 'lo', -1, 'open'),
    D('Lift', 'Foyer', 'h', 10.0, 14.35, 15.25, 'lo', -1, 'slide'),
    D('Technik', 'Stiegenhaus', 'v', 14.2, 11.8, 12.7, 'lo', 1),
]
CORE_WINS = [Wn('Stiegenhaus', 'h', 13, 10.9, 12.7)]
CORE_DOOR_EG = D('AUSSEN', 'Stiegenhaus', 'h', 13, 13.15, 14.15, 'lo', -1)

# ---------------------------------------------------------------- Penthouse (komplett explizit)
PH_ROOMS = [
    ('Wohnküche', 0, 2.2, 13, 6.6, 'wohn'), ('Gäste-WC', 10.5, 6.6, 13, 7.8, 'wc'),
    ('Flur West', 6.0, 6.6, 10.5, 8.9, 'flur'), ('Eltern', 0, 8.9, 4.5, 13, 'schlaf'),
    ('Ankleide', 3.0, 6.6, 6.0, 8.9, 'ankleide'), ('Bad en suite', 0, 6.6, 3.0, 8.9, 'bad'),
    ('Arbeiten', 4.5, 8.9, 7.4, 13, 'arbeit'), ('Gast', 7.4, 8.9, 10.5, 13, 'schlaf'),
    ('Wohnzimmer', 13, 2.2, 26, 7.8, 'wohn'), ('Wellness-Bad', 15.5, 7.8, 18.3, 13, 'bad'),
    ('Atelier', 18.3, 7.8, 26, 13, 'arbeit'),
    ('Diele', 10.5, 7.8, 15.5, 10.0, 'flur'), ('Treppe', 10.5, 10.0, 14.2, 13.0, 'core'),
    ('Lift', 14.2, 10.0, 15.5, 11.7, 'core'), ('Abstell', 14.2, 11.7, 15.5, 13.0, 'abstell'),
    ('Dachterrasse', 0, 0, 26, PHS, 'aussen'),
]
PH_DOORS = [
    D('Lift', 'Diele', 'h', 10.0, 14.35, 15.25, 'lo', -1, 'slide'),
    D('Treppe', 'Diele', 'h', 10.0, 11.0, 11.9, 'lo', -1),
    D('Abstell', 'Treppe', 'v', 14.2, 11.8, 12.7, 'lo', -1),
    D('Diele', 'Flur West', 'v', 10.5, 7.9, 8.8, 'lo', -1),
    D('Diele', 'Wellness-Bad', 'v', 15.5, 7.9, 8.8, 'lo', 1),
    D('Diele', 'Wohnzimmer', 'h', 7.8, 13.6, 14.9, 'lo', -1),
    D('Flur West', 'Wohnküche', 'h', 6.6, 6.4, 7.3, 'lo', -1),
    D('Flur West', 'Gäste-WC', 'v', 10.5, 6.8, 7.6, 'lo', 1),
    D('Flur West', 'Ankleide', 'v', 6.0, 7.3, 8.2, 'lo', -1),
    D('Ankleide', 'Eltern', 'h', 8.9, 3.3, 4.2, 'lo', 1),
    D('Eltern', 'Bad en suite', 'h', 8.9, 0.8, 1.6, 'lo', 1),
    D('Flur West', 'Arbeiten', 'h', 8.9, 6.2, 7.1, 'hi', 1),
    D('Flur West', 'Gast', 'h', 8.9, 8.4, 9.3, 'lo', 1),
    D('Wohnküche', 'Wohnzimmer', 'v', 13, 3.4, 5.4, 'lo', 1, 'open'),
    D('Wohnzimmer', 'Atelier', 'h', 7.8, 21.0, 22.2, 'lo', 1),
    D('Wohnküche', 'Dachterrasse', 'h', 2.2, 3.2, 5.2, 'lo', -1, 'slide'),
    D('Wohnzimmer', 'Dachterrasse', 'h', 2.2, 16.0, 19.0, 'lo', -1, 'slide'),
]
PH_WINS = [
    Wn('Wohnküche', 'h', 2.2, 0.4, 3.2), Wn('Wohnküche', 'h', 2.2, 3.2, 5.2, 'T'), Wn('Wohnküche', 'h', 2.2, 5.2, 12.6),
    Wn('Wohnküche', 'v', 0, 2.8, 6.0),
    Wn('Wohnzimmer', 'h', 2.2, 13.4, 16.0), Wn('Wohnzimmer', 'h', 2.2, 16.0, 19.0, 'T'), Wn('Wohnzimmer', 'h', 2.2, 19.0, 25.6),
    Wn('Wohnzimmer', 'v', 26, 2.8, 7.4),
    Wn('Eltern', 'v', 0, 10.0, 12.2), Wn('Eltern', 'h', 13, 1.0, 3.8), Wn('Bad en suite', 'v', 0, 7.2, 8.2),
    Wn('Arbeiten', 'h', 13, 5.3, 6.9), Wn('Gast', 'h', 13, 8.3, 9.9), Wn('Wellness-Bad', 'h', 13, 16.2, 17.6),
    Wn('Atelier', 'h', 13, 19.0, 25.0), Wn('Atelier', 'v', 26, 8.8, 12.2), Wn('Treppe', 'h', 13, 11.0, 13.0),
]
PH_FURN = {
    'Wohnküche': [('Küchenzeile', 0.3, 5.95, 6.0, 6.5), ('Kochinsel', 1.0, 4.4, 3.8, 5.2), ('Esstisch', 6.5, 3.0, 9.7, 4.2)],
    'Gäste-WC': [('WC', 12.2, 7.1, 12.85, 7.7), ('Waschtisch', 11.45, 7.2, 12.0, 7.7)],
    'Eltern': L_FURN['Eltern'], 'Ankleide': L_FURN['Ankleide'], 'Bad en suite': L_FURN['Bad en suite'],
    'Arbeiten': [('Schreibtisch', 5.0, 12.2, 7.2, 12.9), ('Regal', 4.65, 9.1, 5.25, 11.4)],
    'Gast': [('Bett', 9.0, 10.9, 10.4, 12.9), ('Schrank', 7.55, 9.1, 8.1, 10.5)],
    'Wohnzimmer': [('Sofa', 15.0, 5.2, 18.4, 6.1), ('Sofa', 19.0, 3.6, 19.9, 6.6), ('Couchtisch', 16.0, 3.8, 18.0, 4.6),
                   ('TV-Board', 23.0, 7.2, 25.2, 7.65)],
    'Wellness-Bad': [('Sauna', 15.7, 9.6, 17.1, 11.0), ('Dusche', 17.2, 9.6, 18.1, 10.5), ('Wanne', 16.0, 12.0, 17.8, 12.9),
                     ('Waschtisch', 17.3, 8.0, 18.1, 8.6)],
    'Atelier': [('Schreibtisch', 20.5, 12.0, 23.0, 12.9), ('Regal', 25.4, 9.0, 25.9, 12.0), ('Sofa', 19.0, 9.0, 19.9, 11.0)],
    'Treppe': STAIRS,
}

# tragende Waende (orient, Koordinate, von, bis, Dicke) je Geschoss
BEAR_EGOG = [('h', 8.9, 0, 10.5, T_TIW), ('h', 8.9, 15.5, 26, T_TIW), ('v', 8.0, 0, 6.6, T_TIW), ('v', 18.0, 0, 6.6, T_TIW),
             ('v', 13.0, 0, 7.8, T_KW), ('v', 10.5, 7.8, 13, T_KW), ('v', 15.5, 7.8, 13, T_KW), ('h', 7.8, 10.5, 15.5, T_KW)]
BEAR_PH = [('h', 8.9, 0, 10.5, T_TIW), ('v', 13.0, 2.2, 7.8, T_KW), ('v', 10.5, 7.8, 13, T_KW), ('v', 15.5, 7.8, 13, T_KW),
           ('h', 7.8, 10.5, 15.5, T_KW)]
BEAR = {'EG': BEAR_EGOG, 'OG1': BEAR_EGOG, 'PH': BEAR_PH}


# ---------------------------------------------------------------- Spiegeln / Aufbau
def m_door(d):
    d = dict(d)
    if d['o'] == 'v':
        d['c'] = BW - d['c']; d['sw'] = -d['sw']
    else:
        d['s0'], d['s1'] = BW - d['s1'], BW - d['s0']; d['hinge'] = 'hi' if d['hinge'] == 'lo' else 'lo'
    return d


def m_win(w):
    w = dict(w)
    if w['o'] == 'v': w['c'] = BW - w['c']
    else: w['s0'], w['s1'] = BW - w['s1'], BW - w['s0']
    return w


def build_level(level):
    """liefert dict(rooms, doors, wins, furn) mit vollstaendigen Raum-IDs 'Whg 1: Wohnküche'"""
    rooms, doors, wins, furn = [], [], [], {}
    tname = 'Terrasse' if level == 'EG' else 'Balkon'

    def rid(apt, n):
        if n == 'AUSSEN': return n
        if n.startswith('K:'): return 'Kern: ' + n[2:]
        if n == '@T': n = tname
        return f'{apt}: {n}'

    def add_room(apt, n, x0, y0, x1, y1, t):
        if n == '@T': n = tname
        rooms.append(dict(id=f'{apt}: {n}', apt=apt, n=n, x0=x0, y0=y0, x1=x1, y1=y1, t=t))

    if level in ('EG', 'OG1'):
        apts = ('Whg 1', 'Whg 2') if level == 'EG' else ('Whg 3', 'Whg 4')
        for k, apt in enumerate(apts):
            mir = (k == 1)
            for n, x0, y0, x1, y1, t in L_ROOMS:
                if mir: x0, x1 = BW - x1, BW - x0
                add_room(apt, n, x0, y0, x1, y1, t)
            for d in L_DOORS:
                d2 = m_door(d) if mir else dict(d)
                d2['a'], d2['b'] = rid(apt, d['a']), rid(apt, d['b']); d2['apt'] = apt; doors.append(d2)
            for w in L_WINS:
                w2 = m_win(w) if mir else dict(w); w2['room'] = rid(apt, w['room']); wins.append(w2)
            for n, items in L_FURN.items():
                furn[rid(apt, n)] = [(a, BW - x1, y0, BW - x0, y1) if mir else (a, x0, y0, x1, y1) for a, x0, y0, x1, y1 in items]
        for n, x0, y0, x1, y1, t in CORE_ROOMS: add_room('Kern', n, x0, y0, x1, y1, t)
        for d in CORE_DOORS:
            d2 = dict(d); d2['a'], d2['b'] = rid('Kern', d['a']), rid('Kern', d['b']); d2['apt'] = 'Kern'; doors.append(d2)
        if level == 'EG':
            d2 = dict(CORE_DOOR_EG); d2['b'] = rid('Kern', d2['b']); d2['apt'] = 'Kern'; doors.append(d2)
        for w in CORE_WINS:
            w2 = dict(w); w2['room'] = rid('Kern', w['room']); wins.append(w2)
        furn[rid('Kern', 'Stiegenhaus')] = STAIRS
    else:
        apt = 'Penthouse'
        for n, x0, y0, x1, y1, t in PH_ROOMS: add_room(apt, n, x0, y0, x1, y1, t)
        for d in PH_DOORS:
            d2 = dict(d); d2['a'], d2['b'] = rid(apt, d['a']), rid(apt, d['b']); d2['apt'] = apt; doors.append(d2)
        for w in PH_WINS:
            w2 = dict(w); w2['room'] = rid(apt, w['room']); wins.append(w2)
        for n, items in PH_FURN.items(): furn[rid(apt, n)] = list(items)
    return dict(level=level, rooms=rooms, doors=doors, wins=wins, furn=furn)


LEVELS = {l: build_level(l) for l in ('EG', 'OG1', 'PH')}
BGF_SOLL = {'EG': 338.0, 'OG1': 338.0, 'PH': 280.8}


# ---------------------------------------------------------------- Geometrie-Helfer
EPS = 1e-6
fmt = lambda v, n=1: f'{v:.{n}f}'.replace('.', ',')


def inside_building(level, x, y):
    return 0 <= x <= BW and (PHS if level == 'PH' else 0) <= y <= BD


def room_at(L, x, y):
    for r in L['rooms']:
        if r['t'] == 'aussen': continue
        if r['x0'] + EPS < x < r['x1'] - EPS and r['y0'] + EPS < y < r['y1'] - EPS: return r
    return None


def edge_info(L, r, side):
    """liefert (Dicke, Nachbar) fuer die Seite W/E/S/N eines Raums"""
    lv = L['level']
    xm, ym = (r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2
    if side == 'W': p, c, o, s = (r['x0'] - 0.05, ym), r['x0'], 'v', ym
    if side == 'E': p, c, o, s = (r['x1'] + 0.05, ym), r['x1'], 'v', ym
    if side == 'S': p, c, o, s = (xm, r['y0'] - 0.05), r['y0'], 'h', xm
    if side == 'N': p, c, o, s = (xm, r['y1'] + 0.05), r['y1'], 'h', xm
    if not inside_building(lv, *p): return T_AW, None
    nb = room_at(L, *p)
    if nb is None: return T_NIW, None
    if nb['apt'] != r['apt']: return T_KW, nb
    for (oo, cc, a, b, t) in BEAR[lv]:
        if oo == o and abs(cc - c) < EPS and a - EPS <= s <= b + EPS: return t, nb
    if r['n'] == 'Lift' or nb['n'] == 'Lift': return T_KW, nb
    return T_NIW, nb


def net_area(L, r):
    if r['t'] == 'aussen': return (r['x1'] - r['x0']) * (r['y1'] - r['y0'])
    ins = {s: edge_info(L, r, s)[0] / 2 for s in 'WESN'}
    return (r['x1'] - r['x0'] - ins['W'] - ins['E']) * (r['y1'] - r['y0'] - ins['S'] - ins['N'])


def gross(r): return (r['x1'] - r['x0']) * (r['y1'] - r['y0'])


def is_wnf(r): return r['t'] not in NONWNF and r['n'] not in ('Treppe', 'Lift', 'Technik')


def door_geom(d):
    w = d['s1'] - d['s0']
    if d['o'] == 'v':
        hy = d['s0'] if d['hinge'] == 'lo' else d['s1']; cy = d['s1'] if d['hinge'] == 'lo' else d['s0']
        return (d['c'], hy), (d['c'], cy), (d['c'] + d['sw'] * w, hy)
    hx = d['s0'] if d['hinge'] == 'lo' else d['s1']; cx = d['s1'] if d['hinge'] == 'lo' else d['s0']
    return (hx, d['c']), (cx, d['c']), (hx, d['c'] + d['sw'] * w)


def swing_box(d):
    w = d['s1'] - d['s0']
    if d['o'] == 'v':
        a, b = sorted((d['c'], d['c'] + d['sw'] * w)); return (a, d['s0'], b, d['s1'])
    a, b = sorted((d['c'], d['c'] + d['sw'] * w)); return (d['s0'], a, d['s1'], b)


def overlap(a, b, tol=EPS):
    return a[0] < b[2] - tol and b[0] < a[2] - tol and a[1] < b[3] - tol and b[1] < a[3] - tol


# ---------------------------------------------------------------- Pruefung
ROWS = []          # (Pruefpunkt, Objekt, Soll, Ist, ok)
def row(p, o, soll, ist, ok): ROWS.append((p, o, soll, ist, bool(ok)))


def bfs(adj, start, nodes, removed=frozenset()):
    seen = {start} if start not in removed else set(); q = deque(seen)
    while q:
        u = q.popleft()
        for v in adj.get(u, ()):
            if v in nodes and v not in seen and v not in removed: seen.add(v); q.append(v)
    return seen


def on_edge(r, d, who):
    """Tuer liegt vollstaendig auf einer gemeinsamen Raumkante"""
    if d['o'] == 'v':
        ok = (abs(r['x0'] - d['c']) < EPS or abs(r['x1'] - d['c']) < EPS) and r['y0'] - EPS <= d['s0'] and d['s1'] <= r['y1'] + EPS
    else:
        ok = (abs(r['y0'] - d['c']) < EPS or abs(r['y1'] - d['c']) < EPS) and r['x0'] - EPS <= d['s0'] and d['s1'] <= r['x1'] + EPS
    return ok


def run_checks():
    ROWS.clear(); SUM = {}
    for lv, L in LEVELS.items():
        R = {r['id']: r for r in L['rooms']}
        # 1 BGF
        bg = sum(gross(r) for r in L['rooms'] if r['t'] != 'aussen')
        row('BGF', lv, fmt(BGF_SOLL[lv], 1) + ' m²', fmt(bg, 1) + ' m²', abs(bg - BGF_SOLL[lv]) < 0.01)
        # 2 Ueberlappungen
        bad = [(a['id'], b['id']) for i, a in enumerate(L['rooms']) for b in L['rooms'][i + 1:]
               if overlap((a['x0'], a['y0'], a['x1'], a['y1']), (b['x0'], b['y0'], b['x1'], b['y1']))]
        row('Räume überlappungsfrei', lv, '0', str(len(bad)), not bad)
        # 3 Tueren
        adj = {}
        for d in L['doors']:
            a, b = d['a'], d['b']
            ok = True
            for who in (a, b):
                if who == 'AUSSEN': continue
                ok &= on_edge(R[who], d, who)
            if a != 'AUSSEN' and b != 'AUSSEN':
                ra, rb = R[a], R[b]
                # gemeinsame Kante: beide Seiten beruehren dieselbe Linie c
                ok &= (abs((ra['x0'] if d['o'] == 'v' else ra['y0']) - d['c']) < EPS or abs((ra['x1'] if d['o'] == 'v' else ra['y1']) - d['c']) < EPS)
                ok &= (abs((rb['x0'] if d['o'] == 'v' else rb['y0']) - d['c']) < EPS or abs((rb['x1'] if d['o'] == 'v' else rb['y1']) - d['c']) < EPS)
            w = d['s1'] - d['s0']
            wet = any(R[x]['t'] in WET for x in (a, b) if x != 'AUSSEN')
            need = 0.80 if wet else 0.90
            if d['kind'] != 'open':
                if w + EPS < need: ok = False
            d['ok'] = ok
            if not ok: row('Tür auf Raumkante / Breite', f'{lv} {a}-{b}', f'≥{need:.2f}', f'{w:.2f}', False)
            adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
        nd = [d for d in L['doors'] if d['kind'] != 'open']
        wmin = min(d['s1'] - d['s0'] for d in nd)
        row('Türbreiten (≥0,90; Bad/WC ≥0,80)', lv, f'{len(nd)} Türen', f'min {fmt(wmin,2)} m', all(d['ok'] for d in L['doors']))
        # 4 pro Wohnung
        apts = sorted({r['apt'] for r in L['rooms'] if r['apt'] != 'Kern'})
        for apt in apts:
            rs = [r for r in L['rooms'] if r['apt'] == apt]
            ids = {r['id'] for r in rs}
            start = f'{apt}: Diele'
            # Zugang: genau eine Wohnungstuer zum Kern (PH: Lift im Apartment, keine Tuer zum Kern)
            ent = [d for d in L['doors'] if (d['a'] in ids) != (d['b'] in ids) and 'AUSSEN' not in (d['a'], d['b'])]
            exp = 0 if apt == 'Penthouse' else 1
            row('Wohnungszugänge zum Stiegenhaus', apt, 'PH: 0 (Lift privat)' if exp == 0 else '1', str(len(ent)), len(ent) == exp)
            reach = bfs(adj, start, ids)
            miss = sorted(ids - reach)
            row('BFS: alle Räume erreichbar', apt, f'{len(ids)} Räume', f'{len(reach)} erreicht', not miss)
            # Durchgangszimmer
            thr = []
            for r in rs:
                if r['t'] in AUF and not r['n'].startswith('Wohn'):
                    rest = bfs(adj, start, ids, frozenset({r['id']}))
                    lost = [x for x in ids if x not in rest and x != r['id']]
                    # En-suite-Bad hinter Schlafraum ist erlaubt
                    lost = [x for x in lost if not (R[x]['t'] in WET and adj[x] == {r['id']})]
                    if lost: thr.append(r['n'])
            row('keine Durchgangszimmer (außer Wohn…)', apt, '–', ', '.join(thr) or 'keine', not thr)
            # Schlafraeume nicht ueber Bad/WC / andere Schlafraeume
            slp = [r for r in rs if r['t'] in ('schlaf', 'kind')]
            bad_s = []
            for r in slp:
                blocked = frozenset(x['id'] for x in rs if x['t'] in WET or (x['t'] in ('schlaf', 'kind') and x['id'] != r['id']))
                if r['id'] not in bfs(adj, start, ids, blocked): bad_s.append(r['n'])
            row('Schlafräume nicht über Bad/WC/Schlafraum', apt, f'{len(slp)} Räume', ', '.join(bad_s) or 'alle frei', not bad_s)
            # Fenster
            for r in rs:
                if r['t'] in AUF:
                    ws = [w for w in L['wins'] if w['room'] == r['id']]
                    okw = bool(ws)
                    for w in ws:
                        if w['o'] == 'v': ext = abs(w['c']) < EPS or abs(w['c'] - BW) < EPS; wr = (r['y0'], r['y1']); edge_ok = abs(r['x0'] - w['c']) < EPS or abs(r['x1'] - w['c']) < EPS
                        else: ext = abs(w['c'] - (PHS if lv == 'PH' else 0)) < EPS or abs(w['c'] - BD) < EPS; wr = (r['x0'], r['x1']); edge_ok = abs(r['y0'] - w['c']) < EPS or abs(r['y1'] - w['c']) < EPS
                        okw &= ext and edge_ok and wr[0] - EPS <= w['s0'] and w['s1'] <= wr[1] + EPS
                    area = sum((w['s1'] - w['s0']) * (H_T if w['k'] == 'T' else H_F) for w in ws)
                    q = area / net_area(L, r)
                    row('Fenster in Außenwand, Licht ≥ 1/10', r['id'], 'AW-Fenster; ≥10 %', f'{len(ws)} Fst., {fmt(q*100,0)} %', okw and q >= 0.10)
            # Mindestflaechen
            for r in rs:
                a = net_area(L, r)
                if r['t'] == 'schlaf': row('Mindestfläche Schlafzimmer', r['id'], '≥ 10 m²', fmt(a) + ' m²', a >= 10)
                if r['t'] == 'kind': row('Mindestfläche Kind', r['id'], '≥ 10 m²', fmt(a) + ' m²', a >= 10)
                if r['n'] == 'Wohnküche': row('Mindestfläche Wohnküche', r['id'], '≥ 30 m²', fmt(a) + ' m²', a >= 30)
            wnf = sum(net_area(L, r) for r in rs if is_wnf(r))
            fl = sum(net_area(L, r) for r in rs if r['t'] == 'flur')
            gr = sum(gross(r) for r in rs if r['t'] != 'aussen')
            SUM[(lv, apt)] = dict(wnf=wnf, flur=fl, gross=gr)
            lo, hi = (223.25, 246.75) if apt == 'Penthouse' else (140.0, 145.0)
            row('Wohnnutzfläche', apt, f'{fmt(lo)}–{fmt(hi)} m²' if apt != 'Penthouse' else '235 ±5 % (223,3–246,8)', fmt(wnf) + ' m²', lo - 0.05 <= wnf <= hi + 0.05)
            row('Flur ≤ 8 % WNF', apt, '≤ 8,0 %', f'{fmt(fl)} m² = {fmt(fl/wnf*100)} %', fl / wnf <= 0.08)
        # Moebel
        issues = []
        for rid_, items in L['furn'].items():
            r = R[rid_]
            for i, (k, x0, y0, x1, y1) in enumerate(items):
                if not (r['x0'] - 0.02 <= x0 and x1 <= r['x1'] + 0.02 and r['y0'] - 0.02 <= y0 and y1 <= r['y1'] + 0.02): issues.append(f'{rid_}:{k} ausserhalb')
                for k2, a0, b0, a1, b1 in items[i + 1:]:
                    if overlap((x0, y0, x1, y1), (a0, b0, a1, b1), 0.01): issues.append(f'{rid_}:{k}/{k2} überlappt')
                for d in L['doors']:
                    if d['kind'] == 'd' and rid_ in (d['a'], d['b']) and overlap((x0, y0, x1, y1), swing_box(d), 0.02): issues.append(f'{rid_}:{k} im Türschwenk')
        row('Möbel im Raum, nicht im Türschwenk', lv, '0 Konflikte', f'{len(issues)}' + (': ' + '; '.join(issues[:4]) if issues else ''), not issues)
        # tragende Waende
        for (o, c, a, b, t) in BEAR[lv]:
            pts = [a + 0.03 + i * 0.05 for i in range(int((b - a - 0.06) / 0.05) + 1)]
            ok = True
            for s in pts:
                f = False
                for r in L['rooms']:
                    if r['t'] == 'aussen': continue
                    if o == 'h' and (abs(r['y0'] - c) < EPS or abs(r['y1'] - c) < EPS) and r['x0'] - EPS <= s <= r['x1'] + EPS: f = True
                    if o == 'v' and (abs(r['x0'] - c) < EPS or abs(r['x1'] - c) < EPS) and r['y0'] - EPS <= s <= r['y1'] + EPS: f = True
                    if f: break
                ok &= f
            row('tragende Wand vorhanden', f'{lv} {o}={c} [{a};{b}] d={int(t*100)} cm', 'durchgehend', 'ja' if ok else 'LÜCKE', ok)
    # Durchlauf der Geschosse
    ok1 = BEAR['EG'] == BEAR['OG1']
    row('tragende Wände EG = OG1', 'EG/OG1', 'identisch', 'identisch' if ok1 else 'abweichend', ok1)
    for (o, c, a, b, t) in BEAR['PH']:
        ok = any(oo == o and abs(cc - c) < EPS and aa <= a + EPS and b <= bb + EPS and tt == t for (oo, cc, aa, bb, tt) in BEAR['OG1'])
        row('PH-tragende Wand über OG1-Wand', f'{o}={c} [{a};{b}]', 'darunter vorhanden', 'ja' if ok else 'NEIN', ok)
    return SUM


def print_table(rows, path=None):
    hdr = ('Prüfpunkt', 'Objekt', 'Soll', 'Ist', 'OK')
    data = [hdr] + [(p, o, s, i, 'OK' if k else 'FEHLER') for p, o, s, i, k in rows]
    w = [min(max(len(str(r[c])) for r in data), m) for c, m in zip(range(5), (44, 40, 30, 46, 6))]
    lines = []
    for j, r in enumerate(data):
        lines.append(' | '.join(str(r[c])[:w[c]].ljust(w[c]) for c in range(5)))
        if j == 0: lines.append('-+-'.join('-' * x for x in w))
    txt = '\n'.join(lines)
    print(txt)
    if path: open(path, 'w', encoding='utf-8').write(txt + '\n')


# ---------------------------------------------------------------- Zeichnung (SVG)
S, ML, MT = 36, 80, 120
SVGW = int(2 * ML + BW * S)
SVGH = int(MT + (BD + PHS) * S + 235)
svgh = lambda lv: int(MT + (BD + (0 if lv == 'PH' else PHS)) * S + 235)
PX = lambda x: ML + x * S
PY = lambda y: MT + (BD - y) * S
FILL = {'wohn': '#fff3d1', 'schlaf': '#e2ebff', 'kind': '#e5f3df', 'arbeit': '#efe5f7', 'bad': '#d6eef1', 'wc': '#d6eef1',
        'flur': '#f3f3f3', 'abstell': '#ececec', 'ankleide': '#f0e6dc', 'core': '#dedede'}
FCOL = {'Bett': '#b9c7ee', 'Sofa': '#d9b99b', 'Esstisch': '#d2b48c', 'Küchenzeile': '#cfcfcf', 'Kochinsel': '#cfcfcf', 'Couchtisch': '#e6d5c3',
        'Treppe': '#f7f7f7', 'Wanne': '#ffffff', 'Dusche': '#ffffff', 'WC': '#ffffff', 'Waschtisch': '#ffffff', 'Sauna': '#e0b97a'}


def esc(t): return html.escape(str(t))


def draw_plan(lv, SUM):
    L = LEVELS[lv]
    HH = svgh(lv)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SVGW}" height="{HH}" viewBox="0 0 {SVGW} {HH}" font-family="DejaVu Sans, Arial, sans-serif">',
         f'<rect width="100%" height="100%" fill="#fff"/>']
    titel = {'EG': 'Erdgeschoss', 'OG1': '1. Obergeschoss', 'PH': 'Penthouse (2. Obergeschoss)'}[lv]
    s.append(f'<text x="{ML}" y="38" font-size="22" font-weight="bold">Variante B „Kern im Norden“ – {titel}</text>')
    s.append(f'<text x="{ML}" y="60" font-size="12" fill="#444">Achsmaß, Wandachse = Raumkante · Flächen = Netto-Raumflächen (abzgl. halber Wanddicken) · Entwurf, Annahmen s. BESCHREIBUNG.md</text>')
    # Aussenbereiche
    for r in L['rooms']:
        if r['t'] != 'aussen': continue
        col = '#d9edd0' if r['n'] in ('Terrasse', 'Dachterrasse') else '#ebe6d6'
        s.append(f'<rect x="{PX(r["x0"])}" y="{PY(r["y1"])}" width="{(r["x1"]-r["x0"])*S}" height="{(r["y1"]-r["y0"])*S}" fill="{col}" stroke="#777" stroke-width="1.5" stroke-dasharray="7 4"/>')
        a = gross(r)
        nm = r['n'] + (' (auskragend, Annahme)' if r['n'] == 'Balkon' else '')
        tx = PX(23.8) if r['n'] == 'Dachterrasse' else PX((r["x0"]+r["x1"])/2)
        s.append(f'<text x="{tx}" y="{PY((r["y0"]+r["y1"])/2)-2}" font-size="11" text-anchor="middle" fill="#333">{esc(nm)}</text>'
                 f'<text x="{tx}" y="{PY((r["y0"]+r["y1"])/2)+12}" font-size="10" text-anchor="middle" fill="#555">{fmt(a)} m²</text>')
    # Raeume
    for r in L['rooms']:
        if r['t'] == 'aussen': continue
        s.append(f'<rect x="{PX(r["x0"])}" y="{PY(r["y1"])}" width="{(r["x1"]-r["x0"])*S}" height="{(r["y1"]-r["y0"])*S}" fill="{FILL.get(r["t"], "#eee")}"/>')
    # Moebel
    for rid_, items in L['furn'].items():
        for k, x0, y0, x1, y1 in items:
            fc = FCOL.get(k, '#e8e8e8')
            s.append(f'<rect x="{PX(x0)}" y="{PY(y1)}" width="{(x1-x0)*S}" height="{(y1-y0)*S}" fill="{fc}" stroke="#666" stroke-width="1" rx="2"/>')
            if k == 'Bett':
                if (y1 - y0) >= (x1 - x0): s.append(f'<rect x="{PX(x0)+3}" y="{PY(y1)+3}" width="{(x1-x0)*S-6}" height="{0.4*S}" fill="#fff" stroke="#888" stroke-width=".8"/>')
            if k == 'Treppe':
                n = int((y1 - y0) / 0.28)
                for i in range(1, n): s.append(f'<line x1="{PX(x0)}" x2="{PX(x1)}" y1="{PY(y0+i*0.28)}" y2="{PY(y0+i*0.28)}" stroke="#777" stroke-width=".8"/>')
                s.append(f'<path d="M{PX((x0+x1)/2)} {PY(y0+0.2)} L{PX((x0+x1)/2)} {PY(y1-0.3)} m-5 7 l5 -7 l5 7" fill="none" stroke="#c33" stroke-width="1.5"/>')
            if k == 'Dusche': s.append(f'<line x1="{PX(x0)}" y1="{PY(y1)}" x2="{PX(x1)}" y2="{PY(y0)}" stroke="#888" stroke-width=".8"/>')
            if k == 'WC': s.append(f'<ellipse cx="{PX((x0+x1)/2)}" cy="{PY((y0+y1)/2)}" rx="{(x1-x0)*S*0.32}" ry="{(y1-y0)*S*0.4}" fill="none" stroke="#666" stroke-width="1"/>')
            if k in ('Sofa', 'Esstisch', 'Küchenzeile', 'Kochinsel', 'Sauna', 'Schreibtisch', 'TV-Board') and (x1 - x0) * S > 55 and (y1 - y0) * S > 18:
                s.append(f'<text x="{PX((x0+x1)/2)}" y="{PY((y0+y1)/2)+3.5}" font-size="9" text-anchor="middle" fill="#444">{esc(k)}</text>')
    # Waende
    for r in L['rooms']:
        if r['t'] == 'aussen': continue
        for side in 'WESN':
            t, nb = edge_info(L, r, side)
            if side == 'W': a, b = (r['x0'], r['y0']), (r['x0'], r['y1'])
            if side == 'E': a, b = (r['x1'], r['y0']), (r['x1'], r['y1'])
            if side == 'S': a, b = (r['x0'], r['y0']), (r['x1'], r['y0'])
            if side == 'N': a, b = (r['x0'], r['y1']), (r['x1'], r['y1'])
            col = '#111' if t >= T_KW else ('#222' if t >= T_TIW else '#444')
            s.append(f'<line x1="{PX(a[0])}" y1="{PY(a[1])}" x2="{PX(b[0])}" y2="{PY(b[1])}" stroke="{col}" stroke-width="{t*S:.1f}" stroke-linecap="square"/>')
    # Tueroeffnungen (weiss), dann Fenster, dann Fluegel
    def wthick(d):
        for rid_ in (d['a'], d['b']):
            if rid_ == 'AUSSEN': return T_AW
        ra = next(r for r in L['rooms'] if r['id'] == d['a'])
        side = ('W' if abs(ra['x0'] - d['c']) < EPS else 'E') if d['o'] == 'v' else ('S' if abs(ra['y0'] - d['c']) < EPS else 'N')
        return edge_info(L, ra, side)[0]
    for d in L['doors']:
        t = wthick(d); m = 0.0
        if d['kind'] == 'open': m = 0.0
        if d['o'] == 'v': x, y, w, h = PX(d['c'] - t / 2) - 1, PY(d['s1']) + (0 if d['kind'] != 'open' else 0), t * S + 2, (d['s1'] - d['s0']) * S
        else: x, y, w, h = PX(d['s0']), PY(d['c'] + t / 2) - 1, (d['s1'] - d['s0']) * S, t * S + 2
        fillc = '#fff'
        s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fillc}"/>')
    for w in L['wins']:
        t = T_AW
        if w['o'] == 'v': x, y, ww, hh = PX(w['c'] - t / 2), PY(w['s1']), t * S, (w['s1'] - w['s0']) * S
        else: x, y, ww, hh = PX(w['s0']), PY(w['c'] + t / 2), (w['s1'] - w['s0']) * S, t * S
        s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{ww:.1f}" height="{hh:.1f}" fill="#fff"/>')
        col = '#2a7fd0'
        if w['o'] == 'v':
            for dx in (-t / 2, 0, t / 2): s.append(f'<line x1="{PX(w["c"]+dx)}" x2="{PX(w["c"]+dx)}" y1="{PY(w["s0"])}" y2="{PY(w["s1"])}" stroke="{col}" stroke-width="{2.6 if dx==0 else 1.2}"/>')
        else:
            for dy in (-t / 2, 0, t / 2): s.append(f'<line x1="{PX(w["s0"])}" x2="{PX(w["s1"])}" y1="{PY(w["c"]+dy)}" y2="{PY(w["c"]+dy)}" stroke="{col}" stroke-width="{2.6 if dy==0 else 1.2}"/>')
        if w['k'] == 'T':   # Fenstertuer: Schiebeelement
            if w['o'] == 'h':
                s.append(f'<line x1="{PX(w["s0"])}" x2="{PX((w["s0"]+w["s1"])/2+0.1)}" y1="{PY(w["c"])-4}" y2="{PY(w["c"])-4}" stroke="#d04a2a" stroke-width="1.6"/>'
                         f'<line x1="{PX((w["s0"]+w["s1"])/2-0.1)}" x2="{PX(w["s1"])}" y1="{PY(w["c"])+4}" y2="{PY(w["c"])+4}" stroke="#d04a2a" stroke-width="1.6"/>')
    for d in L['doors']:
        H, C, O = door_geom(d)
        hx, hy, cx, cy, ox, oy = PX(H[0]), PY(H[1]), PX(C[0]), PY(C[1]), PX(O[0]), PY(O[1])
        if d['kind'] == 'd':
            r = math.hypot(ox - hx, oy - hy)
            cr = (cx - hx) * (oy - hy) - (cy - hy) * (ox - hx)
            sweep = 1 if cr > 0 else 0
            s.append(f'<line x1="{hx:.1f}" y1="{hy:.1f}" x2="{ox:.1f}" y2="{oy:.1f}" stroke="#111" stroke-width="2.2"/>')
            s.append(f'<path d="M{cx:.1f} {cy:.1f} A{r:.1f} {r:.1f} 0 0 {sweep} {ox:.1f} {oy:.1f}" fill="none" stroke="#555" stroke-width="1"/>')
        elif d['kind'] == 'slide':
            if d['o'] == 'h':
                s.append(f'<line x1="{PX(d["s0"])}" x2="{PX(d["s1"]-0.25)}" y1="{PY(d["c"])-3}" y2="{PY(d["c"])-3}" stroke="#d04a2a" stroke-width="2"/>'
                         f'<line x1="{PX(d["s0"]+0.25)}" x2="{PX(d["s1"])}" y1="{PY(d["c"])+3}" y2="{PY(d["c"])+3}" stroke="#d04a2a" stroke-width="2"/>')
    # Eingang
    if lv == 'EG':
        s.append(f'<path d="M{PX(13.65)} {PY(13)-32} L{PX(13.65)} {PY(13)-8} m-6 -8 l6 8 l6 -8" fill="none" stroke="#c33" stroke-width="2.4"/>'
                 f'<text x="{PX(13.65)}" y="{PY(13)-38}" font-size="12" font-weight="bold" text-anchor="middle" fill="#c33">Haupteingang (Nord)</text>')
    # Raumbeschriftung
    LAB = {}
    for r in L['rooms']:
        if r['t'] == 'aussen': continue
        a = net_area(L, r)
        cx, cy = (r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2
        w = r['x1'] - r['x0']; h = r['y1'] - r['y0']
        nm = r['n']
        if r['n'] == 'Wohnküche' and lv != 'PH': cx, cy = (r['x0'] + 5.9 if r['apt'] in ('Whg 1', 'Whg 3') else r['x1'] - 5.9), 4.0
        if r['n'] == 'Wohnküche' and lv == 'PH': cx, cy = 7.0, 5.2
        if r['n'] == 'Wohnzimmer': cx, cy = 22.0, 5.4
        if r['n'] == 'Eltern': cy = 9.6
        if r['n'] == 'Stiegenhaus': cx, cy = 12.0, 12.45
        if r['n'] == 'Treppe': cx, cy = 13.62, 11.3
        if r['n'] == 'Wellness-Bad': cy = 11.4
        if r['n'] == 'Gäste-WC': cy = 6.78
        if r['t'] == 'core': a = gross(r)
        fs = 11 if w > 3.0 else (9.5 if w > 1.9 else 8)
        lines = [nm]
        if nm == 'Arbeiten/Gast': lines = ['Arbeiten/', 'Gast']
        if nm == 'Bad en suite': lines = ['Bad', 'en suite']
        if nm == 'Stiegenhaus' and lv == 'PH': lines = ['Treppe zum Dach']
        if nm == 'Treppe' and lv == 'PH': lines = ['Treppe', 'zum Dach']; fs = 8
        if nm == 'Stiegenhaus' and lv != 'PH': lines = ['Stiegenhaus']
        if nm == 'Gäste-WC': lines = []; fs = 8
        if w < 1.6: lines = [nm.replace('Technik', 'Techn.').replace('Abstell', 'Abst.')]
        y0 = PY(cy) - 6 * (len(lines) - 1)
        for i, ln in enumerate(lines):
            s.append(f'<text x="{PX(cx)}" y="{y0+i*12:.1f}" font-size="{fs}" font-weight="bold" text-anchor="middle" fill="#111">{esc(ln)}</text>')
        if nm == 'Gäste-WC': s.append(f'<text x="{PX(cx)}" y="{PY(cy)}" font-size="8" text-anchor="middle" font-weight="bold">Gäste-WC {fmt(a)} m²</text>')
        elif r['n'] != 'Lift':
            s.append(f'<text x="{PX(cx)}" y="{y0+len(lines)*12:.1f}" font-size="{fs-1}" text-anchor="middle" fill="#444">{fmt(a)} m²</text>')
        else:
            s.append(f'<text x="{PX(cx)}" y="{PY(cy)+3}" font-size="9" font-weight="bold" text-anchor="middle">Lift</text>')
    if lv == 'PH':
        s.append(f'<text x="{PX(1.0)}" y="{PY(0.55)}" font-size="9.5" fill="#444">PH-Eingang: ausschließlich Lift (Schlüsselschalter) → private Diele · Stiegenhaus-Aufgang OG1→PH = Fluchttür, nur von innen zu öffnen (Annahme)</text>')
        s.append(f'<text x="{PX(1.0)}" y="{PY(1.5)}" font-size="9.5" fill="#444">Dachterrasse über Kern: Zugang über Treppe (Dach, Nutzung/Brüstung Annahme)</text>')
    # Gesamtmasse
    yb = PY(0 if lv == 'PH' else -PHS) + 22
    s.append(f'<line x1="{PX(0)}" x2="{PX(BW)}" y1="{yb}" y2="{yb}" stroke="#333"/><text x="{PX(13)}" y="{yb+14}" font-size="11" text-anchor="middle">26,00 m</text>')
    s.append(f'<line x1="{PX(0)}" x2="{PX(0)}" y1="{yb-4}" y2="{yb+4}" stroke="#333"/><line x1="{PX(BW)}" x2="{PX(BW)}" y1="{yb-4}" y2="{yb+4}" stroke="#333"/>')
    xr = PX(BW) + 30
    ytop = PY(BD) ; ybot = PY(PHS if lv == 'PH' else 0)
    s.append(f'<line x1="{xr}" x2="{xr}" y1="{ytop}" y2="{ybot}" stroke="#333"/><text x="{xr+8}" y="{(ytop+ybot)/2}" font-size="11" transform="rotate(90 {xr+8} {(ytop+ybot)/2})" text-anchor="middle">{"10,80" if lv=="PH" else "13,00"} m</text>')
    s.append(f'<text x="{PX(BW)+20}" y="{PY(BD)-4}" font-size="16" font-weight="bold">N ↑</text>')
    # Legende + Summen
    y0 = yb + 34
    s.append(f'<text x="{ML}" y="{y0}" font-size="12" font-weight="bold">Wandtypen (wandtypen.md):</text>')
    lx = ML + 250
    for lab, t in (('Außenwand 38', T_AW), ('Trenn-/Kernwand 25', T_KW), ('tragende Innenwand 20', T_TIW), ('nichttragend 11,5', T_NIW)):
        s.append(f'<line x1="{lx}" x2="{lx+34}" y1="{y0-4}" y2="{y0-4}" stroke="#111" stroke-width="{t*S:.1f}"/><text x="{lx+40}" y="{y0}" font-size="11">{lab}</text>')
        lx += 40 + 8 * len(lab) + 14
    s.append(f'<text x="{ML}" y="{y0+20}" font-size="11" fill="#333">Zeichen: blau = Fenster · rot = Schiebe-/Terrassentür · Schwingbogen = Drehflügel (Aufschlag) · Möbel schematisch · Balken = 5 m</text>')
    s.append(f'<line x1="{ML+750}" x2="{ML+750+5*S}" y1="{y0+16}" y2="{y0+16}" stroke="#000" stroke-width="3"/>')
    k = 0; txt = []
    for (l2, apt), v in SUM.items():
        if l2 == lv: txt.append(f'{apt}: WNF {fmt(v["wnf"])} m² (Achsmaß {fmt(v["gross"])} m², Flur {fmt(v["flur"])} m²)')
    if lv != 'PH':
        kern = sum(gross(r) for r in L['rooms'] if r['apt'] == 'Kern')
        txt.append(f'Stiegenhaus/Lift (Kern) {fmt(kern)} m²')
    txt.append(f'BGF {fmt(BGF_SOLL[lv])} m²')
    for i, t_ in enumerate(txt): s.append(f'<text x="{ML}" y="{y0+42+i*17}" font-size="12" font-weight="bold">{esc(t_)}</text>')
    s.append('</svg>')
    path = os.path.join(OUT, f'{lv}.svg')
    open(path, 'w', encoding='utf-8').write('\n'.join(s))
    return path


def render_png(paths):
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          "for(const [p,w,h] of JSON.parse(process.argv[2])){const pg=await b.newPage({viewport:{width:w,height:h}});"
          "await pg.goto('file://'+p+'.svg');await pg.screenshot({path:p+'.png'});await pg.close();}await b.close();})();")
    f = os.path.join(OUT, '_render.js'); open(f, 'w').write(js)
    r = subprocess.run(['node', f, json.dumps([[p[:-4], SVGW, svgh(os.path.basename(p)[:-4])] for p in paths])], capture_output=True, text=True, cwd=OUT)
    os.remove(f)
    if r.returncode: print('PNG-Fehler:', r.stderr[:500])


def raumliste_ausgeben():
    lines = []
    for lv, L in LEVELS.items():
        lines.append(f'== {lv} ==')
        for r in L['rooms']:
            lines.append(f"  {r['id']:28s} ({r['x0']:5.2f},{r['y0']:5.2f})-({r['x1']:5.2f},{r['y1']:5.2f})  brutto {gross(r):6.2f}  netto {net_area(L, r):6.2f} m²  [{r['t']}]")
    return '\n'.join(lines)


if __name__ == '__main__':
    SUM = run_checks()
    print('GESAMT: BGF', sum(BGF_SOLL.values()), 'm²  GFZ', round(sum(BGF_SOLL.values()) / 2000, 4), '(Grundstück 2000 m²)')
    print_table(ROWS, os.path.join(OUT, 'pruefung.txt'))
    print('\nSummen je Wohnung:')
    for (lv, apt), v in SUM.items(): print(f'  {lv:4s} {apt:10s} WNF {v["wnf"]:6.1f} m²  Achsmaß {v["gross"]:6.1f}  Flur {v["flur"]:5.1f} ({v["flur"]/v["wnf"]*100:.1f} %)')
    open(os.path.join(OUT, 'raumliste.txt'), 'w', encoding='utf-8').write(raumliste_ausgeben() + '\n')
    paths = [draw_plan(lv, SUM) for lv in LEVELS]
    render_png(paths)
    print('Pläne:', ', '.join(os.path.basename(p) for p in paths))
    if any(not r[4] for r in ROWS): sys.exit(1)
