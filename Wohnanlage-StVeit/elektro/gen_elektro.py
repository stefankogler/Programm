#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Elektro-Grundplanung (ENTWURF, vom Elektroplaner zu pruefen) - v2.

Liest ausschliesslich ../entwurf_final/raumliste.json (Raeume, Tueren, Fenster, Moebel, Hoehen,
Nebengebaeude) und ../lageplan/lageplan.json und platziert Symbole regelbasiert.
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
fm = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')

# ------------------------------------------------------------------ Symbolkatalog
K = OrderedDict()
def kd(code, name, kat, color, shape, label, kw, h):
    K[code] = dict(name=name, kat=kat, color=color, shape=shape, label=label, kw=kw, h=h)
OR, BL, GR, RD, TL, BK, GY = '#d98e00', '#1f5fbf', '#2a8a3a', '#c0392b', '#0e8a8a', '#111111', '#5d6d7e'
kd('L',  'Lichtauslass Decke', 'Beleuchtung', OR, 'lamp', '', 0.015, 'Decke')
kd('LP', 'Pendel-/Haengeleuchte (Auslass)', 'Beleuchtung', OR, 'lampP', '', 0.02, 'Decke')
kd('LW', 'Wandauslass (Spiegel-/Arbeitsplatten-/Wandleuchte)', 'Beleuchtung', OR, 'lampW', '', 0.015, '1,90 / Arbeitsplatte 0,50')
kd('LA', 'Aussenleuchte Fassade/Terrasse/Balkon', 'Beleuchtung', '#b86e00', 'lampA', '', 0.02, '2,20')
kd('LM', 'Mast-/Pollerleuchte Aussenanlage', 'Beleuchtung', '#b86e00', 'lampM', '', 0.03, 'Poller 0,8 / Mast 3,5')
kd('LN', 'Sicherheitsleuchte (Erfordernis zu pruefen)', 'Beleuchtung', '#a0522d', 'lampN', 'N', 0.005, 'Decke')
kd('S',  'Schalter/Taster (Aus/Wechsel/Serie)', 'Schalten', BL, 'rect', 'S', 0.0, '1,05')
kd('BM', 'Bewegungs-/Praesenzmelder', 'Schalten', '#c2185b', 'circ', 'BM', 0.002, 'Decke')
kd('ST', 'Steckdose (Schuko, Stelle 1-3fach)', 'Steckdosen', GR, 'sock', '', 0.30, '0,30 (Bad 1,10)')
kd('SK', 'Steckdose Arbeitsplatte Kueche', 'Steckdosen', GR, 'sockK', 'K', 0.60, '1,10')
kd('SI', 'Steckdose Kuecheninsel (Insel/Bodendose)', 'Steckdosen', GR, 'sockK', 'I', 0.30, 'Insel')
kd('SA', 'Aussensteckdose Terrasse/Balkon/Carport (spritzwassergeschuetzt)', 'Steckdosen', GR, 'sockK', 'A', 0.30, '0,50')
kd('SF', 'Ladesteckdose E-Bike (Fahrradraum)', 'Steckdosen', GR, 'sockK', 'F', 0.30, '1,00')
kd('H',  'Herdanschluss (Kraft 3~)', 'Geraete', RD, 'sq', 'H', 9.0, '0,30')
kd('GSP', 'Geschirrspueler-Anschluss', 'Geraete', RD, 'sq', 'GS', 2.0, '0,30')
kd('WM', 'Waschmaschinen-Anschluss', 'Geraete', RD, 'sq', 'WM', 2.2, '1,10')
kd('TR', 'Trockner-Anschluss', 'Geraete', RD, 'sq', 'TR', 1.0, '1,10')
kd('KS', 'Kuehlschrank-Anschluss', 'Geraete', RD, 'sq', 'KS', 0.15, '0,30')
kd('DA', 'Dunstabzug-Anschluss', 'Geraete', RD, 'sq', 'DA', 0.15, '2,00')
kd('LF', 'Ventilator-/Lueftungsanschluss', 'Geraete', '#3a7ca5', 'sq', 'LF', 0.03, 'Decke/Wand')
kd('RT', 'Raumthermostat Fussbodenheizung', 'Geraete', '#8e44ad', 'circ', 'RT', 0.005, '1,50')
kd('D',  'Datendose (Cat.-Verkabelung)', 'Kommunikation', TL, 'tri', 'D', 0.01, '0,30')
kd('TV', 'TV/SAT-Dose', 'Kommunikation', TL, 'tri', 'TV', 0.01, '0,30')
kd('MV', 'Multimedia-/Medienverteiler Wohnung', 'Kommunikation', TL, 'box', 'MV', 0.05, '1,50')
kd('GS', 'Gegensprechstelle (Video) innen', 'Kommunikation', '#7b3fa0', 'sq', 'GS', 0.01, '1,50')
kd('TOE', 'Tueroeffner-Taster Wohnungseingang', 'Kommunikation', '#7b3fa0', 'sq', 'TÖ', 0.0, '1,50')
kd('KL', 'Klingeltaster Wohnungstuer (Stiegenhaus)', 'Kommunikation', '#7b3fa0', 'circ', 'K', 0.0, '1,50')
kd('GA', 'Aussensprechstelle/Klingeltableau Haustuer', 'Kommunikation', '#7b3fa0', 'sq', 'GA', 0.02, '1,50')
kd('EOE', 'Elektr. Tueroeffner Haustuer (Tuerbeschlag)', 'Kommunikation', '#7b3fa0', 'sq', 'EÖ', 0.02, 'Tuerrahmen')
kd('RM', 'Rauchmelder (vernetzt, Annahme)', 'Sicherheit', '#d01010', 'circ', 'R', 0.0, 'Decke')
kd('UV', 'Wohnungsverteiler (UV)', 'Verteiler', BK, 'box', 'UV', 0.0, '1,50')
kd('ZV', 'Zaehlerverteiler (5 Whg + Allgemein + WP/Lift/Reserve)', 'Verteiler', BK, 'box', 'ZV', 0.0, '1,50')
kd('HV', 'Hauptverteiler Allgemeinstrom', 'Verteiler', BK, 'box', 'HV', 0.0, '1,50')
kd('HAK', 'Hausanschlusskasten', 'Verteiler', BK, 'box', 'HAK', 0.0, '1,50')
kd('SL', 'Steigleitung/Abzweigkasten im Schacht', 'Verteiler', BK, 'box', 'SL', 0.0, '1,50')
kd('DV', 'Datenverteiler/Glasfaser-Hausuebergabe', 'Verteiler', TL, 'box', 'DV', 0.05, '1,50')
kd('UVN', 'Unterverteiler Nebengebaeude (Garage/Carport/Aussen)', 'Verteiler', BK, 'box', 'UVN', 0.0, '1,50')
kd('LV', 'Verteiler Ladeinfrastruktur (Lastmanagement)', 'Verteiler', BK, 'box', 'LV', 0.0, '1,50')
kd('WR', 'PV-Wechselrichter/Speicher (Platzhalter)', 'Verteiler', BK, 'box', 'WR', 0.0, '1,50')
kd('WP', 'Waermepumpe Inneneinheit (el. Anschluss)', 'Technik', GY, 'floor', 'WP', 8.0, 'Boden')
kd('PU', 'Pufferspeicher (Heizstab/Pumpe, Annahme)', 'Technik', GY, 'floorR', 'PU', 3.0, 'Boden')
kd('LI', 'Lift-Anschluss (Antrieb/Steuerung bzw. Grube)', 'Technik', GY, 'box', 'LI', 7.5, 'Hersteller')
kd('GT', 'Garagentorantrieb (Sektionaltor)', 'Technik', GY, 'sq', 'GT', 0.5, 'Decke')
kd('EV', 'E-Ladeinfrastruktur: Leerrohr-Ende je Stellplatz', 'Technik', '#00897b', 'ev', 'EV', 11.0, '1,20')
kd('PVL', 'PV-DC-Leerrohr Dachdurchfuehrung', 'Technik', '#e6a800', 'box', 'PV', 0.0, 'Schacht')
kd('HE', 'Hauseinfuehrung Mehrspartenhaus (Bodenplatte)', 'Technik', BK, 'sq', 'HE', 0.0, 'unter BP')
kd('NAP', 'Netzanschlusspunkt (Annahme, Ostgrenze)', 'Technik', BK, 'sq', 'NA', 0.0, 'Grenze')
CEIL = {'L', 'LP', 'RM', 'BM', 'LN', 'LF_C', 'GT'}
# Kinds mit zulaessiger Moebel-Ueberdeckung (Anschluss gehoert zum Moebel)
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
        R.furn = []; R.doors = []; R.wins = []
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
    for R in rooms.values():
        if R.id.startswith('K:') and R.nutz == 'Stiegenhaus':
            R.furn.append(dict(art='Treppe', rect=(11.15, 9.4, 13.55, R.rect[3])))
    return rooms

def sector(d, P, m):
    """P im Schwenkbereich (Viertelkreis) der Tuer d (nur fuer Tueren, die in den Raum d['room'] aufschlagen)?"""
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
        self.fl = fl; self.rooms = build_floor(fl); self.syms = []; self.warn = []
        self.cache = {}
        self.cnt = 0

    # ---- Kandidaten (statisch)
    def blocked(self, R, side, s, face, pos, mw, allow):
        for d in R.doors:
            if d['side'] == side and d['lo'] - 0.12 <= s <= d['hi'] + 0.12: return True
            if sector(d, pos, 0.12) or sector(d, face, 0.12): return True
        for w in R.wins:
            if w['side'] == side and w['lo'] - mw <= s <= w['hi'] + mw: return True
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
        placed = [s for s in self.syms if s['raum'] == R.id and s['wall']]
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
            placed = [s for s in self.syms if s['raum'] == R.id and s['wall']]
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
        best = None; bd = 1e9
        for ix in range(-20, 21):
            for iy in range(-20, 21):
                P = (wish[0] + ix * 0.1, wish[1] + iy * 0.1)
                if not (x0 + mg <= P[0] <= x1 - mg and y0 + mg <= P[1] <= y1 - mg): continue
                if any(sector(d, P, sw) for d in R.doors): continue
                if any(math.hypot(P[0] - q['x'], P[1] - q['y']) < sep for q in others): continue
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

# ------------------------------------------------------------------ Mindestausstattung (ANNAHME, Normbezug zu pruefen)
ROLE_TEXT = OrderedDict([
 ('Wohnkueche', 'Deckenauslaesse 1 je 12 m2 (min. 2), Pendelauslass ueber Esstisch und 2 ueber Insel, Wandauslass Arbeitsplatte; Serienschalter an Klinkenseite Tuer + Schalter Terrassenleuchte; Steckdosenstellen min. 5 (1 je 3 m freie Wand), davon 2 am Sofa, 1 am Esstisch; Kueche: 3 Arbeitsplattendosen, Herd, Geschirrspueler, Kuehlschrank, Dunstabzug, 1 Inselsteckdose; 2 Datendosen + 1 TV/SAT; Raumthermostat'),
 ('Wohnen', 'wie Wohnkueche ohne Kuechenanschluesse: Deckenauslaesse 1 je 12 m2, Pendel Esstisch, Steckdosenstellen min. 6, 3 Datendosen, 2 TV/SAT, Raumthermostat'),
 ('Kueche', 'Deckenauslaesse 1 je 12 m2, Pendel ueber Insel, Wandauslass Arbeitsplatte, Herd, Geschirrspueler, Kuehlschrank, Dunstabzug, 4 Arbeitsplattendosen, Inselsteckdose, Raumthermostat'),
 ('Schlafzimmer', 'Decke 1 je 14 m2 (min. 1), Schalter Tuer + Wechselschalter am Bett, 5 Steckdosenstellen (2 am Bett), 1 Datendose, 1 TV/SAT, Rauchmelder, Raumthermostat'),
 ('Kinderzimmer', 'Decke 1 je 14 m2 (min. 1), Schalter Tuer, 4 Steckdosenstellen (2 am Schreibtisch, 1 am Bett), 2 Datendosen, Rauchmelder, Raumthermostat'),
 ('Gastzimmer', 'wie Kinderzimmer (PH Gast)'),
 ('Arbeiten', 'Decke 1 je 12 m2 (min. 2), Schalter, 5 Steckdosenstellen (3 am Schreibtisch), 3 Datendosen, Raumthermostat'),
 ('Bibliothek', 'Decke 1, Schalter, 3 Steckdosenstellen, 1 Datendose, 1 TV/SAT, Raumthermostat'),
 ('Bad', 'Decke 1 je 6 m2 (min. 1), Spiegel-Wandauslass je Waschtisch, Steckdose je Waschtisch (Schutzbereich 0,6 m um Wanne/Dusche freigehalten, zu pruefen), Ventilatoranschluss, Raumthermostat, Schalter Klinkenseite'),
 ('Flur', 'Decke 1 je 2,8 m Laenge, Taster Wohnungstuer + 2 Taster Flurenden/-mitte, Rauchmelder (2 ab 6 m Laenge), 2 Steckdosen, Raumthermostat; mit Wohnungstuer: Wohnungsverteiler, Medienverteiler, Gegensprechstelle, Tueroeffner-Taster'),
 ('Ankleide', 'Decke 1, Schalter, 2 Steckdosen'),
 ('Abstell', 'Decke 1, Schalter, 1 Steckdose'),
 ('HWR', 'Decke 1, Schalter, 2 Steckdosen, Waschmaschinen- und Trockneranschluss (Moebel-Standort), Ventilatoranschluss'),
 ('Technik', 'EG: Hausanschluss, Zaehler-/Hauptverteiler, Datenverteiler/Glasfaser-Uebergabe, Waermepumpe-Inneneinheit; OG1: Reserve + Pufferspeicher; PH: PV-Wechselrichter/Speicher; je 2 Leuchten, 2 Steckdosen, Schalter'),
 ('Schacht', 'Steigleitung/Abzweigkasten je Geschoss, 1 Leuchte'),
 ('Lift', 'EG: Schachtgrube (Leuchte, Steckdose, Revisionsanschluss); PH: Antrieb/Steuerung im Schachtkopf (Hersteller)'),
 ('Stiegenhaus', 'Leuchten mit Bewegungsmeldern (1 Melder je ca. 12 m2), Taster an Wohnungs-/Haustuer, Klingel je Wohnungstuer, Rauchmelder, 1 Sicherheitsleuchte (Erfordernis zu pruefen), 1 Reinigungssteckdose, EG: Haustuer-Sprechstelle, Tueroeffner'),
])

def role(P, R):
    fa = {f['art'] for f in R.furn}; n = R.nutz
    if R.id.startswith('K:'): return {'Stiegenhaus': 'Stiegenhaus', 'Lift': 'Lift', 'Technik': 'Technik', 'Schacht': 'Schacht'}[n]
    if n == 'WK':
        if 'Küche' in fa and 'Sofa' in fa: return 'Wohnkueche'
        return 'Kueche' if 'Küche' in fa else 'Wohnen'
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
        pr = P.rooms[d['partner']].role if d['partner'] in P.rooms else 'Aussen'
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
    """Geraeteanschluesse entlang Kuechenzeile(n)."""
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
        P.place(R, k, side=sd, pref_s=s, span=span, allow=('Küche',), maxd=2.0, mw=0.05, r=0.16, note='Kuechenzeile (Moebel-Standort)', h=1.10 if k == 'SK' else None)
    for f in ins:
        cx, cy = rect_center(f['rect'])
        P.add('SI', R, cx, cy, r=0.16, ausnahme='Moebel-Anschluss (Insel)', note='Inselsteckdose')

def eq_rooms(P):
    for R in P.rooms.values(): R.role = role(P, R)
    for R in P.rooms.values():
        r = R.role; A = R.A
        ess = furn(R, 'Esstisch'); ins = furn(R, 'Insel'); kit = furn(R, 'Küche'); sofa = furn(R, 'Sofa')
        bed = furn(R, 'Bett'); desk = furn(R, 'Schreibtisch'); wt = furn(R, 'Waschtisch')
        keep = [(f['rect'], 0.6) for f in R.furn if f['art'] in ('Wanne', 'Dusche')]
        if r in ('Wohnkueche', 'Wohnen', 'Kueche'):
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
            switches(P, R, sub='Serienschalter' if r != 'Kueche' else None)
            # Terrassen-/Balkontuer: Schalter fuer Aussenleuchte
            for w in R.wins:
                if w['art'] == 'FT':
                    sign = 1
                    P.place(R, 'S', side=w['side'], pref_s=w['hi'] + 0.15, maxd=1.2, mw=0.05, sub='Schalter Aussenleuchte', note='neben ' + w['id'])
                    break
            free = len(P.cands(R)) * STEP
            nst = {'Wohnkueche': max(5, math.ceil(free / 3)), 'Wohnen': max(6, math.ceil(free / 3)), 'Kueche': 0}[r]
            for f in sofa[:1]:
                c = rect_center(f['rect']); 
                for k_ in range(2): P.place(R, 'ST', pref=c, maxd=3.5, note='Sofa')
                nst -= 2
            for f in ess[:1]:
                P.place(R, 'ST', pref=rect_center(f['rect']), maxd=3.5, note='Esstisch'); nst -= 1
            if nst > 0: P.spread(R, 'ST', nst)
            if r != 'Kueche':
                c = rect_center(sofa[0]['rect']) if sofa else (R.cx, R.cy)
                nd = 2 if r == 'Wohnkueche' else 3; ntv = 1 if r == 'Wohnkueche' else 2
                for _ in range(nd): P.place(R, 'D', pref=c, maxd=4.0, r=0.14)
                for _ in range(ntv): P.place(R, 'TV', pref=c, maxd=4.0, r=0.14)
            else:
                for _ in range(2): P.place(R, 'SK', pref=rect_center(kit[0]['rect']), side=None, allow=('Küche',), maxd=3.0, r=0.16, note='Kuechenzeile', h=1.10)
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
            P.ceil(R, 'LF_C', (R.cx, R.cy), r=0.16, sep=0.5, note='Ventilatoranschluss') if False else P.place(R, 'LF', pref=(R.cx, R.cy), maxd=9, r=0.16, mw=0.05, note='Ventilator')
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
                if nrm == 1: wish = (R.cx, R.cy)
                P.ceil(R, 'RM', (wish[0] + (0.9 if horiz else 0), wish[1] + (0 if horiz else 0.9)), r=0.15, sep=0.8)
            sw = switches(P, R, taster=True)
            if ex > 3.0:
                ends = [((R.ri[0] + 0.3, R.cy) if horiz else (R.cx, R.ri[1] + 0.3)), ((R.ri[2] - 0.3, R.cy) if horiz else (R.cx, R.ri[3] - 0.3))]
                if ex > 6: ends.append((R.cx, R.cy))
                for e in ends: P.place(R, 'S', pref=e, maxd=1.5, sub='Taster', mw=0.05, note='Flurende/-mitte')
            wtuer = [d for d in R.doors if d['art'] == 'Wohnungstür']
            if wtuer:
                d = wtuer[0]; sign = 1 if d['latch'] > d['hinge'] else -1
                P.place(R, 'UV', pref=door_pt(d), maxd=99, r=0.30, need_free=0.30, dims=(0.60, 0.25), mw=0.05)
                uv = [s for s in P.syms if s['raum'] == R.id and s['kind'] == 'UV'][0]
                P.place(R, 'MV', pref=(uv['wall']['face']), maxd=99, r=0.25, need_free=0.2, dims=(0.40, 0.20), mw=0.05)
                P.place(R, 'GS', pref=door_pt(d), maxd=2.5, r=0.15, mw=0.05, note='Wohnungseingang')
                P.place(R, 'TOE', pref=door_pt(d), maxd=2.5, r=0.15, mw=0.05, note='Wohnungseingang')
            for k_ in range(max(2, round(ex / 4))): pass
            P.spread(R, 'ST', max(2, round(ex / 4)), against=('ST',))
            P.place(R, 'RT', pref=(R.cx, R.cy), maxd=9, r=0.14, mw=0.05)
        elif r in ('Ankleide', 'Abstell', 'HWR'):
            lights(P, R, 1); switches(P, R)
            if r == 'HWR':
                for art, k in (('Waschmaschine', 'WM'), ('Trockner', 'TR')):
                    for f in furn(R, art):
                        P.place(R, k, pref=rect_center(f['rect']), maxd=2.0, allow=(art, 'Waschmaschine', 'Trockner'), r=0.16, mw=0.05, note='Geraete-Standort', h=1.1)
                P.spread(R, 'ST', 2, against=('ST', 'WM', 'TR'))
                P.place(R, 'LF', pref=(R.cx, R.cy), maxd=9, r=0.16, mw=0.05, note='Ventilator')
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
            P.ceil(R, 'RM', RMw, r=0.15, sep=0.8, note='Stiegenhaus (brandschutzrechtlich zu pruefen)')
            P.ceil(R, 'LN', LNw, r=0.15, sep=0.6, note='Erfordernis zu pruefen')
            switches(P, R, taster=True)
            for d in R.doors:
                if d['art'] == 'Wohnungstür':
                    sign = 1 if d['latch'] > d['hinge'] else -1
                    P.place(R, 'KL', side=d['side'], pref_s=d['latch'] + sign * 0.65, maxd=2.0, r=0.14, mw=0.05, note='Klingel ' + d['id'])
            P.spread(R, 'ST', 1, against=('ST',), note='Reinigungssteckdose')
            if fl == 'EG':
                ht = [d for d in R.doors if d['art'] == 'Haustür'][0]
                P.add('EOE', R, ht['latch'] + 0.02, R.ri[3] - 0.05, r=0.12, ausnahme='Tuerbeschlag am Tuerrahmen', note='Haustuer ' + ht['id'])
        elif r == 'Technik':
            ph = fl == 'PH'
            y0 = R.ri[1]
            if fl == 'EG':
                P.place(R, 'HAK', side='W', pref_s=y0 + 0.45, r=0.28, dims=(0.45, 0.25), mw=0.05, note='Hauseinfuehrung ueber Bodenplatte (Annahme)')
                P.place(R, 'ZV', side='W', pref_s=y0 + 1.75, r=0.65, dims=(1.20, 0.30), mw=0.05, note='5 Whg + Allgemein + WP + Lift + Reserve')
                P.place(R, 'HV', side='W', pref_s=y0 + 2.95, r=0.45, dims=(0.80, 0.30), mw=0.05)
                P.place(R, 'DV', side='S', pref_s=R.cx, r=0.30, dims=(0.50, 0.25), mw=0.05, note='Glasfaser-Uebergabe/Datenverteiler')
                P.add('WP', R, 12.45, 5.25, r=0.4, dims=(0.60, 0.60), note='Waermepumpe-Inneneinheit (Annahme), Platz knapp')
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
    # Steckdosen an den Terrassentueren bevorzugt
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
        P.ext.append(dict(id='A-HT', name='Vorbereich Haustuer', rect=rect, whg='Allgemein', kind='eingang', wins=[]))
        P.add('GA', 'A-HT', 15.15, 13.19 + 0.15, r=0.15, note='neben Haustuer, Fensterlaibung ausgespart (Annahme)', h=1.5)
        P.add('LA', 'A-HT', ht['mid'], 13.19 + 0.30, r=0.17, note='ueber Haustuer', h=2.4)
        P.add('BM', 'A-HT', 13.5, 13.19 + 0.30, r=0.15, note='Bewegungsmelder Eingang', h=2.4)
