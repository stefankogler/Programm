#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Schnitte A-A, B-B, C-C und Ansichten Sued/Nord/Ost/West (SVG + PNG) - v3.

Einzige Quelle: ../entwurf_final/raumliste.json (Waende mit z_von/z_bis, Fenster,
Tueren, Balkone/Terrassen, Moebel, meta.hoehen, Nebengebaeude). Keine duplizierten
Raumlisten, keine hartcodierten Gebaeudehoehen. Nur wenige Darstellungsannahmen
(Tuerhoehe, Liftkopf, Garagenhoehe, Treppengeometrie ...) stehen unten im Block
"ANNAHMEN (nicht in raumliste.json)" und werden in den Plaenen als Annahme genannt.

v3: Terrassen-Rohdecke 2 % geneigt (PIR konstant 110, Belag eben, Stelzlager 20-64), Balkon-Kragplatte
2 % geneigt (Belag eben), Gelaende -0,30 an der Fassade mit Sockelzone, Eingaenge -0,02 mit Rinne,
Schachtkopf OK 10,35.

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

# Terrasse PH v3: Rohdecke selbst geneigt (2 % nach Sueden), PIR konstant, Belag eben
T_SL = TPH['schichten_ueber_rohdecke_mm']
T_PLATTE, T_MATTE, T_ABD = T_SL['belag'] / 1000.0, T_SL['schutz_drainagematte'] / 1000.0, T_SL['abdichtung_bitumen'] / 1000.0
T_PIR, T_DAMPF = T_SL['pir_konstant'] / 1000.0, T_SL['dampfsperre'] / 1000.0
T_STELZ, T_STELZ_S = T_SL['stelzlager_tuer'] / 1000.0, T_SL['stelzlager_suedrand'] / 1000.0
T_AUFBAU = TER['aufbau_hoehe_m']                  # 0,168 an der Tuer (ueber Rohdecke, mit Belag)
T_BELAG_OK = TPH['belag_ok_m']
T_GEF = TPH['gefaelle_prozent'] / 100.0
T_Y_TUER, T_Y_SUED = TER['rect'][3], TER['rect'][1]   # 2,2 / 0
T_ZD_TUER = TPH['rohdecke_ok_tuer_m']             # 6,000
T_D = TPH['rohdecke_dicke_m']                     # 0,28
T_UEBER = T_DAMPF + T_PIR + T_ABD + T_MATTE        # 0,128 Aufbau ohne Belag/Stelzlager


def zrd(u):
    """OK Rohdecke ueber OG1 an der Stelle y = u (Streifen y < 2,2 mit 2 % nach Sueden geneigt)."""
    return T_ZD_TUER - T_GEF * (T_Y_TUER - min(u, T_Y_TUER))


def zuk(u):
    return zrd(u) - T_D


# Balkon OG1 v3: Kragplatte 2 % nach aussen geneigt
BK_G = BK['gefaelle_mm'] / 1000.0 / BK['tiefe_m']      # 0,02


def zbk(u):
    """OK Kragplatte an der Stelle y = u (u <= 0)."""
    return BK['kragplatte_ok_m'] + BK_G * u


# Gelaende v3
GEL = META['gelaende']
G_FASS = GEL['ok_an_fassade_m']                                  # -0,30
G_GEF = GEL['gefaelle_von_fassade_weg']['annahme_prozent'] / 100.0
SOCK_MIN = GEL['sockel']['abdichtung_ok_min_m']                  # 0,00
XPS_D = HO['bodenplatte']['xps_dicke_m']                         # 0,14
TE = GEL['terrassen_eg']
E_BELAG = GEL['eingangsbereiche'][0]['belag_ok_aussen_m']        # -0,02
TOP_LIFT = DACH['liftschachtkopf']['ok_m']                       # 10,35
LIFT_KOPF = round(TOP_LIFT - DACH['ok_substrat_m'], 3)           # 0,902 ueber Dachaufbau


def zte(u):
    """Belag-OK EG-Terrasse an der Stelle y = u (u <= 0), parallel zum Gelaende."""
    return TE['belag_ok_an_fassade_m'] + G_GEF * u


def gz_h(h, h0, h1):
    """Gelaende in der Ansicht: -0,30 an der Fassade, 2 % weg vom Gebaeude (h0..h1 = Gebaeude)."""
    return G_FASS - G_GEF * max(0.0, h0 - h, h - h1)


# ------------------------------------------------------------------ ANNAHMEN (nicht in raumliste.json)
TUER_H = 2.10            # Tuerhoehe Innen-/Haus-/Liftschachttueren
LIFT_DECKE_D = 0.25      # Schachtdecke
KAB_B, KAB_H = 1.10, 2.20  # Kabine Breite (BESCHREIBUNG.md 1,1 x 1,4) / Hoehe
ISO_D = 0.12             # Isokorb-Dicke (Symbol)
GAR_H = 2.80             # Garage/Muellraum OK Dach (Flachdach), Annahme
GAR_TOR = (2.50, 2.20)   # Sektionaltor B x H
STEIN_N, STEIN_T, PODEST_T = 10, 0.28, 0.80   # Treppe schematisch nach EG.svg (10 Stufen a 0,28 m, Podest 0,8 m)
LAUF_B, AUGE, LAUF_D = 1.15, 0.10, 0.18       # Laufbreite, Treppenauge, Laufplattendicke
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
            assert abs(w['z_von_m'] - OKRD[g]) < eps, w['id']
            if 'z_bis_hinweis' in w and g == 'OG1' and abs(w['linienzug'][0][1]) < 1e-9 and abs(w['linienzug'][1][1]) < 1e-9:
                assert abs(w['z_bis_m'] - zuk(0.0)) < eps, ('Suedwand OG1 Wandkopf', w['id'])
            else:
                assert abs(w['z_bis_m'] - UKD[g]) < eps, w['id']
    assert abs(DACH['ok_substrat_m'] - DACH['okrd_dach_m'] - DACH['dachaufbau_m']) < 1e-3
    assert abs(DACH['ok_attika_m'] - DACH['ok_substrat_m'] - DACH['attika_h_m']) < 1e-3
    assert abs(BPL['bp_uk_m'] - (BPL['bp_ok_m'] - BPL['bodenplatte_dicke_m'])) < eps
    assert abs(round(DACH['ok_substrat_m'], 2) - H_GEB) < 0.006 and abs(round(DACH['ok_attika_m'], 2) - H_GEB_A) < 0.006
    # Terrasse PH v3
    assert abs(zrd(0.0) - TPH['rohdecke_ok_suedrand_m']) < 1e-6 and abs(zuk(0.0) - TPH['rohdecke_uk_suedrand_m']) < 1e-6
    assert abs(zuk(T_Y_TUER) - TPH['rohdecke_uk_tuer_m']) < 1e-6 and abs(T_UEBER - 0.128) < 1e-9
    assert abs(zrd(T_Y_TUER) + T_UEBER + T_STELZ + T_PLATTE - T_BELAG_OK) < 1e-6
    assert abs(zrd(0.0) + T_UEBER + T_STELZ_S + T_PLATTE - T_BELAG_OK) < 1e-6
    assert abs(T_BELAG_OK - (OKRD['PH'] + T_AUFBAU)) < 1e-6 and abs(OKFF['PH'] - T_BELAG_OK - 0.032) < 1e-6
    assert abs(zuk(0.0) - 0.01 - OKFF['OG1'] - TPH['lichte_hoehe_og1_darunter_suedrand_m']) < 1e-6
    # Balkon OG1 v3
    assert abs(zbk(BK['rect'][1]) - BK['kragplatte_ok_rand_m']) < 1e-6
    assert abs(zbk(BK['rect'][1]) - BK['kragplatte_cm'] / 100 - BK['kragplatte_uk_rand_m']) < 1e-6
    assert abs(zbk(0.0) + BK['belag_aufbau_m'] - BK['belag_ok_m']) < 1e-6
    assert abs(zbk(BK['rect'][1]) + BK['belag_aufbau_rand_m'] - BK['belag_ok_m']) < 1e-6
    # Gelaende / Eingang / Schachtkopf
    assert abs(zte(0.0) - (G_FASS + TE['aufbau_m'])) < 1e-6 and abs(zte(-2.2) - TE['belag_ok_rand_m']) < 1e-6
    assert abs(TOP_LIFT - DACH['ok_attika_m'] - DACH['liftschachtkopf']['ueber_attika_m']) < 0.006
    assert abs(H_GEB - G_FASS - HO['gebaeudehoehe_ueber_gelaende_fassade_m']['dach_substrat']) < 0.006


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

    def text(s, x, y, t, size=13, anchor='start', weight='normal', fill='#000', rot=None, italic=False, halo=False):
        tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ''
        s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}"'
                   + (' font-style="italic"' if italic else '') + (' stroke="#fff" stroke-width="3.5" paint-order="stroke" stroke-linejoin="round"' if halo else '') + f'{tr}>{esc(t)}</text>')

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
            if s.plane == 'x' and g == 'OG1' and q['pos'] < T_Y_TUER - 1e-9:
                z1 = max(z1 if q['pos'] > 1e-9 else 0.0, zuk(q['u1']))        # Wandkopf folgt der geneigten Rohdecke (v3)
            if s.plane == 'x' and g == 'PH' and q['u0'] < T_Y_TUER - 1e-9:
                z0 = zrd(q['u0'])                                            # PH-Suedwand steht auf der geneigten Rohdecke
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
            if g == 'OG1' and s.plane == 'x':
                s.rohdecke_og1(a, b, s.hole_lift() + s.slab_holes.get(g, []))
                continue
            for (p, q) in subtract((a, b), s.hole_lift() + s.slab_holes.get(g, [])):
                s.box(p, q, z0, z1, '#000')

    def rohdecke_og1(s, a, b, holes=()):
        """Rohdecke ueber OG1: im Streifen y < 2,2 (Terrasse PH) 2 % nach Sueden geneigt, Dicke 28 cm konstant."""
        e = min(b, T_Y_TUER)
        if a < e:
            s.pg([(a, zuk(a)), (e, zuk(e)), (e, zrd(e)), (a, zrd(a))], '#000', '#000', 0.6)
        for (p, q) in subtract((max(a, T_Y_TUER), b), list(holes)):
            s.box(p, q, UKD['OG1'], OKRD['PH'], '#000')

    def zg(s, u):
        """Gelaende-OK ausserhalb des Hauses: -0,30 an der Fassade, 2 % von der Fassade weg."""
        lo, hi = (0.0, YMAX) if s.plane == 'x' else (0.0, XMAX)
        if u < lo: return G_FASS + G_GEF * (u - lo)
        if u > hi: return G_FASS - G_GEF * (u - hi)
        return G_FASS

    def gelaende(s, ulo, uhi, zbot):
        e0, e1 = s.ext['EG']
        def part(a, b):
            s.pg([(a, zbot), (a, s.zg(a)), (b, s.zg(b)), (b, zbot)], 'url(#erd)', 'none', 0)
            s.pg([(a, s.zg(a)), (b, s.zg(b))], 'none', '#000', 2.2, False)
        if ulo < e0: part(ulo, min(uhi, e0))
        if uhi > e1: part(max(ulo, e1), uhi)
        a, b = max(ulo, e0), min(uhi, e1)
        if b > a: s.box(a, b, zbot, 0.0, 'url(#erd)')

    def sockel(s):
        """Perimeter-XPS (bis -0,70) und Sockelzone Gelaende -0,30 bis +-0,00 an beiden EG-Aussenseiten."""
        e0, e1 = s.ext['EG']
        zx = BPL['xps_uk_m']
        for (ua, ub, uf) in ((e0 - XPS_D, e0, e0 - XPS_D), (e1, e1 + XPS_D, e1 + XPS_D)):
            zgr = s.zg(uf)
            s.box(ua, ub, zx, zgr, 'url(#xps)', '#555', 0.8)
            s.box(ua, ub, zgr, SOCK_MIN, '#bdbdbd', '#555', 0.8)
            s.ln(uf, zx, uf, SOCK_MIN, '#000', 2.0)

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
    for it in items:
        z, t, bold, pos = it[:4]
        dyy = it[4] if len(it) > 4 else 0
        y = Zf(z)
        d.line(xl - wtext, y, xl, y, '#000', 1.2 if bold else 0.8)
        d.poly([(xl + 2, y), (xl + 12, y - 6), (xl + 12, y + 6)] if False else [(xl + 11, y - 5), (xl + 21, y - 5), (xl + 16, y + 3)], '#000', '#000', 1)
        d.text(xl, (y - 4 if pos == 'up' else y + 14) + dyy, t, 12.5, 'end', 'bold' if bold else 'normal')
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
BASIS = 'Mehrparteienhaus St. Veit an der Glan · Entwurf v3 · Quelle raumliste.json · Maße in m · Höhen bezogen auf OKFF EG ±0,00'


def lev_items(extra=()):
    L = [(TOP_LIFT, f'OK Schachtkopf {kote(TOP_LIFT)} (Annahme)', False, 'up'),
         (DACH['ok_attika_m'], f'OK Attika {kote(DACH["ok_attika_m"])}', True, 'up'),
         (DACH['ok_substrat_m'], f'OK Dachaufbau {kote(DACH["ok_substrat_m"])}', False, 'up'),
         (DACH['okrd_dach_m'], f'OKRD Dach {kote(DACH["okrd_dach_m"])}', False, 'down'),
         (OKFF['PH'], f'OKFF PH {kote(OKFF["PH"])}', True, 'up'),
         (OKRD['PH'], f'OKRD {kote(OKRD["PH"])}', False, 'down'),
         (OKFF['OG1'], f'OKFF OG1 {kote(OKFF["OG1"])}', True, 'up'),
         (OKRD['OG1'], f'OKRD {kote(OKRD["OG1"])}', False, 'down'),
         (OKFF['EG'], f'OKFF EG {kote(OKFF["EG"])}', True, 'up'),
         (OKRD['EG'], f'OKRD Bodenplatte {kote(OKRD["EG"])}', False, 'down'),
         (G_FASS, f'Gelände an der Fassade {kote(G_FASS)}', True, 'down', 14)]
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
    # Kette 3-5: Gebaeudehoehe ueber OKFF EG (in Klammer ueber Gelaende an der Fassade -0,30)
    for k, (zz, lab) in enumerate(((DACH['ok_substrat_m'], f'Gebäudehöhe {de(H_GEB)} (über Gelände {de(H_GEB - G_FASS)})'),
                                    (DACH['ok_attika_m'], f'mit Attika {de(H_GEB_A)} ({de(H_GEB_A - G_FASS)})'),
                                    (TOP_LIFT, f'mit Schachtkopf {de(TOP_LIFT)} ({de(TOP_LIFT - G_FASS)})'))):
        dim_v(d, x + 88 + 44 * k, [Zf(OKFF['EG']), Zf(zz)], [lab], 12, ref, True)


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
    d.text(tx + (4 if anchor == 'start' else -4), ty + 4, text, size, anchor, halo=True)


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
    """Dachterrasse PH (Schnittebene x), v3: Rohdecke 2 % nach Sueden geneigt (Dicke konstant), PIR 110 mm konstant,
    Belag eben auf hoehenverstellbaren Stelzlagern (20 bis 64 mm), Rinne, Gelaender."""
    ua = sec.ext['OG1'][0]                    # Aussenkante OG1-Wand = Terrassenrand
    uw = sec.ext['PH'][0]                     # Aussenkante PH-Wand
    uP = uw - RINNE_B
    zb = T_BELAG_OK - T_PLATTE
    # Dampfsperre (schwarz), PIR konstant 110 (folgt der Rohdecke), Abdichtung, Schutzmatte
    sec.pg([(ua, zrd(ua)), (uw, zrd(uw)), (uw, zrd(uw) + T_DAMPF), (ua, zrd(ua) + T_DAMPF)], '#000', '#000', 0.5)
    z_r = 0.049                                # unter der Rinne bis Abdichtung
    sec.pg([(ua, zrd(ua) + T_DAMPF), (uw, zrd(uw) + T_DAMPF), (uw, zrd(uw) + z_r), (uP, zrd(uP) + z_r),
            (uP, zrd(uP) + T_DAMPF + T_PIR), (ua, zrd(ua) + T_DAMPF + T_PIR)], 'url(#pir)', '#444', 0.8)
    sec.pg([(ua, zrd(ua) + T_DAMPF + T_PIR + T_ABD), (uP, zrd(uP) + T_DAMPF + T_PIR + T_ABD), (uP, zrd(uP) + T_UEBER), (ua, zrd(ua) + T_UEBER)],
           '#d9d9d9', '#888', 0.6)
    # Stelzlager-Zone (Luft, 20 bis 64 mm)
    sec.pg([(ua, zrd(ua) + T_UEBER), (uP, zrd(uP) + T_UEBER), (uP, zb), (ua, zb)], '#f4f4f4', '#999', 0.7)
    u = ua + 0.12
    while u < uP - 0.08:
        sec.pg([(u - 0.03, zrd(u) + T_UEBER), (u + 0.03, zrd(u) + T_UEBER), (u + 0.03, zb), (u - 0.03, zb)], '#777', '#444', 0.5)
        u += 0.60
    # Abdichtung (Linie) von der Flaeche ueber die Rinne zur Tuerschwelle
    sec.pg([(ua, zrd(ua) + T_DAMPF + T_PIR + T_ABD / 2), (uP, zrd(uP) + T_DAMPF + T_PIR + T_ABD / 2), (uP, zrd(uP) + z_r + 0.006),
            (uw, zrd(uw) + z_r + 0.006), (uw, OKFF['PH'] - 0.012)], 'none', '#000', 2.2, False)
    # Belag eben
    sec.box(ua, uP, zb, T_BELAG_OK, '#555')
    sec.box(uP, uw, T_BELAG_OK - 0.115, T_BELAG_OK, '#fff', '#000', 1.2)
    sec.box(uP, uw, T_BELAG_OK - 0.02, T_BELAG_OK, '#000')
    gh = BAL_OG[0]['gelaender_m']
    sec.ln(ua + 0.05, T_BELAG_OK, ua + 0.05, T_BELAG_OK + gh, '#000', 2.4)
    sec.box(ua + 0.02, ua + 0.09, T_BELAG_OK + gh - 0.03, T_BELAG_OK + gh, '#000')
    return dict(ua=ua, uw=uw, uP=uP)


def draw_balkon_og(sec, b):
    """Balkon OG1, v3: Kragplatte 20 cm konstant, 2 % nach aussen geneigt; Belag eben auf Stelzlagern."""
    uo = sec.ext['OG1'][0]
    ub = b['rect'][1]
    t = b['kragplatte_cm'] / 100.0
    sl = b['aufbau_schichten_mm']
    bel, abd = sl['belag'] / 1000.0, sl['abdichtung_schutzlage'] / 1000.0
    zk = lambda u: b['kragplatte_ok_m'] + BK_G * u
    sec.pg([(ub, zk(ub) - t), (uo - ISO_D, zk(uo - ISO_D) - t), (uo - ISO_D, zk(uo - ISO_D)), (ub, zk(ub))], '#000', '#000', 0.6)
    sec.pg([(uo - ISO_D, zk(uo - ISO_D) - t), (uo, zk(uo) - t), (uo, zk(uo)), (uo - ISO_D, zk(uo - ISO_D))], '#fff', '#000', 1.3)
    sec.ln(uo - ISO_D, zk(uo - ISO_D) - t, uo, zk(uo), '#000', 0.9); sec.ln(uo - ISO_D, zk(uo - ISO_D), uo, zk(uo) - t, '#000', 0.9)
    zbl = b['belag_ok_m'] - bel
    sec.pg([(ub, zk(ub)), (uo, zk(uo)), (uo, zk(uo) + abd), (ub, zk(ub) + abd)], '#8a8a8a', '#444', 0.6)      # Abdichtung/Schutzlage
    sec.pg([(ub, zk(ub) + abd), (uo, zk(uo) + abd), (uo, zbl), (ub, zbl)], '#f4f4f4', '#999', 0.7)           # Stelzlager-Zone
    u = ub + 0.15
    while u < uo - 0.1:
        sec.pg([(u - 0.04, zk(u) + abd), (u + 0.04, zk(u) + abd), (u + 0.04, zbl), (u - 0.04, zbl)], '#777', '#444', 0.5)
        u += 0.60
    sec.box(ub, uo, zbl, b['belag_ok_m'], '#444')
    sec.ln(ub + 0.05, b['belag_ok_m'], ub + 0.05, b['gelaender_ok_m'], '#000', 2.4)
    sec.box(ub + 0.02, ub + 0.09, b['gelaender_ok_m'] - 0.03, b['gelaender_ok_m'], '#000')
    return dict(uo=uo, ub=ub, zk=zk)


def draw_terrasse_eg(sec, b):
    """Terrasse EG auf Gelaende, v3: Belag-OK -0,20 an der Fassade, 2 % von der Fassade weg (Splittbett/Stelzlager 80 + Belag 20)."""
    e0 = sec.ext['EG'][0]
    ua, ub = e0 - XPS_D, b['rect'][1]
    z = lambda u: b['belag_ok_m'] + G_GEF * u
    sec.pg([(ua, z(ua) - TE['aufbau_m']), (ub, z(ub) - TE['aufbau_m']), (ub, z(ub) - 0.02), (ua, z(ua) - 0.02)], 'url(#kies)', '#666', 0.8)
    sec.pg([(ua, z(ua) - 0.02), (ub, z(ub) - 0.02), (ub, z(ub)), (ua, z(ua))], '#555', '#333', 0.6)
    return z


def legend_basis():
    return ['Schwarz = geschnittene Bauteile (Stahlbeton-Wände, Decken, Bodenplatte, Attika; Außenwand 38 cm gesamt, WDVS nicht getrennt dargestellt). Grau = Fußbodenaufbau, Dämm-/Dachschichten, Sockelzone, Erdreich; Möbel und Personen farbig (Möbel nach raumliste.json, Höhen schematisch).',
            f'Wandstärken, Fenster-/Türlagen und Raumfolgen aus raumliste.json; Brüstungen/Fensterhöhen = Annahmen laut meta.fenster_annahmen; Türhöhe {de(TUER_H)} m (Annahme). Wandachsen = Raumkanten, Maßketten in Achsmaßen bzw. lichten Maßen.',
            f'Gelände {kote(G_FASS)} an der Fassade (Spritzwasserzone 30 cm), {de(G_GEF * 100, 0)} % Gefälle von der Fassade weg (Annahme, max. 5 %); Sockelabdichtung/WDVS-Sockelprofil bis ≥ {kote(SOCK_MIN)}, Perimeter-XPS bis {kote(BPL["xps_uk_m"])}. Bodenplatte OKRD {kote(BPL["okrd_m"])}, WU-Platte {de(BPL["bodenplatte_dicke_m"])} m bis {kote(BPL["bp_uk_m"])}, Magerbeton bis {kote(BPL["magerbeton_uk_m"])}, Kies bis {kote(BPL["kies_uk_m"])}. Höhenangaben bezogen auf OKFF EG ±0,00; in Klammern über Gelände an der Fassade.']


def sec_terrasse_texte(d, sec, tp, an, tsg):
    X, Z = sec.X, sec.Z
    x = X(tp['uw']) + tsg * 8
    z = T_BELAG_OK + 2.45
    for k, (t, b) in enumerate((('Dachterrasse Penthouse', True),
                                (f'Belag eben {kote(T_BELAG_OK, 3)} (3,2 cm unter OKFF PH)', False),
                                (f'Rohdecke STB {de(T_D * 100, 0)} cm, 2 % nach Süden geneigt: OK {kote(T_ZD_TUER, 3)} → {kote(zrd(0.0), 3)}', False),
                                (f'PIR {de(T_PIR * 1000, 0)} mm konstant · Stelzlager {de(T_STELZ * 1000, 0)} → {de(T_STELZ_S * 1000, 0)} mm', False))):
        d.text(x, Z(z - 0.30 * k), t, 13 if b else 12, an, 'bold' if b else 'normal')


def sec_lichte_hoehe(d, sec, an, tsg):
    """lichte Hoehe OG1 unter der geneigten Terrassen-Rohdecke (2,566 Suedrand / 2,61 Tuer)."""
    X, Z = sec.X, sec.Z
    xt = X(-0.45)
    for k, (uu, lab) in enumerate(((0.30, f'lichte Höhe OG1 {de(TPH["lichte_hoehe_og1_darunter_suedrand_m"], 3)} m am Südrand (y = 0), UK Rohdecke {kote(zuk(0.0), 3)}'),
                                   (T_Y_TUER - 0.1, f'lichte Höhe OG1 {de(TPH["lichte_hoehe_og1_darunter_tuer_m"])} m an der Tür (y = 2,2), UK Rohdecke {kote(zuk(T_Y_TUER), 3)}'))):
        ty = Z(5.38) + 17 * k
        d.line(xt, ty, X(uu), Z(zuk(uu) - 0.02), '#000', 0.8)
        d.circle(X(uu), Z(zuk(uu) - 0.02), 2, '#000')
        d.text(xt + (-4 if an == 'end' else 4), ty + 4, lab, 12, an, halo=True)


def section_ns(name, c, vs, title, sub, persons, detail=False):
    S = PPM
    Lm, T = 300, 125
    umin = min(b['rect'][1] for b in BAL_OG) - 4.2
    umax = YMAX + AWT / 2 + 3.8
    ztop = TOP_LIFT + 0.6
    zbot = -1.6
    sgn = 1 if vs < 0 else -1
    wsec = (umax - umin) * S
    extra = 1130 if detail else 0
    W = Lm + wsec + 280 + extra
    H = T + (ztop - zbot) * S + 150 + 9 * 18 + 90
    d = Doc(W, H)
    sec = Sec(d, Lm, T + ztop * S, 'x', c, vs, sgn, umin, umax, S)
    header(d, title, sub + ' · ' + MASSTAB)
    d.text(sec.X(umin + 1.0), T - 22, 'SÜD', 20, 'middle', 'bold')
    d.text(sec.X(umax - 1.0), T - 22, 'NORD', 20, 'middle', 'bold')
    d.text(sec.X((umin + umax) / 2), T - 22, f'Schnittebene x = {de(c)} m · Blickrichtung {"West" if vs < 0 else "Ost"}', 13.5, 'middle', fill='#444')
    # Gelaende: -0,30 an der Fassade, 2 % weg von der Fassade
    sec.gelaende(umin, umax, zbot)
    e0, e1 = sec.ext['EG']
    sec.bodenplatte()
    for g in GES: sec.storey(g)
    sec.slabs()
    sec.sockel()
    sec.dach()
    zte_f = None
    for b in BAL_EG:
        if b['rect'][0] < c < b['rect'][2]: zte_f = draw_terrasse_eg(sec, b)
    for b in BAL_OG:
        if b['rect'][0] < c < b['rect'][2]: bo = draw_balkon_og(sec, b)
    tp = draw_terrasse_ph(sec)
    for (u, kind, kw) in persons:
        z0 = {'EG': OKFF['EG'], 'BAL': BK['belag_ok_m'], 'TEG': zte_f(u), 'PH': T_BELAG_OK}[kind]
        sec.person(u, z0, **kw)
    # Beschriftungen
    X, Z = sec.X, sec.Z
    an0 = 'end' if sgn > 0 else 'start'
    xe = X(bo['ub']) + (-14 if sgn > 0 else 14)            # Textlane am Balkonrand
    yb = lambda z: Z(z)
    callout(d, xe, Z(OKFF['OG1']) - 77, X(bo['ub'] + 0.05), Z(BK['gelaender_ok_m'] - 0.3), f'Geländer H = {de(BAL_OG[0]["gelaender_m"])}', an0)
    callout(d, xe, Z(OKFF['OG1']) - 55, X(bo['ub'] + 1.4), Z(BK['belag_ok_m'] - 0.01),
            f'Belag eben {kote(BK["belag_ok_m"])} · Stelzlager {BK["aufbau_schichten_mm"]["stelzlager_anschluss"]}–{BK["aufbau_schichten_mm"]["stelzlager_rand"]} mm', an0)
    callout(d, xe, Z(OKFF['OG1']) - 33, X(bo['ub'] + 0.6), Z(bo['zk'](bo['ub'] + 0.6) - 0.08),
            f'Kragplatte STB 20 cm, 2 % Gefälle ({kote(BK["kragplatte_ok_m"], 3)} → {kote(BK["kragplatte_ok_rand_m"], 3)})', an0)
    callout(d, xe, Z(BK['kragplatte_uk_rand_m']) + 16, X(bo['uo'] - ISO_D / 2), Z(bo['zk'](bo['uo'] - ISO_D / 2) - 0.1), 'Isokorb K (Annahme)', an0)
    tsg = -1 if sgn > 0 else 1
    an = 'end' if sgn > 0 else 'start'
    sec_terrasse_texte(d, sec, tp, an, tsg)
    callout(d, X(tp['uP']) + tsg * 26, Z(T_BELAG_OK + 0.95), X(tp['uP'] + RINNE_B / 2), Z(T_BELAG_OK - 0.03), 'Entwässerungsrinne', an)
    d.text(X((sec.ext['PH'][0] + sec.ext['PH'][1]) / 2), Z(DACH['ok_attika_m']) - 12,
           f'Flachdach (Gründach) {kote(DACH["ok_substrat_m"], 2)} · Attika H {de(DACH["attika_h_m"])} / d {de(DACH["attika_dicke_m"])}', 13, 'middle')
    sec_lichte_hoehe(d, sec, an, tsg)
    # EG-Terrasse, Gelaende, Sockel (Textbloecke im freien Luftraum seitlich des Hauses)
    anS = 'start' if sgn > 0 else 'end'
    xS = X(umin) + (10 if sgn > 0 else -10)
    def block(x, z, lines, size=12):
        for k, t in enumerate(lines):
            d.text(x, Z(z) + 15 * k, t, size, anS, halo=True)
    block(xS, 2.0, ['Terrasse EG auf Gelände:', f'Belag {kote(TE["belag_ok_an_fassade_m"])} an der Fassade,', f'{kote(TE["belag_ok_rand_m"], 3)} am Rand (2 %),', f'Aufbau {de(TE["aufbau_m"] * 100, 0)} cm; Stufe 0,20', 'zur Terrassentür (offen)'])
    block(xS, 0.50, [f'Gelände {kote(G_FASS)} an der Fassade,', '2 % von der Fassade weg', f'({kote(sec.zg(umin), 3)} bei y = {de(umin)})'])
    d.line(xS + (30 if sgn > 0 else -30), Z(0.50) + 33, xS + (30 if sgn > 0 else -30), Z(sec.zg(umin + 0.6)), '#000', 0.8)
    d.circle(xS + (30 if sgn > 0 else -30), Z(sec.zg(umin + 0.6)), 2, '#000')
    dim_v(d, X(e0 - XPS_D - 0.30), [Z(zte_f(e0 - XPS_D - 0.30)), Z(0.0)], ['0,20'], 10.5)
    xN = X(e1 + 0.6) + (0 if sgn > 0 else 0)
    anN = 'start' if sgn > 0 else 'end'
    for k, t in enumerate(['Sockelzone −0,30 bis ±0,00,', f'Sockelabdichtung ≥ {kote(SOCK_MIN)}']):
        d.text(xN, Z(1.55) + 15 * k, t, 12, anN, halo=True)
    d.line(xN, Z(1.55) + 18, X(e1 + XPS_D / 2), Z(-0.15), '#000', 0.8); d.circle(X(e1 + XPS_D / 2), Z(-0.15), 2, '#000')
    for k, t in enumerate([f'Perimeter-XPS {de(XPS_D * 100, 0)} cm', f'bis {kote(BPL["xps_uk_m"])} (≥ 30 cm u. Gel.)']):
        d.text(xN, Z(0.85) + 15 * k, t, 12, anN, halo=True)
    d.line(xN, Z(0.85) + 18, X(e1 + XPS_D / 2), Z(-0.55), '#000', 0.8); d.circle(X(e1 + XPS_D / 2), Z(-0.55), 2, '#000')
    # Hoehenkoten links/rechts
    xl = Lm - 25
    xbld = X(bo['ub']) - 6 if sgn > 0 else X(e1) - 6
    level_marks(d, Z, lev_items(), xl, xbld if sgn > 0 else X(e1) - 6)
    schichten_callouts(d, Z, [(-0.36, f'WU-Stahlbetonplatte {de(BPL["bodenplatte_dicke_m"]*100, 0)} cm'),
                              (-0.63, f'XPS-Perimeterdämmung {de(BPL["xps_dicke_m"]*100, 0)} cm'),
                              (-0.75, f'Magerbeton {de(BPL["magerbeton_dicke_m"]*100, 0)} cm'),
                              (-0.90, f'Kies/Rollierung {de(BPL["kies_dicke_m"]*100, 0)} cm')], xl, (X(e0) if sgn > 0 else X(e1)) - 0.3 * S + 4, Z(OKRD['EG']) + 62)
    xr = max(X(umin), X(umax)) + (40 if sgn > 0 else 150)
    vchain_heights(d, Z, xr, max(X(umin), X(umax)) - 10)
    # lichte Hoehe unter Balkon / Terrasse
    xu = X(bo['ub'] + 0.7)
    uu = bo['ub'] + 0.7
    dim_v(d, xu, [Z(zte_f(uu)), Z(bo['zk'](uu) - BK['kragplatte_cm'] / 100)], [de(TE['lichte_hoehe_unter_balkon_m'])], 11)
    dim_chains(d, sec, Z(zbot), min(b['rect'][1] for b in BAL_OG), TER['rect'][1])
    scalebar(d, 40 + 0, Z(zbot) + 168, S)
    legend_lines(d, 40, Z(zbot) + 205, legend_basis())
    return d, sec, dict(Lm=Lm, T=T, xr=xr, zbot=zbot, ztop=ztop, S=S, H=H, W=W)


def section_AA():
    c = 4.3
    d, sec, info = section_ns('schnitt_AA', c, -1,
                              f'Schnitt A–A – Nord–Süd durch Wohnküche Whg 1 mit Terrasse/Balkon, Gelände und Sockel',
                              BASIS,
                              [(5.0, 'EG', {}), (-1.3, 'BAL', dict(shirt='#2e8b57', pants='#5b4a3a')),
                               (-1.2, 'TEG', dict(shirt='#e0a030', pants='#34495e', h=1.2))])
    return d.svg(), d.W, d.H



def detail_schwelle(d, x0, y0):
    """Detail Dachterrasse PH (v3): Schwelle, Entwaesserungsrinne, geneigte Rohdecke (1:20, Schnittebene x = 5,0)."""
    SD = PPM_D
    umin_d, umax_d = 0.95, 2.95
    zlo, zhi = 5.60, 6.62
    Wd, Hd = (umax_d - umin_d) * SD, (zhi - zlo) * SD
    sec = Sec(d, x0, y0 + zhi * SD, 'x', 5.0, +1, -1, umin_d, umax_d, SD)
    d.text(x0, y0 - 16, 'Detail Dachterrasse PH – Schwelle und Entwässerungsrinne (Rohdecke 2 % geneigt)', 15, 'start', 'bold')
    d.clip_begin(x0, y0, Wd, Hd)
    d.rect(x0, y0, Wd, Hd, '#fff')
    uw = sec.ext['PH'][0]
    sec.rohdecke_og1(umin_d - 0.1, umax_d + 0.1)
    tp = draw_terrasse_ph(sec)
    uP = tp['uP']
    z_w0 = zrd(uw)
    sec.box(uw, uw + AWT, z_w0, OKFF['PH'], '#000')
    sec.box(uw + AWT, umax_d + 0.1, OKRD['PH'], OKFF['PH'], '#d6d6d6', '#888', 0.8)
    sec.box(uw + AWT, umax_d + 0.1, OKFF['PH'] - 0.015, OKFF['PH'], '#c9a27a', '#7a5a3a', 0.6)
    um = uw + AWT / 2
    sec.box(um - 0.09, um + 0.09, OKFF['PH'], OKFF['PH'] + 0.07, '#333')
    sec.ln(um, OKFF['PH'] + 0.07, um, zhi, '#000', 3)
    sec.ln(um - 0.05, OKFF['PH'] + 0.07, um - 0.05, zhi, '#666', 1)
    sec.ln(umin_d, OKFF['PH'], umax_d, OKFF['PH'], '#c00000', 0.8, '6,4')
    sec.ln(umin_d, T_BELAG_OK, uw, T_BELAG_OK, '#0050a0', 0.8, '6,4')
    X, Z = sec.X, sec.Z
    d.text(X(umax_d) + 8, Z(OKRD['PH']) + 18, f'Rohdecke STB {de(T_D * 1000, 0)} mm · OK {kote(zrd(T_Y_TUER), 3)} (Tür)', 12, 'start', fill='#fff')
    d.text(X(umax_d) + 8, Z(OKFF['PH']) - 6, f'OKFF PH {kote(OKFF["PH"])}', 12, 'start', 'bold')
    d.text(X(umin_d) - 8, Z(T_BELAG_OK) - 6, f'Belag-OK / Rost-OK {kote(T_BELAG_OK, 3)}', 12, 'end', 'bold', fill='#0050a0')
    d.text(X(umin_d) - 8, Z(zuk(umin_d)) + 16, f'UK Rohdecke {kote(zuk(T_Y_TUER), 3)} (Tür) → {kote(zuk(0.0), 3)} (Südrand)', 12, 'end', fill='#fff')
    # Knick bei y = 2,2 (Rohdecke geneigt -> waagrecht) markieren
    d.line(X(T_Y_TUER), Z(zrd(T_Y_TUER)) - 4, X(T_Y_TUER), Z(zuk(T_Y_TUER)) + 4, '#c00000', 1.2, '4,3')
    d.clip_end()
    d.text(x0 + 4, y0 + Hd + 36, 'rot gestrichelt: Knick der Rohdecke bei y = 2,2 (Überzug unter PH-Südwand, Statiker)', 11, 'start', fill='#c00000')
    d.rect(x0, y0, Wd, Hd, 'none', '#000', 1.2)
    dim_v(d, x0 - 24, [Z(zrd(T_Y_TUER)), Z(T_BELAG_OK), Z(OKFF['PH'])], [f'{de((T_BELAG_OK - zrd(T_Y_TUER)) * 1000, 0)}', '32'], 11, x0)
    xr = x0 + Wd
    ub = 1.15
    zs = zrd(ub)
    zb = T_BELAG_OK - T_PLATTE
    rows = [((T_BELAG_OK + zb) / 2, f'Feinsteinzeugplatte {de(T_PLATTE * 1000, 0)} mm, eben'),
            ((zb + zs + T_UEBER) / 2, f'Stelzlager höhenverstellbar {de(T_STELZ * 1000, 0)} (Tür) bis {de(T_STELZ_S * 1000, 0)} mm (Südrand)'),
            (zs + T_DAMPF + T_PIR + T_ABD + T_MATTE / 2, f'Schutz-/Drainagematte {de(T_MATTE * 1000, 0)} mm'),
            (zs + T_DAMPF + T_PIR + T_ABD / 2, f'Abdichtung Bitumen 2-lagig {de(T_ABD * 1000, 0)} mm'),
            (zs + T_DAMPF + T_PIR / 2, f'Dämmung PIR {de(T_PIR * 1000, 0)} mm konstant (parallel zur Rohdecke)'),
            (zs + T_DAMPF / 2, f'Dampfsperre Bitumen {de(T_DAMPF * 1000, 0)} mm'),
            (zs - T_D / 2, f'Stahlbeton-Rohdecke {de(T_D * 1000, 0)} mm, 2 % nach Süden geneigt')]
    for k, (z, t) in enumerate(rows):
        ty = y0 + 20 + k * 21
        d.line(xr + 40, ty, X(ub), Z(z), '#000', 0.7)
        d.circle(X(ub), Z(z), 2, '#000')
        d.text(xr + 44, ty + 4, t, 12, 'start')
    callout(d, x0 + Wd - 16, y0 + 24, X(uP + RINNE_B / 2), Z(T_BELAG_OK) - 4, 'Gitterrost-Rinne ca. 10 cm', 'end', 12)
    callout(d, x0 + 110, y0 + 24, X(uw + AWT / 2), Z(OKFF['PH'] + 0.06), 'Schwelle Hebeschiebetür', 'end', 12)
    callout(d, X(uw) + 60, y0 + Hd - 12 - 70, X(uw), Z(OKFF['PH'] - 0.07), 'Abdichtung über Rinne zur Schwelle', 'start', 12)
    d.text(x0 + Wd / 2, y0 + Hd + 20, 'Maßstab 1:20 bei Ausdruck mit 127 dpi · Innen links (Nord), Terrasse rechts (Süd)'.replace('Innen links (Nord), Terrasse rechts (Süd)', 'Innen links (Nord), Terrasse rechts (Süd)'), 12, 'middle', fill='#333')
    return Wd, Hd


def section_CC():
    c = 5.0
    d, sec, info = section_ns('schnitt_CC', c, +1,
                              'Schnitt C–C – Nord–Süd durch die Dachterrasse des Penthouse (Rinne, Schwelle, geneigte Rohdecke)', BASIS,
                              [(-1.3, 'BAL', dict(shirt='#2e8b57', pants='#5b4a3a')),
                               (-1.2, 'TEG', dict(shirt='#e0a030', pants='#34495e', h=1.2)),
                               (4.6, 'EG', dict(shirt='#8e44ad', pants='#34495e'))], detail=True)
    x0 = info['xr'] + 235
    Wd, Hd = detail_schwelle(d, x0, 150)
    yn = 150 + Hd + 50
    legend_lines(d, x0, yn, [
        f'Terrasse PH v3 (raumliste.json / HOEHEN.md): Rohdecke STB 28 cm selbst 2 % nach Süden geneigt (2,2 m × 2 % = 44 mm), Dicke konstant: OK {kote(zrd(T_Y_TUER), 3)} (Tür, y = 2,2) → {kote(zrd(0.0), 3)} (Südrand), UK {kote(zuk(T_Y_TUER), 3)} → {kote(zuk(0.0), 3)}.',
        f'Aufbau über Rohdecke 128 mm (Dampfsperre 5 + PIR 110 konstant + Abdichtung 8 + Schutzmatte 5), Stelzlager {de(T_STELZ * 1000, 0)} mm an der Tür bis {de(T_STELZ_S * 1000, 0)} mm am Südrand, Belag eben {kote(T_BELAG_OK, 3)} = 3,2 cm unter OKFF PH. U = 0,187 W/m²K überall gleich (PIR λ 0,022, Annahme).',
        f'Lichte Höhe OG1 darunter {de(TPH["lichte_hoehe_og1_darunter_tuer_m"])} m (Tür) bis {de(TPH["lichte_hoehe_og1_darunter_suedrand_m"], 3)} m (Südrand, ≥ 2,55 m).',
        'Barrierefreie Schwelle (Absatz 3,2 cm): Abdichtungsanschluss an der Tür nur mit Entwässerungsrinne + Überdachung als Ausnahme (Abdichter bestätigt, „zu prüfen“; ÖNORM B 7220 / Flachdachrichtlinie). Statik: Knick der Rohdecke bei y = 2,2, Überzug/Unterzug unter der PH-Südwand (Statiker).'], 12, 520)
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
    top = TOP_LIFT
    ztop = top + 0.95
    zbot = BPL['liftgrube_uk_m'] - BPL['bodenplatte_dicke_m'] - 0.3 - 0.35
    oz = T + ztop * S
    w1 = (umax - umin) * S
    ox1 = Lm
    ox2 = ox1 + w1 + 320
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
    s1.gelaende(umin, umax, zbot)
    e0, e1 = s1.ext['EG']
    s1.bodenplatte()
    for g in GES: s1.storey(g)
    s1.slabs()
    s1.sockel()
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
    level_marks(d, Z, lev_items(), xl, X(e0) - 6)
    schichten_callouts(d, Z, [(-0.36, f'WU-Stahlbetonplatte {de(BPL["bodenplatte_dicke_m"]*100, 0)} cm'),
                              (-0.63, f'XPS-Perimeterdämmung {de(BPL["xps_dicke_m"]*100, 0)} cm'),
                              (-0.75, f'Magerbeton {de(BPL["magerbeton_dicke_m"]*100, 0)} cm'),
                              (-0.90, f'Kies/Rollierung {de(BPL["kies_dicke_m"]*100, 0)} cm')], xl, X(e0 - 0.2), Z(OKRD['EG']) + 62)
    xr = X(umax) + 40
    vchain_heights(d, Z, xr, X(umax) - 10)
    uk_sd = top - LIFT_DECKE_D
    dim_v(d, xr + 224, [Z(BPL['liftgrube_uk_m']), Z(OKFF['EG']), Z(OKFF['PH']), Z(uk_sd)],
          [f'Grube {de(-BPL["liftgrube_uk_m"])}', f'Fahrweg {de(OKFF["PH"])}', f'Überfahrt {de(uk_sd - OKFF["PH"])}'], 12, X(umax) - 10, True)
    d.text(xr + 224, T + 4, 'Aufzug', 13, 'middle', 'bold')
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
    s2.gelaende(u2a, u2b, zbot)
    s2.bodenplatte()
    for g in GES: s2.storey(g)
    s2.slabs(); s2.sockel(); s2.dach()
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
    s3.gelaende(u3a, u3b, zbot)
    s3.bodenplatte()
    for g in GES: s3.storey(g)
    s3.slabs(); s3.sockel(); s3.dach()
    stair_profile(s3)
    d.clip_end()
    d.rect(ox3, T - 2, w3, (ztop - zbot) * S + 4, 'none', '#999', 1, extra='stroke-dasharray="6,4"')
    sg = stair_geom('EG')
    dim_h(d, [s3.X(u) for u in (sg['room']['rect'][1], sg['y0'], sg['y_ls'], sg['room']['rect'][3])], Z(zbot) + 26,
          [de(sg['y0'] - sg['room']['rect'][1]), de(sg['y_ls'] - sg['y0']) + ' Lauf', de(PODEST_T)], Z(zbot))
    scalebar(d, 40, Z(zbot) + 170, S)
    k = legend_lines(d, 40, Z(zbot) + 208, legend_basis() + [
        'Hinweis Schnittführung: Technik/Aufzug (y 2,5–6,5) und Stiegenhaus (y 6,5–13,0) liegen im Grundriss hintereinander. Der Hauptschnitt B–B liegt daher durch Technik und Aufzug (Liftgrube, Überfahrt, Schachtkopf); das Stiegenhaus ist als Ausschnitt B1–B1 (y = 10,80) und als Längsschnitt B2–B2 durch den Treppenlauf dargestellt.',
        f'Annahmen: Liftgrube {kote(BPL["liftgrube_uk_m"])} (Grubenplatte 40 cm), Schachtkopf OK {kote(TOP_LIFT)} = {de(LIFT_KOPF)} m über OK Dachaufbau und {de(TOP_LIFT - DACH['ok_attika_m'])} m über Attika, Schachtdecke {de(LIFT_DECKE_D)} m, Überfahrt = UK Schachtdecke – OKFF PH; Treppe {STEIN_N} Steigungen je Lauf, Auftritt {de(STEIN_T * 100, 0)} cm, Podest {de(PODEST_T)} m, Laufplatte {de(LAUF_D * 100, 0)} cm (Hersteller/Statik offen).'], 12.5, W - 80)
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
    top = TOP_LIFT
    ztop, zbot = top + 0.9, -1.0
    W = Lm + (hmax - hmin) * S + 300
    H = T + (ztop - zbot) * S + 160 + 8 * 18 + 90
    hb0, hb1 = sorted((Hm(-hw), Hm((XMAX if face in 'SN' else YMAX) + hw)))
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

    def P(pts, fill='#fff', stroke='#000', sw=1.4):
        d.poly([(X(h), Z(z)) for h, z in pts], fill, stroke, sw)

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
    gpts = [(hmin, zbot), (hmin, gz_h(hmin, hb0, hb1)), (hb0, G_FASS), (hb1, G_FASS), (hmax, gz_h(hmax, hb0, hb1)), (hmax, zbot)]
    P(gpts, 'url(#erd)', 'none', 0)
    # --- Hintergrund: Liftkopf, Garage/Nebengebaeude
    ly = (LIFT['rect'][0] - KW_T / 2, LIFT['rect'][2] + KW_T / 2) if face in 'SN' else (LIFT['rect'][1] - KW_T / 2, LIFT['rect'][3] + KW_T / 2)
    a, b = iv(*ly)
    R(a, b, DACH['okrd_dach_m'], top, '#fff', '#000', 1.8)
    d.text(X((a + b) / 2), Z(top) - 6, f'Aufzugsschachtkopf OK {kote(top)} (Annahme)', 11, 'middle', fill='#333')
    d.line(X(a) - 6, Z(DACH['ok_attika_m']), X(a) - 6 - 0, Z(top), '#c00000', 1.2)
    d.text(X(a) - 10, (Z(DACH['ok_attika_m']) + Z(top)) / 2 + 4, f'{de(top - DACH["ok_attika_m"])} über Attika', 10.5, 'end', fill='#c00000')
    def nebenbau():
        if face in 'SN':
            gh0, gh1 = iv(garx[0], garx[1])
            R(gh0, gh1, G_FASS, E_BELAG, '#d6d6d6', '#000', 1.2)          # Vorplatz/Sockel unter der Garage (Annahme)
            R(gh0, gh1, E_BELAG, GAR_H, '#fff', '#000', 1.8)
            R(gh0, gh1, GAR_H - 0.14, GAR_H, '#eee', '#000', 1.0)
            if face == 'N':
                wtor, htor = GAR_TOR
                plw = (garx[1] - garx[0]) / 2
                for k in range(2):
                    xc = garx[0] + plw * (k + 0.5)
                    h0_, h1_ = iv(xc - wtor / 2, xc + wtor / 2)
                    R(h0_, h1_, E_BELAG, htor, '#f4f4f4', '#000', 1.5)
                    for zz in [E_BELAG + i * (htor - E_BELAG) / 6 for i in range(1, 6)]:
                        d.line(X(h0_), Z(zz), X(h1_), Z(zz), '#999', 0.7)
                    R(h0_ - 0.1, h1_ + 0.1, E_BELAG - 0.05, E_BELAG, '#444', '#000', 1.0)     # Rinne vor dem Tor
                d.text(X((gh0 + gh1) / 2), Z(GAR_H) - 6, 'Garage (2 Stellplätze), Tore Nordseite', 12, 'middle')
                d.text(X((gh0 + gh1) / 2), Z(G_FASS) + 13, f'Vorplatz/Schwelle {kote(E_BELAG)} mit Rinne, ≤ 5 % von der Garage weg (Annahme)', 11, 'middle', fill='#222')
            else:
                d.text(X((gh0 + gh1) / 2), Z(GAR_H / 2), 'Müll-/Fahrradraum', 12, 'middle', fill='#333')
                d.text(X((gh0 + gh1) / 2), Z(GAR_H) - 6, f'Garage / Müll-/Fahrradraum, OK Dach {kote(GAR_H)} (Annahme)', 12, 'middle')
        else:
            for rr, nm in ((MUE, 'Müll-/Fahrrad'), (GAR, 'Garage')):
                h0_, h1_ = iv(rr[1], rr[3])
                R(h0_, h1_, G_FASS, E_BELAG, '#d6d6d6', '#000', 1.2)
                R(h0_, h1_, E_BELAG, GAR_H, '#fff', '#000', 1.8)
                R(h0_, h1_, GAR_H - 0.14, GAR_H, '#eee', '#000', 1.0)
                if face == 'O':
                    d.text(X((h0_ + h1_) / 2), Z(GAR_H / 2), nm, 12, 'middle', fill='#333')
            if face == 'O':
                d.text(X(Hm(0.5)), Z(GAR_H) - 6, f'Garage / Müll-/Fahrradraum, OK Dach {kote(GAR_H)} (Annahme)', 12, 'middle')
    if face != 'O': nebenbau()
    # --- Baukoerper (Gelaende -0,30 an der Fassade, Sockelzone bis +-0,00)
    full = iv(-hw, (XMAX if face in 'SN' else YMAX) + hw)
    ph = full if face in 'SN' else iv(TER['rect'][3] - hw, YMAX + hw)
    R(ph[0], ph[1], OKRD['PH'], DACH['okrd_dach_m'], '#fff', '#000', 2)
    R(ph[0], ph[1], DACH['okrd_dach_m'], DACH['ok_attika_m'], '#fff', '#000', 2)
    d.line(X(ph[0]), Z(DACH['okrd_dach_m']), X(ph[1]), Z(DACH['okrd_dach_m']), '#000', 1)
    if face == 'S':
        R(full[0], full[1], G_FASS, zrd(-hw), '#fff', '#000', 2)           # Rohdeckenkante Terrasse geneigt: 5,952 am Suedrand
    elif face == 'N':
        R(full[0], full[1], G_FASS, OKRD['PH'], '#fff', '#000', 2)
    else:                                                                  # Seitenansicht: Kante der geneigten Rohdecke
        P([(Hm(-hw), G_FASS), (Hm(YMAX + hw), G_FASS), (Hm(YMAX + hw), OKRD['PH']), (Hm(T_Y_TUER), OKRD['PH']), (Hm(-hw), zrd(-hw))], '#fff', '#000', 2)
    # Sockelzone Gelaende -0,30 bis +-0,00 (Abdichtung/Sockelprofil >= +-0,00)
    R(full[0], full[1], G_FASS, SOCK_MIN, '#bdbdbd', '#000', 1.4)
    d.text(X((full[0] + full[1]) / 2), Z(G_FASS) - 4, f'Sockelzone {kote(G_FASS)} bis {kote(SOCK_MIN)} (Spritzwasser, Sockelabdichtung ≥ {kote(SOCK_MIN)})', 10.5, 'middle', fill='#111')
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
            pw = 1.4
            R(h0 - pw, h1 + pw, G_FASS, E_BELAG, '#d6d6d6', '#000', 1.2)      # Eingangspodest/Rampe, Belag-OK -0,02
            R(h0, h1, E_BELAG, TUER_H, '#d8d8d8', '#000', 2)
            R(h0, h1, E_BELAG - 0.05, E_BELAG, '#444', '#000', 1.0)           # Rinne vor der Haustuer
            d.line(X(h1) - 8, Z(1.0), X(h1) - 8, Z(1.3), '#000', 2.5)
            d.text(X((h0 + h1) / 2), Z(TUER_H) - 5, 'Haustür', 11, 'middle')
            d.text(X((h0 + h1) / 2), Z(G_FASS) + 13, f'Eingang barrierefrei, Belag {kote(E_BELAG)} + Rinne · Fußweg ≤ 5 % bis Gelände {kote(G_FASS)}', 11, 'middle', fill='#222')
    # Dachterrasse PH (v3): Rohdecke 2 % geneigt, PIR konstant, Belag eben auf Stelzlagern; Gelaender
    gh = BAL_OG[0]['gelaender_m']
    zbl = T_BELAG_OK - T_PLATTE
    if face == 'S':
        t0, t1 = iv(-hw, XMAX + hw)
        R(t0, t1, zrd(-hw), zrd(-hw) + T_UEBER, '#f4f4f4', '#000', 1.2)            # Aufbau am Suedrand (PIR, Abdichtung)
        R(t0, t1, zrd(-hw) + T_UEBER, zbl, '#e0e0e0', '#555', 0.8)                 # Stelzlager-Zone offen
        for k in range(1, int((t1 - t0) / 0.6)):
            d.line(X(t0 + 0.6 * k), Z(zrd(-hw) + T_UEBER), X(t0 + 0.6 * k), Z(zbl), '#666', 1.4)
        R(t0, t1, zbl, T_BELAG_OK, '#555', '#000', 1.0)
        railing(t0, t1, T_BELAG_OK, gh)
    elif face in 'OW':
        y0t, y1t = -hw, TER['rect'][3] - hw
        zu = lambda y: zrd(y)
        P([(Hm(y0t), zu(y0t) + T_UEBER), (Hm(y1t), zu(y1t) + T_UEBER), (Hm(y1t), zu(y1t)), (Hm(y0t), zu(y0t))], '#f4f4f4', '#000', 1.2)
        P([(Hm(y0t), zbl), (Hm(y1t), zbl), (Hm(y1t), zu(y1t) + T_UEBER), (Hm(y0t), zu(y0t) + T_UEBER)], '#e0e0e0', '#555', 0.8)
        P([(Hm(y0t), T_BELAG_OK), (Hm(y1t), T_BELAG_OK), (Hm(y1t), zbl), (Hm(y0t), zbl)], '#555', '#000', 1.0)
        railing(*iv(y0t, y1t), T_BELAG_OK, gh)
    # Balkone OG1 / Terrassen EG
    for blist in (BAL_OG, BAL_EG):
        for b in blist:
            if face == 'S':
                h0, h1 = iv(b['rect'][0] - (hw if b['rect'][0] == 0 else 0), b['rect'][2] + (hw if abs(b['rect'][2] - XMAX) < 1e-6 else 0))
                if 'kragplatte_ok_m' in b:
                    t = b['kragplatte_cm'] / 100.0
                    sl = b['aufbau_schichten_mm']
                    zr = b['kragplatte_ok_rand_m']
                    zb2 = b['belag_ok_m'] - sl['belag'] / 1000.0
                    R(h0, h1, zr - t, zr, '#fff', '#000', 2)
                    R(h0, h1, zr, zr + sl['abdichtung_schutzlage'] / 1000.0, '#8a8a8a', '#000', 1.0)
                    R(h0, h1, zr + sl['abdichtung_schutzlage'] / 1000.0, zb2, '#e0e0e0', '#555', 0.8)
                    for k in range(1, int((h1 - h0) / 0.6)):
                        d.line(X(h0 + 0.6 * k), Z(zr + 0.02), X(h0 + 0.6 * k), Z(zb2), '#666', 1.4)
                    R(h0, h1, zb2, b['belag_ok_m'], '#555', '#000', 1.0)
                    railing(h0, h1, b['belag_ok_m'], b['gelaender_m'])
                else:
                    zr = b['belag_ok_rand_m']
                    R(h0, h1, zr - TE['aufbau_m'], zr, '#bdbdbd', '#000', 1.2)
                    d.line(X(h0), Z(b['belag_ok_m']), X(h1), Z(b['belag_ok_m']), '#555', 0.8, '5,3')
            elif face in 'OW':
                edge = XMAX if face == 'O' else 0
                if abs((b['rect'][2] if face == 'O' else b['rect'][0]) - edge) > 1e-6: continue
                ya, yb = b['rect'][1], -hw
                if 'kragplatte_ok_m' in b:
                    t = b['kragplatte_cm'] / 100.0
                    sl = b['aufbau_schichten_mm']
                    zk = lambda y: b['kragplatte_ok_m'] + BK_G * y
                    ab, bl = sl['abdichtung_schutzlage'] / 1000.0, sl['belag'] / 1000.0
                    P([(Hm(ya), zk(ya) - t), (Hm(yb), zk(yb) - t), (Hm(yb), zk(yb)), (Hm(ya), zk(ya))], '#fff', '#000', 2)
                    P([(Hm(ya), zk(ya)), (Hm(yb), zk(yb)), (Hm(yb), zk(yb) + ab), (Hm(ya), zk(ya) + ab)], '#8a8a8a', '#000', 1.0)
                    P([(Hm(ya), zk(ya) + ab), (Hm(yb), zk(yb) + ab), (Hm(yb), b['belag_ok_m'] - bl), (Hm(ya), b['belag_ok_m'] - bl)], '#e0e0e0', '#555', 0.8)
                    P([(Hm(ya), b['belag_ok_m'] - bl), (Hm(yb), b['belag_ok_m'] - bl), (Hm(yb), b['belag_ok_m']), (Hm(ya), b['belag_ok_m'])], '#555', '#000', 1.0)
                    railing(*iv(ya, yb), b['belag_ok_m'], b['gelaender_m'])
                else:
                    P([(Hm(ya), zte(ya) - TE['aufbau_m']), (Hm(yb), zte(yb) - TE['aufbau_m']), (Hm(yb), zte(yb)), (Hm(ya), zte(ya))], '#bdbdbd', '#000', 1.2)
    if face == 'O': nebenbau()
    # Personen
    if face == 'S':
        person(Hm(6.0), BK['belag_ok_m'], shirt='#2e8b57', pants='#5b4a3a')
        person(Hm(20.5), zte(-1.1), shirt='#e0a030', pants='#34495e')
        person(Hm(9.0), T_BELAG_OK, shirt='#3b78c4', pants='#2c3e50')
    if face == 'N':
        person(Hm(14.3) + 0.9, E_BELAG, shirt='#8e44ad', pants='#34495e')
    # Gelaendelinie: -0,30 an der Fassade, 2 % von der Fassade weg
    d.poly([(X(h), Z(z)) for h, z in gpts[1:-1]], 'none', '#000', 2.4, False)
    if face in 'OW':
        d.text(X(hmin) + 8, Z(gz_h(hmin, hb0, hb1)) + 16, f'Gelände {kote(G_FASS)} an der Fassade, 2 % von der Fassade weg (Annahme)', 11, 'start', fill='#222')
    # Hoehenkoten, Ketten
    level_marks(d, Z, [i for i in lev_items() if not i[1].startswith('OKRD Boden')], 275, X(Hm(-hw)) - 8 if face in 'SN' else X(min(iv(-hw, -hw)[0], hmin + 1.6)) - 8)
    xr = X(hmax) + 40
    n2 = [OKFF['EG'], OKFF['OG1'], OKFF['PH'], DACH['okrd_dach_m']]
    dim_v(d, xr, [Z(z) for z in n2], [de(n2[i + 1] - n2[i]) for i in range(3)], 12, X(hmax) - 10)
    for k, (zz, lab) in enumerate(((DACH['ok_substrat_m'], f'Gebäudehöhe {de(H_GEB)} (über Gelände {de(H_GEB - G_FASS)})'),
                                    (DACH['ok_attika_m'], f'mit Attika {de(H_GEB_A)} ({de(H_GEB_A - G_FASS)})'),
                                    (TOP_LIFT, f'mit Schachtkopf {de(TOP_LIFT)} ({de(TOP_LIFT - G_FASS)})'))):
        dim_v(d, xr + 44 * (k + 1), [Z(0), Z(zz)], [lab], 12, X(hmax) - 10, True)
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
             f'Gelände {kote(G_FASS)} an der Fassade (Spritzwasserzone 30 cm), 2 % Gefälle von der Fassade weg (Annahme, max. 5 %); Sockelzone {kote(G_FASS)} bis {kote(SOCK_MIN)}, Sockelabdichtung/WDVS-Sockelprofil ≥ {kote(SOCK_MIN)}. Höhen bezogen auf OKFF EG ±0,00, in Klammern über Gelände an der Fassade (Bebauungsplan prüfen).',
             f'Eingänge Haustür Nord und Garage barrierefrei auf Schwellenniveau: Belag-OK außen {kote(E_BELAG)} (Annahme) mit Rinne, Fußweg/Vorplatz ≤ 5 % bis Gelände {kote(G_FASS)}; Höhenlage Garage zu klären. EG-Terrassen Belag {kote(TE["belag_ok_an_fassade_m"])} (Rand {kote(TE["belag_ok_rand_m"], 3)}), Stufe 0,20 zur Terrassentür offen.',
             f'Balkone OG1: Kragplatte STB {de(BK["kragplatte_cm"] / 100)} m, 2 % geneigt (OK {kote(BK["kragplatte_ok_m"], 3)} → {kote(BK["kragplatte_ok_rand_m"], 3)}), Belag eben {kote(BK["belag_ok_m"])} auf Stelzlagern (Rand offen, Annahme), Isokorb K (Annahme), Geländer {de(BK["gelaender_m"])} m. Dachterrasse PH: Rohdecke 2 % nach Süden geneigt ({kote(zrd(T_Y_TUER), 3)} → {kote(zrd(0.0), 3)}), Belag eben {kote(T_BELAG_OK, 3)}, Geländer {de(BK["gelaender_m"])} m.',
             f'Nebengebäude (Garage {de(GAR[2] - GAR[0])} × {de(GAR[3] - GAR[1])} m, Müll-/Fahrradraum) nach raumliste.json (haus-lokal); Höhe {de(GAR_H)} m, Tore {de(GAR_TOR[0])} × {de(GAR_TOR[1])} m = Annahmen. Aufzugsschachtkopf OK {kote(TOP_LIFT)} ({de(LIFT_KOPF)} m über Dachaufbau, {de(TOP_LIFT - DACH["ok_attika_m"])} m über Attika) = Annahme.']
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
