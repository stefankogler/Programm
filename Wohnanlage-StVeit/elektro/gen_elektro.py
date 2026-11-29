#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Elektro-Grundplanung (ENTWURF, vom Elektroplaner zu prüfen) - v3 (Planungsstand raumliste v3).

Liest ausschliesslich ../entwurf_final/raumliste.json (Raeume, Türen, Fenster, Möbel, Hoehen,
Nebengebäude) und ../lageplan/lageplan.json und platziert Symbole regelbasiert.
Ausgabe: elektro_EG|OG1|PH.svg, elektro_Lageplan.svg, elektro.json, elektro.md (Zahlenteil wird
mit dem handgeschriebenen Konzepttext aus elektro_text.md zusammengesetzt - hier generiert).
PNG: node render.js
"""
import json, math, os, sys
from collections import OrderedDict, defaultdict, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RL = json.load(open(os.path.join(HERE, '..', 'entwurf_final', 'raumliste.json'), encoding='utf-8'))
LPJ = json.load(open(os.path.join(HERE, '..', 'lageplan', 'lageplan.json'), encoding='utf-8'))
EPS = 1e-6
SIDE_N = {'S': (0, 1), 'N': (0, -1), 'W': (1, 0), 'E': (-1, 0)}
WSIDE = {'Nord': 'N', 'Süd': 'S', 'Ost': 'E', 'West': 'W'}
FLOORS = ['EG', 'OG1', 'PH']
BW, BD, PHS = 26.0, 13.0, 2.2
OFFX, OFFY = LPJ['nebengebaeude']['haus']['lokal_offset']
# v3: Belag-OK der Außenzonen (Bezug OKFF EG = 0), für absolute Montagehöhen der Außensymbole (Außenmontage = Höhe über Belag)
BELAG_OK = {'B-EG-1': -0.20, 'B-EG-2': -0.20, 'B-OG1-1': 3.07, 'B-OG1-2': 3.07, 'B-PH-01': 6.168, 'A-HT': -0.02, 'A-GT': -0.02, 'A-MT': -0.02}
fm = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')

# ------------------------------------------------------------------ Symbolkatalog
K = OrderedDict()
def kd(code, name, kat, color, shape, label, kw, h):
    K[code] = dict(name=name, kat=kat, color=color, shape=shape, label=label, kw=kw, h=h)
OR, BL, GR, RD, TL, BK, GY = '#d98e00', '#1f5fbf', '#2a8a3a', '#c0392b', '#0e8a8a', '#111111', '#5d6d7e'
kd('L',  'Lichtauslass Decke', 'Beleuchtung', OR, 'lamp', '', 0.015, 'Decke')
kd('LP', 'Pendel-/Hängeleuchte (Auslass)', 'Beleuchtung', OR, 'lampP', '', 0.02, 'Decke')
kd('LW', 'Wandauslass (Spiegel-/Arbeitsplatten-/Wandleuchte)', 'Beleuchtung', OR, 'lampW', '', 0.015, '1,90 / Arbeitsplatte 0,50')
kd('LA', 'Außenleuchte Fassade/Terrasse/Balkon', 'Beleuchtung', '#b86e00', 'lampA', '', 0.02, '2,20')
kd('LM', 'Mast-/Pollerleuchte Außenanlage', 'Beleuchtung', '#b86e00', 'lampM', '', 0.03, 'Poller 0,8 / Mast 3,5')
kd('LN', 'Sicherheitsleuchte (Erfordernis zu prüfen)', 'Beleuchtung', '#a0522d', 'lampN', 'N', 0.005, 'Decke')
kd('S',  'Schalter/Taster (Aus/Wechsel/Serie)', 'Schalten', BL, 'rect', 'S', 0.0, '1,05')
kd('BM', 'Bewegungs-/Präsenzmelder', 'Schalten', '#c2185b', 'circ', 'BM', 0.002, 'Decke')
kd('ST', 'Steckdose (Schuko, Stelle 1-3fach)', 'Steckdosen', GR, 'sock', '', 0.30, '0,30 (Bad 1,10)')
kd('SK', 'Steckdose Arbeitsplatte Küche', 'Steckdosen', GR, 'sockK', 'K', 0.60, '1,10')
kd('SI', 'Steckdose Kücheninsel (Insel/Bodendose)', 'Steckdosen', GR, 'sockK', 'I', 0.30, 'Insel')
kd('SA', 'Außensteckdose Terrasse/Balkon/Carport (spritzwassergeschuetzt)', 'Steckdosen', GR, 'sockK', 'A', 0.30, '0,50')
kd('SF', 'Ladesteckdose E-Bike (Fahrradraum)', 'Steckdosen', GR, 'sockK', 'F', 0.30, '1,00')
kd('H',  'Herdanschluss (Kraft 3~)', 'Geräte', RD, 'sq', 'H', 9.0, '0,30')
kd('GSP', 'Geschirrspüler-Anschluss', 'Geräte', RD, 'sq', 'GP', 2.0, '0,30')
kd('WM', 'Waschmaschinen-Anschluss', 'Geräte', RD, 'sq', 'WM', 2.2, '1,10')
kd('TR', 'Trockner-Anschluss', 'Geräte', RD, 'sq', 'TR', 1.0, '1,10')
kd('KS', 'Kühlschrank-Anschluss', 'Geräte', RD, 'sq', 'KS', 0.15, '0,30')
kd('DA', 'Dunstabzug-Anschluss', 'Geräte', RD, 'sq', 'DA', 0.15, '2,00')
kd('LF', 'Ventilator-/Lüftungsanschluss', 'Geräte', '#3a7ca5', 'sq', 'LF', 0.03, 'Decke/Wand')
kd('RT', 'Raumthermostat Fußbodenheizung', 'Geräte', '#8e44ad', 'circ', 'RT', 0.005, '1,50')
kd('D',  'Datendose (Cat.-Verkabelung)', 'Kommunikation', TL, 'tri', 'D', 0.01, '0,30')
kd('TV', 'TV/SAT-Dose', 'Kommunikation', TL, 'tri', 'TV', 0.01, '0,30')
kd('MV', 'Multimedia-/Medienverteiler Wohnung', 'Kommunikation', TL, 'box', 'MV', 0.05, '1,50')
kd('GS', 'Gegensprechstelle (Video) innen', 'Kommunikation', '#7b3fa0', 'sq', 'GS', 0.01, '1,50')
kd('TOE', 'Türöffner-Taster Wohnungseingang', 'Kommunikation', '#7b3fa0', 'sq', 'TÖ', 0.0, '1,50')
kd('KL', 'Klingeltaster Wohnungstür (Stiegenhaus)', 'Kommunikation', '#7b3fa0', 'circ', 'K', 0.0, '1,50')
kd('GA', 'Außensprechstelle/Klingeltableau Haustür', 'Kommunikation', '#7b3fa0', 'sq', 'GA', 0.02, '1,50')
kd('EOE', 'Elektr. Türöffner Haustür (Türbeschlag)', 'Kommunikation', '#7b3fa0', 'sq', 'EÖ', 0.02, 'Türrahmen')
kd('RM', 'Rauchmelder (vernetzt, Annahme)', 'Sicherheit', '#d01010', 'circ', 'R', 0.0, 'Decke')
kd('UV', 'Wohnungsverteiler (UV)', 'Verteiler', BK, 'box', 'UV', 0.0, '1,50')
kd('ZV', 'Zählerverteiler (5 Whg + Allgemein + WP/Lift/Reserve)', 'Verteiler', BK, 'box', 'ZV', 0.0, '1,50')
kd('HV', 'Hauptverteiler Allgemeinstrom', 'Verteiler', BK, 'box', 'HV', 0.0, '1,50')
kd('HAK', 'Hausanschlusskasten', 'Verteiler', BK, 'box', 'HAK', 0.0, '1,50')
kd('SL', 'Steigleitung/Abzweigkasten im Schacht', 'Verteiler', BK, 'box', 'SL', 0.0, '1,50')
kd('DV', 'Datenverteiler/Glasfaser-Hausübergabe', 'Verteiler', TL, 'box', 'DV', 0.05, '1,50')
kd('UVN', 'Unterverteiler Nebengebäude (Garage/Carport/Außen)', 'Verteiler', BK, 'box', 'UVN', 0.0, '1,50')
kd('LV', 'Verteiler Ladeinfrastruktur (Lastmanagement)', 'Verteiler', BK, 'box', 'LV', 0.0, '1,50')
kd('WR', 'PV-Wechselrichter/Speicher (Platzhalter)', 'Verteiler', BK, 'box', 'WR', 0.0, '1,50')
kd('WP', 'Wärmepumpe Inneneinheit (el. Anschluss)', 'Technik', GY, 'floor', 'WP', 8.0, 'Boden')
kd('PU', 'Pufferspeicher (Heizstab/Pumpe, Annahme)', 'Technik', GY, 'floorR', 'PU', 3.0, 'Boden')
kd('LI', 'Lift-Anschluss (Antrieb/Steuerung bzw. Grube)', 'Technik', GY, 'box', 'LI', 7.5, 'Hersteller')
kd('GT', 'Garagentorantrieb (Sektionaltor)', 'Technik', GY, 'sq', 'GT', 0.5, 'Decke')
kd('EV', 'E-Ladeinfrastruktur: Leerrohr-Ende je Stellplatz', 'Technik', '#00897b', 'ev', 'EV', 11.0, '1,20')
kd('PVL', 'PV-DC-Leerrohr Dachdurchfuehrung', 'Technik', '#e6a800', 'box', 'PV', 0.0, 'Schacht')
kd('HE', 'Hauseinführung Mehrspartenhaus (Bodenplatte)', 'Technik', BK, 'sq', 'HE', 0.0, 'unter BP')
kd('NAP', 'Netzanschlusspunkt (Annahme, Ostgrenze)', 'Technik', BK, 'sq', 'NA', 0.0, 'Grenze')
CEIL = {'L', 'LP', 'RM', 'BM', 'LN', 'LF', 'GT'}
# Kinds mit zulaessiger Möbel-Überdeckung (Anschluss gehoert zum Möbel)
FURN_OK = {'SK', 'SI', 'H', 'GSP', 'WM', 'TR', 'KS', 'DA', 'LW', 'LI', 'PU', 'WP', 'ZV', 'HV', 'HAK', 'WR', 'DV'}

# ------------------------------------------------------------------ Geometrie
class Room:
    pass

def build_floor(fl):
    G = RL[fl]
    walls = G['waende']
    def wall_t(orient, coord, a, b):
        t = 0
        for w in walls:
            (x0, y0), (x1, y1) = w['linienzug']
            if orient == 'h' and abs(y0 - coord) < EPS and abs(y1 - coord) < EPS: lo, hi = sorted((x0, x1))
            elif orient == 'v' and abs(x0 - coord) < EPS and abs(x1 - coord) < EPS: lo, hi = sorted((y0, y1))
            else: continue
            if min(hi, b) - max(lo, a) > 0.05: t = max(t, w['dicke_cm'] / 100)
        return t or 0.115
    rooms = OrderedDict()
    for r in G['raeume']:
        R = Room(); R.fl = fl; R.id = r['id']; R.name = r['name']; R.whg = r['wohnung']; R.typ = r['typ']
        R.nutz = r['nutzung']; R.rect = tuple(r['rect']); R.A = r['flaeche_m2']
        x0, y0, x1, y1 = R.rect
        R.t = {'S': wall_t('h', y0, x0, x1), 'N': wall_t('h', y1, x0, x1), 'W': wall_t('v', x0, y0, y1), 'E': wall_t('v', x1, y0, y1)}
        R.ri = (x0 + R.t['W'] / 2, y0 + R.t['S'] / 2, x1 - R.t['E'] / 2, y1 - R.t['N'] / 2)
        R.furn = []; R.doors = []; R.wins = []; R.passages = []; R.inner = []
        R.cx, R.cy = (R.ri[0] + R.ri[2]) / 2, (R.ri[1] + R.ri[3]) / 2
        R.role = None
        rooms[R.id] = R
    for m in G['moebel']:
        rooms[m['raum']].furn.append(dict(art=m['art'], rect=tuple(m['rect'])))
    for f in G['fenster']:
        rooms[f['raum']].wins.append(dict(id=f['id'], side=WSIDE[f['wand']], lo=f['position_von'], hi=f['position_bis'], art=f['art'], sill=f['bruestung_m']))
    for t in G['tueren']:
        orient = 'h' if t['wand_richtung'].startswith('x') else 'v'
        c = t['wand_koordinate']; mid = t['position_mitte'][0 if orient == 'h' else 1]; w = t['breite_m']
        lo, hi = mid - w / 2, mid + w / 2
        auf = t['aufschlag']
        hinge_lo = ('kleiner' in auf['angel']) if auf else None
        if len(set(t['verbindung'])) == 1:
            # v3: Durchgang innerhalb eines Raumes (Wandscheibe PH x=5,5): kein Türsymbol, Durchgang wird als Lücke der Innenwand geführt
            rooms[t['verbindung'][0]].passages.append(dict(id=t['id'], orient=orient, c=c, lo=lo, hi=hi))
            continue
        for rid in t['verbindung']:
            if rid == 'AUSSEN': continue
            R = rooms[rid]; x0, y0, x1, y1 = R.rect; side = None
            if orient == 'h':
                if abs(y0 - c) < EPS and x0 - EPS <= mid <= x1 + EPS: side = 'S'
                elif abs(y1 - c) < EPS and x0 - EPS <= mid <= x1 + EPS: side = 'N'
            else:
                if abs(x0 - c) < EPS and y0 - EPS <= mid <= y1 + EPS: side = 'W'
                elif abs(x1 - c) < EPS and y0 - EPS <= mid <= y1 + EPS: side = 'E'
            assert side, (t['id'], rid)
            d = dict(id=t['id'], art=t['art'], side=side, orient=orient, c=c, lo=lo, hi=hi, w=w, mid=mid,
                     partner=[x for x in t['verbindung'] if x != rid][0],
                     swing=bool(auf and auf['schwenkt_in_raum'] == rid), hinge_lo=hinge_lo, room=rid)
            if hinge_lo is not None:
                d['hinge'] = lo if hinge_lo else hi; d['latch'] = hi if hinge_lo else lo
            else:
                d['hinge'] = lo; d['latch'] = hi
            R.doors.append(d)
    # v3: Innenwände, die im Rauminneren enden (Wandscheibe), als Hindernis (Lücken = Durchgänge)
    for R in rooms.values():
        x0, y0, x1, y1 = R.rect
        for w in walls:
            (a, b), (c_, d_) = w['linienzug']; th = w['dicke_cm'] / 100
            if abs(a - c_) < EPS and x0 + 0.05 < a < x1 - 0.05:
                lo, hi = sorted((b, d_)); lo, hi = max(lo, y0), min(hi, y1)
                if hi - lo < 0.3 or (lo <= y0 + EPS and hi >= y1 - EPS): continue
                segs = [(lo, hi)]
                for p in R.passages:
                    if p['orient'] == 'v' and abs(p['c'] - a) < EPS:
                        segs = [q for s0, s1 in segs for q in ((s0, min(s1, p['lo'])), (max(s0, p['hi']), s1)) if q[1] - q[0] > 0.02]
                for s0, s1 in segs: R.inner.append((a - th / 2, s0, a + th / 2, s1))
            elif abs(b - d_) < EPS and y0 + 0.05 < b < y1 - 0.05:
                lo, hi = sorted((a, c_)); lo, hi = max(lo, x0), min(hi, x1)
                if hi - lo < 0.3 or (lo <= x0 + EPS and hi >= x1 - EPS): continue
                R.inner.append((lo, b - th / 2, hi, b + th / 2))
    for R in rooms.values():
        if R.id.startswith('K:') and R.nutz == 'Stiegenhaus':
            R.furn.append(dict(art='Treppe', rect=(11.15, 9.4, 13.55, R.rect[3])))
    return rooms

def sector(d, P, m):
    """P im Schwenkbereich (Viertelkreis) der Tür d (nur fuer Türen, die in den Raum d['room'] aufschlagen)?"""
    if not d['swing']: return False
    n = SIDE_N[d['side']]
    if d['orient'] == 'h':
        H = (d['hinge'], d['c']); u = (1 if d['hinge_lo'] else -1, 0)
    else:
        H = (d['c'], d['hinge']); u = (0, 1 if d['hinge_lo'] else -1)
    dx, dy = P[0] - H[0], P[1] - H[1]
    a = dx * u[0] + dy * u[1]; b = dx * n[0] + dy * n[1]
    return a >= -m and b >= -m and math.hypot(a, b) <= d['w'] + m

def in_rect(P, r, m=0.0):
    return r[0] - m <= P[0] <= r[2] + m and r[1] - m <= P[1] <= r[3] + m

def face_pt(R, side, s):
    x0, y0, x1, y1 = R.ri
    return {'S': (s, y0), 'N': (s, y1), 'W': (x0, s), 'E': (x1, s)}[side]

CC, OFF, STEP = 0.20, 0.15, 0.05

class Plan:
    def __init__(self, fl):
        self.fl = fl; self.rooms = build_floor(fl) if fl in RL else OrderedDict(); self.syms = []; self.warn = []
        self.cache = {}
        self.cnt = 0

    # ---- Kandidaten (statisch)
    def blocked(self, R, side, s, face, pos, mw, allow):
        for d in R.doors:
            if d['side'] == side and d['lo'] - 0.12 <= s <= d['hi'] + 0.12: return True
            if sector(d, pos, 0.12) or sector(d, face, 0.12): return True
        for w in R.wins:
            if w['side'] == side and w['lo'] - mw <= s <= w['hi'] + mw: return True
        for ir in R.inner:
            if in_rect(pos, ir, 0.17) or in_rect(face, ir, 0.17): return True
        for f in R.furn:
            if f['art'] in allow: continue
            fx0, fy0, fx1, fy1 = f['rect']
            if in_rect(pos, f['rect'], 0.03): return True
            if side == 'S' and fy0 <= face[1] + 0.08 and fy1 > face[1] + 0.01 and fx0 - 0.15 <= s <= fx1 + 0.15: return True
            if side == 'N' and fy1 >= face[1] - 0.08 and fy0 < face[1] - 0.01 and fx0 - 0.15 <= s <= fx1 + 0.15: return True
            if side == 'W' and fx0 <= face[0] + 0.08 and fx1 > face[0] + 0.01 and fy0 - 0.15 <= s <= fy1 + 0.15: return True
            if side == 'E' and fx1 >= face[0] - 0.08 and fx0 < face[0] - 0.01 and fy0 - 0.15 <= s <= fy1 + 0.15: return True
        return False

    def cands(self, R, allow=(), mw=0.10):
        key = (R.id, tuple(allow), mw)
        if key in self.cache: return self.cache[key]
        out = []; x0, y0, x1, y1 = R.ri
        for side in 'SNWE':
            lo, hi = (x0, x1) if side in 'SN' else (y0, y1)
            n = int((hi - lo - 2 * CC) / STEP + 1e-9)
            for i in range(n + 1):
                s = round(lo + CC + i * STEP, 3)
                face = face_pt(R, side, s); nx, ny = SIDE_N[side]
                pos = (face[0] + nx * OFF, face[1] + ny * OFF)
                if self.blocked(R, side, s, face, pos, mw, allow): continue
                out.append(dict(side=side, s=s, face=face, pos=pos))
        self.cache[key] = out
        return out

    # ---- Registrierung
    def add(self, kind, R, x, y, **kw):
        self.cnt += 1
        S = dict(id=f'{self.fl}-{self.cnt:04d}', kind=kind, geschoss=self.fl, raum=R.id if hasattr(R, 'id') else R, x=round(x, 3), y=round(y, 3),
                 r=kw.pop('r', 0.17), wall=kw.pop('wall', None), sub=kw.pop('sub', ''), note=kw.pop('note', ''), ausnahme=kw.pop('ausnahme', ''),
                 dims=kw.pop('dims', None), h=kw.pop('h', None))
        S.update(kw)
        self.syms.append(S)
        return S

    def room_syms(self, R, kinds=None):
        return [s for s in self.syms if s['raum'] == R.id and (kinds is None or s['kind'] in kinds)]

    def place(self, R, kind, pref=None, side=None, maxd=99, allow=(), r=0.17, sub='', note='', mw=0.10, span=None,
              pref_s=None, need_free=0.0, keepout=None, dims=None, h=None, fallback=True, ausnahme=''):
        if pref is None and pref_s is not None and side: pref = face_pt(R, side, pref_s)
        base = self.cands(R, allow, mw)
        keyset = [(c['side'], c['s']) for c in base] if need_free else None
        placed = [s for s in self.syms if s['raum'] == R.id]
        best = None; bd = 1e9
        for c in base:
            if side and c['side'] != side: continue
            if span and not (span[0] - 0.05 <= c['s'] <= span[1] + 0.05): continue
            if need_free:
                ok = all(any(k2[0] == c['side'] and abs(k2[1] - (c['s'] + dd)) < 0.026 for k2 in keyset) for dd in (-need_free, need_free))
                if not ok: continue
            if any(math.hypot(c['pos'][0] - q['x'], c['pos'][1] - q['y']) < r + q['r'] + 0.04 for q in placed): continue
            if keepout and any(self.rdist(c['pos'], kr) < kd_ for kr, kd_ in keepout): continue
            dist = math.hypot(c['face'][0] - pref[0], c['face'][1] - pref[1]) if pref else 0
            if dist < bd - 1e-9 and dist <= maxd: bd = dist; best = c
        if best is None:
            if fallback and (side is not None or span is not None or maxd < 90):
                return self.place(R, kind, pref=pref, side=None, maxd=99, allow=allow, r=r, sub=sub, note=(note + ' (Ausweichposition)').strip(), mw=mw,
                                  span=None, need_free=need_free, keepout=keepout, dims=dims, h=h, fallback=False, ausnahme=ausnahme)
            self.warn.append(f'{self.fl} {R.id} {kind}: keine freie Wandstelle')
            return None
        return self.add(kind, R, best['pos'][0], best['pos'][1], r=r, wall=dict(side=best['side'], s=best['s'], face=best['face']),
                        sub=sub, note=note, dims=dims, h=h, ausnahme=ausnahme)

    @staticmethod
    def rdist(P, r):
        dx = max(r[0] - P[0], 0, P[0] - r[2]); dy = max(r[1] - P[1], 0, P[1] - r[3])
        return math.hypot(dx, dy)

    def spread(self, R, kind, n, allow=(), r=0.17, sub='', note='', keepout=None, against=('ST', 'SK'), h=None):
        out = []
        for _ in range(n):
            base = self.cands(R, allow)
            placed = [s for s in self.syms if s['raum'] == R.id]
            ref = [s for s in self.syms if s['raum'] == R.id and s['kind'] in against]
            best = None; bv = -1
            for c in base:
                if any(math.hypot(c['pos'][0] - q['x'], c['pos'][1] - q['y']) < r + q['r'] + 0.04 for q in placed): continue
                if keepout and any(self.rdist(c['pos'], kr) < kd_ for kr, kd_ in keepout): continue
                if ref: v = min(math.hypot(c['pos'][0] - q['x'], c['pos'][1] - q['y']) for q in ref)
                else:
                    v = min([math.hypot(c['pos'][0] - (d['mid'] if d['side'] in 'SN' else d['c']), c['pos'][1] - (d['c'] if d['side'] in 'SN' else d['mid'])) for d in R.doors] or [1])
                if v > bv + 1e-9: bv = v; best = c
            if best is None:
                self.warn.append(f'{self.fl} {R.id} {kind}: nur {len(out)} von {n} Stellen frei'); break
            out.append(self.add(kind, R, best['pos'][0], best['pos'][1], r=r, wall=dict(side=best['side'], s=best['s'], face=best['face']), sub=sub, note=note, h=h))
        return out

    # ---- Decke
    def ceil(self, R, kind, wish, r=0.2, sep=0.55, sub='', note='', sw=0.2, free=True):
        x0, y0, x1, y1 = R.ri; mg = 0.30
        others = [s for s in self.syms if s['raum'] == R.id and s['kind'] in CEIL]
        allq = [s for s in self.syms if s['raum'] == R.id]
        best = None; bd = 1e9
        for ix in range(-20, 21):
            for iy in range(-20, 21):
                P = (wish[0] + ix * 0.1, wish[1] + iy * 0.1)
                if not (x0 + mg <= P[0] <= x1 - mg and y0 + mg <= P[1] <= y1 - mg): continue
                if any(sector(d, P, sw) for d in R.doors): continue
                if any(in_rect(P, ir, 0.30) for ir in R.inner): continue
                if any(math.hypot(P[0] - q['x'], P[1] - q['y']) < sep for q in others): continue
                if any(math.hypot(P[0] - q['x'], P[1] - q['y']) < 0.38 for q in allq): continue
                dd = math.hypot(P[0] - wish[0], P[1] - wish[1])
                if dd < bd - 1e-9: bd = dd; best = P
        if best is None:
            self.warn.append(f'{self.fl} {R.id} {kind}: kein Deckenplatz'); return None
        return self.add(kind, R, best[0], best[1], r=r, sub=sub, note=note)

    def grid(self, R, n):
        x0, y0, x1, y1 = R.ri; w, h = x1 - x0, y1 - y0
        best = None
        for nx in range(1, 9):
            for ny in range(1, 9):
                if nx * ny < n or nx * ny > n + 1: continue
                cell = (w / nx, h / ny); asp = max(cell) / min(cell)
                sc = (nx * ny - n) * 10 + asp
                if best is None or sc < best[0]: best = (sc, nx, ny)
        _, nx, ny = best
        return [(x0 + (i + .5) * w / nx, y0 + (j + .5) * h / ny) for j in range(ny) for i in range(nx)]

# ------------------------------------------------------------------ Mindestausstattung (ANNAHME, Normbezug zu prüfen)
ROLE_TEXT = OrderedDict([
 ('Wohnkueche', 'Deckenauslaesse 1 je 12 m2 (min. 2), Pendelauslass über Esstisch und 2 über Insel, Wandauslass Arbeitsplatte; Serienschalter an Klinkenseite Tür + Schalter Terrassenleuchte; Steckdosenstellen min. 5 (1 je 3 m freie Wand), davon 2 am Sofa, 1 am Esstisch; Küche: 3 Arbeitsplattendosen, Herd, Geschirrspüler, Kühlschrank, Dunstabzug, 1 Inselsteckdose; 2 Datendosen + 1 TV/SAT; Raumthermostat'),
 ('Wohnen', 'wie Wohnkueche ohne Küchenanschluesse: Deckenauslaesse 1 je 12 m2, Pendel Esstisch, Steckdosenstellen min. 6, 3 Datendosen, 2 TV/SAT, Raumthermostat'),
 ('Küche', 'Deckenauslaesse 1 je 12 m2, Pendel über Insel, Wandauslass Arbeitsplatte, Herd, Geschirrspüler, Kühlschrank, Dunstabzug, 4 Arbeitsplattendosen, Inselsteckdose, Raumthermostat'),
 ('Schlafzimmer', 'Decke 1 je 14 m2 (min. 1), Schalter Tür + Wechselschalter am Bett, 5 Steckdosenstellen (2 am Bett), 1 Datendose, 1 TV/SAT, Rauchmelder, Raumthermostat'),
 ('Kinderzimmer', 'Decke 1 je 14 m2 (min. 1), Schalter Tür, 4 Steckdosenstellen (2 am Schreibtisch, 1 am Bett), 2 Datendosen, Rauchmelder, Raumthermostat'),
 ('Gastzimmer', 'wie Kinderzimmer (PH Gast)'),
 ('Arbeiten', 'Decke 1 je 12 m2 (min. 2), Schalter, 5 Steckdosenstellen (3 am Schreibtisch), 3 Datendosen, Raumthermostat'),
 ('Bibliothek', 'Decke 1, Schalter, 3 Steckdosenstellen, 1 Datendose, 1 TV/SAT, Raumthermostat'),
 ('Bad', 'Decke 1 je 6 m2 (min. 1), Spiegel-Wandauslass je Waschtisch, Steckdose je Waschtisch (Schutzbereich 0,6 m um Wanne/Dusche freigehalten, zu prüfen), Ventilatoranschluss, Raumthermostat, Schalter Klinkenseite'),
 ('Flur', 'Decke 1 je 2,8 m Länge, Taster Wohnungstür + 2 Taster Flurenden/-mitte, Rauchmelder (2 ab 6 m Länge), 2 Steckdosen, Raumthermostat; mit Wohnungstür: Wohnungsverteiler, Medienverteiler, Gegensprechstelle, Türöffner-Taster'),
 ('Ankleide', 'Decke 1, Schalter, 2 Steckdosen'),
 ('Abstell', 'Decke 1, Schalter, 1 Steckdose'),
 ('HWR', 'Decke 1, Schalter, 2 Steckdosen, Waschmaschinen- und Trockneranschluss (Möbel-Standort), Ventilatoranschluss'),
 ('Technik', 'EG: Hausanschluss, Zähler-/Hauptverteiler, Datenverteiler/Glasfaser-Übergabe, Wärmepumpe-Inneneinheit; OG1: Reserve + Pufferspeicher; PH: PV-Wechselrichter/Speicher; je 2 Leuchten, 2 Steckdosen, Schalter'),
 ('Schacht', 'Steigleitung/Abzweigkasten je Geschoss, 1 Leuchte'),
 ('Lift', 'EG: Schachtgrube (Leuchte, Steckdose, Revisionsanschluss); PH: Antrieb/Steuerung im Schachtkopf (Hersteller)'),
 ('Stiegenhaus', 'Leuchten mit Bewegungsmeldern (1 Melder je ca. 12 m2), Taster an Wohnungs-/Haustür, Klingel je Wohnungstür, Rauchmelder, 1 Sicherheitsleuchte (Erfordernis zu prüfen), 1 Reinigungssteckdose, EG: Haustür-Sprechstelle, Türöffner'),
])

def role(P, R):
    fa = {f['art'] for f in R.furn}; n = R.nutz
    if R.id.startswith('K:'): return {'Stiegenhaus': 'Stiegenhaus', 'Lift': 'Lift', 'Technik': 'Technik', 'Schacht': 'Schacht'}[n]
    if n == 'WK':
        if 'Küche' in fa and 'Sofa' in fa: return 'Wohnkueche'
        return 'Küche' if 'Küche' in fa else 'Wohnen'
    if n == 'Schlaf': return 'Schlafzimmer' if R.name == 'Eltern' else 'Gastzimmer'
    if n == 'Kind': return 'Kinderzimmer'
    if n == 'Arbeiten': return 'Arbeiten'
    if n == 'Aufenthalt': return 'Bibliothek'
    if n == 'Bad': return 'Bad'
    if n in ('Flur', 'Diele'): return 'Flur'
    if n == 'HWR': return 'HWR'
    if n == 'Abstell': return 'Ankleide' if R.name == 'Ankleide' else 'Abstell'
    raise ValueError(R.id)

def rect_center(r): return ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
def furn(R, art): return [f for f in R.furn if f['art'] == art]
def door_pt(d): return (d['mid'], d['c']) if d['orient'] == 'h' else (d['c'], d['mid'])

def entry_doors(P, R):
    out = []
    for d in R.doors:
        if d['art'] == 'Lift': continue
        pr = P.rooms[d['partner']].role if d['partner'] in P.rooms else 'Außen'
        if d['swing'] or d['art'] == 'Öffnung' or pr in ('Flur', 'Stiegenhaus') or R.role == 'Schacht':
            out.append(d)
    return out

def switches(P, R, sub=None, taster=False):
    ds = entry_doors(P, R); n = len(ds); res = []
    for d in ds:
        s_ = sub or ('Wechselschalter' if n >= 2 else 'Ausschalter')
        if taster: s_ = 'Taster'
        sign = 1 if d['latch'] > d['hinge'] else -1
        res.append(P.place(R, 'S', side=d['side'], pref_s=d['latch'] + sign * 0.2, maxd=1.6, mw=0.05, sub=s_, note='Klinkenseite ' + d['id']))
    return res

def lights(P, R, n, kind='L'):
    for w in P.grid(R, n): P.ceil(R, kind, w)

def kueche_runs(P, R, kit, ins):
    """Geräteanschluesse entlang Küchenzeile(n)."""
    runs = sorted(kit, key=lambda f: -(max(f['rect'][2] - f['rect'][0], f['rect'][3] - f['rect'][1])))
    def run_side(f):
        x0, y0, x1, y1 = f['rect']; ri = R.ri
        cands = {'S': abs(y0 - ri[1]), 'N': abs(y1 - ri[3]), 'W': abs(x0 - ri[0]), 'E': abs(x1 - ri[2])}
        return min(cands, key=cands.get)
    def at(f, frac):
        x0, y0, x1, y1 = f['rect']; sd = run_side(f)
        lo, hi = (x0, x1) if sd in 'SN' else (y0, y1)
        return sd, lo + frac * (hi - lo), (lo, hi)
    plan = []
    if len(runs) == 1:
        plan = [(runs[0], 'KS', .10), (runs[0], 'GSP', .30), (runs[0], 'SK', .44), (runs[0], 'H', .58), (runs[0], 'DA', .70), (runs[0], 'SK', .82), (runs[0], 'SK', .94)]
    else:
        a, b = runs[0], runs[1]
        plan = [(a, 'KS', .10), (a, 'GSP', .38), (a, 'SK', .62), (a, 'SK', .90), (b, 'H', .45), (b, 'DA', .68), (b, 'SK', .88), (b, 'SK', .15)]
    for f, k, fr in plan:
        sd, s, span = at(f, fr)
        P.place(R, k, side=sd, pref_s=s, span=span, allow=('Küche',), maxd=2.0, mw=0.05, r=0.16, note='Küchenzeile (Möbel-Standort)', h=1.10 if k == 'SK' else None)
    for f in ins:
        cx, cy = rect_center(f['rect'])
        P.add('SI', R, cx, cy, r=0.16, ausnahme='Möbel-Anschluss (Insel)', note='Inselsteckdose')

def eq_rooms(P):
    for R in P.rooms.values(): R.role = role(P, R)
    for R in P.rooms.values():
        r = R.role; A = R.A
        ess = furn(R, 'Esstisch'); ins = furn(R, 'Insel'); kit = furn(R, 'Küche'); sofa = furn(R, 'Sofa')
        bed = furn(R, 'Bett'); desk = furn(R, 'Schreibtisch'); wt = furn(R, 'Waschtisch')
        keep = [(f['rect'], 0.6) for f in R.furn if f['art'] in ('Wanne', 'Dusche')]
        if r in ('Wohnkueche', 'Wohnen', 'Küche'):
            lights(P, R, max(2, round(A / 12)))
            for f in ess: cx, cy = rect_center(f['rect']); P.ceil(R, 'LP', (cx, cy), r=0.2, sep=0.5, sub='Esstisch')
            for f in ins:
                x0, y0, x1, y1 = f['rect']
                for fr in (1 / 3, 2 / 3): P.ceil(R, 'LP', (x0 + fr * (x1 - x0), (y0 + y1) / 2), r=0.2, sep=0.5, sub='Insel')
            for f in kit:
                x0, y0, x1, y1 = f['rect']; cx, cy = rect_center(f['rect'])
                sd = min({'S': abs(y0 - R.ri[1]), 'N': abs(y1 - R.ri[3]), 'W': abs(x0 - R.ri[0]), 'E': abs(x1 - R.ri[2])}.items(), key=lambda kv: kv[1])[0]
                P.place(R, 'LW', side=sd, pref_s=(cx if sd in 'SN' else cy), allow=('Küche',), sub='Arbeitsplatte', mw=0.05, h=0.5)
            if kit: kueche_runs(P, R, kit, ins)
            switches(P, R, sub='Serienschalter' if r != 'Küche' else None)
            # Terrassen-/Balkontür: Schalter fuer Außenleuchte
            for w in R.wins:
                if w['art'] == 'FT':
                    sign = 1
                    P.place(R, 'S', side=w['side'], pref_s=w['hi'] + 0.15, maxd=1.2, mw=0.05, sub='Schalter Außenleuchte', note='neben ' + w['id'])
                    break
            free = len(P.cands(R)) * STEP
            nst = {'Wohnkueche': max(5, math.ceil(free / 3)), 'Wohnen': max(6, math.ceil(free / 3)), 'Küche': 0}[r]
            for f in sofa[:1]:
                c = rect_center(f['rect']); 
                for k_ in range(2): P.place(R, 'ST', pref=c, maxd=3.5, note='Sofa')
                nst -= 2
            for f in ess[:1]:
                P.place(R, 'ST', pref=rect_center(f['rect']), maxd=3.5, note='Esstisch'); nst -= 1
            if nst > 0: P.spread(R, 'ST', nst)
            if r != 'Küche':
                c = rect_center(sofa[0]['rect']) if sofa else (R.cx, R.cy)
                nd = 2 if r == 'Wohnkueche' else 3; ntv = 1 if r == 'Wohnkueche' else 2
                for _ in range(nd): P.place(R, 'D', pref=c, maxd=4.0, r=0.14)
                for _ in range(ntv): P.place(R, 'TV', pref=c, maxd=4.0, r=0.14)
            else:
                # v3: Esstisch West (PH Küche/Essen) -> Steckdosen am Esstisch statt zusätzlicher Arbeitsplattendosen an freien Wänden
                for f in ess[:1]: P.place(R, 'ST', pref=rect_center(f['rect']), maxd=3.5, note='Esstisch')
                P.spread(R, 'ST', 1)
            P.place(R, 'RT', pref=door_pt(entry_doors(P, R)[0]) if entry_doors(P, R) else (R.cx, R.cy), maxd=3.0, r=0.14, mw=0.05)
        elif r in ('Schlafzimmer', 'Kinderzimmer', 'Gastzimmer'):
            lights(P, R, max(1, round(A / 14)))
            switches(P, R)
            nst = 5 if r == 'Schlafzimmer' else 4
            if bed:
                c = rect_center(bed[0]['rect'])
                P.place(R, 'S', pref=c, maxd=3.0, sub='Wechselschalter Bett', mw=0.05, note='Bett')
                for k_ in range(2 if r == 'Schlafzimmer' else 1): P.place(R, 'ST', pref=c, maxd=3.0, note='Bett'); nst -= 1
            for f in desk:
                if r != 'Schlafzimmer':
                    for k_ in range(2): P.place(R, 'ST', pref=rect_center(f['rect']), maxd=2.5, note='Schreibtisch'); nst -= 1
            if nst > 0: P.spread(R, 'ST', nst)
            c = rect_center(desk[0]['rect']) if desk else (R.cx, R.cy)
            for _ in range(2 if r != 'Schlafzimmer' else 1): P.place(R, 'D', pref=c, maxd=4.0, r=0.14)
            if r == 'Schlafzimmer': P.place(R, 'TV', pref=rect_center(bed[0]['rect']), maxd=4.0, r=0.14)
            P.ceil(R, 'RM', (R.cx, R.cy), r=0.15, sep=0.8)
            P.place(R, 'RT', pref=(R.cx, R.cy), maxd=9, r=0.14, mw=0.05)
        elif r in ('Arbeiten', 'Bibliothek'):
            lights(P, R, max(2, round(A / 12)) if r == 'Arbeiten' else 1)
            switches(P, R)
            nst = 5 if r == 'Arbeiten' else 3
            for f in desk:
                for k_ in range(3): P.place(R, 'ST', pref=rect_center(f['rect']), maxd=3.0, note='Schreibtisch'); nst -= 1
            if nst > 0: P.spread(R, 'ST', nst)
            c = rect_center(desk[0]['rect']) if desk else (R.cx, R.cy)
            for _ in range(3 if r == 'Arbeiten' else 1): P.place(R, 'D', pref=c, maxd=4.0, r=0.14)
            if r == 'Bibliothek': P.place(R, 'TV', pref=(R.cx, R.cy), maxd=9, r=0.14)
            P.place(R, 'RT', pref=(R.cx, R.cy), maxd=9, r=0.14, mw=0.05)
        elif r == 'Bad':
            lights(P, R, max(1, round(A / 6)))
            switches(P, R, sub='Serienschalter' if wt else None)
            for f in wt:
                x0, y0, x1, y1 = f['rect']; cx, cy = rect_center(f['rect'])
                sd = min({'S': abs(y0 - R.ri[1]), 'N': abs(y1 - R.ri[3]), 'W': abs(x0 - R.ri[0]), 'E': abs(x1 - R.ri[2])}.items(), key=lambda kv: kv[1])[0]
                P.place(R, 'LW', side=sd, pref_s=(cx if sd in 'SN' else cy), allow=('Waschtisch',), sub='Spiegelleuchte', mw=0.05, h=1.9)
                P.place(R, 'ST', pref=(cx, cy), maxd=2.5, keepout=keep, note='Waschtisch', h=1.10)
            if A >= 10: P.spread(R, 'ST', 1, keepout=keep, h=1.10)
            P.ceil(R, 'LF', (R.cx, R.cy), r=0.16, sep=0.5, note='Ventilatoranschluss')
            P.place(R, 'RT', pref=(R.cx, R.cy), maxd=9, r=0.14, mw=0.05)
        elif r == 'Flur':
            ex = max(R.ri[2] - R.ri[0], R.ri[3] - R.ri[1]); horiz = (R.ri[2] - R.ri[0]) >= (R.ri[3] - R.ri[1])
            n = max(1, math.ceil(ex / 2.8))
            for i in range(n):
                wish = (R.ri[0] + (i + .5) * (R.ri[2] - R.ri[0]) / n, R.cy) if horiz else (R.cx, R.ri[1] + (i + .5) * (R.ri[3] - R.ri[1]) / n)
                P.ceil(R, 'L', wish, sw=0.25)
            nrm = 2 if ex > 6 else 1
            for i in range(nrm):
                wish = (R.ri[0] + (i + .5) * (R.ri[2] - R.ri[0]) / nrm, R.cy) if horiz else (R.cx, R.ri[1] + (i + .5) * (R.ri[3] - R.ri[1]) / nrm)
                P.ceil(R, 'RM', (wish[0] + (0.6 if horiz else 0), wish[1] + (0 if horiz else 0.6)), r=0.15, sep=0.8)
            sw = switches(P, R, taster=True)
            if ex > 3.0:
                ends = [((R.ri[0] + 0.3, R.cy) if horiz else (R.cx, R.ri[1] + 0.3)), ((R.ri[2] - 0.3, R.cy) if horiz else (R.cx, R.ri[3] - 0.3))]
                if ex > 6: ends.append((R.cx, R.cy))
                for e in ends: P.place(R, 'S', pref=e, maxd=1.5, sub='Taster', mw=0.05, note='Flurende/-mitte')
            wtür = [d for d in R.doors if d['art'] == 'Wohnungstür']
            if wtür:
                d = wtür[0]; sign = 1 if d['latch'] > d['hinge'] else -1
                P.place(R, 'UV', pref=door_pt(d), maxd=99, r=0.30, need_free=0.30, dims=(0.60, 0.25), mw=0.05)
                uv = [s for s in P.syms if s['raum'] == R.id and s['kind'] == 'UV'][0]
                P.place(R, 'MV', pref=(uv['wall']['face']), maxd=99, r=0.25, need_free=0.2, dims=(0.40, 0.20), mw=0.05)
                P.place(R, 'GS', pref=door_pt(d), maxd=2.5, r=0.15, mw=0.05, note='Wohnungseingang')
                P.place(R, 'TOE', pref=door_pt(d), maxd=2.5, r=0.15, mw=0.05, note='Wohnungseingang')
            for k_ in range(max(2, round(ex / 4))): pass
            P.spread(R, 'ST', max(2, round(ex / 4)) if R.A >= 7 else 1, against=('ST',))
            if R.nutz != 'Diele': P.place(R, 'RT', pref=(R.cx, R.cy), maxd=9, r=0.14, mw=0.05)
        elif r in ('Ankleide', 'Abstell', 'HWR'):
            lights(P, R, 1); switches(P, R)
            if r == 'HWR':
                for art, k in (('Waschmaschine', 'WM'), ('Trockner', 'TR')):
                    for f in furn(R, art):
                        P.place(R, k, pref=rect_center(f['rect']), maxd=2.0, allow=(art, 'Waschmaschine', 'Trockner'), r=0.16, mw=0.05, note='Geräte-Standort', h=1.1)
                P.spread(R, 'ST', 2, against=('ST', 'WM', 'TR'))
                P.ceil(R, 'LF', (R.cx, R.cy), r=0.16, sep=0.5, note='Ventilatoranschluss')
            else:
                P.spread(R, 'ST', 2 if r == 'Ankleide' else 1, against=('ST',))

def eq_core(P):
    fl = P.fl
    for R in P.rooms.values():
        r = R.role
        if r == 'Stiegenhaus':
            if fl == 'PH':
                Ls = [(13.0, 8.8), (13.2, 11.6)]; BMs = [(12.4, 10.2)]; RMw = (14.2, 10.2); LNw = (14.2, 12.2)
            else:
                Ls = [(13.0, 7.9), (14.2, 10.0), (14.2, 12.0)]; BMs = [(12.3, 8.4), (14.0, 11.0)]; RMw = (14.2, 9.0); LNw = (13.0, 12.3)
            for w in Ls: P.ceil(R, 'L', w)
            for w in BMs: P.ceil(R, 'BM', w, r=0.15, sep=0.45, note='Bewegungsmelder Stiegenhaus')
            P.ceil(R, 'RM', RMw, r=0.15, sep=0.8, note='Stiegenhaus (brandschutzrechtlich zu prüfen)')
            P.ceil(R, 'LN', LNw, r=0.15, sep=0.6, note='Erfordernis zu prüfen')
            switches(P, R, taster=True)
            for d in R.doors:
                if d['art'] == 'Wohnungstür':
                    sign = 1 if d['latch'] > d['hinge'] else -1
                    P.place(R, 'KL', side=d['side'], pref_s=d['latch'] + sign * 0.65, maxd=2.0, r=0.14, mw=0.05, note='Klingel ' + d['id'])
            P.spread(R, 'ST', 1, against=('ST',), note='Reinigungssteckdose')
            if fl == 'EG':
                ht = [d for d in R.doors if d['art'] == 'Haustür'][0]
                P.add('EOE', R, ht['latch'] + 0.02, R.ri[3] - 0.05, r=0.12, ausnahme='Türbeschlag am Türrahmen', note='Haustür ' + ht['id'])
        elif r == 'Technik':
            ph = fl == 'PH'
            y0 = R.ri[1]
            if fl == 'EG':
                P.place(R, 'HAK', side='W', pref_s=y0 + 0.45, r=0.28, dims=(0.45, 0.25), mw=0.05, note='Hauseinführung über Bodenplatte (Annahme)')
                P.place(R, 'ZV', side='W', pref_s=y0 + 1.75, r=0.65, dims=(1.20, 0.30), mw=0.05, note='5 Whg + Allgemein + WP + Lift + Reserve')
                P.place(R, 'HV', side='W', pref_s=y0 + 2.95, r=0.45, dims=(0.80, 0.30), mw=0.05)
                P.place(R, 'DV', side='S', pref_s=R.cx, r=0.30, dims=(0.50, 0.25), mw=0.05, note='Glasfaser-Übergabe/Datenverteiler')
                P.add('WP', R, 12.45, 5.25, r=0.4, dims=(0.60, 0.60), note='Wärmepumpe-Inneneinheit (Annahme), Platz knapp')
            elif fl == 'OG1':
                P.add('PU', R, 12.40, 5.15, r=0.4, dims=(0.75, 0.75), note='Pufferspeicher ca. 500 l (Annahme) - Reserveflaeche')
            else:
                P.place(R, 'WR', side='W', pref_s=y0 + 1.6, r=0.45, dims=(0.80, 0.30), mw=0.05, note='PV-Wechselrichter/Speicher (Annahme)')
            for w in ((R.cx, R.cy - 0.9), (R.cx, R.cy + 0.9)): P.ceil(R, 'L', w, sw=0.2, sep=0.8, note='Technik')
            switches(P, R)
            ag = ('ST', 'HAK', 'ZV', 'HV', 'DV', 'WR')
            P.spread(R, 'ST', 2, against=ag)
        elif r == 'Schacht':
            P.place(R, 'SL', side='E', pref_s=R.cy, r=0.30, dims=(0.50, 0.20), mw=0.05, note='Steigleitung (Annahme)')
            if fl == 'PH': P.place(R, 'PVL', side='E', pref_s=R.cy, r=0.22, dims=(0.30, 0.20), mw=0.05, note='2 DC-Leerrohre Dach -> Technik PH')
            P.ceil(R, 'L', (R.cx, R.cy), sw=0.1, note='Wartungsleuchte')
            if R.doors: switches(P, R)
        elif r == 'Lift':
            if fl == 'EG':
                P.place(R, 'LI', side='W', pref_s=R.cy, r=0.30, dims=(0.50, 0.20), mw=0.05, note='Schachtgrube -1,50: Leuchte/Steckdose/Revision (Annahme)')
                P.place(R, 'ST', side='E', pref_s=R.cy, r=0.17, mw=0.05, note='Revisionssteckdose')
            elif fl == 'PH':
                P.place(R, 'LI', side='W', pref_s=R.cy, r=0.30, dims=(0.50, 0.20), mw=0.05, note='Antrieb/Steuerung Schachtkopf (Annahme, Hersteller)')
                P.place(R, 'ST', side='E', pref_s=R.cy, r=0.17, mw=0.05, note='Revisionssteckdose')

def facade_terrace(P, T):
    """Symbole an der Fassade fuer Terrasse/Balkon T (aus raumliste)."""
    x0, y0, x1, y1 = T['rect']; rid = T['id']
    south = abs(y1 - 0.0) < EPS            # Terrasse unter dem Haus (y<0)
    fy = 0.0 if south else y1             # Fassadenachse (Wandachse)
    t = 0.38
    face = fy - t / 2 if not south else fy - t / 2
    yc = (fy - t / 2 - OFF) if True else None
    if south: yc = fy - t / 2 - OFF        # y<0
    else: yc = fy - t / 2 - OFF            # PH-Terrasse liegt Sued (y<fy)
    wins = []
    ftr = []
    for R in P.rooms.values():
        if abs(R.rect[1] - fy) < EPS:
            for w in R.wins:
                if w['side'] == 'S' and w['hi'] > x0 and w['lo'] < x1:
                    wins.append((w['lo'], w['hi'])); 
                    if w['art'] == 'FT': ftr.append((w['lo'], w['hi'], R))
    def free(s, mw=0.12): return x0 + 0.3 <= s <= x1 - 0.3 and not any(a - mw <= s <= b + mw for a, b in wins)
    cand = [round(x0 + 0.3 + i * 0.05, 3) for i in range(int((x1 - x0 - 0.6) / 0.05) + 1)]
    cand = [s for s in cand if free(s)]
    placed = []
    def put(kind, wish, **kw):
        best = None; bd = 1e9
        for s in cand:
            if any(abs(s - q) < 0.45 for q in placed): continue
            if abs(s - wish) < bd: bd = abs(s - wish); best = s
        if best is None: P.warn.append(f'{P.fl} {rid} {kind}: keine freie Fassadenstelle'); return None
        placed.append(best)
        return P.add(kind, rid, best, yc, r=0.17, wall=dict(side='FASSADE', s=best, face=(best, fy - t / 2)), **kw)
    w = x1 - x0
    nl = max(2, round(w / 5.0)); ns = 3 if w > 20 else 2
    # Steckdosen an den Terrassentüren bevorzugt
    wishes_s = []
    for lo, hi, R in ftr[:ns]: wishes_s.append(hi + 0.3)
    while len(wishes_s) < ns: wishes_s.append(x0 + (len(wishes_s) + .5) * w / ns)
    for ws in wishes_s: put('SA', ws, note='Terrasse/Balkon, schaltbar (Annahme)', h=0.5)
    for i in range(nl): put('LA', x0 + (i + .5) * w / nl, note='Wandleuchte Terrasse/Balkon', h=2.2)
    return wins

def eq_exterior_house(P):
    fl = P.fl; G = RL[fl]
    P.ext = []
    for T in G['balkone_terrassen']:
        P.ext.append(dict(id=T['id'], name=T['name'], rect=tuple(T['rect']), whg=T['wohnung'], kind='terrasse', wins=None))
        P.ext[-1]['wins'] = facade_terrace(P, T)
    if fl == 'EG':
        ht = [d for R in P.rooms.values() for d in R.doors if d['art'] == 'Haustür'][0]
        rect = (13.0, 13.19, 16.0, 14.7)
        P.ext.append(dict(id='A-HT', name='Vorbereich Haustür', rect=rect, whg='Allgemein', kind='eingang', wins=[]))
        P.add('GA', 'A-HT', 15.15, 13.19 + 0.15, r=0.15, note='neben Haustür, Fensterlaibung ausgespart (Annahme)', h=1.5)
        P.add('LA', 'A-HT', ht['mid'], 13.19 + 0.30, r=0.17, note='über Haustür', h=2.4)
        P.add('BM', 'A-HT', 13.5, 13.19 + 0.30, r=0.15, note='Bewegungsmelder Eingang', h=2.4)

# ------------------------------------------------------------------ Lageplan / Nebengebäude (absolute Grundstueckskoordinaten)
NB = LPJ['nebengebaeude']; GR_RECT = LPJ['grundstueck']['rect']
HAUS = NB['haus']['rect']

def mk_room(P, rid, name, rect, role_, t=0.25):
    R = Room(); R.fl = 'LP'; R.id = rid; R.name = name; R.whg = 'Allgemein'; R.typ = 'Nebengebäude'; R.nutz = role_
    R.rect = tuple(rect); x0, y0, x1, y1 = rect; R.A = (x1 - x0) * (y1 - y0)
    R.t = {k: t for k in 'SNWE'}; R.ri = (x0 + t / 2, y0 + t / 2, x1 - t / 2, y1 - t / 2)
    R.furn = []; R.doors = []; R.wins = []; R.passages = []; R.inner = []; R.cx, R.cy = (R.ri[0] + R.ri[2]) / 2, (R.ri[1] + R.ri[3]) / 2; R.role = role_
    P.rooms[rid] = R
    return R

def build_site():
    P = Plan('LP'); P.rooms = OrderedDict(); P.ext = []; P.trassen = []
    ga = NB['garage']['rect']; mu = NB['muell_fahrradraum']['rect']
    G = mk_room(P, 'N:GA', 'Garage (2 Stellplätze)', ga, 'Garage')
    M = mk_room(P, 'N:MR', 'Müll-/Fahrradraum', mu, 'Müll')
    # Annahme: je Stellplatz ein Sektionaltor 2,5 m in der Nordwand (lt. lageplan.json Tore Nord)
    for sp in NB['stellplaetze'][:2]:
        cx = (sp['rect'][0] + sp['rect'][2]) / 2
        G.doors.append(dict(id='TOR-' + sp['id'][3:], art='Tor', side='N', orient='h', c=ga[3], lo=cx - 1.25, hi=cx + 1.25, w=2.5, mid=cx,
                            partner='AUSSEN', swing=False, hinge_lo=None, hinge=cx - 1.25, latch=cx + 1.25, room='N:GA'))
    # Annahme: Tür Müll-/Fahrradraum West, 1,0 m, Angel Sued, schlaegt nach innen
    M.doors.append(dict(id='T-MR', art='Tür', side='W', orient='v', c=mu[0], lo=6.2, hi=7.2, w=1.0, mid=6.7, partner='AUSSEN', swing=True,
                        hinge_lo=True, hinge=6.2, latch=7.2, room='N:MR'))
    # --- Garage
    for w in ((G.rect[0] + (G.rect[2] - G.rect[0]) / 4, 10.3), (G.rect[0] + 3 * (G.rect[2] - G.rect[0]) / 4, 10.3)): P.ceil(G, 'L', w, note='Wannenleuchte LED')
    P.ceil(G, 'BM', (44.2, 11.6), r=0.15, note='Präsenzmelder')
    for d in G.doors: P.ceil(G, 'GT', (d['mid'], 12.35), r=0.22, sep=0.6, note='Antrieb ' + d['id'])
    P.place(G, 'S', side='W', pref_s=12.3, maxd=1.5, sub='Torsteuertaster', mw=0.05, note='Tor/Licht')
    P.place(G, 'S', side='E', pref_s=12.3, maxd=1.5, sub='Torsteuertaster', mw=0.05, note='Tor/Licht')
    for sp in NB['stellplaetze'][:2]:
        cx = (sp['rect'][0] + sp['rect'][2]) / 2
        P.place(G, 'EV', side='S', pref_s=cx, r=0.2, maxd=1.0, mw=0.05, note='Leerrohr ' + sp['id'])
    P.spread(G, 'ST', 4, against=('ST', 'EV'))
    # --- Müll/Fahrrad
    for x in (43.3, 45.4): P.ceil(M, 'L', (x, M.cy), note='Feuchtraumleuchte')
    P.ceil(M, 'BM', (44.4, M.cy), r=0.15, sep=0.5, note='Präsenzmelder')
    P.place(M, 'S', side='W', pref_s=7.4, maxd=1.2, sub='Ausschalter', mw=0.05, note='Klinkenseite T-MR')
    P.place(M, 'UVN', side='E', pref_s=6.0, r=0.30, dims=(0.60, 0.25), mw=0.05, note='Garage, Carport, Außen')
    P.place(M, 'LV', side='E', pref_s=6.95, r=0.30, dims=(0.60, 0.25), mw=0.05, note='Lastmanagement 12 Ladepunkte (Annahme)')
    P.spread(M, 'SF', 4, against=('SF',), note='E-Bike-Laden (Annahme)')
    P.spread(M, 'ST', 2, against=('ST', 'SF'))
    # --- Außen-Regionen
    def ext(id_, name, rect, kind='außen'): P.ext.append(dict(id=id_, name=name, rect=tuple(rect), whg='Allgemein', kind=kind, wins=[])); return id_
    ext('A-GT', 'Garagentor-Vorzone', (ga[0], ga[3] + 0.125, ga[2], ga[3] + 1.6))
    for d in G.doors: P.add('LA', 'A-GT', d['mid'], ga[3] + 0.125 + 0.15, r=0.17, note='über ' + d['id'], h=2.4)
    ext('A-MT', 'Zugang Müll-/Fahrradraum (FW-4)', (39.4, 5.6, 41.4, 7.9))
    P.add('LA', 'A-MT', 41.4 - 0.125 - 0.15, 7.45, r=0.17, note='Zugangsbeleuchtung neben T-MR (Belag -0,02, Rinne vor Tür)', h=2.4)
    cp = NB['carport']['rect']; ext('A-CP', 'Carport (4 Stellplätze)', cp)
    ext('A-VP', 'Offene Stellplätze V1-V6', (45.0, 24.0, 50.0, 39.0))
    ext('A-AUSSEN', 'Außenanlage (Grundstueck)', GR_RECT)
    for sp in NB['stellplaetze'][2:6]:
        cy = (sp['rect'][1] + sp['rect'][3]) / 2
        P.add('LA', 'A-CP', 37.0, cy, r=0.2, note='Carport-Deckenleuchte ' + sp['id'], h=2.4)
        P.add('EV', 'A-CP', sp['rect'][2] - 0.3, cy, r=0.2, note='Leerrohr ' + sp['id'])
    P.add('BM', 'A-CP', 37.0, 29.0, r=0.15, note='Präsenzmelder Carport', h=2.4)
    P.add('SA', 'A-CP', 39.2, 24.45, r=0.17, note='Carport-Steckdose Pfosten', h=0.5)
    for sp in NB['stellplaetze'][6:]:
        cy = (sp['rect'][1] + sp['rect'][3]) / 2
        P.add('EV', 'A-VP', sp['rect'][0] + 0.3, cy, r=0.2, note='Leerrohr ' + sp['id'])
    for x, y in ((39.8, 18.5), (39.8, 21.2), (48.6, 21.2), (44.7, 27.5), (44.7, 33.5), (44.7, 38.2)): P.add('LM', 'A-AUSSEN', x, y, r=0.2, note='Mastleuchte 3,5 m (Annahme)', h=3.5)
    for x, y in ((38.8, 9.5), (38.8, 13.5), (38.8, 17.5), (29.0, 21.8), (33.0, 21.8), (37.0, 21.8), (27.4, 21.5), (40.3, 6.0)): P.add('LM', 'A-AUSSEN', x, y, r=0.15, note='Pollerleuchte 0,8 m (Annahme)', h=0.8)
    P.add('HE', 'A-AUSSEN', 25.0, 8.0 - 0.19 - 0.12, r=0.2, note='Hauseinführung Sued (Annahme) -> Technik EG')
    P.add('NAP', 'A-AUSSEN', 49.8, 4.0, r=0.2, note='Netzanschlusspunkt Ostgrenze (Annahme)')
    P.trassen = [
        dict(typ='Netzzuleitung (Annahme)', color='#c0392b', pts=[(49.8, 4.0), (25.0, 4.0), (25.0, 7.69)]),
        dict(typ='Versorgung Nebengebäude (Annahme)', color='#1f5fbf', pts=[(25.0, 4.0), (40.3, 4.0), (40.3, 5.9), (41.4, 5.9)]),
        dict(typ='E-Ladeinfrastruktur Leerrohrtrasse (Annahme)', color='#00897b', pts=[(41.4, 6.95), (40.3, 6.95), (40.3, 37.75)]),
    ]
    P.stubs = []
    for sp in NB['stellplaetze'][2:6]:
        cy = (sp['rect'][1] + sp['rect'][3]) / 2; P.stubs.append([(40.3, cy), (sp['rect'][2] - 0.3, cy)])
    for sp in NB['stellplaetze'][6:]:
        cy = (sp['rect'][1] + sp['rect'][3]) / 2; P.stubs.append([(40.3, cy), (sp['rect'][0] + 0.3, cy)])
    return P

# ------------------------------------------------------------------ Prüfung
def verify(P):
    viol = []; n = 0
    for S in P.syms:
        n += 1; pt = (S['x'], S['y']); ex = S['ausnahme']
        if S['raum'] in P.rooms:
            R = P.rooms[S['raum']]
            if not in_rect(pt, R.ri, 0.001): viol.append((S['id'], 'außerhalb Raum ' + R.id))
            for ir in R.inner:
                if in_rect(pt, ir, 0.03): viol.append((S['id'], 'in Innenwand (Wandscheibe)'))
            if not ex:
                for d in R.doors:
                    if sector(d, pt, 0.05): viol.append((S['id'], 'Türschwenkbereich ' + d['id']))
                    if S['wall'] and S['wall']['side'] == d['side'] and d['lo'] <= S['wall']['s'] <= d['hi']: viol.append((S['id'], 'Türlaibung ' + d['id']))
                if S['wall']:
                    for w in R.wins:
                        if w['side'] == S['wall']['side'] and w['lo'] - 0.04 <= S['wall']['s'] <= w['hi'] + 0.04: viol.append((S['id'], 'vor Fenster ' + w['id']))
                if S['kind'] not in FURN_OK:
                    for f in R.furn:
                        if in_rect(pt, f['rect'], 0.0) and S['kind'] not in CEIL: viol.append((S['id'], 'in Möbel ' + f['art']))
                        if S['wall'] and in_rect(S['wall']['face'], f['rect'], 0.0) and f['art'] != 'Treppe': viol.append((S['id'], 'Wand hinter Möbel ' + f['art']))
                        if S['wall'] and f['art'] == 'Treppe' and in_rect(S['wall']['face'], f['rect'], 0.0): viol.append((S['id'], 'Wand hinter Treppe'))
                if R.role == 'Bad' and S['kind'] == 'ST':
                    for f in R.furn:
                        if f['art'] in ('Wanne', 'Dusche') and Plan.rdist(pt, f['rect']) < 0.6 - 1e-9: viol.append((S['id'], 'Schutzbereich Nassbereich < 0,6 m'))
            for Q in P.syms:
                if Q['id'] <= S['id'] or Q['raum'] != S['raum'] or Q['ausnahme'] or ex: continue
                if math.hypot(Q['x'] - S['x'], Q['y'] - S['y']) < 0.25: viol.append((S['id'], 'überlappt ' + Q['id']))
        else:
            E = next((e for e in P.ext if e['id'] == S['raum']), None)
            if not E: viol.append((S['id'], 'unbekannte Zone ' + S['raum'])); continue
            if not in_rect(pt, E['rect'], 0.001): viol.append((S['id'], 'außerhalb Zone ' + E['id']))
            if S['wall'] and S['wall']['side'] == 'FASSADE':
                for a, b in E['wins']:
                    if a - 0.04 <= S['wall']['s'] <= b + 0.04: viol.append((S['id'], 'vor Fenster/Terrassentür (Fassade)'))
            if P.fl == 'LP':
                if in_rect(pt, HAUS, -0.0) and S['kind'] not in ('HE',): viol.append((S['id'], 'im Haus-Grundriss'))
                if in_rect(pt, NB['zufahrt']['rect'], 0.0): viol.append((S['id'], 'in Zufahrt'))
                for key in ('garage', 'muell_fahrradraum'):
                    if in_rect(pt, NB[key]['rect'], 0.0): viol.append((S['id'], 'im Nebengebäude (Außensymbol)'))
    return n, viol

# ------------------------------------------------------------------ Aufbau
def build_all():
    PL = OrderedDict()
    for fl in FLOORS:
        P = Plan(fl); eq_rooms(P); eq_core(P); eq_exterior_house(P); PL[fl] = P
    PL['LP'] = build_site()
    return PL

# ------------------------------------------------------------------ Zeichnung Geschosse
S_ = 38; MX = 70; MT = 130
def tx(x): return MX + x * S_
WALLC = {'AW': '#111', 'WTW/KW': '#3a3a3a', 'TIW': '#707070', 'NIW': '#a6a6a6'}
WHGC = {'Whg 1': '#fff6dc', 'Whg 3': '#fff6dc', 'Whg 2': '#e4f0ff', 'Whg 4': '#e4f0ff', 'PH': '#ffecec', 'Kern': '#ececec'}
SWLAB = {'Ausschalter': 'S', 'Wechselschalter': 'W', 'Serienschalter': 'S2', 'Taster': 'T', 'Torsteuertaster': 'T', 'Schalter Außenleuchte': 'S', 'Wechselschalter Bett': 'W'}

def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def sym_svg(S, X, Y, legend=False, sc=None):
    sc = sc or S_
    """Symbol als SVG; X,Y: Meter->Pixel (Y mit Spiegelung)."""
    k = S['kind']; d = K[k]; c = d['color']; cx, cy = X(S['x']), Y(S['y']); sh = d['shape']; lab = d['label']; o = ''
    if k == 'S': lab = SWLAB.get(S.get('sub', ''), 'S')
    if sh == 'lamp':
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="#fff" stroke="{c}" stroke-width="1.8"/><path d="M{cx-4:.1f},{cy-4:.1f}L{cx+4:.1f},{cy+4:.1f}M{cx-4:.1f},{cy+4:.1f}L{cx+4:.1f},{cy-4:.1f}" stroke="{c}" stroke-width="1.3"/>'
    elif sh == 'lampP':
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.5" fill="#fff" stroke="{c}" stroke-width="1.8"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="{c}"/>'
    elif sh == 'lampW':
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#fff" stroke="{c}" stroke-width="1.8"/><path d="M{cx-5:.1f},{cy:.1f}H{cx+5:.1f}" stroke="{c}" stroke-width="1.5"/>'
    elif sh in ('lampA', 'lampM'):
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{6 if sh=="lampA" else 5}" fill="{c}" stroke="#fff" stroke-width="1"/><path d="M{cx-4:.1f},{cy-4:.1f}L{cx+4:.1f},{cy+4:.1f}M{cx-4:.1f},{cy+4:.1f}L{cx+4:.1f},{cy-4:.1f}" stroke="#fff" stroke-width="1.2"/>'
    elif sh == 'lampN':
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="#fff" stroke="{c}" stroke-width="1.8"/><text x="{cx:.1f}" y="{cy+3:.1f}" text-anchor="middle" font-size="8" font-weight="bold" fill="{c}">N</text>'
    elif sh == 'rect':
        o = f'<rect x="{cx-7:.1f}" y="{cy-5.5:.1f}" width="14" height="11" fill="#fff" stroke="{c}" stroke-width="1.8"/><text x="{cx:.1f}" y="{cy+3:.1f}" text-anchor="middle" font-size="8" font-weight="bold" fill="{c}">{lab}</text>'
    elif sh == 'circ':
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.5" fill="{c}" stroke="#fff" stroke-width="1"/><text x="{cx:.1f}" y="{cy+2.8:.1f}" text-anchor="middle" font-size="{6.5 if len(lab)>1 else 8}" font-weight="bold" fill="#fff">{lab}</text>'
    elif sh == 'sock':
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{c}" stroke="#fff" stroke-width="1"/><path d="M{cx-2:.1f},{cy-2:.1f}v4M{cx+2:.1f},{cy-2:.1f}v4" stroke="#fff" stroke-width="1.2"/>'
    elif sh == 'sockK':
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.5" fill="{c}" stroke="#fff" stroke-width="1"/><text x="{cx:.1f}" y="{cy+2.8:.1f}" text-anchor="middle" font-size="7.5" font-weight="bold" fill="#fff">{lab}</text>'
    elif sh == 'sq':
        o = f'<rect x="{cx-7:.1f}" y="{cy-7:.1f}" width="14" height="14" fill="{c}" stroke="#fff" stroke-width="1"/><text x="{cx:.1f}" y="{cy+2.8:.1f}" text-anchor="middle" font-size="{6.2 if len(lab)>1 else 8}" font-weight="bold" fill="#fff">{lab}</text>'
    elif sh == 'tri':
        o = f'<path d="M{cx:.1f},{cy-7:.1f}L{cx+7:.1f},{cy+6:.1f}L{cx-7:.1f},{cy+6:.1f}Z" fill="{c}" stroke="#fff" stroke-width="1"/><text x="{cx:.1f}" y="{cy+4.8:.1f}" text-anchor="middle" font-size="6" font-weight="bold" fill="#fff">{lab}</text>'
    elif sh == 'ev':
        o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="{c}" stroke="#fff" stroke-width="1.2"/><path d="M{cx+1:.1f},{cy-5:.1f}L{cx-2.5:.1f},{cy+0.5:.1f}H{cx+0.5:.1f}L{cx-1:.1f},{cy+5:.1f}L{cx+3:.1f},{cy-1:.1f}H{cx:.1f}Z" fill="#fff"/>'
    elif sh in ('box', 'floor', 'floorR'):
        dims = S.get('dims') or (0.5, 0.22)
        if legend: wpx, hpx, vert = 24, 12, False
        else:
            sd = (S.get('wall') or {}).get('side', 'S'); vert = sd in 'WE'
            wpx, hpx = (dims[1] * sc, dims[0] * sc) if vert else (dims[0] * sc, dims[1] * sc)
            if sh == 'box' and S.get('wall') and S['wall'].get('face'):
                fx, fy = S['wall']['face']; nx, ny = SIDE_N[sd]; dep = dims[1] / 2
                cx, cy = X(fx + nx * dep), Y(fy + ny * dep)
        if sh == 'floorR':
            o = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{dims[0]*sc/2 if not legend else 8:.1f}" fill="#e3e8ee" stroke="{c}" stroke-width="1.6" stroke-dasharray="4 2"/><text x="{cx:.1f}" y="{cy+3:.1f}" text-anchor="middle" font-size="8" font-weight="bold" fill="{c}">{lab}</text>'
        else:
            fill = '#e3e8ee' if sh == 'floor' else (c if k not in ('MV', 'DV', 'PVL') else '#fff')
            tcol = c if sh == 'floor' or k in ('MV', 'DV') else '#fff'
            if k == 'PVL': fill = '#e6a800'; tcol = '#fff'
            rot = f' transform="rotate(-90 {cx:.1f} {cy:.1f})"' if vert and wpx < hpx and len(lab) > 2 else ''
            if vert and len(lab) > 2: tcol_ = tcol; rot = f' transform="rotate(-90 {cx:.1f} {cy:.1f})"'
            fs = 8 if min(wpx, hpx) >= 8 else 6.5
            o = (f'<rect x="{cx-wpx/2:.1f}" y="{cy-hpx/2:.1f}" width="{wpx:.1f}" height="{hpx:.1f}" fill="{fill}" stroke="{c}" stroke-width="1.5"{"" if sh!="floor" else " stroke-dasharray=\"4 2\""}/>'
                 f'<text x="{cx:.1f}" y="{cy+2.8:.1f}" text-anchor="middle" font-size="{fs}" font-weight="bold" fill="{tcol}"{rot}>{lab}</text>')
    return o

def door_svg(t, X, Y, rooms):
    orient = 'h' if t['wand_richtung'].startswith('x') else 'v'
    c = t['wand_koordinate']; mid = t['position_mitte'][0 if orient == 'h' else 1]; w = t['breite_m']; lo, hi = mid - w / 2, mid + w / 2
    th = 0.25 * S_
    for rid in t['verbindung']:
        if rid in rooms:
            R = rooms[rid]; sd = {'h': ('S', 'N'), 'v': ('W', 'E')}[orient]
            for q in sd:
                coord = {'S': R.rect[1], 'N': R.rect[3], 'W': R.rect[0], 'E': R.rect[2]}[q]
                if abs(coord - c) < EPS: th = max(th, R.t[q] * S_)
    o = ''
    if orient == 'h': o += f'<rect x="{X(lo):.1f}" y="{Y(c)-th/2-.5:.1f}" width="{w*S_:.1f}" height="{th+1:.1f}" fill="#fff"/>'
    else: o += f'<rect x="{X(c)-th/2-.5:.1f}" y="{Y(hi):.1f}" width="{th+1:.1f}" height="{w*S_:.1f}" fill="#fff"/>'
    auf = t['aufschlag']
    if not auf or t['art'] == 'Öffnung':
        if t['art'] == 'Lift':
            o += (f'<line x1="{X(lo):.1f}" y1="{Y(c):.1f}" x2="{X(hi):.1f}" y2="{Y(c):.1f}" stroke="#111" stroke-width="2.5"/>')
        else:
            for pp in (lo, hi):
                if orient == 'h': o += f'<line x1="{X(pp):.1f}" x2="{X(pp):.1f}" y1="{Y(c)-th/2-2:.1f}" y2="{Y(c)+th/2+2:.1f}" stroke="#444" stroke-width="2"/>'
        return o
    hinge_lo = 'kleiner' in auf['angel']; hp = lo if hinge_lo else hi; op = hi if hinge_lo else lo
    nv = {'Nord': (0, 1), 'Süd': (0, -1), 'Ost': (1, 0), 'West': (-1, 0)}[auf['schwenkt_nach']]
    if orient == 'h': H = (hp, c); Cl = (op, c)
    else: H = (c, hp); Cl = (c, op)
    Op = (H[0] + nv[0] * w, H[1] + nv[1] * w)
    Hs, Cs, Os = (X(H[0]), Y(H[1])), (X(Cl[0]), Y(Cl[1])), (X(Op[0]), Y(Op[1]))
    cr = (Os[0] - Hs[0]) * (Cs[1] - Hs[1]) - (Os[1] - Hs[1]) * (Cs[0] - Hs[0]); sw = 1 if cr > 0 else 0
    rad = w * S_
    o += f'<path d="M{Os[0]:.1f} {Os[1]:.1f} A{rad:.1f} {rad:.1f} 0 0 {sw} {Cs[0]:.1f} {Cs[1]:.1f}" fill="none" stroke="#888" stroke-width="1" stroke-dasharray="3 2"/>'
    o += f'<line x1="{Hs[0]:.1f}" y1="{Hs[1]:.1f}" x2="{Os[0]:.1f}" y2="{Os[1]:.1f}" stroke="#222" stroke-width="{3 if t["art"] in ("Wohnungstür","Haustür") else 2}"/>'
    return o

def win_svg(R, w, X, Y):
    x0, y0, x1, y1 = R.rect; sd = w['side']; t = R.t[sd] * S_
    col = {'F': '#2a8cff', 'FT': '#0b5fd0', 'EV': '#00a6d6'}[w['art']]
    if sd in 'SN':
        yy = Y(y0 if sd == 'S' else y1); a, b = X(w['lo']), X(w['hi'])
        o = f'<rect x="{a:.1f}" y="{yy-t/2:.1f}" width="{b-a:.1f}" height="{t:.1f}" fill="#fff"/>'
        for dy in (-t / 2, 0, t / 2): o += f'<line x1="{a:.1f}" x2="{b:.1f}" y1="{yy+dy:.1f}" y2="{yy+dy:.1f}" stroke="{col}" stroke-width="1.4"/>'
    else:
        xx = X(x0 if sd == 'W' else x1); a, b = Y(w['hi']), Y(w['lo'])
        o = f'<rect x="{xx-t/2:.1f}" y="{a:.1f}" width="{t:.1f}" height="{b-a:.1f}" fill="#fff"/>'
        for dx in (-t / 2, 0, t / 2): o += f'<line x1="{xx+dx:.1f}" x2="{xx+dx:.1f}" y1="{a:.1f}" y2="{b:.1f}" stroke="{col}" stroke-width="1.4"/>'
    return o

FURNC = {'Bett': '#efe6d4', 'Sofa': '#dfe7c4', 'Esstisch': '#ecd9b6', 'Küche': '#cfd8e0', 'Insel': '#cfd8e0'}

def legend_svg(kinds, counts, x, y, colw, ncol, X_Y=None):
    o = ''; rows = (len(kinds) + ncol - 1) // ncol
    for i, k in enumerate(kinds):
        cx = x + (i // rows) * colw; cy = y + (i % rows) * 21
        S = dict(kind=k, x=0, y=0, sub='', dims=None, wall=None)
        o += sym_svg(S, lambda v: cx + 10, lambda v: cy + 8, legend=True)
        nm = K[k]['name']
        o += f'<text x="{cx+26:.1f}" y="{cy+11:.1f}" font-size="10.5" fill="#222">{esc(nm)} <tspan font-weight="bold">· {counts.get(k, 0)}</tspan></text>'
    return o, rows

def svg_floor(P):
    fl = P.fl; G = RL[fl]; ymin = -PHS if fl != 'PH' else 0.0
    X = lambda x: MX + x * S_; Y = lambda y: MT + (BD - y) * S_
    titel = {'EG': 'Erdgeschoss', 'OG1': '1. Obergeschoss', 'PH': 'Penthouse'}[fl]
    used = [k for k in K if any(s['kind'] == k for s in P.syms)]
    cnt = Counter(s['kind'] for s in P.syms)
    W = int(2 * MX + BW * S_)
    ncol = 2; rows = (len(used) + ncol - 1) // ncol
    plan_bottom = MT + (BD - ymin) * S_
    H = int(plan_bottom + 60 + rows * 21 + 70)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">', '<rect width="100%" height="100%" fill="#fff"/>']
    o.append(f'<text x="{MX}" y="32" font-size="22" font-weight="bold">Elektro-Grundplanung {titel} – ENTWURF (M ≈ 1:100)</text>')
    o.append(f'<text x="{MX}" y="54" font-size="12.5" fill="#333">Regelbasiert aus raumliste.json {RL['meta']['version']} (gen_elektro.py): {len(P.syms)} Symbole · Positionen indikativ, vom Elektroplaner zu prüfen · Normbezug (ÖVE/ÖNORM E 8015-1, E 8001) zu prüfen</text>')
    o.append(f'<text x="{MX}" y="73" font-size="11" fill="#555">Wandsymbole: Schalter an Türklinkenseite, Steckdosen an freien Wandabschnitten (nicht im Türschwenkbereich/vor Fenster/Möbel); Decke in Raummitte.</text>')
    # Terrassen
    for T in G['balkone_terrassen']:
        x0, y0, x1, y1 = T['rect']
        o.append(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*S_:.1f}" height="{(y1-y0)*S_:.1f}" fill="#e2f0d9" stroke="#7a7" stroke-dasharray="6 4"/>')
        o.append(f'<text x="{X((x0+x1)/2):.1f}" y="{Y((y0+y1)/2)+(S_*0.4 if fl=="PH" else 20):.1f}" text-anchor="middle" font-size="10.5" fill="#375">{esc(T["name"])} ({T["wohnung"]})</text>')
    # Raeume
    for R in P.rooms.values():
        x0, y0, x1, y1 = R.rect
        o.append(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*S_:.1f}" height="{(y1-y0)*S_:.1f}" fill="{WHGC.get(R.whg,"#fff")}"/>')
    for R in P.rooms.values():
        for f in R.furn:
            if f['art'] == 'Treppe': continue
            a, b, c_, d_ = f['rect']
            o.append(f'<rect x="{X(a):.1f}" y="{Y(d_):.1f}" width="{(c_-a)*S_:.1f}" height="{(d_-b)*S_:.1f}" rx="2" fill="{FURNC.get(f["art"],"#f1f1f1")}" stroke="#bbb" stroke-width=".8"/>')
    # Treppe/Lift
    for xa, xb in ((11.15, 12.3), (12.4, 13.55)):
        o.append(f'<rect x="{X(xa):.1f}" y="{Y(12.2):.1f}" width="{(xb-xa)*S_:.1f}" height="{(12.2-9.4)*S_:.1f}" fill="#fafafa" stroke="#aaa" stroke-width=".8"/>')
        for i in range(1, 10): o.append(f'<line x1="{X(xa):.1f}" x2="{X(xb):.1f}" y1="{Y(9.4+i*2.8/10):.1f}" y2="{Y(9.4+i*2.8/10):.1f}" stroke="#ccc" stroke-width=".7"/>')
    # Waende
    for w in G['waende']:
        (a, b), (c_, d_) = w['linienzug']; t = w['dicke_cm'] / 100 * S_; col = WALLC[w['typ']]
        if abs(b - d_) < EPS:
            o.append(f'<rect x="{X(min(a,c_))-t/2:.1f}" y="{Y(b)-t/2:.1f}" width="{abs(c_-a)*S_+t:.1f}" height="{t:.1f}" fill="{col}"/>')
        else:
            o.append(f'<rect x="{X(a)-t/2:.1f}" y="{Y(max(b,d_))-t/2:.1f}" width="{t:.1f}" height="{abs(d_-b)*S_+t:.1f}" fill="{col}"/>')
    for R in P.rooms.values():
        for w in R.wins: o.append(win_svg(R, w, X, Y))
    for t in G['tueren']: o.append(door_svg(t, X, Y, P.rooms))
    # Raumnamen
    for R in P.rooms.values():
        o.append(f'<text x="{X(R.cx):.1f}" y="{Y(R.cy)+3:.1f}" text-anchor="middle" font-size="{10 if min(R.rect[2]-R.rect[0],R.rect[3]-R.rect[1])>2 else 8.5}" fill="#9a9a9a" stroke="#fff" stroke-width="2.5" paint-order="stroke">{esc(R.name)}</text>')
    for whg, (xx, yy, anc) in {'Whg 1': (0.4, 13.45, 'start'), 'Whg 3': (0.4, 13.45, 'start'), 'Whg 2': (25.6, 13.45, 'end'), 'Whg 4': (25.6, 13.45, 'end'), 'PH': (0.4, 13.45, 'start')}.items():
        if any(R.whg == whg for R in P.rooms.values()):
            o.append(f'<text x="{X(xx):.1f}" y="{Y(yy)+2:.1f}" font-size="14" font-weight="bold" fill="#444" text-anchor="{anc}">{"Penthouse" if whg=="PH" else whg}</text>')
    # PH: PV-Vorbereitung
    if fl == 'PH':
        for nm, r in (('PV-Feld West', (1.0, 3.4, 10.0, 12.0)), ('PV-Feld Ost', (16.0, 3.4, 25.0, 12.0))):
            o.append(f'<rect x="{X(r[0]):.1f}" y="{Y(r[3]):.1f}" width="{(r[2]-r[0])*S_:.1f}" height="{(r[3]-r[1])*S_:.1f}" fill="#f5c400" fill-opacity=".08" stroke="#d4a000" stroke-width="2" stroke-dasharray="10 5"/>')
            o.append(f'<text x="{X((r[0]+r[2])/2):.1f}" y="{Y(r[3])+14:.1f}" text-anchor="middle" font-size="11" font-weight="bold" fill="#b88700" stroke="#fff" stroke-width="2.5" paint-order="stroke">{nm} (Dachfläche darüber, Annahme)</text>')
        pvl = [s for s in P.syms if s['kind'] == 'PVL'][0]
        for a in ((10.0, 3.8), (16.0, 3.8)):
            o.append(f'<polyline points="{X(a[0]):.1f},{Y(a[1]):.1f} {X(14.0):.1f},{Y(3.8):.1f} {X(pvl["x"]):.1f},{Y(pvl["y"]):.1f}" fill="none" stroke="#d4a000" stroke-width="2" stroke-dasharray="6 3"/>')
        o.append(f'<text x="{X(13.0):.1f}" y="{Y(3.1)+0:.1f}" text-anchor="middle" font-size="9" fill="#b88700" stroke="#fff" stroke-width="2.5" paint-order="stroke">DC-Trasse Dach → Schacht</text>')
    # Symbole: zuerst Boxen/Boden, dann Rest
    for S in sorted(P.syms, key=lambda s: 0 if K[s['kind']]['shape'] in ('box', 'floor', 'floorR') else 1): o.append(sym_svg(S, X, Y))
    if fl == 'EG':
        ht = [d for R in P.rooms.values() for d in R.doors if d['art'] == 'Haustür'][0]
        o.append(f'<line x1="{X(ht["lo"]):.1f}" x2="{X(ht["hi"]):.1f}" y1="{Y(13.19+0.5):.1f}" y2="{Y(13.19+0.5):.1f}" stroke="#4aa3df" stroke-width="3" stroke-dasharray="5 2"/>')
        o.append(f'<text x="{X(ht["lo"])-4:.1f}" y="{Y(13.19+0.5)+3:.1f}" text-anchor="end" font-size="9" fill="#2a6fa0" stroke="#fff" stroke-width="2.5" paint-order="stroke">Rinne (kein E-Teil im Rinnenbereich)</text>')
    if fl == 'PH':
        sc = [R for R in P.rooms.values() if R.id == 'K:SC'][0]; a, b, c_, d_ = sc.rect
        o.append(f'<rect x="{X(a):.1f}" y="{Y(d_):.1f}" width="{(c_-a)*S_:.1f}" height="{(d_-b)*S_:.1f}" fill="none" stroke="#c00000" stroke-width="2" stroke-dasharray="6 3"/>')
        o.append(f'<line x1="{X((a+c_)/2):.1f}" y1="{Y(b):.1f}" x2="{X((a+c_)/2):.1f}" y2="{Y(1.75):.1f}" stroke="#c00000" stroke-width="1.2"/>')
        o.append(f'<text x="{X((a+c_)/2):.1f}" y="{Y(1.55):.1f}" text-anchor="middle" font-size="10" font-weight="bold" fill="#c00000" stroke="#fff" stroke-width="3" paint-order="stroke">Revisionszugang Schacht PH: OFFEN (Lage/Tür nicht festgelegt)</text>')
    # Nordpfeil + Masse
    o.append(f'<g transform="translate({X(26)+22},{Y(BD)+6})"><path d="M0 28 L0 0 M0 0 l-5 9 m5 -9 l5 9" stroke="#000" fill="none" stroke-width="2"/><text x="-4" y="44" font-size="13" font-weight="bold">N</text></g>')
    ly = plan_bottom + 28
    o.append(f'<text x="{MX}" y="{ly}" font-size="14" font-weight="bold">Legende (Anzahl in diesem Plan)</text>')
    lg, _ = legend_svg(used, cnt, MX, ly + 12, (W - 2 * MX) / ncol, ncol)
    o.append(lg)
    ly2 = ly + 12 + rows * 21 + 18
    o.append(f'<text x="{MX}" y="{ly2}" font-size="11" fill="#555">Schalter: S Ausschalter · W Wechsel · S2 Serie · T Taster. Möbel schematisch aus raumliste.json; Küchen-/Geräteanschlüsse am Möbelstandort. Ein Symbol = eine Stelle (Steckdose: Stelle 1–3fach).</text>')
    o.append('</svg>')
    return '\n'.join(o), W, H

# ------------------------------------------------------------------ Zeichnung Lageplan
def svg_site(PL):
    P = PL['LP']; PEG = PL['EG']
    Ss = 96 / 25.4 * 1000 / 200; MXs, MTs = 70, 150
    X = lambda x: MXs + x * Ss; Y = lambda y: MTs + (40 - y) * Ss
    inset_x0 = int(MXs + 54 * Ss + 60); IS = 52
    W = inset_x0 + int(7.4 * IS) + 40
    used = [k for k in K if any(s['kind'] == k for s in P.syms)]
    cnt = Counter(s['kind'] for s in P.syms)
    ncol = 2; rows = (len(used) + ncol - 1) // ncol
    H = int(MTs + 40 * Ss + 70 + rows * 21 + 80)
    def rect(r, **kw):
        a = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
        return f'<rect x="{X(r[0]):.1f}" y="{Y(r[3]):.1f}" width="{(r[2]-r[0])*Ss:.1f}" height="{(r[3]-r[1])*Ss:.1f}" {a}/>'
    def tx_(x, y, t, fs=11, anchor='middle', fill='#222', bold=False, rot=None):
        tr = f' transform="rotate({rot} {X(x):.1f} {Y(y):.1f})"' if rot else ''
        return f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="{fs}" text-anchor="{anchor}" fill="{fill}"{" font-weight=\"bold\"" if bold else ""}{tr}>{esc(t)}</text>'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">', '<rect width="100%" height="100%" fill="#fff"/>']
    o.append(f'<text x="{MXs}" y="32" font-size="22" font-weight="bold">Elektro-Lageplan (Garage, Carport, Außenanlage) – ENTWURF (M 1:200)</text>')
    o.append(f'<text x="{MXs}" y="54" font-size="12.5" fill="#333">Grundlage lageplan.json v3 / raumliste.json {RL['meta']['version']}. {len(P.syms)} Symbole außerhalb des Hauses (Zählung: Plan Lageplan). Positionen indikativ, vom Elektroplaner zu prüfen.</text>')
    o.append(f'<text x="{MXs}" y="76" font-size="12.5" font-weight="bold" fill="#b00000">ANNAHMEN: Weg an der Ostgrenze (vom Auftraggeber zu bestätigen), Netzanschlusspunkt Ostgrenze y = 4 m, Trassen schematisch.</text>')
    o.append(f'<text x="{MXs}" y="96" font-size="11" fill="#555">Garage-/Müllraum-Innenausstattung siehe Detail rechts (M ≈ 1:75). Hauseinführung Süd (Bodenplatte) → Technikraum EG. E-Ladeinfrastruktur nur Leerverrohrung (12 Stellplätze).</text>')
    N = NB
    o.append(rect(N['weg']['rect'], fill='#cfcfcf', stroke='#888'))
    o.append(tx_(53.2, 12, 'Öffentlicher Weg (Annahme)', 11, fill='#333', rot=-90))
    o.append(rect(GR_RECT, fill='#eef5e6', stroke='#000', stroke_width=2.5))
    for key in ('vorplatz', 'fahrgasse_nord'): o.append(rect(N[key]['rect'], fill='#dadada', stroke='#999'))
    o.append(rect(N['zufahrt']['rect'], fill='#c4c4c4', stroke='#888'))
    for f in N['fussweg']: o.append(rect(f['rect'], fill='#f1e4c2', stroke='#b8a060'))
    for sp in N['stellplaetze']:
        o.append(rect(sp['rect'], fill='#fff' if sp['typ'] != 'Garage' else '#f4d9a8', stroke='#777', stroke_width=1))
    o.append(rect(N['carport']['rect'], fill='none', stroke='#2a7a2a', stroke_width=2, stroke_dasharray='10 3'))
    o.append(rect(N['garage']['rect'], fill='#f4d9a8', stroke='#000', stroke_width=3)); o.append(rect(N['muell_fahrradraum']['rect'], fill='#e8e0c8', stroke='#000', stroke_width=3))
    o.append(tx_(43.7, 10.2, 'Garage', 11, bold=True)); o.append(tx_(44.2, 6.4, 'Müll/Fahrrad', 9))
    o.append(rect((41.2, 7.5, 47.2, 13.15), fill='none', stroke='#c00000', stroke_width=1.6, stroke_dasharray='6 3'))
    o.append(tx_(44.2, 9.0, 'Gehtür/Zugang', 9, fill='#c00000', bold=True)); o.append(tx_(44.2, 8.55, 'Garage: OFFEN', 9, fill='#c00000', bold=True))
    o.append(rect((12.2, 2.3, 19.8, 4.9), fill='none', stroke='#c00000', stroke_width=1.8, stroke_dasharray='7 4'))
    o.append(tx_(16.0, 3.45, 'Wärmepumpen-Außeneinheit', 10, fill='#c00000', bold=True))
    o.append(tx_(16.0, 2.95, 'Position OFFEN (Schall/Abstand)', 9, fill='#c00000'))
    o.append(tx_(16.0, 2.5, 'kein Symbol gezählt', 9, fill='#c00000'))
    gy = N['garage']['rect'][3] + 0.125 + 0.22
    o.append(f'<line x1="{X(N["garage"]["rect"][0]):.1f}" x2="{X(N["garage"]["rect"][2]):.1f}" y1="{Y(gy):.1f}" y2="{Y(gy):.1f}" stroke="#4aa3df" stroke-width="3" stroke-dasharray="5 2"/>')
    o.append(f'<line x1="{X(41.4-0.125-0.25):.1f}" x2="{X(41.4-0.125-0.25):.1f}" y1="{Y(6.2):.1f}" y2="{Y(7.2):.1f}" stroke="#4aa3df" stroke-width="3" stroke-dasharray="5 2"/>')
    o.append(tx_(44.2, 13.9, 'Rinne vor Garagentor (v3, kein E-Teil im Rinnenbereich)', 8.5, fill='#2a6fa0'))
    o.append(rect(HAUS, fill='#f0d4b8', stroke='#000', stroke_width=3))
    o.append(tx_(25, 15.0, 'Wohnhaus 26 × 13 m', 15, bold=True))
    # PV
    for nm, r in (('PV-Feld West', (13.0, 11.4, 22.0, 20.0)), ('PV-Feld Ost', (28.0, 11.4, 37.0, 20.0))):
        o.append(rect(r, fill='#f5c400', fill_opacity='.18', stroke='#d4a000', stroke_width=2, stroke_dasharray='9 4'))
        o.append(tx_((r[0] + r[2]) / 2, (r[1] + r[3]) / 2 + 0.3, nm + ' (Flachdach, Annahme)', 10, fill='#8a6400', bold=True))
    o.append(tx_(25, 17.2, 'Kern/Aufbauten', 9, fill='#7a5a00'))
    for nm, r in (('Terrasse/Balkon', (12, 5.8, 23, 8)), ('Terrasse/Balkon', (27, 5.8, 38, 8))): o.append(rect(r, fill='#d9eccf', stroke='#6a6', stroke_opacity='.8')); o.append(tx_((r[0]+r[2])/2, 6.8, nm, 9, fill='#375'))
    # Trassen
    for t in P.trassen:
        o.append('<polyline points="' + ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in t['pts']) + f'" fill="none" stroke="{t["color"]}" stroke-width="2.6" stroke-dasharray="9 5"/>')
    for st in P.stubs:
        o.append('<polyline points="' + ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in st) + '" fill="none" stroke="#00897b" stroke-width="1.8" stroke-dasharray="4 3"/>')
    o.append(tx_(33.0, 3.5, 'Netzzuleitung + Versorgung Nebengebäude (Erdkabel/Leerrohr, Annahme)', 10, fill='#a02020'))
    o.append(tx_(41.0, 31.0, 'EV-Leerrohrtrasse', 10, fill='#00695c', rot=-90, anchor='middle'))
    o.append(tx_(26.3, 24.9, 'Haustür Nord (GA, Außenleuchte, Melder: siehe Plan EG)', 9.5, fill='#444', anchor='middle'))
    # Symbole (Haus: nur Haustür aus Plan EG)
    for S in PEG.syms:
        if S['raum'] == 'A-HT':
            Q = dict(S); Q['x'] += OFFX; Q['y'] += OFFY; o.append(sym_svg(Q, X, Y))
    for S in P.syms:
        if S['raum'] in ('N:GA', 'N:MR'): continue
        o.append(sym_svg(S, X, Y))
    # Masstab
    o.append(f'<g transform="translate({MXs},{MTs+40*Ss+28})"><rect x="0" y="0" width="{5*Ss:.1f}" height="5" fill="#000"/><rect x="{5*Ss:.1f}" y="0" width="{5*Ss:.1f}" height="5" fill="#bbb"/><text x="0" y="18" font-size="10">0</text><text x="{5*Ss-3:.1f}" y="18" font-size="10">5</text><text x="{10*Ss-6:.1f}" y="18" font-size="10">10 m</text></g>')
    o.append(f'<g transform="translate({X(54)-30},{MTs+10})"><path d="M0 28 L0 0 M0 0 l-5 9 m5 -9 l5 9" stroke="#000" fill="none" stroke-width="2"/><text x="-4" y="44" font-size="13" font-weight="bold">N</text></g>')
    # Trassenlegende
    ly = MTs + 40 * Ss + 62
    o.append(f'<text x="{MXs}" y="{ly}" font-size="14" font-weight="bold">Legende (Anzahl im Lageplan inkl. Garage/Müllraum)</text>')
    lg, _ = legend_svg(used, cnt, MXs, ly + 12, 420, ncol); o.append(lg)
    ty = ly + 12 + rows * 21 + 20
    xx = MXs
    for t in P.trassen:
        o.append(f'<line x1="{xx}" x2="{xx+34}" y1="{ty-4}" y2="{ty-4}" stroke="{t["color"]}" stroke-width="2.6" stroke-dasharray="9 5"/><text x="{xx+40}" y="{ty}" font-size="10.5">{esc(t["typ"])}</text>'); xx += 330
    # ---- Detail Garage / Müllraum
    gx0, gy0, gx1, gy1 = 40.4, 4.8, 47.8, 14.3
    iy0 = 150
    Xi = lambda x: inset_x0 + (x - gx0) * IS; Yi = lambda y: iy0 + (gy1 - y) * IS
    o.append(f'<text x="{inset_x0}" y="{iy0-18}" font-size="14" font-weight="bold">Detail Garage + Müll-/Fahrradraum (M ≈ 1:75)</text>')
    o.append(f'<rect x="{Xi(gx0)}" y="{Yi(gy1)}" width="{(gx1-gx0)*IS:.1f}" height="{(gy1-gy0)*IS:.1f}" fill="#eef5e6" stroke="#999"/>')
    def rect_i(r, **kw):
        a = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
        return f'<rect x="{Xi(r[0]):.1f}" y="{Yi(r[3]):.1f}" width="{(r[2]-r[0])*IS:.1f}" height="{(r[3]-r[1])*IS:.1f}" {a}/>'
    o.append(rect_i((gx0, 13.0, gx1, 14.3), fill='#dadada')); o.append(rect_i((gx0, 6.1, 41.4, 7.3), fill='#f1e4c2', stroke='#b8a060'))
    for key in ('garage', 'muell_fahrradraum'):
        r = N[key]['rect']; o.append(rect_i(r, fill='#faf3e3' if key == 'garage' else '#f1ecdc', stroke='#111', stroke_width=0.25 * IS))
    for sp in N['stellplaetze'][:2]:
        o.append(rect_i(sp['rect'], fill='none', stroke='#aaa', stroke_dasharray='5 4', stroke_width=1.2))
        o.append(f'<text x="{Xi((sp["rect"][0]+sp["rect"][2])/2):.1f}" y="{Yi(9.6):.1f}" text-anchor="middle" font-size="11" fill="#999">{sp["id"][3:]}</text>')
    ga = N['garage']['rect']
    for d in P.rooms['N:GA'].doors:
        o.append(f'<rect x="{Xi(d["lo"]):.1f}" y="{Yi(ga[3])-0.125*IS-1:.1f}" width="{d["w"]*IS:.1f}" height="{0.25*IS+2:.1f}" fill="#fff" stroke="#c07000" stroke-dasharray="6 3" stroke-width="1.5"/>')
        o.append(f'<text x="{Xi(d["mid"]):.1f}" y="{Yi(ga[3])+(-0.125*IS-5):.1f}" text-anchor="middle" font-size="9" fill="#a05800">Sektionaltor 2,5 m (Annahme)</text>')
    md = P.rooms['N:MR'].doors[0]; mu = N['muell_fahrradraum']['rect']
    o.append(f'<rect x="{Xi(mu[0])-0.125*IS-1:.1f}" y="{Yi(md["hi"]):.1f}" width="{0.25*IS+2:.1f}" height="{md["w"]*IS:.1f}" fill="#fff"/>')
    Hh = (Xi(mu[0]), Yi(md['lo'])); Oo = (Xi(mu[0] + md['w']), Yi(md['lo'])); Cc = (Xi(mu[0]), Yi(md['hi']))
    o.append(f'<path d="M{Oo[0]:.1f} {Oo[1]:.1f} A{md["w"]*IS:.1f} {md["w"]*IS:.1f} 0 0 0 {Cc[0]:.1f} {Cc[1]:.1f}" fill="none" stroke="#888" stroke-dasharray="3 2"/><line x1="{Hh[0]:.1f}" y1="{Hh[1]:.1f}" x2="{Oo[0]:.1f}" y2="{Oo[1]:.1f}" stroke="#222" stroke-width="2.5"/>')
    o.append(f'<text x="{Xi(44.2):.1f}" y="{Yi(12.3)+0:.1f}" text-anchor="middle" font-size="9" fill="#777"></text>')
    for S in sorted([s for s in P.syms if s['raum'] in ('N:GA', 'N:MR')], key=lambda s: 0 if K[s['kind']]['shape'] in ('box',) else 1): o.append(sym_svg(S, Xi, Yi, sc=IS))
    o.append(f'<text x="{Xi(44.2):.1f}" y="{Yi(8.4):.1f}" text-anchor="middle" font-size="10" fill="#555">Garage 2 Stellplätze 5,6 × 5,4 m</text>')
    o.append(f'<text x="{Xi(44.2):.1f}" y="{Yi(5.85):.1f}" text-anchor="middle" font-size="10" fill="#555">Müll-/Fahrradraum 5,6 × 2,2 m</text>')
    o.append(f'<text x="{inset_x0}" y="{Yi(gy0)+20:.1f}" font-size="10" fill="#555">Wandstärke Nebengebäude 0,25 m, Tor- und Türmaße = Annahme.</text>')
    o.append(f'<text x="{inset_x0}" y="{Yi(gy0)+34:.1f}" font-size="10" fill="#a00">Garage ohne Gehtür laut Lageplan: Zugang/Fluchtweg OFFEN</text>')
    o.append(f'<text x="{inset_x0}" y="{Yi(gy0)+48:.1f}" font-size="10" fill="#a00">(offener Punkt; Raumliste/Lageplan unverändert).</text>')
    o.append('</svg>')
    return '\n'.join(o), W, H

# ------------------------------------------------------------------ Auswertung
WHGS = ['Whg 1', 'Whg 2', 'Whg 3', 'Whg 4', 'PH', 'Allgemein']
WNAME = {'Whg 1': 'Whg 1 (EG)', 'Whg 2': 'Whg 2 (EG)', 'Whg 3': 'Whg 3 (OG1)', 'Whg 4': 'Whg 4 (OG1)', 'PH': 'Penthouse', 'Allgemein': 'Allgemein/Außen'}

def whg_of(P, S):
    if S['raum'] in P.rooms:
        w = P.rooms[S['raum']].whg
        return 'Allgemein' if w in ('Kern', 'Allgemein') else w
    E = next(e for e in P.ext if e['id'] == S['raum'])
    return E['whg']

def raum_name(P, S):
    if S['raum'] in P.rooms: return P.rooms[S['raum']].name
    return next(e for e in P.ext if e['id'] == S['raum'])['name']

def all_syms(PL):
    out = []
    for fl, P in PL.items():
        for S in P.syms:
            Q = dict(S); Q['wohnung'] = whg_of(P, S); Q['raum_name'] = raum_name(P, S); Q['kw'] = K[S['kind']]['kw']
            Q['hoehe'] = S['h'] if S['h'] is not None else K[S['kind']]['h']
            Q['ok_belag'] = BELAG_OK.get(S['raum']) if isinstance(S['h'], (int, float)) else None
            Q['ok_okff'] = round(Q['ok_belag'] + S['h'], 3) if Q['ok_belag'] is not None else None
            out.append(Q)
    return out

def completeness(PL):
    res = []
    def add(t, ok, d=''): res.append(dict(pruefung=t, ok=bool(ok), detail=d))
    syms = all_syms(PL)
    for w in ['Whg 1', 'Whg 2', 'Whg 3', 'Whg 4', 'PH']:
        for k in ('UV', 'MV', 'GS', 'TOE'):
            n = sum(1 for s in syms if s['wohnung'] == w and s['kind'] == k); add(f'{WNAME[w]}: {K[k]["name"]} = 1', n == 1, f'{n}')
    for fl in FLOORS:
        P = PL[fl]
        for R in P.rooms.values():
            ks = Counter(s['kind'] for s in P.syms if s['raum'] == R.id)
            if R.role in ('Flur', 'Schlafzimmer', 'Kinderzimmer', 'Gastzimmer') and R.nutz != 'Diele' or (R.nutz == 'Diele'):
                add(f'{fl} {R.id} {R.name}: Rauchmelder ≥ 1', ks['RM'] >= 1, str(ks['RM']))
            if R.role not in ('Lift', 'Schacht'):
                add(f'{fl} {R.id} {R.name}: Lichtauslass ≥ 1', ks['L'] + ks['LP'] >= 1, str(ks['L'] + ks['LP']))
                add(f'{fl} {R.id} {R.name}: Schalter/Melder ≥ 1', ks['S'] + ks['BM'] >= 1 or R.role == 'Technik' and ks['S'] >= 1, str(ks['S'] + ks['BM']))
                add(f'{fl} {R.id} {R.name}: Steckdose ≥ 1', ks['ST'] + ks['SK'] >= 1, str(ks['ST'] + ks['SK']))
        for E in P.ext:
            if E['kind'] == 'terrasse':
                ks = Counter(s['kind'] for s in P.syms if s['raum'] == E['id'])
                add(f'{fl} {E["id"]}: Außensteckdose + Außenleuchte', ks['SA'] >= 1 and ks['LA'] >= 1, f'SA {ks["SA"]}, LA {ks["LA"]}')
    kc = Counter(s['kind'] for s in PL['LP'].syms)
    add('Lageplan: 12 E-Ladeinfrastruktur-Leerrohr-Enden (12 Stellplätze)', kc['EV'] == 12, str(kc['EV']))
    add('Lageplan: 2 Garagentorantriebe', kc['GT'] == 2, str(kc['GT']))
    add('Technik EG: Hausanschluss, Zählerverteiler, Hauptverteiler, Wärmepumpe', all(any(s['kind'] == k and s['geschoss'] == 'EG' for s in syms) for k in ('HAK', 'ZV', 'HV', 'WP')))
    add('Steigleitung in Schacht je Geschoss', all(any(s['kind'] == 'SL' and s['geschoss'] == f for s in syms) for f in FLOORS))
    add('PV-Vorbereitung: DC-Leerrohr Dachdurchführung + Wechselrichter-Platz PH', any(s['kind'] == 'PVL' for s in syms) and any(s['kind'] == 'WR' for s in syms))
    add('Platzierung ohne Warnung (alle Soll-Stellen gefunden)', not any(P.warn for P in PL.values()), '; '.join(w for P in PL.values() for w in P.warn))
    return res

def leistung(syms):
    per = {}
    for w in WHGS:
        per[w] = round(sum(s['kw'] for s in syms if s['wohnung'] == w and s['kind'] != 'EV'), 1)
    ev = sum(s['kw'] for s in syms if s['kind'] == 'EV')
    return per, ev

def build_stats(PL, syms):
    kinds = [k for k in K if any(s['kind'] == k for s in syms)]
    je_whg = OrderedDict()
    for k in kinds: je_whg[k] = {w: sum(1 for s in syms if s['kind'] == k and s['wohnung'] == w) for w in WHGS}; je_whg[k]['gesamt'] = sum(je_whg[k].values())
    je_raum = []
    for fl, P in PL.items():
        ids = list(P.rooms.keys()) + [e['id'] for e in P.ext]
        for rid in ids:
            ss = [s for s in syms if s['geschoss'] == fl and s['raum'] == rid]
            if not ss: continue
            c = Counter(s['kind'] for s in ss)
            rm = P.rooms.get(rid)
            je_raum.append(dict(geschoss=fl if fl != 'LP' else 'Lageplan', raum_id=rid, raum=ss[0]['raum_name'], wohnung=ss[0]['wohnung'], flaeche_m2=(rm.A if rm else None),
                                rolle=(rm.role if rm else 'Außen'), stueckzahlen={k: c[k] for k in K if c[k]}, summe=sum(c.values())))
    return kinds, je_whg, je_raum

HOEHEN_TXT = [('Deckenauslass/-melder', 'lichte Höhe 2,61 m über OKFF (EG ±0,00 / OG1 +3,10 / PH +6,20; HOEHEN.md)'),
              ('Schalter/Taster', '1,05 m über OKFF (Annahme)'), ('Steckdosen Wohnräume', '0,30 m'), ('Steckdosen Bad/Küche (Arbeitsplatte)', '1,10 m'),
              ('Gegensprechstelle, Türöffner-Taster, Raumthermostat, Verteiler-Oberkante', '1,50 m'), ('Wandauslass Spiegel / Arbeitsplatte', '1,90 m / 0,50 m'),
              ('Außensteckdose / Außenleuchte Fassade', '0,50 m / 2,20 m über Belag-OK (v3: Terrasse EG −0,20, Balkon OG1 +3,07, Dachterrasse PH +6,168, Haustür/Garage/Müllraum-Zugang −0,02; Gelände an der Fassade −0,30)'), ('Liftgrube', '−1,50 m unter OKFF EG (Annahme, Hersteller)'),
              ('Hauseinführung', 'unter Bodenplatte (OKRD −0,16, Unterkante BP −0,56), Annahme')]

def write_json(PL, syms, stats, comp, ver, leist):
    kinds, je_whg, je_raum = stats
    per, ev = leist
    D = OrderedDict()
    D['meta'] = OrderedDict(projekt='Mehrparteienhaus St. Veit an der Glan – Elektro-Grundplanung (ENTWURF, vom Elektroplaner zu prüfen)', stand=RL['meta']['stand'], quelle=['entwurf_final/raumliste.json (' + RL['meta']['version'] + ')', 'lageplan/lageplan.json (v3)'],
                            erzeugt_von='gen_elektro.py', koordinaten='Geschosse: lokale Hausmeter (x West→Ost 0–26, y Süd→Nord 0–13), Lageplan: absolute Grundstücksmeter; Symbolposition = Zeichenmittelpunkt, Wandsymbole 0,15 m von der Wandfläche',
                            status='Entwurf, nicht ausführungsreif; Normbezüge (ÖVE/ÖNORM E 8015-1, E 8001) nur zu prüfen')
    D['mindestausstattung_annahme'] = ROLE_TEXT
    D['symbolkatalog'] = OrderedDict((k, dict(name=v['name'], kategorie=v['kat'], montagehoehe=v['h'], leistung_kw_annahme=v['kw'])) for k, v in K.items())
    D['stueckzahlen_je_wohnung'] = je_whg
    D['stueckzahlen_je_raum'] = je_raum
    D['stueckzahlen_gesamt'] = OrderedDict((k, je_whg[k]['gesamt']) for k in kinds)
    D['stueckzahlen_je_geschoss'] = {fl: dict(Counter(s['kind'] for s in syms if s['geschoss'] == fl)) for fl in PL}
    D['leistung_annahme'] = leist_dict(per, ev, syms)
    D['pruefung'] = OrderedDict(automatisch=ver, vollstaendigkeit=comp)
    D['trassen_lageplan'] = [dict(typ=t['typ'], punkte_abs=t['pts']) for t in PL['LP'].trassen] + [dict(typ='EV-Stichleitung', punkte_abs=st) for st in PL['LP'].stubs]
    D['offene_punkte_v3'] = [
        dict(id='OP-1', punkt='Gehtür/Zugang zur Garage', status='offen', hinweis='Raumliste/Lageplan unverändert (nur 2 Sektionaltore, keine Gehtür); Torsteuertaster/Beleuchtung/Notentriegelung/Fluchtweg nach Festlegung', plan='Lageplan (rot gestrichelt)'),
        dict(id='OP-2', punkt='Revisionszugang Schacht PH', status='offen', hinweis='PH-Schacht (K:SC) ohne Tür in Raumliste; Zugänglichkeit SL/PVL und Wartungsleuchte hängt davon ab', plan='Plan PH (rot gestrichelt)'),
        dict(id='OP-3', punkt='Wärmepumpen-Außeneinheit', status='offene Position', hinweis='Im Lageplan nicht verortet (Schall/Abstand, Leitungsweg zur Technik EG); rot gestrichelte Fläche ohne Symbol, nicht gezählt', plan='Lageplan (grobe Zone südlich Haus, unverbindlich)')]
    D['pv_vorbereitung'] = dict(felder_haus_lokal=[[1.0, 3.4, 10.0, 12.0], [16.0, 3.4, 25.0, 12.0]], flaeche_m2_gesamt=round(2 * 9.0 * 8.6, 1), leistung_kwp_annahme=20,
                                hinweis='Aufständerung O/W auf Flachdach/Substrat (Annahme), Statik/Gründach/Attika/Absturzsicherung zu prüfen; DC-Leerrohre Dach → Schacht → Technik PH')
    D['symbole'] = [OrderedDict(id=s['id'], typ=s['kind'], geschoss=s['geschoss'] if s['geschoss'] != 'LP' else 'Lageplan', raum_id=s['raum'], raum=s['raum_name'], wohnung=s['wohnung'], x=s['x'], y=s['y'],
                                wand=(dict(seite=s['wall']['side'], pos=s['wall']['s']) if s['wall'] else None), variante=s['sub'] or None, hoehe=s['hoehe'], hoehe_ueber_belag_bezug_okff_m=s['ok_okff'], bemerkung=s['note'] or None,
                                ausnahme=s['ausnahme'] or None, leistung_kw=s['kw']) for s in syms]
    json.dump(D, open(os.path.join(HERE, 'elektro.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

BEDARF_G = 0.6; GLEICHZ_WHG = 0.55; EV_LM = 0.25
def leist_dict(per, ev, syms):
    whg_b = {w: round(per[w] * BEDARF_G, 1) for w in WHGS[:5]}
    sum_whg = round(sum(whg_b.values()) * GLEICHZ_WHG, 1)
    allg = round(per['Allgemein'] * 0.7, 1)
    ev_b = round(ev * EV_LM, 1)
    return OrderedDict(
        annahmen=['Anschlusswerte je Symbol pauschal (siehe symbolkatalog.leistung_kw_annahme), Steckdosen 0,3 kW je Stelle pauschal (nicht 3,68 kW Nennwert)', f'Wohnungsbedarf = {BEDARF_G} × Anschlusswert; Gleichzeitigkeit 5 Wohnungen {GLEICHZ_WHG} (Annahme)', 'Allgemein/Außen: 0,7 × Anschlusswert', f'E-Ladeinfrastruktur: 12 × 11 kW = {ev:.0f} kW im Endausbau, mit Lastmanagement {int(EV_LM*100)} % gleichzeitig (Annahme)', 'PV 20 kWp ist Einspeiser, nicht im Bezug enthalten', 'Alle Werte nur Größenordnung; Netzanfrage und Berechnung durch Elektroplaner'],
        anschlusswert_kw=per, bedarf_wohnung_kw=whg_b, bedarf_wohnungen_gleichzeitig_kw=sum_whg, bedarf_allgemein_kw=allg, ev_installiert_kw=ev, ev_bedarf_lastmanagement_kw=ev_b,
        bedarf_gesamt_kw=round(sum_whg + allg + ev_b, 1), hausanschluss_grob_kw='ca. ' + str(int(math.ceil((sum_whg + allg + ev_b) / 10.0) * 10)) + ' kW (≈ ' + str(int(math.ceil((sum_whg + allg + ev_b) * 1000 / (math.sqrt(3) * 400) / 10.0) * 10)) + ' A bei 3~ 400 V), Annahme')

def write_md(PL, syms, stats, comp, ver, leist):
    kinds, je_whg, je_raum = stats
    per, ev = leist
    L = leist_dict(per, ev, syms)
    nviol = sum(len(v['verstoesse']) for v in ver.values())
    tot = len(syms)
    T = lambda t: t
    o = []
    o.append('# Elektro-Grundplanung – Mehrparteienhaus St. Veit an der Glan (ENTWURF)\n')
    o.append('> **Status: Entwurf, vom Elektroplaner/Elektriker zu prüfen und zu dimensionieren – nicht ausführungsreif.** Alles mit **(Annahme)** ist aus den Unterlagen nicht belegt. Normbezüge (ÖVE/ÖNORM E 8015-1, E 8001 bzw. Nachfolgenormen, OIB-Richtlinien) sind durchgehend **zu prüfen**; es werden keine Normwerte behauptet. Die Mindestausstattung in Abschnitt 3 ist eine Planungsannahme, kein Normnachweis.\n')
    o.append('Verbindliche Quellen: `entwurf_final/raumliste.json` (v3: Räume, Türen mit Aufschlag, Fenster, Möbel, Höhen, Nebengebäude), `HOEHEN.md`, `BESCHREIBUNG.md`, Pläne EG/OG1/PH und `lageplan/lageplan.json` (Garage, Carport, Stellplätze). Außerhalb von `elektro/` wurde nichts verändert. **Stand v3** (Änderungen gegenüber v2 siehe Abschnitt 10).\n')
    o.append('Dateien: `elektro_EG|OG1|PH.svg/png`, `elektro_Lageplan.svg/png`, `elektro.json` (alle Symbole mit Koordinaten, Zählung, Prüfung), `gen_elektro.py` (Generator), `render.js` (PNG via Playwright).\n')
    o.append('## 1 Methode\n')
    o.append('`gen_elektro.py` liest alle Geometrie aus `raumliste.json` / `lageplan.json` und platziert Symbole regelbasiert:\n')
    o.append('- **Schalter** an der Türklinkenseite (Gegenseite der Angel laut `aufschlag`) in dem Raum, in den die Tür aufschlägt (bzw. bei Öffnungen und Türen zu Flur/Stiegenhaus); Räume mit mehreren Zugängen erhalten Wechselschalter, Flure Taster (Wohnungstür + Flurenden/-mitte).')
    o.append('- **Steckdosen** an freien Wandabschnitten: ausgeschlossen sind Türlaibung (+0,12 m), Türschwenkbereich (Viertelkreis + 0,12 m), Fenster (+0,10 m, auch Brüstungsfenster), Wandabschnitte hinter Möbeln (+0,15 m), Ecken (< 0,20 m) und im Bad der Bereich < 0,60 m um Wanne/Dusche (Annahme, Schutzbereiche zu prüfen). Verteilung nach „größter Abstand“ plus Bindung an Sofa, Esstisch, Bett, Schreibtisch, Waschtisch.')
    o.append('- **Geräteanschlüsse** (Herd, Geschirrspüler, Kühlschrank, Dunstabzug, Arbeitsplatten-/Inselsteckdosen, Waschmaschine, Trockner) am Möbelstandort aus der Raumliste (Möbel „Küche“, „Insel“, „Waschmaschine“, „Trockner“).')
    o.append('- **Deckenauslässe/Melder** im Raster, verschoben aus Türschwenkbereichen und mit Mindestabstand zu anderen Symbolen.')
    o.append(f'- **Automatische Prüfung** je Symbol (Abschnitt 8): innerhalb des Raumes (lichte Fläche abzüglich halber Wanddicke), nicht im Türschwenkbereich, nicht in Türlaibung, nicht vor Fenstern, nicht in/hinter Möbeln (Ausnahme: Anschlüsse, die zum Möbel gehören), Mindestabstand zu Nachbarsymbolen. Ergebnis: **{tot} Symbole geprüft, {nviol} Verstöße**.\n')
    o.append('## 2 Konzept\n')
    o.append('**Einspeisung (Annahme):** Netzanschlusspunkt an der Ostgrenze (der öffentliche Weg an der Ostgrenze ist laut Lageplan selbst eine Annahme), Erdkabel/Leerrohr entlang der Südseite zur **Hauseinführung** in der Südfassade bei x = 25 m (Kerngasse zwischen den Terrassen), durch die Bodenplatte unter Dusche/WC in den **Technikraum EG**. Netzbetreiber, Anschlusspunkt, Leistung und Zählerplatzvorgabe sind anzufragen.\n')
    o.append('**Technikraum EG (8,0 m², Achsmaß; lichte Fläche ca. 6,6 m²):** Hausanschlusskasten, Zählerverteiler (5 Wohnungen + Allgemein + Wärmepumpe + Lift + Reserve), Hauptverteiler Allgemeinstrom, Datenverteiler/Glasfaser-Übergabe und **Wärmepumpe-Inneneinheit** (nur elektrischer Anschluss, 8 kW Annahme). Die Aufstellung ist sehr knapp (Bedienbereich vor ZV/HV ca. 0,8 m nur mit Verzicht auf weiteres Gerät): **Pufferspeicher (ca. 500 l, Annahme) ist deshalb in der Technik OG1 vorgesehen**, Wechselrichter/Speicher der PV in der Technik PH. Die Wärmepumpen-Außeneinheit bzw. Erdsonde ist im Lageplan nicht verortet: **offene Position** (im Lageplan als rot gestrichelte Fläche ohne Symbol vermerkt, nicht mitgezählt).\n')
    o.append('**Steigleitung:** im Schacht (3,0 m², x 13–15, y 2,5–4,0) über alle Geschosse; je Geschoss Abzweigkasten (SL) auf der Ostwand. Von dort Kabeltrasse im Stiegenhaus/Flur zu den Wohnungsverteilern. PH-Schacht hat laut Raumliste keine Tür: **Revisionszugang Schacht PH ist ein offener Punkt** (im Plan PH rot markiert, Raumliste unverändert).\n')
    o.append('**Wohnungsverteiler (UV) + Medienverteiler (MV):** je Wohnung im Flur bzw. in der PH-Diele nahe der Wohnungstür, daneben **Gegensprechstelle (GS)** und **Türöffner-Taster (TÖ)**. Vor der Wohnungstür im Stiegenhaus Klingeltaster (K). **Haustür** (EG, Nordseite): Außensprechstelle/Klingeltableau, elektrischer Türöffner, Außenleuchte und Melder.\n')
    o.append('**Stiegenhaus/Lift:** LED-Leuchten mit Bewegungsmeldern (1 Melder je ca. 12 m², Annahme), Taster an den Türen, 1 Sicherheitsleuchte je Geschoss (Erfordernis zu prüfen), Rauchmelder (brandschutzrechtlich zu prüfen), Reinigungssteckdose. Lift: Schachtgrube EG (Leuchte/Steckdose, −1,50 m) und Antrieb/Steuerung im Schachtkopf PH (Annahme, Herstellerangabe maßgebend).\n')
    o.append('**Stromkreisaufteilung je Wohnung (Vorschlag, Annahme):** Licht (2 Kreise), Steckdosen Wohnen / Schlafen / Kind-Arbeiten, Küche Arbeitsfläche, Küche Kühlschrank-Dunstabzug, Herd (Kraft), Geschirrspüler, Waschmaschine, Trockner, Bad (FI), Medienverteiler, Reserve – Kreisanzahl, Schutzeinrichtungen und Selektivität vom Elektroplaner.\n')
    o.append('**Terrassen/Balkone:** je Terrasse EG und Balkon OG1 2 Wandleuchten + 2 Außensteckdosen (spritzwassergeschützt, vom Innenraum schaltbar) an der Fassade außerhalb der Fenster/Terrassentüren; Dachterrasse PH 6 Leuchten + 3 Steckdosen. Schalter für die Außenleuchten neben der Terrassentür.\n')
    o.append('**Garage/Müll-Fahrradraum/Carport (Lageplan):** Garage 2 Stellplätze: 2 Leuchten, Präsenzmelder, 4 Steckdosen, 2 Torsteuertaster, **2 Garagentorantriebe** (Annahme: 2 Sektionaltore je 2,5 m in der Nordwand, 0,25 m Wandstärke); Müll-/Fahrradraum: Leuchten, Melder, 4 Ladesteckdosen E-Bike, **Unterverteiler Nebengebäude** und **Verteiler Ladeinfrastruktur** (Lastmanagement). Carport: 4 Leuchten, Melder, Steckdose. Außenanlage: Mast- und Pollerleuchten an Vorplatz, Fahrgasse und Fußwegen.\n')
    o.append('**E-Ladeinfrastruktur:** nur **Leerverrohrung** für alle **12 Stellplätze** (2 Garage, 4 Carport, 6 offen): Trasse vom Verteiler im Müll-/Fahrradraum entlang x = 40,3 m mit Stichen zu je einem Leerrohr-Ende je Stellplatz; Rohrnennweite, Kabelquerschnitt, Zählung/Abrechnung und Lastmanagement später, Normbezug zu prüfen.\n')
    o.append('**PV-Vorbereitung Flachdach:** zwei Felder (West/Ost, je ca. 9 × 8,6 m, zusammen ca. 155 m², Annahme ca. 20 kWp), Randstreifen und Kernaufbauten frei; 2 DC-Leerrohre über den Schacht (PVL) zum Wechselrichter-/Speicherplatz in der Technik PH, AC-Einspeisung über Zählerverteiler EG (Zählerplatz Erzeugung vorsehen). Statik, Gründach, Attika, Absturzsicherung, Brandschutz zu prüfen.\n')
    o.append('## 3 Mindestausstattung je Raumtyp (Annahme, Normbezug E 8015-1 / E 8001 zu prüfen)\n')
    o.append('| Raumtyp | Annahme Mindestausstattung |\n|---|---|')
    for k, v in ROLE_TEXT.items(): o.append(f'| {k.replace("Kueche","Küche")} | {v} |')
    o.append('')
    o.append('## 4 Montagehöhen (Annahme, über OKFF)\n')
    o.append('| Position | Höhe |\n|---|---|')
    for a, b in HOEHEN_TXT: o.append(f'| {a} | {b} |')
    o.append('')
    o.append('## 5 Stückzahlen je Wohnung und gesamt\n')
    o.append('Ein Symbol = eine Stelle (Steckdose: Stelle 1–3fach). „Allgemein/Außen“ = Kern (Stiegenhaus, Lift, Technik, Schacht), Fassade Haustür, Lageplan, Garage, Carport, Müll-/Fahrradraum.\n')
    o.append('| Code | Bezeichnung | ' + ' | '.join(WNAME[w] for w in WHGS) + ' | **Gesamt** |\n|---|---|' + '---:|' * (len(WHGS) + 1))
    for k in kinds:
        o.append(f'| {k} | {K[k]["name"]} | ' + ' | '.join(str(je_whg[k][w]) if je_whg[k][w] else '–' for w in WHGS) + f' | **{je_whg[k]["gesamt"]}** |')
    sums = {w: sum(je_whg[k][w] for k in kinds) for w in WHGS}
    o.append('| | **Summe Symbole** | ' + ' | '.join(f'**{sums[w]}**' for w in WHGS) + f' | **{sum(sums.values())}** |\n')
    o.append('Je Geschoss: ' + '; '.join(f'{fl if fl!="LP" else "Lageplan"} {len(PL[fl].syms)}' for fl in PL) + '.\n')
    o.append('## 6 Stückzahlen je Raum\n')
    o.append('| Geschoss | Raum | Wohnung | m² | Rolle | Ausstattung (Code × Anzahl) |\n|---|---|---|---:|---|---|')
    for r in je_raum:
        o.append(f'| {r["geschoss"]} | {r["raum"]} (`{r["raum_id"]}`) | {WNAME.get(r["wohnung"], r["wohnung"])} | {fm(r["flaeche_m2"]) if r["flaeche_m2"] else "–"} | {r["rolle"]} | ' + ', '.join(f'{k} {n}' for k, n in r['stueckzahlen'].items()) + ' |')
    o.append('')
    o.append('## 7 Leistung grob (Annahme, nur Größenordnung)\n')
    o.append('| Posten | Anschlusswert [kW] | Bedarf [kW] |\n|---|---:|---:|')
    for w in WHGS[:5]: o.append(f'| {WNAME[w]} | {per[w]} | {L["bedarf_wohnung_kw"][w]} |')
    o.append(f'| Wohnungen gleichzeitig (Faktor {GLEICHZ_WHG}) | {round(sum(per[w] for w in WHGS[:5]),1)} | **{L["bedarf_wohnungen_gleichzeitig_kw"]}** |')
    o.append(f'| Allgemein/Außen (Wärmepumpe 8, Puffer 3, Lift 7,5, Garagentore, Beleuchtung; ohne EV) | {per["Allgemein"]} | {L["bedarf_allgemein_kw"]} |')
    o.append(f'| E-Ladeinfrastruktur 12 × 11 kW (Endausbau, nur Leerrohr jetzt) | {ev:.0f} | {L["ev_bedarf_lastmanagement_kw"]} (Lastmanagement {int(EV_LM*100)} %) |')
    o.append(f'| **Summe Bedarf** | | **{L["bedarf_gesamt_kw"]}** |')
    o.append(f'\nDaraus grob **{L["hausanschluss_grob_kw"]}**. Annahmen: ' + '; '.join(L['annahmen']) + '. PV-Einspeisung ca. 20 kWp (Annahme) nicht enthalten.\n')
    o.append('## 8 Automatische Prüfung\n')
    o.append(f'Geprüft werden alle {tot} Symbole (`elektro.json` → `pruefung`). Kriterien: Symbol im Raum bzw. in der Außenzone; kein Symbol im Türschwenkbereich oder in der Türlaibung; keine Wandsymbole vor Fenstern; keine Symbole in/hinter Möbeln (Ausnahme Möbelanschlüsse: SK, SI, H, GP, WM, TR, KS, DA, LW am Möbel, Geräte/Verteiler); Deckenauslässe dürfen über Möbeln liegen; Bad-Steckdosen ≥ 0,60 m von Wanne/Dusche; Mindestabstand 0,25 m; Außensymbole nicht im Haus/Garage/Zufahrt.\n')
    o.append('| Plan | Symbole | Verstöße |\n|---|---:|---:|')
    for k, v in ver.items(): o.append(f'| {k if k!="LP" else "Lageplan"} | {v["symbole"]} | {len(v["verstoesse"])} |')
    bad = [c for c in comp if not c['ok']]
    o.append(f'\nVollständigkeitsprüfung (Soll/Ist, {len(comp)} Prüfpunkte): **{len(comp)-len(bad)} erfüllt, {len(bad)} nicht erfüllt**' + ('.' if not bad else ': ' + '; '.join(c['pruefung'] for c in bad)) + '\n')
    o.append('Hinweis: Die Prüfung belegt nur die geometrische Plausibilität im Entwurf; sie ersetzt keine Normprüfung.\n')
    o.append('## 9 Annahmen und offene Punkte\n')
    for t in [
        'Netzanschlusspunkt, Hauseinführung Süd, Leitungstrassen: Annahme; Lage des öffentlichen Weges (Ostgrenze) laut Lageplan ebenfalls Annahme.',
        'Technik EG 8 m² ist für HAK, ZV, HV, DV, Wärmepumpe-Inneneinheit knapp; Puffer in OG1 (Annahme). Wärmepumpe-Außeneinheit/Erdsonde und deren Schall (K-BV) nicht verortet. Prüfen, ob die 11 m² Technikzone (mit Schacht) für Zählerplätze, Bedienbereiche und Entflechtung reicht.',
        'Schacht 3 m²: Trennung Elektro/Wasser/Heizung/Lüftung, Brandabschottung je Geschoss (Schottung) zu prüfen; PH-Schacht ohne Tür: Revisionszugang offen.',
        'OFFEN (v3): Gehtür/Zugang zur Garage fehlt in Raumliste/Lageplan (nur 2 Sektionaltore); Elektro: Torsteuertaster, Beleuchtung und Notentriegelung/Fluchtweg erst nach Festlegung. OFFEN (v3): Revisionszugang Schacht PH (Tür/Klappe, Lage, Seite) – SL/PVL-Zugänglichkeit hängt davon ab. OFFEN (v3): Wärmepumpen-Außeneinheit nicht im Lageplan verortet (Position, Schall, Leitungsweg zur Technik EG).',
        'Garage laut Lageplan ohne Gehtür; Torbreite/Torart und Müllraumtür (1,0 m, Angel Süd) sind Annahmen; Zugang/Fluchtweg und Torschlupf zu klären.',
        'Möbelstellung ist schematisch (Raumliste); Steckdosen/Datendosen sind nach Detailmöblierung und Küchenplanung nachzuziehen. Brüstungsfenster blockieren Wandabschnitte pauschal.',
        'Sicherheitsbeleuchtung, Rauchmelder im Stiegenhaus, Blitzschutz, Erdung/Fundamenterder, Potentialausgleich, Überspannungsschutz, Fluchtwegbeleuchtung: Erfordernis und Ausführung zu prüfen, nicht geplant.',
        'Beschattung (Raffstore/Rollläden) und Lüftungsanlage nicht festgelegt: nur Ventilatoranschlüsse in Bädern/HWR; bei kontrollierter Wohnraumlüftung entfallen sie bzw. kommen Anschlüsse hinzu.',
        'Fußbodenheizung: je Raum 1 Raumthermostat; Heizkreisverteiler (Stellantriebe) je Wohnung ist nicht verortet (Annahme: neben UV/MV).',
        'Beleuchtung: nur Auslässe, kein Lichtkonzept; Leuchtenanzahl 1 je 12–14 m² ist Annahme.',
        'E-Ladeinfrastruktur: Leerrohr-Nennweite, Last-/Zählerkonzept, Förderung/gesetzliche Vorgaben zu prüfen; Ladepunkt-Lage am Stellplatz Annahme.',
        'PV: Statik, Gründach (Substrat), Absturzsicherung, Brandschutz, Netzbetreiberanforderungen, Speicher offen; Leistung 20 kWp Annahme.',
        'Anschlusswerte/Bedarf sind Größenordnungen, keine Berechnung; Hausanschlussleistung mit Netzbetreiber klären.',
    ]: o.append('- ' + t)
    o.append('\n## 10 Änderungen gegenüber v2 (Planungsstand v3, Elektro nachgezogen)\n')
    for t in [
        '**PH-Wand x = 5,5 durchgehend y 6,5–13, Durchgang 1,3 m (T-PH-07, Sturz):** Der Durchgang liegt innerhalb des Raumes „Küche / Essen“ und ist kein Türsymbol; der Generator führt die Wandscheibe (y 6,5–9) als Hindernis. Keine Wandsymbole an der Wandscheibe und keine Deckenauslässe in der Wand (Abstand 0,30 m); Kabelführung durch Sturz/Wandscheibe mit Statiker abzustimmen (Leerrohr im Beton nur nach Freigabe).',
        '**Öffnung Wohnen|Küche in y = 6,5 nur noch 2,0 m (T-PH-06):** Schalter (Klinkenseite/Öffnungskante) und Steckdosenstellen entlang der Wand neu verteilt, Pfeilerseite frei.',
        '**Möbel PH:** Insel Ost (x 6,7–9,1), Esstisch West (x 0,9–2,9) in Küche/Essen: Pendelleuchten über Insel/Esstisch und Inselsteckdose am neuen Standort, Steckdosen am Esstisch West statt zwei zusätzlicher Arbeitsplattendosen an freien Wänden (SK 6 → 4 in PH).',
        '**Gelände/Eingänge:** Gelände-OK −0,30 an der Fassade; Haustür Nord und Garage/Zugang Müll-/Fahrradraum barrierefrei auf Schwellenniveau (Belag −0,02) mit Entwässerungsrinne: im Rinnenbereich keine E-Teile, Außenleuchten/Melder/Sprechstelle über Belag montiert (2,4 / 1,5 m); neu **Zugangsbeleuchtung** neben der Tür Müll-/Fahrradraum (LA im Lageplan). Rinnen im Plan blau gestrichelt (Annahme).',
        '**Balkone/Terrassen Höhen:** Außensteckdose 0,50 m und Außenleuchte 2,20 m **über Belag-OK**: Terrasse EG −0,20 (Stufe/Rampe zur Terrassentür offen: Steckdosen/Leuchten im Spritzwasserbereich, Belag-OK kann sich ändern), Balkon OG1 +3,07, Dachterrasse PH +6,168 (Rohdecke 2 % geneigt, Belag eben: Höhen am Belag gleich). Absolute Höhe je Außensymbol in `elektro.json` (`hoehe_ueber_belag_bezug_okff_m`).',
        '**Offene Punkte v3 (Raumliste unverändert):** Gehtür/Zugang Garage; Revisionszugang Schacht PH; Position Wärmepumpen-Außeneinheit (Lageplan).',
    ]: o.append('- ' + t)
    open(os.path.join(HERE, 'elektro.md'), 'w', encoding='utf-8').write('\n'.join(o) + '\n')

def main():
    PL = build_all()
    ver = OrderedDict()
    for k, P in PL.items():
        n, v = verify(P); ver[k] = dict(symbole=n, verstoesse=[dict(id=a, grund=b) for a, b in v])
    syms = all_syms(PL)
    comp = completeness(PL)
    stats = build_stats(PL, syms)
    leist = leistung(syms)
    for fl in FLOORS:
        svg, W, H = svg_floor(PL[fl]); open(os.path.join(HERE, f'elektro_{fl}.svg'), 'w', encoding='utf-8').write(svg)
    svg, W, H = svg_site(PL); open(os.path.join(HERE, 'elektro_Lageplan.svg'), 'w', encoding='utf-8').write(svg)
    write_json(PL, syms, stats, comp, ver, leist)
    write_md(PL, syms, stats, comp, ver, leist)
    nv = sum(len(v['verstoesse']) for v in ver.values())
    print('Symbole', len(syms), 'Verstöße', nv, 'Vollständigkeit nicht ok:', [c['pruefung'] for c in comp if not c['ok']])
    for P in PL.values():
        for w in P.warn: print('WARN', w)
    return 1 if nv else 0

if __name__ == '__main__':
    sys.exit(main())
