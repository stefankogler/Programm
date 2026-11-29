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
                nm = 'Aufzugschacht' if r['nutzung'] == 'Lift' else r['name']
                s.tx((a + b) / 2, OKFF[g] + LICHT[g] - 0.30, nm, 13)

    def slabs(s):
        pairs = [('EG', 'OG1', UKD['EG'], OKRD['OG1']), ('OG1', 'PH', UKD['OG1'], OKRD['PH']), ('PH', None, UKD['PH'], DACH['okrd_dach_m'])]
        for g, n, z0, z1 in pairs:
            gs = [x for x in (g, n) if x and x in s.ext]
            if not gs: continue
            a = min(s.ext[x][0] for x in gs); b = max(s.ext[x][1] for x in gs)
            for (p, q) in subtract((a, b), s.hole_lift()):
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


def legend_lines(d, x, y, lines, size=12.5):
    for i, l in enumerate(lines):
        d.text(x, y + i * 18, l, size, 'start', fill='#222')
