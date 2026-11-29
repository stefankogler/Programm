#!/usr/bin/env python3
"""Erzeugt archicad/build_plan.json (maschinenlesbarer Bauplan, Meter) aus entwurf_final/raumliste.json,
aufbauten/archicad_aufbauten.json und wandtypen.json. Aufruf: python3 gen_build_plan.py"""
import os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..')
R = json.load(open(os.path.join(D, 'entwurf_final', 'raumliste.json'), encoding='utf-8'))
AUF = json.load(open(os.path.join(D, 'aufbauten', 'archicad_aufbauten.json'), encoding='utf-8'))
M = R['meta']; H = M['hoehen']; BP = H['bodenplatte']; DK = H['dach']
GESCH = ('EG', 'OG1', 'PH')
OUT = 0.19
X0, X1, Y0, Y1 = -OUT, 26.0 + OUT, -OUT, 13.0 + OUT
LICHT = H['lichte_raumhoehe_m']
OX, OY = R['nebengebaeude']['haus']['lokal_offset']
r3 = lambda v: round(v, 3)


def orient(w):
    (xa, ya), (xb, yb) = w['linienzug']
    return 'h' if abs(ya - yb) < 1e-9 else 'v'


def covers(w, o, c, a, b):
    (xa, ya), (xb, yb) = w['linienzug']
    if o == 'h': return abs(ya - c) < 1e-6 and abs(yb - c) < 1e-6 and min(xa, xb) <= a + 1e-6 and max(xa, xb) >= b - 1e-6
    return abs(xa - c) < 1e-6 and abs(xb - c) < 1e-6 and min(ya, yb) <= a + 1e-6 and max(ya, yb) >= b - 1e-6


def room_at(g, x, y):
    for r in R[g]['raeume']:
        if r['x0'] - 1e-9 <= x <= r['x1'] + 1e-9 and r['y0'] - 1e-9 <= y <= r['y1'] + 1e-9: return r


def archicad_name(g, w):
    """identisch zu ifc/build_ifc.py (Mapping Wandtyp -> Archicad-Bauteilname)."""
    t = w['typ']
    if t == 'AW': return 'AW 38 STB-WDVS'
    if t == 'TIW': return 'TIW 20 STB'
    if t == 'NIW': return 'NIW 11,5'
    o = orient(w); (xa, ya), (xb, yb) = w['linienzug']; th = w['dicke_cm'] / 100
    sides = ([], [])
    for fr in (0.25, 0.5, 0.75):
        px, py = xa + (xb - xa) * fr, ya + (yb - ya) * fr
        d = th / 2 + 0.1
        pts = ((px, py - d), (px, py + d)) if o == 'h' else ((px - d, py), (px + d, py))
        for i, (qx, qy) in enumerate(pts):
            r = room_at(g, qx, qy)
            if r: sides[i].append(r)
    A, B = sides
    names = lambda L: {r['name'] for r in L}; whg = lambda L: {r['wohnung'] for r in L if r['wohnung'] != 'Kern'}
    if ('Stiegenhaus' in names(A) and whg(B)) or ('Stiegenhaus' in names(B) and whg(A)): return 'STW 37 STB-MW'
    if (whg(A) or whg(B)) and (whg(A) != whg(B) or (names(A) | names(B)) & {'Lift', 'Technik', 'Schacht', 'Technik PH'}): return 'WTW 34 STB-VS'
    return 'KW 25 STB'


def rect_net(g, r):
    out = []
    for coord, o, lo, hi in ((r['x0'], 'v', r['y0'], r['y1']), (r['x1'], 'v', r['y0'], r['y1']), (r['y0'], 'h', r['x0'], r['x1']), (r['y1'], 'h', r['x0'], r['x1'])):
        best = 0.0; th = 0.0
        for w in R[g]['waende']:
            if orient(w) != o: continue
            (xa, ya), (xb, yb) = w['linienzug']
            if abs((xa if o == 'v' else ya) - coord) > 1e-6: continue
            a, b = sorted((ya, yb) if o == 'v' else (xa, xb))
            ov = min(hi, b) - max(lo, a)
            if ov > best + 1e-9: best, th = ov, w['dicke_cm'] / 100
        out.append(th / 2)
    return [r3(r['x0'] + out[0]), r3(r['y0'] + out[2]), r3(r['x1'] - out[1]), r3(r['y1'] - out[3])]


def hinge(auf):
    ax = re.search(r'\b([xy])\b', auf['angel']).group(1)
    return {'achse': ax, 'seite': 'klein' if 'kleiner' in auf['angel'] else 'gross'}


verbund = {a['name']: {'gesamtdicke_mm': a['gesamtdicke_mm'], 'schichten_aussen_innen': [[s['baustoff'], s['dicke_mm']] for s in a['schichten']], 'beschreibung': a['beschreibung']} for a in AUF}
EXTRA = {
    'TIW 20 STB': 'nicht in archicad_aufbauten.json: Einfachwand Stahlbeton C30/37, 20 cm (anzulegen, siehe AUFBAU_ANLEITUNG.md)',
    'NIW 11,5': 'nicht in archicad_aufbauten.json: Einfachwand 11,5 cm Ziegel/Trockenbau inkl. Putz (anzulegen)',
    'KW 25 STB': 'nicht in archicad_aufbauten.json: Kernwand Stahlbeton 25 cm ohne Vorsatzschale/Dämmung (Kern-Kern-Wände; anzulegen)'}

wandtypen = [
    {'raumliste_typ': 'AW', 'archicad_bauteil': 'AW 38 STB-WDVS', 'dicke_m': 0.38, 'tragend': True, 'referenzlinie': 'Mitte der Gesamtdicke (Linienzug = Wandachse, 19 cm je Seite)', 'quelle': 'archicad_aufbauten.json'},
    {'raumliste_typ': 'WTW/KW', 'archicad_bauteil': 'WTW 34 STB-VS', 'dicke_m': 0.25, 'tragend': True, 'referenzlinie': 'Mitte des Stahlbetonkerns (25 cm); Dämmung/Vorsatzschale liegt zusätzlich außerhalb der Raumachse', 'bedingung': 'Wohnung <-> Wohnung sowie Kern (Technik/Lift/Schacht) <-> Wohnung', 'quelle': 'archicad_aufbauten.json'},
    {'raumliste_typ': 'WTW/KW', 'archicad_bauteil': 'STW 37 STB-MW', 'dicke_m': 0.25, 'tragend': True, 'referenzlinie': 'Mitte des Stahlbetonkerns (25 cm)', 'bedingung': 'Stiegenhaus <-> Wohnung', 'quelle': 'archicad_aufbauten.json'},
    {'raumliste_typ': 'WTW/KW', 'archicad_bauteil': 'KW 25 STB', 'dicke_m': 0.25, 'tragend': True, 'referenzlinie': 'Mitte', 'bedingung': 'Kern <-> Kern (Stiegenhaus/Lift/Technik/Schacht untereinander)', 'quelle': 'EXTRA (nicht in archicad_aufbauten.json)'},
    {'raumliste_typ': 'TIW', 'archicad_bauteil': 'TIW 20 STB', 'dicke_m': 0.20, 'tragend': True, 'referenzlinie': 'Mitte', 'quelle': 'wandtypen.json (Einfachbauteil, anzulegen)'},
    {'raumliste_typ': 'NIW', 'archicad_bauteil': 'NIW 11,5', 'dicke_m': 0.115, 'tragend': False, 'referenzlinie': 'Mitte', 'quelle': 'wandtypen.json (Einfachbauteil, anzulegen)'},
]

geschosse = []
for i, g in enumerate(GESCH):
    h = R[g]['hoehen']
    geschosse.append({'name': g, 'okff_m': h['okff_m'], 'hoehe_bis_naechstes_geschoss_m': H['geschosshoehe_m'] if g != 'PH' else None,
                      'okrd_m': h['okrd_m'], 'fussbodenaufbau_m': h['fussbodenaufbau_m'], 'wand_z_von_m': h['wand_z_von_m'], 'wand_z_bis_m': h['wand_z_bis_m'],
                      'wand_basis_relativ_zum_geschoss_m': r3(h['wand_z_von_m'] - h['okff_m']), 'wand_hoehe_m': r3(h['wand_z_bis_m'] - h['wand_z_von_m']),
                      'uk_rohdecke_darueber_m': h['uk_rohdecke_darueber_m'], 'lichte_hoehe_m': h['lichte_hoehe_m']})

rect = lambda x0, y0, x1, y1: [[r3(x0), r3(y0)], [r3(x1), r3(y0)], [r3(x1), r3(y1)], [r3(x0), r3(y1)]]
okrd = H['okrd_m']; uk = H['uk_rohdecke_m']
platten = [
    {'id': 'PL-BP', 'name': 'Bodenplatte EG', 'geschoss': 'EG', 'archicad_bauteil': 'BP 80 WU-XPS', 'polygon': rect(X0, Y0, X1, Y1),
     'wu_beton_ok_m': BP['bp_ok_m'], 'wu_beton_uk_m': BP['bp_uk_m'], 'fussbodenaufbau_darueber_m': BP['okrd_m'] * -1, 'xps_uk_m': BP['xps_uk_m'], 'magerbeton_uk_m': BP['magerbeton_uk_m'], 'kies_uk_m': BP['kies_uk_m'],
     'ok_verbund_m': 0.0, 'hinweis': 'Verbund BP 80 enthält Fußbodenaufbau 0,16 + WU 0,40 + XPS 0,14 + Magerbeton 0,10 = 0,80; Kies 0,20 (UK -1,00) als eigene Schicht/Platte; WU-Beton OK muss -0,16 sein'},
    {'id': 'PL-GD1', 'name': 'Geschossdecke über EG', 'geschoss': 'OG1', 'archicad_bauteil': 'GD 49 STB-FBH', 'polygon': rect(X0, Y0, X1, Y1),
     'rohdecke_uk_m': uk['ueber_EG'], 'rohdecke_ok_m': okrd['OG1'], 'ok_verbund_m': H['okff_m']['OG1'], 'dicke_verbund_m': 0.49, 'oeffnungen': [{'name': 'Treppenöffnung', 'polygon': rect(11.125, 8.4, 14.875, 12.875)}]},
    {'id': 'PL-GD2', 'name': 'Geschossdecke über OG1', 'geschoss': 'PH', 'archicad_bauteil': 'GD 49 STB-FBH', 'polygon': rect(X0, 2.2 - OUT, X1, Y1),
     'rohdecke_uk_m': uk['ueber_OG1'], 'rohdecke_ok_m': okrd['PH'], 'ok_verbund_m': H['okff_m']['PH'], 'dicke_verbund_m': 0.49, 'oeffnungen': [{'name': 'Treppenöffnung', 'polygon': rect(11.125, 8.4, 14.875, 12.875)}]},
    {'id': 'PL-TD', 'name': 'Terrassendecke PH (Dach über OG1)', 'geschoss': 'PH', 'archicad_bauteil': 'TD 46 STB-Terrasse', 'polygon': rect(X0, Y0, X1, 2.2 - OUT),
     'rohdecke_uk_m': uk['ueber_OG1'], 'rohdecke_ok_m': okrd['PH'], 'belag_ok_m': R['PH']['balkone_terrassen'][0]['belag_ok_m'], 'aufbau_hoehe_m': R['PH']['balkone_terrassen'][0]['aufbau_hoehe_m'],
     'hinweis': 'Verbund TD 46: Belag-OK +6,168 (3,2 cm unter OKFF PH), Rohdecke OK +6,00, Gefälle 2 % in der Dämmung, Rinne vor den Türen'},
    {'id': 'PL-DACH', 'name': 'Dachplatte PH', 'geschoss': 'PH', 'archicad_bauteil': 'FD 64 STB-Gruendach', 'polygon': rect(X0, 2.2 - OUT, X1, Y1),
     'rohdecke_uk_m': uk['ueber_PH_dach'], 'rohdecke_ok_m': DK['okrd_dach_m'], 'ok_substrat_m': DK['ok_substrat_m'], 'dachaufbau_m': DK['dachaufbau_m'],
     'attika': {'hoehe_m': DK['attika_h_m'], 'dicke_m': DK['attika_dicke_m'], 'ok_m': DK['ok_attika_m'], 'umlaufend': True}},
]
balkone = []
for b in R['OG1']['balkone_terrassen']:
    x0, y0, x1, y1 = b['rect']
    balkone.append({'id': b['id'], 'wohnung': b['wohnung'], 'geschoss': 'OG1', 'archicad_bauteil': 'BA 37 STB-Kragplatte', 'polygon': rect(x0, y0, x1, -OUT),
                    'kragplatte_ok_m': b['kragplatte_ok_m'], 'kragplatte_uk_m': b['kragplatte_uk_m'], 'belag_ok_m': b['belag_ok_m'], 'gelaender_hoehe_m': b['gelaender_m'], 'gelaender_ok_m': b['gelaender_ok_m'],
                    'isokorb': b['isokorb_typ'], 'thermisch_getrennt': b['thermisch_getrennt']})
terrassen_eg = [{'id': b['id'], 'wohnung': b['wohnung'], 'geschoss': 'EG', 'polygon': rect(b['rect'][0], b['rect'][1], b['rect'][2], -OUT), 'belag_ok_m': b['belag_ok_m'], 'hinweis': b['hinweis']} for b in R['EG']['balkone_terrassen']]

elemente = {}
soll = {}
for g in GESCH:
    G = R[g]; WL = G['waende']; hw = {}
    waende = []
    for w in WL:
        o = orient(w)
        waende.append({'id': w['id'], 'typ': w['typ'], 'archicad_bauteil': archicad_name(g, w), 'dicke_m': r3(w['dicke_cm'] / 100), 'tragend': w['tragend'],
                       'start': w['linienzug'][0], 'ende': w['linienzug'][1], 'laenge_m': w['laenge_m'], 'z_von_m': w['z_von_m'], 'z_bis_m': w['z_bis_m'],
                       'basis_relativ_geschoss_m': r3(w['z_von_m'] - R[g]['hoehen']['okff_m']), 'hoehe_m': r3(w['z_bis_m'] - w['z_von_m']),
                       'vorsatzschale': w['vorsatzschale'], 'vorsatzschale_aufbau': 'Mineralwolle 50 + GKP 2 x 12,5 = 75 mm' if w['vorsatzschale'] else None,
                       'aw_enden_verlaengern_um_m': OUT if w['typ'] == 'AW' else 0.0})
    raeume = [{'id': r['id'], 'name': r['name'], 'wohnung': r['wohnung'], 'zone': ('Allgemein (Kern)' if r['wohnung'] == 'Kern' else r['wohnung']), 'rect': r['rect'],
               'flaeche_achsmass_m2': r['flaeche_m2'], 'rect_netto': rect_net(g, r)} for r in G['raeume']]
    tueren = []
    for t in G['tueren']:
        o = 'h' if t['wand_richtung'].startswith('x') else 'v'
        c = t['wand_koordinate']; p = t['position_mitte'][0 if o == 'h' else 1]
        host = next(w['id'] for w in WL if orient(w) == o and covers(w, o, c, p - t['breite_m'] / 2, p + t['breite_m'] / 2))
        a = t['aufschlag']
        tueren.append({'id': t['id'], 'art': t['art'], 'verbindung': t['verbindung'], 'wand_id': host, 'position_mitte': t['position_mitte'], 'breite_m': t['breite_m'], 'hoehe_m': 2.1, 'brüstung_m': 0.0,
                       'aufschlag': None if not a else {'band_bei': a['angel'], 'schwenkt_nach': a['schwenkt_nach'], 'schwenkt_in_raum': a['schwenkt_in_raum'], 'band': hinge(a)}})
    fenster = []
    for fe in G['fenster']:
        o = 'h' if fe['koordinate_laengs'] == 'x' else 'v'
        host = next(w['id'] for w in WL if orient(w) == o and covers(w, o, fe['achse_koordinate'], fe['position_von'], fe['position_bis']))
        fenster.append({'id': fe['id'], 'raum': fe['raum'], 'wand': fe['wand'], 'art': fe['art'], 'wand_id': host, 'achse_koordinate': fe['achse_koordinate'], 'koordinate_laengs': fe['koordinate_laengs'],
                        'von_m': fe['position_von'], 'bis_m': fe['position_bis'], 'breite_m': fe['breite_m'], 'brüstung_m': fe['bruestung_m'], 'hoehe_m': fe['hoehe_m']})
    elemente[g] = {'waende': waende, 'raeume': raeume, 'tueren': tueren, 'fenster': fenster, 'moebel': G['moebel']}
    soll[g] = {'IfcWall': len(waende), 'IfcDoor': len(tueren), 'IfcWindow': len(fenster), 'IfcSpace': len(raeume), 'IfcFurniture': len(G['moebel'])}
soll['gesamt'] = {k: sum(soll[g][k] for g in GESCH) for k in soll['EG']}

NB = R['nebengebaeude']
loc = lambda r: [r3(r[0] - OX), r3(r[1] - OY), r3(r[2] - OX), r3(r[3] - OY)]
nebengebaeude = {
    'hinweis': 'Koordinaten absolut (Grundstück, Ursprung SW-Ecke Grundstück) und haus-lokal (= absolut - (12, 8)). Wanddicke 0,25 / Wandhöhe 2,60 / Dach 0,20 / Bodenplatte 0,20 sind ANNAHMEN (nicht in raumliste).',
    'garage': {'rect_abs': NB['garage']['rect'], 'rect_lokal': loc(NB['garage']['rect']), 'plaetze': 2, 'tore': 'Nord, 2 Sektionaltore je 2,50 x 2,10 m (Mitte x_abs 42,8 / 45,6)', 'wand_dicke_m': 0.25, 'wand_hoehe_m': 2.6, 'dach_dicke_m': 0.2},
    'muell_fahrradraum': {'rect_abs': NB['muell_fahrradraum']['rect'], 'rect_lokal': loc(NB['muell_fahrradraum']['rect']), 'tuer': 'West, 1,00 x 2,10 m, Mitte y_abs 6,7', 'wand_dicke_m': 0.25, 'wand_hoehe_m': 2.6, 'dach_dicke_m': 0.2},
    'carport': {'rect_abs': NB['carport']['rect'], 'rect_lokal': loc(NB['carport']['rect']), 'plaetze': 4, 'offen': True, 'stuetzen': '6 Stahlstützen 20 x 20 cm, Höhe 2,50 m (Annahme)', 'dach_dicke_m': 0.15, 'dach_ok_m': 2.65},
}

plan = {
    'meta': {
        'projekt': M['projekt'], 'quelle': 'entwurf_final/raumliste.json (v%s), aufbauten/archicad_aufbauten.json, wandtypen.json, entwurf_final/HOEHEN.md' % M['version'],
        'einheit': 'Meter, Höhen bezogen auf OKFF EG = ±0,00', 'koordinaten': M['koordinaten'],
        'koordinatenursprung': 'Haus-lokal (0|0) = Schnittpunkt der Wandachsen SW-Ecke Baukörper; im Archicad-Projekt als Projektnullpunkt (0|0|0) setzen',
        'offset_haus_auf_grundstueck_m': [OX, OY], 'grundstueck_rect_m': R['grundstueck']['rect'],
        'konventionen': {'wand_linienzug': 'Wandachse; Dicke symmetrisch (siehe wandtypen.referenzlinie)', 'aw_ecken': 'AW-Enden um 0,19 m verlängern (Außenkante), Linienzug-Länge bleibt Achslänge',
                         'raum_rect': 'Raumkante = Wandachse (Achsmaß-Fläche); rect_netto = abzüglich halber Wanddicken', 'tuer_hoehe_m': 2.1, 'aufschlag': 'band = Seite des Türbands entlang der Wandachse (klein = kleineres x bzw. y)'},
        'annahmen': M['annahmen'],
    },
    'geschosse': geschosse,
    'dach_hilfsebene': {'okrd_dach_m': DK['okrd_dach_m'], 'ok_substrat_m': DK['ok_substrat_m'], 'ok_attika_m': DK['ok_attika_m'], 'hinweis': 'optionales Archicad-Geschoss "Dach" bei +9,10 nur falls nötig; sonst Dachplatte im Geschoss PH mit Versatz'},
    'wandtypen': wandtypen,
    'verbundbauteile': verbund, 'verbundbauteile_extra_anzulegen': EXTRA,
    'platten': platten, 'balkone_og1': balkone, 'terrassen_eg': terrassen_eg,
    'liftschacht': {'raum': 'K:LI', 'rect': next(r for r in R['EG']['raeume'] if r['id'] == 'K:LI')['rect'], 'grube_uk_m': BP['liftgrube_uk_m'], 'schachtkopf_ueber_dach_m': 0.8, 'hinweis': 'Annahmen (Hersteller/Statik)'},
    'stiegenhaus': {'raum': 'K:ST', 'treppe': 'zweiläufig, 2 x 9 Steigungen (17,2 cm), Auftritt 28 cm, Laufbreite 1,20 m, Zwischenpodest; Lauf 1 x 11,25-12,45 ab y 8,4; Lauf 2 x 13,55-14,75; Treppenöffnung x 11,125-14,875 / y 8,4-12,875 (schematisch, EG->OG1 und OG1->PH)'},
    'nebengebaeude': nebengebaeude,
    'soll_anzahl': soll,
    'elemente': elemente,
}
out = os.path.join(HERE, 'build_plan.json')
json.dump(plan, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('geschrieben', out, {g: soll[g] for g in soll})
