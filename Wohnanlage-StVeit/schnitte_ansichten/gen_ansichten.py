#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Schnitte A-A, B-B, C-C und Ansichten Sued/Nord/Ost/West (SVG + PNG) - v2.

Einzige Quelle: ../entwurf_final/raumliste.json (Waende mit z_von/z_bis, Fenster,
Tueren, Balkone/Terrassen, Moebel, meta.hoehen, Nebengebaeude). Keine duplizierten
Raumlisten, keine hartcodierten Gebaeudehoehen. Nur wenige Darstellungsannahmen
(Tuerhoehe, Liftkopf, Garagenhoehe, Treppengeometrie ...) stehen unten im Block
"ANNAHMEN (nicht in raumliste.json)" und werden in den Plaenen als Annahme genannt.

Schreibt ausschliesslich in den Ordner dieses Skripts.
Aufruf:  python3 gen_ansichten.py     (PNG per Playwright/Node, chromium.launch())
"""
import os, json, math, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RL = json.load(open(os.path.join(ROOT, 'entwurf_final', 'raumliste.json'), encoding='utf-8'))

# ------------------------------------------------------------------ Daten aus raumliste.json
META = RL['meta']
HO = META['hoehen']
GES = ['EG', 'OG1', 'PH']
OKFF = {g: RL[g]['hoehen']['okff_m'] for g in GES}
OKRD = {g: RL[g]['hoehen']['okrd_m'] for g in GES}
UKD = {g: RL[g]['hoehen']['uk_rohdecke_darueber_m'] for g in GES}      # UK Rohdecke ueber dem Geschoss
LICHT = {g: RL[g]['hoehen']['lichte_hoehe_m'] for g in GES}
FUSS = {g: RL[g]['hoehen']['fussbodenaufbau_m'] for g in GES}
DECKE = HO['geschossdecke_rohbau_m']
BPL = HO['bodenplatte']
DACH = HO['dach']
TPH = HO['terrasse_ph']
BKO = HO['balkon_og1']
H_GEB, H_GEB_A = HO['gebaeudehoehe_m'], HO['gebaeudehoehe_mit_attika_m']
BAL_OG = RL['OG1']['balkone_terrassen']
BAL_EG = RL['EG']['balkone_terrassen']
TER = RL['PH']['balkone_terrassen'][0]
BK = BAL_OG[0]
GAR = RL['nebengebaeude']['garage']['rect_lokal']          # x0,y0,x1,y1 (haus-lokal)
MUE = RL['nebengebaeude']['muell_fahrradraum']['rect_lokal']
_aw = [w for w in RL['EG']['waende'] if w['typ'] == 'AW']
XMAX = max(p[0] for w in _aw for p in w['linienzug'])
YMAX = max(p[1] for w in _aw for p in w['linienzug'])
AWT = _aw[0]['dicke_cm'] / 100.0
LIFT = next(r for r in RL['EG']['raeume'] if r['nutzung'] == 'Lift')
STW = next(r for r in RL['EG']['raeume'] if r['nutzung'] == 'Stiegenhaus')
SCH = TPH  # Alias

# Terrassenaufbau PH (Schichten aussen->innen aus raumliste.json)
_s = {x['schicht'].split()[0]: x['dicke_mm'] / 1000.0 for x in TER['schichten_aussen_innen']}
_sl = [x['dicke_mm'] / 1000.0 for x in TER['schichten_aussen_innen']]
T_PLATTE, T_STELZ, T_MATTE, T_ABD, T_PIR_MITTEL, T_DAMPF = _sl[:6]
T_AUFBAU = TER['aufbau_hoehe_m']
T_PIR_TUER = round(T_AUFBAU - (T_PLATTE + T_STELZ + T_MATTE + T_ABD + T_DAMPF), 4)   # 0,110 an der Tuer
T_BELAG_OK = TER['belag_ok_m']

# ------------------------------------------------------------------ ANNAHMEN (nicht in raumliste.json)
TUER_H = 2.10            # Tuerhoehe Innen-/Haus-/Liftschachttueren
LIFT_KOPF = 0.80         # Schachtkopf ueber OK Dachaufbau (HOEHEN.md: 0,6-1,0 m)
LIFT_DECKE_D = 0.25      # Schachtdecke
KAB_B, KAB_H = 1.10, 2.20  # Kabine Breite (BESCHREIBUNG.md 1,1 x 1,4) / Hoehe
ISO_D = 0.12             # Isokorb-Dicke (Symbol)
GAR_H = 2.80             # Garage/Muellraum OK Dach (Flachdach), Annahme
GAR_TOR = (2.50, 2.20)   # Sektionaltor B x H
STEIN_N, STEIN_T, PODEST_T = 10, 0.28, 0.80   # Treppe schematisch nach EG.svg (10 Stufen a 0,28 m, Podest 0,8 m)
LAUF_B, AUGE, LAUF_D = 1.15, 0.10, 0.18       # Laufbreite, Treppenauge, Laufplattendicke
GEFAELLE = 0.02          # Gefaelle Terrasse PH 2 % (HOEHEN.md)
RINNE_B = 0.10           # Rinne ca. 10 cm (HOEHEN.md)
PPM = 50                 # px je m (1:100 bei 127 dpi)
PPM_D = 250              # Detail 1:20

# ------------------------------------------------------------------ Konsistenzpruefung der Eingangsdaten
def pruefe():
    eps = 1e-6
    for g, n in (('EG', 'OG1'), ('OG1', 'PH')):
        assert abs(UKD[g] - (OKRD[n] - DECKE)) < eps, ('UK Rohdecke', g)
    assert abs(UKD['PH'] - (DACH['okrd_dach_m'] - DECKE)) < eps
    for g in GES:
        assert abs(OKFF[g] - OKRD[g] - FUSS[g]) < eps, ('Fussboden', g)
        for w in RL[g]['waende']:
            assert abs(w['z_von_m'] - OKRD[g]) < eps and abs(w['z_bis_m'] - UKD[g]) < eps, w['id']
    assert abs(DACH['ok_substrat_m'] - DACH['okrd_dach_m'] - DACH['dachaufbau_m']) < 1e-3
    assert abs(DACH['ok_attika_m'] - DACH['ok_substrat_m'] - DACH['attika_h_m']) < 1e-3
    assert abs(BPL['bp_uk_m'] - (BPL['bp_ok_m'] - BPL['bodenplatte_dicke_m'])) < eps
    assert abs(round(DACH['ok_substrat_m'], 2) - H_GEB) < 0.006 and abs(round(DACH['ok_attika_m'], 2) - H_GEB_A) < 0.006
    assert abs(T_BELAG_OK - (OKRD['PH'] + T_AUFBAU)) < 1e-6
    assert T_PIR_TUER > 0.1
pruefe()

# ------------------------------------------------------------------ Hilfsfunktionen
FONT = "Arial, Helvetica, 'DejaVu Sans', sans-serif"


def de(v, nd=2):
    return f'{v:.{nd}f}'.replace('.', ',')


def kote(v, nd=2):
    if abs(v) < 5e-9:
        return '±0,00'
    return ('+' if v > 0 else '−') + de(abs(v), nd)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def subtract(iv, holes):
    """iv=(a,b); holes: Liste (a,b) -> verbleibende Intervalle."""
    res = [iv]
    for h0, h1 in sorted(holes):
        n = []
        for a, b in res:
            if h1 <= a or h0 >= b:
                n.append((a, b))
            else:
                if h0 > a: n.append((a, h0))
                if h1 < b: n.append((h1, b))
        res = n
    return [(a, b) for a, b in res if b - a > 1e-6]


class Doc:
    def __init__(s, W, H):
        s.W, s.H, s.o, s.defs, s.nclip = int(math.ceil(W)), int(math.ceil(H)), [], [], 0

    def raw(s, x): s.o.append(x)

    def rect(s, x, y, w, h, fill='none', stroke='none', sw=1, op=None, extra=''):
        if w < 0: x, w = x + w, -w
        if h < 0: y, h = y + h, -h
        s.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
                   + (f' opacity="{op}"' if op else '') + f' {extra}/>')

    def line(s, x1, y1, x2, y2, stroke='#000', sw=1, dash=None, op=None):
        s.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"'
                   + (f' stroke-dasharray="{dash}"' if dash else '') + (f' opacity="{op}"' if op else '') + '/>')

    def poly(s, pts, fill='none', stroke='#000', sw=1, close=True, op=None, dash=None):
        p = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        tag = 'polygon' if close else 'polyline'
        s.o.append(f'<{tag} points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"'
                   + (f' opacity="{op}"' if op else '') + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')

    def circle(s, x, y, r, fill='none', stroke='none', sw=1):
        s.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(s, x, y, t, size=13, anchor='start', weight='normal', fill='#000', rot=None, italic=False):
        tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ''
        s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}"'
                   + (' font-style="italic"' if italic else '') + f'{tr}>{esc(t)}</text>')

    def clip_begin(s, x, y, w, h):
        s.nclip += 1
        s.defs.append(f'<clipPath id="c{s.nclip}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/></clipPath>')
        s.o.append(f'<g clip-path="url(#c{s.nclip})">')

    def clip_end(s): s.o.append('</g>')

    def svg(s):
        pat = (
            '<pattern id="erd" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="9" stroke="#9a9a9a" stroke-width="1"/></pattern>'
            '<pattern id="kies" width="8" height="8" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#777"/><circle cx="6" cy="6" r="1.1" fill="#777"/></pattern>'
            '<pattern id="xps" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="#777" stroke-width="0.8"/><line x1="0" y1="0" x2="8" y2="0" stroke="#777" stroke-width="0.8"/></pattern>'
            '<pattern id="pir" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="7" stroke="#888" stroke-width="0.8"/></pattern>'
            '<pattern id="dach" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="0.9" fill="#666"/></pattern>'
            '<pattern id="glas" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="10" stroke="#fff" stroke-width="2.5" opacity=".7"/></pattern>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.W}" height="{s.H}" viewBox="0 0 {s.W} {s.H}" font-family="{FONT}">'
                f'<defs>{pat}{"".join(s.defs)}</defs><rect width="{s.W}" height="{s.H}" fill="#fff"/>' + '\n'.join(s.o) + '</svg>')


# Moebel: Hoehe [m], Farbe
MOEBEL = {
    'Küche': (0.90, '#c9a27a'), 'Insel': (0.92, '#b58b5e'), 'Sofa': (0.85, '#6f9fd0'), 'Couchtisch': (0.40, '#d9b27c'),
    'Esstisch': (0.75, '#d9b27c'), 'Bett': (0.55, '#e6a8a8'), 'Schrank': (2.00, '#a67c52'), 'Regal': (2.00, '#a67c52'),
    'Schreibtisch': (0.75, '#d9b27c'), 'Kommode': (0.85, '#b58b5e'), 'Waschtisch': (0.85, '#8fd0dc'), 'WC': (0.80, '#8fd0dc'),
    'Dusche': (0.10, '#8fd0dc'), 'Wanne': (0.55, '#8fd0dc'), 'Waschmaschine': (0.85, '#c3cfda'), 'Trockner': (0.85, '#c3cfda'),
    'Sessel': (0.85, '#e0a458'),
}


# ------------------------------------------------------------------ Schnitt-Klasse
class Sec:
    """Schnittebene plane='x' (x=c, Laufrichtung u=y) oder plane='y' (y=c, u=x).
    vs = Blickrichtung (+1/-1 entlang der Ebenen-Normalen), sgn = Spiegelung der u-Achse am Blatt."""

    def __init__(s, d, ox, oz, plane, c, vs, sgn, umin, umax, S=PPM):
        s.d, s.ox, s.oz, s.plane, s.c, s.vs, s.sgn, s.umin, s.umax, s.S = d, ox, oz, plane, c, vs, sgn, umin, umax, S
        s.cuts, s.rooms = {}, {}
        s.slab_holes, s.label_u = {}, {}
        for g in GES:
            cl = []
            for w in RL[g]['waende']:
                (xa, ya), (xb, yb) = w['linienzug']
                t = w['dicke_cm'] / 100.0
                if plane == 'x' and abs(ya - yb) < 1e-9 and min(xa, xb) < c < max(xa, xb): pos = ya
                elif plane == 'y' and abs(xa - xb) < 1e-9 and min(ya, yb) < c < max(ya, yb): pos = xa
                else: continue
                cl.append(dict(pos=pos, t=t, u0=pos - t / 2, u1=pos + t / 2, w=w))
            s.cuts[g] = sorted(cl, key=lambda q: q['pos'])
            rl = []
            for r in RL[g]['raeume']:
                x0, y0, x1, y1 = r['rect']
                if plane == 'x' and x0 < c < x1: rl.append((r, (y0, y1)))
                elif plane == 'y' and y0 < c < y1: rl.append((r, (x0, x1)))
            s.rooms[g] = rl
        s.ext = {g: (min(q['u0'] for q in s.cuts[g]), max(q['u1'] for q in s.cuts[g])) for g in GES if s.cuts[g]}
        # Liftschacht in der Ebene?
        s.lift = None
        for g in GES:
            for r, (a, b) in s.rooms[g]:
                if r['nutzung'] == 'Lift':
                    lo = [q for q in s.cuts[g] if abs(q['pos'] - a) < 1e-6]
                    hi = [q for q in s.cuts[g] if abs(q['pos'] - b) < 1e-6]
                    if lo and hi:
                        s.lift = dict(u0=lo[0]['u0'], u1=hi[0]['u1'], i0=lo[0]['u1'], i1=hi[0]['u0'])

    # --- Koordinaten
    def X(s, u): return s.ox + ((u - s.umin) if s.sgn > 0 else (s.umax - u)) * s.S
    def Z(s, z): return s.oz - z * s.S

    def box(s, u0, u1, z0, z1, fill='#000', stroke='none', sw=1, op=None):
        xa, xb = sorted((s.X(u0), s.X(u1)))
        s.d.rect(xa, s.Z(z1), xb - xa, (z1 - z0) * s.S, fill, stroke, sw, op)

    def ln(s, u0, z0, u1, z1, stroke='#000', sw=1, dash=None):
        s.d.line(s.X(u0), s.Z(z0), s.X(u1), s.Z(z1), stroke, sw, dash)

    def pg(s, pts, fill='none', stroke='#000', sw=1, close=True, op=None):
        s.d.poly([(s.X(u), s.Z(z)) for u, z in pts], fill, stroke, sw, close, op)

    def tx(s, u, z, t, size=13, anchor='middle', weight='normal', fill='#000', dy=0, rot=None):
        s.d.text(s.X(u), s.Z(z) + dy, t, size, anchor, weight, fill, rot)

    # --- Oeffnungen in geschnittenen Waenden
    def openings(s, g, pos):
        res, okff = [], OKFF[g]
        for f in RL[g]['fenster']:
            if abs(f['achse_koordinate'] - pos) > 1e-6: continue
            if f['koordinate_laengs'] != s.plane.replace('x', 'x'):  # Fenster liegt in Wand, die entlang plane-Achse laeuft
                pass
            lang = 'x' if s.plane == 'x' else 'y'
            if f['koordinate_laengs'] == lang and f['position_von'] < s.c < f['position_bis']:
                res.append(dict(z0=okff + f['bruestung_m'], z1=okff + f['bruestung_m'] + f['hoehe_m'], art=f['art']))
        for t in RL[g]['tueren']:
            wr = t['wand_richtung'][0]
            if abs(t['wand_koordinate'] - pos) > 1e-6: continue
            if s.plane == 'x' and wr == 'x' and abs(t['position_mitte'][0] - s.c) < t['breite_m'] / 2:
                res.append(dict(z0=okff, z1=okff + TUER_H, art='T'))
            if s.plane == 'y' and wr == 'y' and abs(t['position_mitte'][1] - s.c) < t['breite_m'] / 2:
                res.append(dict(z0=okff, z1=okff + TUER_H, art='T'))
        return res

    def hole_lift(s):
        return [(s.lift['i0'], s.lift['i1'])] if s.lift else []

    # --- Erdreich
    def ground(s, ulo, uhi, zbot):
        s.box(ulo, uhi, zbot, 0.0, 'url(#erd)')
        s.ln(ulo, 0, uhi, 0, '#000', 2.2)

    # --- Bodenplatte + Schichten
    def bodenplatte(s):
        e0, e1 = s.ext['EG']
        ov = 0.30
        holes = s.hole_lift()
        pit = s.lift
        for (a, b) in subtract((e0 - ov, e1 + ov), [(pit['u0'], pit['u1'])] if pit else []):
            s.box(a, b, BPL['kies_uk_m'], BPL['magerbeton_uk_m'], 'url(#kies)', '#666', 0.8)
            s.box(a, b, BPL['magerbeton_uk_m'], BPL['xps_uk_m'], '#c4c4c4', '#666', 0.8)
            s.box(a, b, BPL['xps_uk_m'], BPL['bp_uk_m'], 'url(#xps)', '#666', 0.8)
        for (a, b) in subtract((e0, e1), holes if not pit else [(pit['u0'], pit['u1'])]):
            s.box(a, b, BPL['bp_uk_m'], BPL['bp_ok_m'], '#000')
        if pit:
            gz = BPL['liftgrube_uk_m']
            gp = BPL['bodenplatte_dicke_m']
            a, b = pit['u0'], pit['u1']
            s.box(a, b, gz - gp, gz, '#000')                               # Grubenplatte
            s.box(a - ov, b + ov, gz - gp - 0.10, gz - gp, '#c4c4c4', '#666', 0.8)   # Magerbeton
            s.box(a - ov, b + ov, gz - gp - 0.30, gz - gp - 0.10, 'url(#kies)', '#666', 0.8)  # Kies
            for q in (a, pit['i0']), (pit['i1'], b):                       # Grubenwaende
                s.box(q[0], q[1], gz, BPL['bp_ok_m'], '#000')

    # --- Geschoss (Fussboden, Raeume, Moebel, Waende, Fenster)
    def storey_floor(s, g):
        for r, (a, b) in s.rooms[g]:
            if r['nutzung'] == 'Lift': continue
            s.box(a, b, OKRD[g], OKFF[g], '#d6d6d6', '#888', 0.6)

    def back_items(s, g, r):
        """Fenster/Tueren in der gegenueberliegenden Wand desselben Raumes (nicht geschnitten)."""
        x0, y0, x1, y1 = r['rect']
        if s.plane == 'x': back, lang, wr = (x0 if s.vs < 0 else x1), 'y', 'y'
        else: back, lang, wr = (y0 if s.vs < 0 else y1), 'x', 'x'
        okff = OKFF[g]
        for f in RL[g]['fenster']:
            if f['raum'] == r['id'] and f['koordinate_laengs'] == lang and abs(f['achse_koordinate'] - back) < 1e-6:
                s.box(f['position_von'], f['position_bis'], okff + f['bruestung_m'], okff + f['bruestung_m'] + f['hoehe_m'], '#e4edf3', '#6d7f8c', 1)
                s.box(f['position_von'], f['position_bis'], okff + f['bruestung_m'], okff + f['bruestung_m'] + f['hoehe_m'], 'url(#glas)', 'none')
        for t in RL[g]['tueren']:
            if r['id'] in t['verbindung'] and t['wand_richtung'][0] == wr and abs(t['wand_koordinate'] - back) < 1e-6:
                m = t['position_mitte'][1] if s.plane == 'x' else t['position_mitte'][0]
                col = '#c3cfda' if t['art'] == 'Lift' else '#ececec'
                s.box(m - t['breite_m'] / 2, m + t['breite_m'] / 2, okff, okff + TUER_H, col, '#555', 1)

    def furniture(s, g, rooms_ids):
        okff = OKFF[g]
        for m in RL[g]['moebel']:
            if m['raum'] not in rooms_ids: continue
            x0, y0, x1, y1 = m['rect']
            h, col = MOEBEL[m['art']]
            if s.plane == 'x':
                cut, beyond, u = (x0 <= s.c <= x1), ((x1 < s.c) if s.vs < 0 else (x0 > s.c)), (y0, y1)
            else:
                cut, beyond, u = (y0 <= s.c <= y1), ((y1 < s.c) if s.vs < 0 else (y0 > s.c)), (x0, x1)
            if cut:
                s.box(u[0], u[1], okff, okff + h, col, '#333', 1.2)
                if m['art'] == 'Dusche': s.box(u[0], u[1], okff + h, okff + 2.0, 'none', '#6fb3c4', 1)
            elif beyond:
                s.box(u[0], u[1], okff, okff + h, col, '#777', 0.8, 0.5)

    def storey(s, g, labels=True):
        s.storey_floor(g)
        ids = [r['id'] for r, _ in s.rooms[g]]
        for r, _ in s.rooms[g]: s.back_items(g, r)
        s.furniture(g, ids)
        for q in s.cuts[g]:
            ops = s.openings(g, q['pos'])
            z0, z1 = OKRD[g], UKD[g]
            for a, b in subtract((z0, z1), [(o['z0'], o['z1']) for o in ops]):
                s.box(q['u0'], q['u1'], a, b, '#000')
            for o in ops:
                if o['art'] == 'T': continue
                um = q['pos']
                s.ln(um, o['z0'], um, o['z1'], '#000', 1.6)
                s.box(um - 0.04, um + 0.04, o['z0'], o['z0'] + 0.05, '#000')
                s.box(um - 0.04, um + 0.04, o['z1'] - 0.05, o['z1'], '#000')
                if o['art'] in ('FT',):
                    s.box(q['u0'], q['u1'], o['z0'], o['z0'] + 0.02, '#000')   # Schwelle
        if labels:
            for r, (a, b) in s.rooms[g]:
                nm = 'Aufzug' if r['nutzung'] == 'Lift' else r['name']
                s.tx(s.label_u.get(r['nutzung'], (a + b) / 2), OKFF[g] + LICHT[g] - 0.30, nm, 13)

    def slabs(s):
        pairs = [('EG', 'OG1', UKD['EG'], OKRD['OG1']), ('OG1', 'PH', UKD['OG1'], OKRD['PH']), ('PH', None, UKD['PH'], DACH['okrd_dach_m'])]
        for g, n, z0, z1 in pairs:
            gs = [x for x in (g, n) if x and x in s.ext]
            if not gs: continue
            a = min(s.ext[x][0] for x in gs); b = max(s.ext[x][1] for x in gs)
            for (p, q) in subtract((a, b), s.hole_lift() + s.slab_holes.get(g, [])):
                s.box(p, q, z0, z1, '#000')

    def dach(s):
        if 'PH' not in s.ext: return
        a, b = s.ext['PH']
        ad = DACH['attika_dicke_m']
        z0, zs, za = DACH['okrd_dach_m'], DACH['ok_substrat_m'], DACH['ok_attika_m']
        hl = []
        if s.lift: hl = [(s.lift['u0'], s.lift['u1'])]
        for (p, q) in subtract((a + ad, b - ad), hl):
            s.box(p, q, z0, zs, 'url(#dach)', '#555', 0.8)
        s.box(a, a + ad, z0, za, '#000'); s.box(b - ad, b, z0, za, '#000')
        if s.lift:
            top = zs + LIFT_KOPF
            s.box(s.lift['u0'], s.lift['i0'], UKD['PH'], top, '#000')
            s.box(s.lift['i1'], s.lift['u1'], UKD['PH'], top, '#000')
            s.box(s.lift['u0'], s.lift['u1'], top - LIFT_DECKE_D, top, '#000')
            return top

    def person(s, u, z0, h=1.75, shirt='#d9534f', pants='#34495e', skin='#f1c27d'):
        S, X, Z = s.S, s.X, s.Z
        px = X(u)
        s.d.rect(px - 0.17 * S, Z(z0 + h * 0.52), 0.15 * S, h * 0.52 * S, pants, '#222', 0.8)
        s.d.rect(px + 0.02 * S, Z(z0 + h * 0.52), 0.15 * S, h * 0.52 * S, pants, '#222', 0.8)
        s.d.rect(px - 0.21 * S, Z(z0 + h - 0.22), 0.42 * S, (h * 0.48 - 0.22) * S + 0.0, shirt, '#222', 0.8)
        s.d.rect(px - 0.28 * S, Z(z0 + h - 0.26), 0.07 * S, 0.62 * S, shirt, '#222', 0.8)
        s.d.rect(px + 0.21 * S, Z(z0 + h - 0.26), 0.07 * S, 0.62 * S, shirt, '#222', 0.8)
        s.d.circle(px, Z(z0 + h - 0.10), 0.10 * S, skin, '#222', 0.8)


# ------------------------------------------------------------------ Masslinien / Hoehenkoten
def dim_h(d, xs, y, labels, ref=None, size=12):
    d.line(xs[0], y, xs[-1], y, '#000', 1)
    for x in xs:
        d.line(x - 4, y + 4, x + 4, y - 4, '#000', 1.5)
        if ref is not None: d.line(x, ref, x, y + 5, '#888', 0.7, '2,3')
    for i, l in enumerate(labels):
        w = abs(xs[i + 1] - xs[i])
        xm = (xs[i] + xs[i + 1]) / 2
        if w < 34: d.text(xm + 4, y - 4, l, size - 2, 'start', rot=-90)
        else: d.text(xm, y - 5, l, size, 'middle')


def dim_v(d, x, ys, labels, size=12, ref=None, bold=False):
    d.line(x, ys[0], x, ys[-1], '#000', 1)
    for y in ys:
        d.line(x - 4, y + 4, x + 4, y - 4, '#000', 1.5)
        if ref is not None: d.line(ref, y, x - 5, y, '#888', 0.7, '2,3')
    for i, l in enumerate(labels):
        h = abs(ys[i + 1] - ys[i])
        ym = (ys[i] + ys[i + 1]) / 2
        if h < 14: d.text(x - 5, ym + 4, l, size - 3, 'end')
        else: d.text(x - 5, ym, l, size, 'middle', rot=-90, weight='bold' if bold else 'normal')


def level_marks(d, sec_or_Z, items, xl, xbld, wtext=230, rows=None):
    """items: [(z, text, bold, pos)] pos 'up'/'down' Text ueber/unter der Linie. xl: rechtes Ende der Linie."""
    Zf = sec_or_Z
    for z, t, bold, pos in items:
        y = Zf(z)
        d.line(xl - wtext, y, xl, y, '#000', 1.2 if bold else 0.8)
        d.poly([(xl + 2, y), (xl + 12, y - 6), (xl + 12, y + 6)] if False else [(xl + 11, y - 5), (xl + 21, y - 5), (xl + 16, y + 3)], '#000', '#000', 1)
        d.text(xl, y - 4 if pos == 'up' else y + 14, t, 12.5, 'end', 'bold' if bold else 'normal')
        d.line(xl + 22, y, xbld, y, '#aaa', 0.7, '1,4')


def schichten_callouts(d, Zf, rows, xl, xbld, y0):
    """rows: [(z, text)] mit Fuehrungslinien auf versetzten Textzeilen."""
    y = y0
    for z, t in rows:
        d.line(xl - 215, y + 3, xl, y + 3, '#000', 0.7)
        d.text(xl, y, t, 12, 'end')
        d.poly([(xl, y + 3), (xl + 22, Zf(z)), (xbld, Zf(z))], 'none', '#000', 0.7, False)
        d.circle(xbld, Zf(z), 2, '#000')
        y += 16


def scalebar(d, x, y, S=PPM, n=5):
    for i in range(n):
        d.rect(x + i * S, y, S, 7, '#000' if i % 2 == 0 else '#fff', '#000', 1)
    for i in range(n + 1):
        d.text(x + i * S, y - 4, str(i) + (' m' if i == n else ''), 12, 'middle')


def header(d, title, sub, x=40):
    d.text(x, 48, title, 30, 'start', 'bold')
    d.text(x, 76, sub, 14.5, 'start', fill='#333')


MASSTAB = 'Maßstab 1:100 bei Ausdruck mit 127 dpi (1 m = 10 mm), Maßstabsleiste maßgebend'
BASIS = 'Mehrparteienhaus St. Veit an der Glan · Entwurf v2 · Quelle raumliste.json · Maße in m · Höhen bezogen auf OKFF EG ±0,00'


def lev_items(extra=()):
    L = [(DACH['ok_attika_m'], f'OK Attika {kote(DACH["ok_attika_m"])}', True, 'up'),
         (DACH['ok_substrat_m'], f'OK Dachaufbau {kote(DACH["ok_substrat_m"])}', False, 'up'),
         (DACH['okrd_dach_m'], f'OKRD Dach {kote(DACH["okrd_dach_m"])}', False, 'down'),
         (OKFF['PH'], f'OKFF PH {kote(OKFF["PH"])}', True, 'up'),
         (OKRD['PH'], f'OKRD {kote(OKRD["PH"])}', False, 'down'),
         (OKFF['OG1'], f'OKFF OG1 {kote(OKFF["OG1"])}', True, 'up'),
         (OKRD['OG1'], f'OKRD {kote(OKRD["OG1"])}', False, 'down'),
         (OKFF['EG'], f'OKFF EG {kote(OKFF["EG"])} = Gelände (Annahme)', True, 'up'),
         (OKRD['EG'], f'OKRD Bodenplatte {kote(OKRD["EG"])}', False, 'down')]
    return L + list(extra)


def bp_rows():
    return [(BPL['bp_uk_m'], f'UK WU-Platte {kote(BPL["bp_uk_m"])}'), (BPL['xps_uk_m'], f'UK XPS {kote(BPL["xps_uk_m"])}'),
            (BPL['magerbeton_uk_m'], f'UK Magerbeton {kote(BPL["magerbeton_uk_m"])}'), (BPL['kies_uk_m'], f'UK Kies {kote(BPL["kies_uk_m"])}')]


def vchain_heights(d, Zf, x, ref):
    """Geschosshoehen, lichte Hoehe, Gebaeudehoehe (rechte Seite)."""
    z_lich = [(OKFF[g], OKFF[g] + LICHT[g]) for g in GES]
    # Kette 1: lichte Hoehe / Rest je Geschoss
    ys, lab = [Zf(OKRD['EG'])], []
    nodes = [OKRD['EG'], OKFF['EG']]
    lab.append(de(FUSS['EG']))
    for i, g in enumerate(GES):
        nodes.append(OKFF[g] + LICHT[g]); lab.append(f'lichte H. {de(LICHT[g])}')
        nxt = OKRD[GES[i + 1]] if i + 1 < 3 else DACH['okrd_dach_m']
        nodes.append(nxt); lab.append(de(nxt - OKFF[g] - LICHT[g]))
        if i + 1 < 3:
            nodes.append(OKFF[GES[i + 1]]); lab.append(de(FUSS[GES[i + 1]]))
    dim_v(d, x, [Zf(z) for z in nodes], lab, 11, ref)
    # Kette 2: Geschosshoehen
    n2 = [OKFF['EG'], OKFF['OG1'], OKFF['PH'], DACH['okrd_dach_m']]
    dim_v(d, x + 44, [Zf(z) for z in n2], [de(n2[i + 1] - n2[i]) for i in range(3)], 12, ref)
    # Kette 3/4: Gebaeudehoehe
    dim_v(d, x + 88, [Zf(OKFF['EG']), Zf(DACH['ok_substrat_m'])], [f'Gebäudehöhe {de(H_GEB)}'], 12, ref, True)
    dim_v(d, x + 132, [Zf(OKFF['EG']), Zf(DACH['ok_attika_m'])], [f'mit Attika {de(H_GEB_A)}'], 12, ref, True)


def legend_lines(d, x, y, lines, size=12.5, width=None):
    import textwrap
    n = int(((width or (d.W - x - 40))) / (size * 0.52))
    k = 0
    for l in lines:
        for part in textwrap.wrap(l, n):
            d.text(x, y + k * 18, part, size, 'start', fill='#222'); k += 1
    return k


def callout(d, tx, ty, px, py, text, anchor='start', size=12):
    d.line(tx, ty, px, py, '#000', 0.8)
    d.circle(px, py, 2, '#000')
    d.text(tx + (4 if anchor == 'start' else -4), ty + 4, text, size, anchor)


def dim_chains(d, sec, zbot_y, pre_eg=None, pre_ph=None, outer=False):
    """Masslinien unter dem Schnitt: lichte Masse EG, Achsen EG, Achsen PH, gesamt (+ Aussenmass)."""
    X = sec.X
    cuts = sec.cuts['EG']
    ref = zbot_y
    nodes, lab = [], []
    for i, q in enumerate(cuts):
        if i == 0: nodes.append(X(q['u0']))
        nodes.append(X(q['u1'])); lab.append(de(q['t'], 3 if round(q['t'] * 100, 6) % 1 else 2))
        if i + 1 < len(cuts):
            nodes.append(X(cuts[i + 1]['u0'])); lab.append(de(cuts[i + 1]['u0'] - q['u1']))
    dim_h(d, nodes, zbot_y + 26, lab, ref)
    pos = ([pre_eg] if pre_eg is not None else []) + [q['pos'] for q in cuts]
    dim_h(d, [X(u) for u in pos], zbot_y + 56, [de(pos[i + 1] - pos[i]) for i in range(len(pos) - 1)], ref)
    if sec.cuts['PH']:
        p2 = ([pre_ph] if pre_ph is not None else []) + [q['pos'] for q in sec.cuts['PH']]
        dim_h(d, [X(u) for u in p2], zbot_y + 86, [de(p2[i + 1] - p2[i]) for i in range(len(p2) - 1)], ref)
    dim_h(d, [X(pos[0]), X(pos[-1])], zbot_y + 116, [de(pos[-1] - pos[0]) + ('  (Balkon bis Nordachse)' if pre_eg is not None else '  (Achsmaß)')], ref)
    if outer:
        dim_h(d, [X(sec.ext['EG'][0]), X(sec.ext['EG'][1])], zbot_y + 146, [de(sec.ext['EG'][1] - sec.ext['EG'][0]) + '  (Außenmaß inkl. WDVS)'], ref)


def draw_terrasse_ph(sec, with_labels=True):
    """Dachterrasse PH (Schnittebene x): Aufbau, Gefaelle, Rinne, Gelaender."""
    ua = sec.ext['OG1'][0]                    # Aussenkante OG1-Wand = Terrassenrand
    uw = sec.ext['PH'][0]                     # Aussenkante PH-Wand
    uP = uw - RINNE_B
    z0 = OKRD['PH']
    sec.box(ua, uw, z0, z0 + T_DAMPF, '#000')
    zt = z0 + T_DAMPF + T_PIR_TUER
    pir = lambda u: zt - GEFAELLE * (uP - u)
    sec.pg([(ua, z0 + T_DAMPF), (uP, z0 + T_DAMPF), (uP, zt), (ua, pir(ua))], 'url(#pir)', '#444', 0.8)
    zb = T_BELAG_OK - T_PLATTE
    sec.pg([(ua, pir(ua) + T_ABD + T_MATTE), (uP, zt + T_ABD + T_MATTE), (uP, zb), (ua, zb)], '#f0f0f0', '#888', 0.7)
    sec.pg([(ua, pir(ua) + T_ABD / 2), (uP, zt + T_ABD / 2), (uP, z0 + 0.055), (uw, z0 + 0.055), (uw, OKFF['PH'] - 0.012)], 'none', '#000', 2.2, False)
    sec.box(ua, uP, zb, T_BELAG_OK, '#555')
    sec.box(uP, uw, T_BELAG_OK - 0.115, T_BELAG_OK, '#fff', '#000', 1.2)
    sec.box(uP, uw, T_BELAG_OK - 0.02, T_BELAG_OK, '#000')
    gh = BAL_OG[0]['gelaender_m']
    sec.ln(ua + 0.05, T_BELAG_OK, ua + 0.05, T_BELAG_OK + gh, '#000', 2.4)
    sec.box(ua + 0.02, ua + 0.09, T_BELAG_OK + gh - 0.03, T_BELAG_OK + gh, '#000')
    return dict(ua=ua, uw=uw, uP=uP)


def draw_balkon_og(sec, b):
    uo = sec.ext['OG1'][0]
    ub = b['rect'][1]
    kz0, kz1 = b['kragplatte_uk_m'], b['kragplatte_ok_m']
    sec.box(ub, uo - ISO_D, kz0, kz1, '#000')
    sec.box(uo - ISO_D, uo, kz0, kz1, '#fff', '#000', 1.3)
    sec.ln(uo - ISO_D, kz0, uo, kz1, '#000', 0.9); sec.ln(uo - ISO_D, kz1, uo, kz0, '#000', 0.9)
    sec.box(ub, uo, kz1, b['belag_ok_m'], '#cfcfcf', '#555', 0.8)
    sec.box(ub, uo, b['belag_ok_m'] - 0.02, b['belag_ok_m'], '#444')
    sec.ln(ub + 0.05, b['belag_ok_m'], ub + 0.05, b['gelaender_ok_m'], '#000', 2.4)
    sec.box(ub + 0.02, ub + 0.09, b['gelaender_ok_m'] - 0.03, b['gelaender_ok_m'], '#000')
    return dict(uo=uo, ub=ub)


def draw_terrasse_eg(sec, b):
    uo = sec.ext['EG'][0]
    sec.box(b['rect'][1], uo, b['belag_ok_m'] - 0.16, b['belag_ok_m'], '#bdbdbd', '#555', 0.8)


def legend_basis():
    return ['Schwarz = geschnittene Bauteile (Stahlbeton-Wände, Decken, Bodenplatte, Attika; Außenwand 38 cm gesamt, WDVS nicht getrennt dargestellt). Grau = Fußbodenaufbau, Dämm-/Dachschichten, Erdreich; Möbel und Personen farbig (Möbel nach raumliste.json, Höhen schematisch).',
            f'Wandstärken, Fenster-/Türlagen und Raumfolgen aus raumliste.json; Brüstungen/Fensterhöhen = Annahmen laut meta.fenster_annahmen; Türhöhe {de(TUER_H)} m (Annahme). Wandachsen = Raumkanten, Maßketten in Achsmaßen bzw. lichten Maßen.',
            f'Gelände = OKFF EG ±0,00 (Annahme, mit Bebauungsplan abzugleichen). Bodenplatte OKRD {kote(BPL["okrd_m"])}, WU-Platte {de(BPL["bodenplatte_dicke_m"])} m bis {kote(BPL["bp_uk_m"])}, XPS bis {kote(BPL["xps_uk_m"])}, Magerbeton bis {kote(BPL["magerbeton_uk_m"])}, Kies bis {kote(BPL["kies_uk_m"])}.']


def section_ns(name, c, vs, title, sub, persons, detail=False):
    S = PPM
    Lm, T = 300, 125
    umin = min(b['rect'][1] for b in BAL_OG) - 2.2
    umax = YMAX + AWT / 2 + 2.2
    ztop = DACH['ok_attika_m'] + 1.0
    zbot = -1.6
    sgn = 1 if vs < 0 else -1
    wsec = (umax - umin) * S
    extra = 1020 if detail else 0
    W = Lm + wsec + 230 + extra
    H = T + (ztop - zbot) * S + 150 + 7 * 18 + 90
    d = Doc(W, H)
    sec = Sec(d, Lm, T + ztop * S, 'x', c, vs, sgn, umin, umax, S)
    header(d, title, sub + ' · ' + MASSTAB)
    d.text(sec.X(umin + 1.0 if sgn > 0 else umin + 1.0), T - 22, 'SÜD' if sgn > 0 else 'NORD', 20, 'middle', 'bold')
    d.text(sec.X(umax - 1.0 if sgn > 0 else umax - 1.0), T - 22, 'NORD' if sgn > 0 else 'SÜD', 20, 'middle', 'bold')
    d.text(sec.X((umin + umax) / 2), T - 22, f'Schnittebene x = {de(c)} m · Blickrichtung {"West" if vs < 0 else "Ost"}', 13.5, 'middle', fill='#444')
    # Gelaende (Linie nur ausserhalb Gebaeude/Terrasse)
    sec.box(umin, umax, zbot, 0.0, 'url(#erd)')
    e0, e1 = sec.ext['EG']
    tr = [b['rect'][1] for b in BAL_EG if b['rect'][0] < c < b['rect'][2]]
    sec.ln(umin, 0, min(tr + [e0]), 0, '#000', 2.2); sec.ln(e1, 0, umax, 0, '#000', 2.2)
    sec.bodenplatte()
    for g in GES: sec.storey(g)
    sec.slabs()
    sec.dach()
    for b in BAL_EG:
        if b['rect'][0] < c < b['rect'][2]: draw_terrasse_eg(sec, b)
    for b in BAL_OG:
        if b['rect'][0] < c < b['rect'][2]: bo = draw_balkon_og(sec, b)
    tp = draw_terrasse_ph(sec)
    for (u, z, kw) in persons: sec.person(u, z, **kw)
    # Beschriftungen
    X, Z = sec.X, sec.Z
    callout(d, X(bo['ub']) + (-60 if sgn > 0 else 60), Z(OKFF['OG1']) - 90, X(bo['ub'] + 0.05), Z(BK['gelaender_ok_m'] - 0.3), f'Geländer H = {de(BAL_OG[0]["gelaender_m"])}', 'end' if sgn > 0 else 'start')
    callout(d, X(bo['uo'] - ISO_D / 2) + (-100 if sgn > 0 else 100), Z(BK['kragplatte_uk_m']) + 52, X(bo['uo'] - ISO_D / 2), Z((BK['kragplatte_ok_m'] + BK['kragplatte_uk_m']) / 2) , 'Isokorb K (Annahme)', 'end' if sgn > 0 else 'start')
    callout(d, X(bo['ub'] + 0.6) + (-120 if sgn > 0 else 120), Z(BK['kragplatte_uk_m']) + 30, X(bo['ub'] + 0.6), Z(BK['kragplatte_uk_m'] + 0.03), 'Kragplatte STB 20 cm', 'end' if sgn > 0 else 'start')
    ent = sec.ext['PH'][1]
    d.text(X((tp['ua'] + tp['uw']) / 2) - (0 if sgn > 0 else 0), Z(T_BELAG_OK + 2.4), 'Dachterrasse Penthouse', 13, 'middle', 'bold')
    d.text(X((tp['ua'] + tp['uw']) / 2), Z(T_BELAG_OK + 2.05), f'Belag {kote(T_BELAG_OK, 3)} · Gefälle 2 %', 12, 'middle')
    callout(d, X(tp['uP']) + (-70 if sgn > 0 else 70), Z(T_BELAG_OK + 1.45), X(tp['uP'] + RINNE_B / 2), Z(T_BELAG_OK - 0.03), 'Entwässerungsrinne', 'end' if sgn > 0 else 'start')
    d.text(X(sec.ext['PH'][1] - 0.125) if False else X((sec.ext['PH'][0] + sec.ext['PH'][1]) / 2), Z(DACH['ok_attika_m']) - 12,
           f'Flachdach (Gründach) {kote(DACH["ok_substrat_m"], 2)} · Attika H {de(DACH["attika_h_m"])} / d {de(DACH["attika_dicke_m"])}', 13, 'middle')
    # Hoehenkoten links/rechts
    xl = Lm - 25 if sgn > 0 else Lm - 25
    xb = min(X(umin), X(umax)) + 0
    xbld = X(bo['ub']) - 6 if sgn > 0 else X(e1) - 6
    level_marks(d, Z, lev_items(), xl, xbld if sgn > 0 else X(e1) - 6)
    schichten_callouts(d, Z, [(-0.36, f'WU-Stahlbetonplatte {de(BPL["bodenplatte_dicke_m"]*100, 0)} cm'),
                              (-0.63, f'XPS-Perimeterdämmung {de(BPL["xps_dicke_m"]*100, 0)} cm'),
                              (-0.75, f'Magerbeton {de(BPL["magerbeton_dicke_m"]*100, 0)} cm'),
                              (-0.90, f'Kies/Rollierung {de(BPL["kies_dicke_m"]*100, 0)} cm')], xl, (X(e0) if sgn > 0 else X(e1)) - 0.3 * S + 4, Z(OKRD['EG']) + 38)
    xr = max(X(umin), X(umax)) + 40
    vchain_heights(d, Z, xr, max(X(umin), X(umax)) - 10 - (0 if sgn > 0 else 0))
    # lichte Hoehe unter Balkon / Terrasse
    ub = bo['ub']
    xu = X(ub + 0.7)
    dim_v(d, xu, [Z(BAL_EG[0]['belag_ok_m']), Z(BK['kragplatte_uk_m'])], [de(BAL_EG[0]['unter_balkon_lichte_hoehe_m'])], 11)
    d.text(X(umin + 0.2), Z(0) - 6 if sgn > 0 else Z(0) - 6, '', 1)
    dim_chains(d, sec, Z(zbot), min(b['rect'][1] for b in BAL_OG), TER['rect'][1])
    scalebar(d, 40 + 0, Z(zbot) + 168, S)
    legend_lines(d, 40, Z(zbot) + 205, legend_basis())
    return d, sec, dict(Lm=Lm, T=T, xr=xr, zbot=zbot, ztop=ztop, S=S, H=H, W=W)


PERS_SOMMER = dict()


def section_AA():
    c = 4.3
    d, sec, info = section_ns('schnitt_AA', c, -1,
                              f'Schnitt A–A – Nord–Süd durch Wohnküche Whg 1 mit Terrasse/Balkon',
                              BASIS,
                              [(5.0, OKFF['EG'], {}), (-1.3, BK['belag_ok_m'], dict(shirt='#2e8b57', pants='#5b4a3a')),
                               (0.9, T_BELAG_OK, dict(shirt='#3b78c4', pants='#2c3e50')), (-1.2, BAL_EG[0]['belag_ok_m'], dict(shirt='#e0a030', pants='#34495e', h=1.2))])
    return d.svg(), d.W, d.H



def detail_schwelle(d, x0, y0):
    """Detail Dachterrasse PH: Schwelle + Entwaesserungsrinne (1:20, Schnittebene x = 5,0)."""
    SD = PPM_D
    umin_d, umax_d = 0.95, 2.95
    zlo, zhi = 5.66, 6.62
    Wd, Hd = (umax_d - umin_d) * SD, (zhi - zlo) * SD
    sec = Sec(d, x0, y0 + zhi * SD, 'x', 5.0, +1, -1, umin_d, umax_d, SD)
    d.text(x0, y0 - 16, 'Detail Dachterrasse PH – Schwelle und Entwässerungsrinne', 15, 'start', 'bold')
    d.clip_begin(x0, y0, Wd, Hd)
    d.rect(x0, y0, Wd, Hd, '#fff')
    uw = sec.ext['PH'][0]
    tp = draw_terrasse_ph(sec)
    uP = tp['uP']
    sec.box(umin_d - 0.1, umax_d + 0.1, UKD['OG1'], OKRD['PH'], '#000')
    sec.box(uw, uw + AWT, OKRD['PH'], OKFF['PH'], '#000')
    sec.box(uw + AWT, umax_d + 0.1, OKRD['PH'], OKFF['PH'], '#d6d6d6', '#888', 0.8)
    sec.box(uw + AWT, umax_d + 0.1, OKFF['PH'] - 0.015, OKFF['PH'], '#c9a27a', '#7a5a3a', 0.6)
    um = uw + AWT / 2
    sec.box(um - 0.09, um + 0.09, OKFF['PH'], OKFF['PH'] + 0.07, '#333')
    sec.ln(um, OKFF['PH'] + 0.07, um, zhi, '#000', 3)
    sec.ln(um - 0.05, OKFF['PH'] + 0.07, um - 0.05, zhi, '#666', 1)
    sec.ln(umin_d, OKFF['PH'], umax_d, OKFF['PH'], '#c00000', 0.8, '6,4')
    sec.ln(umin_d, T_BELAG_OK, uw, T_BELAG_OK, '#0050a0', 0.8, '6,4')
    X, Z = sec.X, sec.Z
    d.text(X(umax_d) + 8, Z(OKRD['PH']) + 18, f'Rohdecke STB {de(DECKE * 1000, 0)} mm · OKRD {kote(OKRD["PH"])}', 12, 'start', fill='#fff')
    d.text(X(umax_d) + 8, Z(OKFF['PH']) - 6, f'OKFF PH {kote(OKFF["PH"])}', 12, 'start', 'bold')
    d.text(X(umin_d) - 8, Z(T_BELAG_OK) - 6, f'Belag-OK / Rost-OK {kote(T_BELAG_OK, 3)}', 12, 'end', 'bold', fill='#0050a0')
    d.clip_end()
    d.rect(x0, y0, Wd, Hd, 'none', '#000', 1.2)
    dim_v(d, x0 - 24, [Z(OKRD['PH']), Z(T_BELAG_OK), Z(OKFF['PH'])], [f'{de(T_AUFBAU * 1000, 0)}', '32'], 11, x0)
    d.text(x0 - 46, Z(OKFF['PH']) - 6, 'Aufbau / Absatz [mm]', 11, 'end', fill='#333')
    xr = x0 + Wd
    ub = 1.15
    pir = lambda u: OKRD['PH'] + T_DAMPF + T_PIR_TUER - GEFAELLE * (uP - u)
    zb = T_BELAG_OK - T_PLATTE
    zs = pir(ub)
    rows = [((T_BELAG_OK + zb) / 2, f'Feinsteinzeugplatte {de(T_PLATTE * 1000, 0)} mm'),
            ((zb + zs + T_ABD + T_MATTE) / 2, f'Stelzlager höhenverstellbar {de(T_STELZ * 1000, 0)} bis ca. {de((T_STELZ + GEFAELLE * (uP - umin_d)) * 1000, 0)} mm'),
            (zs + T_ABD + T_MATTE / 2, f'Schutz-/Drainagematte {de(T_MATTE * 1000, 0)} mm'),
            (zs + T_ABD / 2, f'Abdichtung Bitumen 2-lagig {de(T_ABD * 1000, 0)} mm'),
            ((zs + OKRD['PH'] + T_DAMPF) / 2, f'Gefälledämmung PIR, {de(T_PIR_TUER * 1000, 0)} mm an der Tür'),
            (OKRD['PH'] + T_DAMPF / 2, f'Dampfsperre Bitumen {de(T_DAMPF * 1000, 0)} mm'),
            ((OKRD['PH'] + UKD['OG1']) / 2, f'Stahlbeton-Rohdecke {de(DECKE * 1000, 0)} mm')]
    for k, (z, t) in enumerate(rows):
        ty = y0 + 20 + k * 21
        d.line(xr + 40, ty, X(ub), Z(z), '#000', 0.7)
        d.circle(X(ub), Z(z), 2, '#000')
        d.text(xr + 44, ty + 4, t, 12, 'start')
    callout(d, x0 + Wd - 16, y0 + 24, X(uP + RINNE_B / 2), Z(T_BELAG_OK) - 4, 'Gitterrost-Rinne ca. 10 cm', 'end', 12)
    callout(d, x0 + 110, y0 + 24, X(uw + AWT / 2), Z(OKFF['PH'] + 0.06), 'Schwelle Hebeschiebetür', 'end', 12)
    callout(d, X(uw) + 60, y0 + Hd - 12 - 70, X(uw), Z(OKFF['PH'] - 0.07), 'Abdichtung über Rinne zur Schwelle', 'start', 12)
    d.text(x0 + Wd / 2, y0 + Hd + 20, 'Maßstab 1:20 bei Ausdruck mit 127 dpi · Innen links (Nord), Terrasse rechts (Süd)', 12, 'middle', fill='#333')
    return Wd, Hd


def section_CC():
    c = 5.0
    d, sec, info = section_ns('schnitt_CC', c, +1,
                              'Schnitt C–C – Nord–Süd durch die Dachterrasse des Penthouse (Rinne, Schwelle)', BASIS,
                              [(0.8, T_BELAG_OK, dict(shirt='#3b78c4', pants='#2c3e50')),
                               (-1.3, BK['belag_ok_m'], dict(shirt='#2e8b57', pants='#5b4a3a')),
                               (-1.2, BAL_EG[0]['belag_ok_m'], dict(shirt='#e0a030', pants='#34495e', h=1.2)),
                               (4.6, OKFF['EG'], dict(shirt='#8e44ad', pants='#34495e'))], detail=True)
    x0 = info['xr'] + 235
    Wd, Hd = detail_schwelle(d, x0, 150)
    yn = 150 + Hd + 50
    legend_lines(d, x0, yn, [
        'Terrassenaufbau PH nach raumliste.json / HOEHEN.md: Aufbauhöhe über Rohdecke 168 mm, Belag-OK +6,168 = 3,2 cm unter OKFF PH, kein Deckenversprung, lichte Höhe OG1 darunter 2,61 m.',
        'Offener Punkt: HOEHEN.md nennt Gefälledämmung 110 mm (Tür) bis 154 mm (Süd) und zugleich Gefälle 2 % nach Süd mit Stelzlagern 20 bis 64 mm. Bei ebener Rohdecke und ebenem Belag folgt daraus PIR-Dicke 110 mm an der Tür und ca. 66 mm am Südrand (nicht 154 mm) – U-Wert dort ca. 0,30 W/m²K > 0,20. Gefälleführung (Rohdecke mit Gefälle oder Gefälle zur Rinne) mit Planer klären.',
        'Barrierefreie Schwelle (Absatz 3,2 cm) und Abdichtungsanschluss über der Rinne: ÖNORM B 7220 / Flachdachrichtlinie zu prüfen (Annahme).'], 12, 520)
    return d.svg(), d.W, d.H



def stair_geom(g):
    """Treppe schematisch: Lauf 1 (West) steigt nach Nord, Podest nordseitig, Lauf 2 (Ost) zurueck nach Sued."""
    r = next(q for q in RL[g]['raeume'] if q['nutzung'] == 'Stiegenhaus')
    x0, y0r, x1, y1r = r['rect']
    n = STEIN_N
    y_ls = y1r - PODEST_T
    y0 = y_ls - n * STEIN_T
    f1 = (x0 + 0.15, x0 + 0.15 + LAUF_B)
    f2 = (f1[1] + AUGE, f1[1] + AUGE + LAUF_B)
    nxt = GES[GES.index(g) + 1]
    z0, zn = OKFF[g], OKFF[nxt]
    mid = (z0 + zn) / 2
    return dict(y0=y0, y_ls=y_ls, n=n, f1=f1, f2=f2, z0=z0, zn=zn, mid=mid, r=(mid - z0) / n, room=r)


def stair_cut_y(sec, c):
    """Treppe in Schnittebene y=c (Panel B1): Laeufe geschnitten, Podest/Laeufe dahinter."""
    d = sec.d
    for g in ('EG', 'OG1'):
        st = stair_geom(g)
        if not (st['y0'] <= c <= st['y_ls']): continue
        i = max(1, math.ceil((c - st['y0']) / STEIN_T - 1e-9))
        z1 = st['z0'] + i * st['r']
        z2 = st['zn'] - (i - 1) * st['r']
        # dahinter (Nord): Lauf 1 steigt bis Podest, Lauf 2 faellt zum Podest, Podest
        sec.box(st['f1'][0], st['f2'][1], st['mid'] - LAUF_D, st['mid'], '#c9c9c9', '#666', 0.8)
        sec.box(st['f1'][0], st['f1'][1], z1, st['mid'], '#e2e2e2', '#777', 0.8)
        for k in range(i + 1, st['n'] + 1):
            zz = st['z0'] + k * st['r']
            sec.ln(st['f1'][0], zz, st['f1'][1], zz, '#999', 0.6)
        sec.box(st['f2'][0], st['f2'][1], st['mid'] + st['r'] - 0.25, z2, '#e2e2e2', '#777', 0.8)
        sec.box(st['f1'][0], st['f1'][1], z1 - 0.26, z1, '#000')
        sec.box(st['f2'][0], st['f2'][1], z2 - 0.26, z2, '#000')
        sec.tx((st['f1'][0] + st['f1'][1]) / 2, z1 + 0.12, 'Lauf 1', 10.5, fill='#444')
        sec.tx((st['f2'][0] + st['f2'][1]) / 2, z2 + 0.12, 'Lauf 2', 10.5, fill='#444')


def stair_profile(sec):
    """Panel B2: Laengsschnitt durch Lauf 1 (x = Laufmitte), Lauf 2 gestrichelt dahinter."""
    for g in ('EG', 'OG1'):
        st = stair_geom(g)
        y0, t, r, z0, n = st['y0'], STEIN_T, st['r'], st['z0'], st['n']
        d_ = LAUF_D / math.cos(math.atan(r / t))
        pts = [(y0, z0)]
        for i in range(1, n + 1):
            pts += [(y0 + (i - 1) * t, z0 + i * r), (y0 + i * t, z0 + i * r)]
        pts += [(st['y_ls'], st['mid'] - d_), (y0, z0 - 0.0)]
        sec.pg(pts, '#000', '#000', 1)
        wall_in = [q for q in sec.cuts[g] if abs(q['pos'] - st['room']['rect'][3]) < 1e-6][0]['u0']
        sec.box(st['y_ls'], wall_in, st['mid'] - LAUF_D, st['mid'], '#000')
        # Lauf 2 dahinter (gestrichelt)
        zn = st['zn']
        pts2 = []
        for i in range(1, n + 1):
            zi = zn - (i - 1) * r
            pts2 += [(y0 + (i - 1) * t, zi), (y0 + i * t, zi)]
            if i < n: pts2.append((y0 + i * t, zn - i * r))
        sec.d.poly([(sec.X(u), sec.Z(z)) for u, z in pts2], 'none', '#555', 1, False, None, '5,3')
        sec.tx(y0 + 0.2, st['mid'] + 0.45, f'Podest {kote(st["mid"], 2)}', 11, 'start')
        sec.tx(y0 - 0.1, z0 + 0.45, f'{n} × {de(r * 100, 1)} cm', 10.5, 'end', fill='#333')
        sec.tx(y0 - 0.1, z0 + 0.25, f'Auftritt {de(t * 100, 0)} cm', 10.5, 'end', fill='#333')


def section_BB():
    S = PPM
    Lm, T = 300, 130
    c1, c2 = 5.2, 10.8
    umin, umax = -1.8, XMAX + AWT / 2 + 1.8
    top = DACH['ok_substrat_m'] + LIFT_KOPF
    ztop = top + 0.95
    zbot = BPL['liftgrube_uk_m'] - BPL['bodenplatte_dicke_m'] - 0.3 - 0.35
    oz = T + ztop * S
    w1 = (umax - umin) * S
    ox1 = Lm
    ox2 = ox1 + w1 + 290
    u2a, u2b = 8.9, 17.1
    w2 = (u2b - u2a) * S
    ox3 = ox2 + w2 + 120
    u3a, u3b = 6.2, 13.8
    w3 = (u3b - u3a) * S
    W = ox3 + w3 + 70
    H = T + (ztop - zbot) * S + 150 + 8 * 18 + 90
    d = Doc(W, H)
    header(d, 'Schnitt B–B – West–Ost durch Technik, Aufzug und Stiegenhaus', BASIS + ' · ' + MASSTAB)
    # ---------------- Panel 1: y = 5,20 (Technik, Aufzug)
    s1 = Sec(d, ox1, oz, 'y', c1, +1, +1, umin, umax, S)
    X, Z = s1.X, s1.Z
    d.text(X((umin + umax) / 2), T - 22, f'B–B · Schnittebene y = {de(c1)} m (Technik, Aufzug) · Blickrichtung Nord', 14, 'middle', 'bold')
    d.text(X(umin + 0.9), T + 4, 'WEST', 18, 'middle', 'bold'); d.text(X(umax - 0.9), T + 4, 'OST', 18, 'middle', 'bold')
    s1.box(umin, umax, zbot, 0.0, 'url(#erd)')
    e0, e1 = s1.ext['EG']
    s1.ln(umin, 0, e0, 0, '#000', 2.2); s1.ln(e1, 0, umax, 0, '#000', 2.2)
    s1.bodenplatte()
    for g in GES: s1.storey(g)
    s1.slabs()
    s1.dach()
    lf = s1.lift
    uc = (lf['i0'] + lf['i1']) / 2
    s1.box(uc - KAB_B / 2, uc + KAB_B / 2, OKFF['EG'] + 0.05, OKFF['EG'] + 0.05 + KAB_H, '#9fb4c7', '#2c3e50', 1.4)
    s1.ln(uc, OKFF['EG'] + 0.05, uc, OKFF['EG'] + 0.05 + KAB_H, '#2c3e50', 1)
    s1.tx(uc, OKFF['EG'] + 1.2, 'Kabine', 11, fill='#1c2833')
    s1.ln(uc, OKFF['EG'] + 0.05 + KAB_H, uc, top - LIFT_DECKE_D, '#888', 1, '3,3')
    s1.tx(uc, top - 0.75, 'Überfahrt', 11, fill='#333')
    s1.tx(uc, BPL['liftgrube_uk_m'] + 0.35, f'Grube {kote(BPL["liftgrube_uk_m"])}', 11, fill='#333')
    s1.tx(uc, top + 0.2, 'Schachtkopf', 11, weight='normal')
    s1.person(2.2, OKFF['EG'])
    s1.person(7.0, OKFF['PH'], shirt='#2e8b57', pants='#5b4a3a')
    s1.person(22.5, OKFF['OG1'], shirt='#3b78c4', pants='#2c3e50')
    xl = Lm - 25
    items = lev_items([(top, f'OK Schachtkopf {kote(top)} (Annahme)', False, 'up'),
                       ])
    level_marks(d, Z, items, xl, X(e0) - 6)
    schichten_callouts(d, Z, [(-0.36, f'WU-Stahlbetonplatte {de(BPL["bodenplatte_dicke_m"]*100, 0)} cm'),
                              (-0.63, f'XPS-Perimeterdämmung {de(BPL["xps_dicke_m"]*100, 0)} cm'),
                              (-0.75, f'Magerbeton {de(BPL["magerbeton_dicke_m"]*100, 0)} cm'),
                              (-0.90, f'Kies/Rollierung {de(BPL["kies_dicke_m"]*100, 0)} cm')], xl, X(e0 - 0.2), Z(OKRD['EG']) + 38)
    xr = X(umax) + 40
    vchain_heights(d, Z, xr, X(umax) - 10)
    uk_sd = top - LIFT_DECKE_D
    dim_v(d, xr + 176, [Z(BPL['liftgrube_uk_m']), Z(OKFF['EG']), Z(OKFF['PH']), Z(uk_sd)],
          [f'Grube {de(-BPL["liftgrube_uk_m"])}', f'Fahrweg {de(OKFF["PH"])}', f'Überfahrt {de(uk_sd - OKFF["PH"])}'], 12, X(umax) - 10, True)
    d.text(xr + 176, T + 4, 'Aufzug', 13, 'middle', 'bold')
    dim_chains(d, s1, Z(zbot), None, None, outer=True)
    # ---------------- Panel 2: y = 10,80 Stiegenhaus (Ausschnitt)
    s2 = Sec(d, ox2, oz, 'y', c2, +1, +1, u2a, u2b, S)
    d.text(ox2 + w2 / 2, T - 22, f'B1–B1 · Ausschnitt Stiegenhaus · y = {de(c2)} m', 14, 'middle', 'bold')
    d.text(ox2 + w2 / 2, T - 6, 'Blickrichtung Nord · Treppe schematisch', 12, 'middle', fill='#444')
    st = stair_geom('EG')
    hole = [(STW['rect'][0] + 0.125, st['f2'][1] + 0.05)]
    s2.slab_holes = {'EG': hole, 'OG1': hole}
    s2.label_u = {'Stiegenhaus': 14.3}
    d.clip_begin(ox2, T - 2, w2, (ztop - zbot) * S + 4)
    s2.box(u2a, u2b, zbot, 0.0, 'url(#erd)')
    s2.ln(u2a, 0, u2b, 0, '#000', 2.2)
    s2.bodenplatte()
    for g in GES: s2.storey(g)
    s2.slabs(); s2.dach()
    stair_cut_y(s2, c2)
    d.clip_end()
    d.rect(ox2, T - 2, w2, (ztop - zbot) * S + 4, 'none', '#999', 1, extra='stroke-dasharray="6,4"')
    p2 = [q['pos'] for q in s2.cuts['EG'] if u2a < q['pos'] < u2b]
    dim_h(d, [s2.X(u) for u in p2], Z(zbot) + 26, [de(p2[i + 1] - p2[i]) + ' (Achsmaß)' for i in range(len(p2) - 1)], Z(zbot))
    # ---------------- Panel 3: Treppenlauf Laengsschnitt
    cx = stair_geom('EG')['f1'][0] + LAUF_B / 2
    s3 = Sec(d, ox3, oz, 'x', cx, -1, +1, u3a, u3b, S)
    d.text(ox3 + w3 / 2, T - 22, f'B2–B2 · Treppenlauf, Längsschnitt x = {de(cx)} m', 14, 'middle', 'bold')
    d.text(ox3 + w3 / 2, T - 6, 'schematisch · Lauf 2 gestrichelt dahinter', 12, 'middle', fill='#444')
    gy = [stair_geom('EG')['y0'], stair_geom('EG')['y_ls']]
    wi = max(q['u0'] for q in s3.cuts['EG'])
    s3.slab_holes = {'EG': [(gy[0], wi)], 'OG1': [(gy[0], wi)]}
    d.clip_begin(ox3, T - 2, w3, (ztop - zbot) * S + 4)
    s3.box(u3a, u3b, zbot, 0.0, 'url(#erd)')
    s3.ln(u3a, 0, u3b, 0, '#000', 2.2)
    s3.bodenplatte()
    for g in GES: s3.storey(g)
    s3.slabs(); s3.dach()
    stair_profile(s3)
    d.clip_end()
    d.rect(ox3, T - 2, w3, (ztop - zbot) * S + 4, 'none', '#999', 1, extra='stroke-dasharray="6,4"')
    sg = stair_geom('EG')
    dim_h(d, [s3.X(u) for u in (sg['room']['rect'][1], sg['y0'], sg['y_ls'], sg['room']['rect'][3])], Z(zbot) + 26,
          [de(sg['y0'] - sg['room']['rect'][1]), de(sg['y_ls'] - sg['y0']) + ' Lauf', de(PODEST_T)], Z(zbot))
    scalebar(d, 40, Z(zbot) + 170, S)
    k = legend_lines(d, 40, Z(zbot) + 208, legend_basis() + [
        'Hinweis Schnittführung: Technik/Aufzug (y 2,5–6,5) und Stiegenhaus (y 6,5–13,0) liegen im Grundriss hintereinander. Der Hauptschnitt B–B liegt daher durch Technik und Aufzug (Liftgrube, Überfahrt, Schachtkopf); das Stiegenhaus ist als Ausschnitt B1–B1 (y = 10,80) und als Längsschnitt B2–B2 durch den Treppenlauf dargestellt.',
        f'Annahmen: Liftgrube {kote(BPL["liftgrube_uk_m"])} (Grubenplatte 40 cm), Schachtkopf {de(LIFT_KOPF)} m über OK Dachaufbau, Schachtdecke {de(LIFT_DECKE_D)} m, Überfahrt = UK Schachtdecke – OKFF PH; Treppe {STEIN_N} Steigungen je Lauf, Auftritt {de(STEIN_T * 100, 0)} cm, Podest {de(PODEST_T)} m, Laufplatte {de(LAUF_D * 100, 0)} cm (Hersteller/Statik offen).'], 12.5, W - 80)
    return d.svg(), d.W, d.H


# ------------------------------------------------------------------ Ansichten
KW_T = META['wandtypen']['WTW/KW']['dicke_cm'] / 100.0
FACES = {'S': 'Süd', 'N': 'Nord', 'O': 'Ost', 'W': 'West'}


def elevation(face):
    S = PPM
    hw = AWT / 2
    wand = FACES[face]
    Hm = {'S': lambda u: u, 'N': lambda u: XMAX - u, 'O': lambda u: u, 'W': lambda u: YMAX - u}[face]
    along = 'x' if face in 'SN' else 'y'
    garx = (GAR[0], GAR[2]); mux = (MUE[0], MUE[2])
    cand = []
    if face in 'SN':
        cand += [Hm(-hw), Hm(XMAX + hw), Hm(garx[0]), Hm(garx[1])]
    else:
        cand += [Hm(-hw), Hm(YMAX + hw), Hm(MUE[1]), Hm(GAR[3]), Hm(min(b['rect'][1] for b in BAL_OG))]
    hmin, hmax = min(cand) - 1.6, max(cand) + 1.6
    Lm, T = 300, 125
    top = DACH['ok_substrat_m'] + LIFT_KOPF
    ztop, zbot = top + 0.9, -1.0
    W = Lm + (hmax - hmin) * S + 250
    H = T + (ztop - zbot) * S + 160 + 6 * 18 + 90
    d = Doc(W, H)
    X = lambda h: Lm + (h - hmin) * S
    Z = lambda z: T + (ztop - z) * S

    def R(h0, h1, z0, z1, fill='#fff', stroke='#000', sw=1.6, op=None):
        a, b = sorted((X(h0), X(h1)))
        d.rect(a, Z(z1), b - a, (z1 - z0) * S, fill, stroke, sw, op)

    def iv(a, b):
        return sorted((Hm(a), Hm(b)))

    def glass_panel(h0, h1, z0, z1):
        R(h0, h1, z0, z1, '#e4edf3', '#333', 1.0)
        R(h0, h1, z0, z1, 'url(#glas)', 'none')

    def window(h0, h1, z0, z1, art):
        R(h0, h1, z0, z1, '#dfe9f0', '#000', 1.8)
        R(h0, h1, z0, z1, 'url(#glas)', 'none')
        e = 0.05
        R(h0 + e, h1 - e, z0 + e, z1 - e, 'none', '#000', 0.9)
        w = h1 - h0
        if art == 'F':
            zm = (z0 + z1) / 2
            d.poly([(X(h1 - e), Z(z0 + e)), (X(h0 + e), Z(zm)), (X(h1 - e), Z(z1 - e))], 'none', '#555', 0.8, False)
        else:
            n = max(1, int(round(w / (1.1 if art == 'FT' else 2.8))))
            for k in range(1, n):
                hh = h0 + w * k / n
                d.line(X(hh), Z(z0 + e), X(hh), Z(z1 - e), '#000', 1.2)

    def railing(h0, h1, zb, gh, nposts=None):
        R(h0, h1, zb, zb + gh, '#e4edf3', 'none', 0, 0.55)
        R(h0, h1, zb, zb + gh, 'url(#glas)', 'none')
        d.line(X(h0), Z(zb + gh), X(h1), Z(zb + gh), '#000', 2.2)
        n = max(2, int(round(abs(h1 - h0) / 1.2)) + 1)
        for k in range(n):
            hh = h0 + (h1 - h0) * k / (n - 1)
            d.line(X(hh), Z(zb), X(hh), Z(zb + gh), '#000', 1.3)

    def person(h, z0, hgt=1.75, shirt='#d9534f', pants='#34495e', skin='#f1c27d'):
        px = X(h)
        d.rect(px - 0.17 * S, Z(z0 + hgt * 0.52), 0.15 * S, hgt * 0.52 * S, pants, '#222', 0.8)
        d.rect(px + 0.02 * S, Z(z0 + hgt * 0.52), 0.15 * S, hgt * 0.52 * S, pants, '#222', 0.8)
        d.rect(px - 0.21 * S, Z(z0 + hgt - 0.22), 0.42 * S, (hgt * 0.48 - 0.22) * S, shirt, '#222', 0.8)
        d.rect(px - 0.28 * S, Z(z0 + hgt - 0.26), 0.07 * S, 0.62 * S, shirt, '#222', 0.8)
        d.rect(px + 0.21 * S, Z(z0 + hgt - 0.26), 0.07 * S, 0.62 * S, shirt, '#222', 0.8)
        d.circle(px, Z(z0 + hgt - 0.10), 0.10 * S, skin, '#222', 0.8)

    names = {'S': 'Ansicht Süd', 'N': 'Ansicht Nord', 'O': 'Ansicht Ost', 'W': 'Ansicht West'}
    blick = {'S': 'Blick von Süden nach Norden', 'N': 'Blick von Norden nach Süden', 'O': 'Blick von Osten nach Westen', 'W': 'Blick von Westen nach Osten'}
    links = {'S': ('WEST', 'OST'), 'N': ('OST', 'WEST'), 'O': ('SÜD', 'NORD'), 'W': ('NORD', 'SÜD')}
    header(d, names[face], BASIS + ' · ' + MASSTAB)
    d.text(X(hmin + 1.0), T - 16, links[face][0], 18, 'middle', 'bold')
    d.text(X(hmax - 1.0), T - 16, links[face][1], 18, 'middle', 'bold')
    d.text(X((hmin + hmax) / 2), T - 16, blick[face], 13.5, 'middle', fill='#444')
    # Gelaende
    d.rect(X(hmin), Z(0), (hmax - hmin) * S, (0 - zbot) * S, 'url(#erd)', 'none')
    # --- Hintergrund: Liftkopf, Garage/Nebengebaeude
    ly = (LIFT['rect'][0] - KW_T / 2, LIFT['rect'][2] + KW_T / 2) if face in 'SN' else (LIFT['rect'][1] - KW_T / 2, LIFT['rect'][3] + KW_T / 2)
    a, b = iv(*ly)
    R(a, b, DACH['okrd_dach_m'], top, '#fff', '#000', 1.8)
    d.text(X((a + b) / 2), Z(top) - 6, 'Aufzugsschachtkopf (Annahme)', 11, 'middle', fill='#333')
    def nebenbau():
        if face in 'SN':
            gh0, gh1 = iv(garx[0], garx[1])
            R(gh0, gh1, 0, GAR_H, '#fff', '#000', 1.8)
            R(gh0, gh1, GAR_H - 0.14, GAR_H, '#eee', '#000', 1.0)
            if face == 'N':
                wtor, htor = GAR_TOR
                plw = (garx[1] - garx[0]) / 2
                for k in range(2):
                    xc = garx[0] + plw * (k + 0.5)
                    h0_, h1_ = iv(xc - wtor / 2, xc + wtor / 2)
                    R(h0_, h1_, 0, htor, '#f4f4f4', '#000', 1.5)
                    for zz in [i * htor / 6 for i in range(1, 6)]:
                        d.line(X(h0_), Z(zz), X(h1_), Z(zz), '#999', 0.7)
                d.text(X((gh0 + gh1) / 2), Z(GAR_H) - 6, 'Garage (2 Stellplätze), Tore Nordseite', 12, 'middle')
            else:
                d.text(X((gh0 + gh1) / 2), Z(GAR_H / 2), 'Müll-/Fahrradraum', 12, 'middle', fill='#333')
                d.text(X((gh0 + gh1) / 2), Z(GAR_H) - 6, f'Garage / Müll-/Fahrradraum, OK Dach {kote(GAR_H)} (Annahme)', 12, 'middle')
        else:
            for rr, nm in ((MUE, 'Müll-/Fahrrad'), (GAR, 'Garage')):
                h0_, h1_ = iv(rr[1], rr[3])
                R(h0_, h1_, 0, GAR_H, '#fff', '#000', 1.8)
                R(h0_, h1_, GAR_H - 0.14, GAR_H, '#eee', '#000', 1.0)
                if face == 'O':
                    d.text(X((h0_ + h1_) / 2), Z(GAR_H / 2), nm, 12, 'middle', fill='#333')
            if face == 'O':
                d.text(X(Hm(0.5)), Z(GAR_H) - 6, f'Garage / Müll-/Fahrradraum, OK Dach {kote(GAR_H)} (Annahme)', 12, 'middle')
    if face != 'O': nebenbau()
    # --- Baukoerper
    if face in 'SNOW':
        full = iv(-hw, (XMAX if face in 'SN' else YMAX) + hw)
        ph = full if face in 'SN' else iv(TER['rect'][3] - hw, YMAX + hw)
        R(ph[0], ph[1], OKRD['PH'], DACH['okrd_dach_m'], '#fff', '#000', 2)
        R(ph[0], ph[1], DACH['okrd_dach_m'], DACH['ok_attika_m'], '#fff', '#000', 2)
        d.line(X(ph[0]), Z(DACH['okrd_dach_m']), X(ph[1]), Z(DACH['okrd_dach_m']), '#000', 1)
        R(full[0], full[1], 0, OKRD['PH'], '#fff', '#000', 2)
    # PH-Fenster (Fassadenflaeche PH)
    for g in GES:
        for f in RL[g]['fenster']:
            if f['wand'] != wand: continue
            h0, h1 = iv(f['position_von'], f['position_bis'])
            z0 = OKFF[g] + f['bruestung_m']
            window(h0, h1, z0, z0 + f['hoehe_m'], f['art'])
    # Haustuer
    for t in RL['EG']['tueren']:
        if t['art'] == 'Haustür' and face == 'N':
            xm = t['position_mitte'][0]
            h0, h1 = iv(xm - t['breite_m'] / 2, xm + t['breite_m'] / 2)
            R(h0, h1, 0, TUER_H, '#d8d8d8', '#000', 2)
            d.line(X(h1) - 8, Z(1.0), X(h1) - 8, Z(1.3), '#000', 2.5)
            d.text(X((h0 + h1) / 2), Z(TUER_H) - 5, 'Haustür', 11, 'middle')
    # Dachterrasse PH: Rand, Gelaender
    gh = BAL_OG[0]['gelaender_m']
    if face in 'SOW':
        if face == 'S':
            t0, t1 = iv(-hw, XMAX + hw)
        else:
            t0, t1 = iv(TER['rect'][1] - hw, TER['rect'][3] - hw)
        R(t0, t1, OKRD['PH'], T_BELAG_OK, '#e8e8e8', '#000', 1.5)
        railing(t0, t1, T_BELAG_OK, gh)
        if face in 'OW':
            # Gelaender an der Stirnseite (Ost/West) laeuft entlang der Terrassenkante -> in der Seitenansicht Glasflaeche
            pass
    # Balkone OG1 / Terrassen EG
    for blist, z_belag in ((BAL_OG, None), (BAL_EG, None)):
        for b in blist:
            if face == 'S':
                h0, h1 = iv(b['rect'][0] - (hw if b['rect'][0] == 0 else 0), b['rect'][2] + (hw if abs(b['rect'][2] - XMAX) < 1e-6 else 0))
            elif face in 'OW':
                edge = XMAX if face == 'O' else 0
                if abs((b['rect'][2] if face == 'O' else b['rect'][0]) - edge) > 1e-6: continue
                h0, h1 = iv(b['rect'][1], -hw)
            else:
                continue
            if 'kragplatte_ok_m' in b:
                R(h0, h1, b['kragplatte_uk_m'], b['kragplatte_ok_m'], '#fff', '#000', 2)
                R(h0, h1, b['kragplatte_ok_m'], b['belag_ok_m'], '#cfcfcf', '#000', 1.2)
                railing(h0, h1, b['belag_ok_m'], b['gelaender_m'])
            else:
                R(h0, h1, b['belag_ok_m'] - 0.12, b['belag_ok_m'], '#bdbdbd', '#000', 1.2)
    if face == 'O': nebenbau()
    # Personen
    if face == 'S':
        person(Hm(6.0), BK['belag_ok_m'], shirt='#2e8b57', pants='#5b4a3a')
        person(Hm(20.5), BAL_EG[0]['belag_ok_m'], shirt='#e0a030', pants='#34495e')
        person(Hm(9.0), T_BELAG_OK, shirt='#3b78c4', pants='#2c3e50')
    if face == 'N':
        person(Hm(15.15), 0, shirt='#8e44ad', pants='#34495e')
    # Gelaendelinie
    d.line(X(hmin), Z(0), X(hmax), Z(0), '#000', 2.4)
    # Hoehenkoten, Ketten
    level_marks(d, Z, lev_items()[:-1], 275, X(Hm(-hw)) - 8 if face in 'SN' else X(min(iv(-hw, -hw)[0], hmin + 1.6)) - 8)
    xr = X(hmax) + 40
    n2 = [OKFF['EG'], OKFF['OG1'], OKFF['PH'], DACH['okrd_dach_m']]
    dim_v(d, xr, [Z(z) for z in n2], [de(n2[i + 1] - n2[i]) for i in range(3)], 12, X(hmax) - 10)
    dim_v(d, xr + 44, [Z(0), Z(DACH['ok_substrat_m'])], [f'Gebäudehöhe {de(H_GEB)}'], 12, X(hmax) - 10, True)
    dim_v(d, xr + 88, [Z(0), Z(DACH['ok_attika_m'])], [f'mit Attika {de(H_GEB_A)}'], 12, X(hmax) - 10, True)
    # Horizontale Ketten
    def hch(us, y, suffix=''):
        pts = sorted(((X(Hm(u)), u) for u in us))
        xs = [p[0] for p in pts]
        dim_h(d, xs, y, [de(abs(pts[i + 1][1] - pts[i][1])) for i in range(len(pts) - 1)], Z(zbot))
    y0 = Z(zbot) + 26
    if face in 'SN':
        bal = sorted({b['rect'][0] for b in BAL_OG} | {b['rect'][2] for b in BAL_OG} | {0, XMAX})
        hch(bal, y0)
        hch([0, XMAX], y0 + 30)
        hch(list(garx), y0 + 60)
        d.text(X(Hm(sum(garx) / 2)), y0 + 78, 'Garage / Müll-/Fahrradraum', 11, 'middle', fill='#333')
        hch([-hw, XMAX + hw], y0 + 96)
    else:
        us = sorted({min(b['rect'][1] for b in BAL_OG), 0, TER['rect'][3], YMAX})
        hch(us, y0)
        hch([0, YMAX], y0 + 30)
        hch([MUE[1], MUE[3], GAR[3]], y0 + 60)
        d.text(X(Hm((MUE[1] + GAR[3]) / 2)), y0 + 78, 'Müll-/Fahrradraum | Garage', 11, 'middle', fill='#333')
        hch([-hw, YMAX + hw], y0 + 96)
    scalebar(d, 40, Z(zbot) + 150, S)
    notes = ['Ansichten: Fenster, Fenstertüren und Eckverglasungen nach raumliste.json (Lage, Brüstung, Höhe; Rohbaumaße, Höhen = Annahmen laut meta.fenster_annahmen); Fassade verputzt (WDVS), Flachdach mit Attika, Gründach.',
             f'Balkone OG1: Kragplatte STB {de(BK["kragplatte_cm"] / 100)} m, thermisch getrennt (Isokorb K, Annahme), Geländer {de(BK["gelaender_m"])} m; Terrassen EG auf Gelände (Belag {kote(BAL_EG[0]["belag_ok_m"])}); Dachterrasse PH Belag {kote(T_BELAG_OK, 3)} mit Geländer {de(BK["gelaender_m"])} m.',
             f'Nebengebäude (Garage {de(GAR[2] - GAR[0])} × {de(GAR[3] - GAR[1])} m, Müll-/Fahrradraum) nach raumliste.json (haus-lokal); Höhe {de(GAR_H)} m, Tore {de(GAR_TOR[0])} × {de(GAR_TOR[1])} m, Aufzugsschachtkopf {de(LIFT_KOPF)} m über Dach = Annahmen. Gelände = OKFF EG ±0,00 (Annahme).']
    legend_lines(d, 40, Z(zbot) + 188, notes, 12.5, W - 80)
    return d.svg(), d.W, d.H


JOBS = {'schnitt_AA': section_AA, 'schnitt_BB': section_BB, 'schnitt_CC': section_CC,
        'ansicht_sued': lambda: elevation('S'), 'ansicht_nord': lambda: elevation('N'),
        'ansicht_ost': lambda: elevation('O'), 'ansicht_west': lambda: elevation('W')}

def main():
    jobs = []
    for name, fn in JOBS.items():
        svg, W, H = fn()
        sp = os.path.join(HERE, name + '.svg')
        open(sp, 'w', encoding='utf-8').write(svg)
        jobs.append(dict(svg=sp, png=os.path.join(HERE, name + '.png'), w=W, h=H))
        print(name, W, H)
    env = dict(os.environ)
    try:
        env['NODE_PATH'] = subprocess.check_output(['npm', 'root', '-g'], text=True).strip() + os.pathsep + env.get('NODE_PATH', '')
    except Exception:
        pass
    subprocess.run(['node', '-e', PNG_JS, json.dumps(jobs)], check=True, env=env, cwd=HERE)


PNG_JS = r"""
const {chromium}=require('playwright');
const jobs=JSON.parse(process.argv[process.argv.length-1]);
(async()=>{
  const b=await chromium.launch();
  for(const j of jobs){
    const p=await b.newPage({viewport:{width:j.w,height:j.h}});
    await p.goto('file://'+j.svg);
    await p.screenshot({path:j.png,fullPage:false});
    await p.close();
  }
  await b.close();
})();
"""

if __name__ == '__main__':
    main()
