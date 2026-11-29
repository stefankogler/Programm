#!/usr/bin/env python3
"""Erzeugt archicad/build_plan.json (maschinenlesbarer Bauplan, Meter, Stand Planung v3) aus entwurf_final/raumliste.json,
aufbauten/archicad_aufbauten.json und wandtypen.json. Aufruf: python3 gen_build_plan.py"""
import os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..')
R = json.load(open(os.path.join(D, 'entwurf_final', 'raumliste.json'), encoding='utf-8'))
AUF = json.load(open(os.path.join(D, 'aufbauten', 'archicad_aufbauten.json'), encoding='utf-8'))
BPN = next(a['name'] for a in AUF if a['name'].startswith('BP '))      # v3: 'BP 100 FBH-WU-XPS'
M = R['meta']; H = M['hoehen']; BP = H['bodenplatte']; DK = H['dach']; TH = H['terrasse_ph']; GEL = M['gelaende']; KNICK = 2.2; Y0_ = 0.0
GESCH = ('EG', 'OG1', 'PH')
OUT = 0.19
X0, X1, Y0, Y1 = -OUT, 26.0 + OUT, -OUT, 13.0 + OUT
SOCKEL_D = 0.02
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


KERN_TECH = {'Lift', 'Technik', 'Schacht', 'Technik PH'}
KLASSE = {'STW': 3, 'WTW': 2, 'KW': 1, 'INTERN': 0}
KLASSE_NAME = {'STW': 'STW 37 STB-MW', 'WTW': 'WTW 34 STB-VS', 'KW': 'KW 25 STB', 'INTERN': 'KW 25 STB'}


def seg_klasse(A, B):
    """identisch zu ifc/build_ifc.py: STW = Stiegenhaus <-> Wohnung; WTW = Wohnung <-> andere Wohnung bzw. Technik/Lift/Schacht <-> Wohnung;
    KW = Kern <-> Kern; INTERN = beide Seiten dieselbe Wohnung (tragende Wand 25 cm innerhalb der Wohnung)."""
    if A is None or B is None: return 'KW'
    wa, wb = A['wohnung'], B['wohnung']
    if (A['name'] == 'Stiegenhaus' and wb != 'Kern') or (B['name'] == 'Stiegenhaus' and wa != 'Kern'): return 'STW'
    if wa != 'Kern' and wb != 'Kern': return 'WTW' if wa != wb else 'INTERN'
    if wa != 'Kern' or wb != 'Kern': return 'WTW' if ({A['name'], B['name']} & KERN_TECH) else 'KW'
    return 'KW'


def wall_segments(g, w):
    o = orient(w); (xa, ya), (xb, yb) = w['linienzug']; th = w['dicke_cm'] / 100
    L = abs(xb - xa) if o == 'h' else abs(yb - ya); n = max(1, int(round(L * 20))); d = th / 2 + 0.1; segs = []
    for i in range(n):
        t = (i + .5) / n; px, py = xa + (xb - xa) * t, ya + (yb - ya) * t
        A = room_at(g, px, py - d) if o == 'h' else room_at(g, px - d, py)
        B = room_at(g, px, py + d) if o == 'h' else room_at(g, px + d, py)
        key = (A['id'] if A else None, B['id'] if B else None); pos = px if o == 'h' else py
        if segs and segs[-1]['key'] == key: segs[-1]['bis'] = pos + L / n / 2
        else: segs.append({'key': key, 'von': pos - L / n / 2, 'bis': pos + L / n / 2, 'A': A, 'B': B})
    for sg in segs: sg['klasse'] = seg_klasse(sg['A'], sg['B'])
    return segs


def seg_json(g, w):
    o = orient(w); nm = lambda r: (f"{r['wohnung']}: {r['name']} ({r['id']})" if r and r['wohnung'] != 'Kern' else (f"Kern: {r['name']} ({r['id']})" if r else 'außen'))
    return [{'achse': 'x' if o == 'h' else 'y', 'von_m': round(sg['von'], 2), 'bis_m': round(sg['bis'], 2), 'seite_A': nm(sg['A']), 'seite_B': nm(sg['B']), 'klasse': sg['klasse']} for sg in wall_segments(g, w)]


def archicad_name(g, w):
    """Wandtyp (raumliste) -> Archicad-Bauteilname; WTW/KW: hoechste Klasse aller Abschnitte (STW > WTW > KW), identisch zu ifc/build_ifc.py."""
    t = w['typ']
    if t == 'AW': return 'AW 38 STB-WDVS'
    if t == 'TIW': return 'TIW 20 STB'
    if t == 'NIW': return 'NIW 11,5'
    return KLASSE_NAME[max((sg['klasse'] for sg in wall_segments(g, w)), key=KLASSE.get)]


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

def kern_versatz(name):
    """Abstand Kernmitte zur Gesamtmitte des Verbunds (mm, positiv = Kern liegt zur ersten Schicht hin) – gerechnet aus archicad_aufbauten.json."""
    a = next(x for x in AUF if x['name'] == name); sch = a['schichten']; tot = sum(x['dicke_mm'] for x in sch); pos = 0.0
    for x in sch:
        if x['baustoff'].startswith('Stahlbeton'): return round(tot / 2 - (pos + x['dicke_mm'] / 2), 1), tot, x['dicke_mm'], [(y['baustoff'], y['dicke_mm']) for y in sch]
        pos += x['dicke_mm']


KV = {n: kern_versatz(n) for n in ('AW 38 STB-WDVS', 'WTW 34 STB-VS', 'STW 37 STB-MW')}
wandtypen = [
    {'raumliste_typ': 'AW', 'archicad_bauteil': 'AW 38 STB-WDVS', 'dicke_m': 0.38, 'tragend': True, 'referenzlinie': 'Mitte der Gesamtdicke (Linienzug = Wandachse, 19 cm je Seite); Stahlbetonkern 20 cm liegt %.0f mm von der Gesamtmitte nach innen versetzt' % -KV['AW 38 STB-WDVS'][0], 'quelle': 'archicad_aufbauten.json'},
    {'raumliste_typ': 'WTW/KW', 'archicad_bauteil': 'WTW 34 STB-VS', 'dicke_m': 0.25, 'tragend': True, 'referenzlinie': 'IFC/Raumliste: Linienzug = Mitte des Stahlbetonkerns (25 cm). Archicad-Verbund 340 mm: Kernmitte liegt %.0f mm von der Verbundmitte entfernt -> Probewand bauen, Referenzlinie prüfen' % abs(KV['WTW 34 STB-VS'][0]), 'bedingung': 'Wohnung <-> Wohnung sowie Kern (Technik/Lift/Schacht) <-> Wohnung', 'quelle': 'archicad_aufbauten.json'},
    {'raumliste_typ': 'WTW/KW', 'archicad_bauteil': 'STW 37 STB-MW', 'dicke_m': 0.25, 'tragend': True, 'referenzlinie': 'IFC/Raumliste: Linienzug = Mitte des Stahlbetonkerns (25 cm). Archicad-Verbund 370 mm: Kernmitte liegt %.0f mm von der Verbundmitte entfernt -> Probewand bauen, Referenzlinie prüfen' % abs(KV['STW 37 STB-MW'][0]), 'bedingung': 'Stiegenhaus <-> Wohnung', 'quelle': 'archicad_aufbauten.json'},
    {'raumliste_typ': 'WTW/KW', 'archicad_bauteil': 'KW 25 STB', 'dicke_m': 0.25, 'tragend': True, 'referenzlinie': 'Mitte', 'bedingung': 'Kern <-> Kern (Stiegenhaus/Lift/Technik/Schacht untereinander); auch Wände, die nur innerhalb einer Wohnung stehen (Abschnittsklasse INTERN)', 'quelle': 'EXTRA (nicht in archicad_aufbauten.json)'},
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
    {'id': 'PL-BP', 'name': 'Bodenplatte EG', 'geschoss': 'EG', 'archicad_bauteil': BPN, 'polygon': rect(X0, Y0, X1, Y1),
     'wu_beton_ok_m': BP['bp_ok_m'], 'wu_beton_uk_m': BP['bp_uk_m'], 'fussbodenaufbau_darueber_m': BP['okrd_m'] * -1, 'xps_uk_m': BP['xps_uk_m'], 'magerbeton_uk_m': BP['magerbeton_uk_m'], 'kies_uk_m': BP['kies_uk_m'],
     'ok_verbund_m': 0.0, 'hinweis': 'Verbund ' + BPN + ' (1000 mm): Fußbodenaufbau 0,16 + WU 0,40 + XPS 0,14 + Magerbeton 0,10 + Kies 0,20 (UK -1,00); alternativ getrennte Bauteile Fussbodenaufbau EG 160 / Bodenplatte-Rohbau 400 / Unterbau 440 (nicht zusätzlich zum Gesamtverbund); WU-Beton OK muss -0,16 sein'},
    {'id': 'PL-GD1', 'name': 'Geschossdecke über EG', 'geschoss': 'OG1', 'archicad_bauteil': 'GD 49 STB-FBH', 'polygon': rect(X0, Y0, X1, Y1),
     'rohdecke_uk_m': uk['ueber_EG'], 'rohdecke_ok_m': okrd['OG1'], 'ok_verbund_m': H['okff_m']['OG1'], 'dicke_verbund_m': 0.49, 'oeffnungen': [{'name': 'Treppenöffnung', 'polygon': rect(11.125, 8.4, 14.875, 12.875)}]},
    {'id': 'PL-GD2', 'name': 'Geschossdecke über OG1', 'geschoss': 'PH', 'archicad_bauteil': 'GD 49 STB-FBH', 'polygon': rect(X0, KNICK, X1, Y1), 'hinweis': 'v3: beginnt am Knick y = 2,2 (davor Terrassen-Rohdecke geneigt)',
     'rohdecke_uk_m': uk['ueber_OG1'], 'rohdecke_ok_m': okrd['PH'], 'ok_verbund_m': H['okff_m']['PH'], 'dicke_verbund_m': 0.49, 'oeffnungen': [{'name': 'Treppenöffnung', 'polygon': rect(11.125, 8.4, 14.875, 12.875)}]},
    {'id': 'PL-TD', 'name': 'Terrassendecke PH (Dach über OG1), 2 % nach Süden geneigt', 'geschoss': 'PH', 'archicad_bauteil': 'TD 46 STB-Terrasse (v3: Verbund auf geneigter Rohdecke)',
     'polygon': rect(X0, Y0, X1, KNICK), 'geneigt': True, 'neigung_prozent': TH['gefaelle_prozent'], 'neigung_richtung': 'nach Süden (-y), Knick bei y = 2,2 (Fußlinie der Neigung)',
     'rohdecke_dicke_m': TH['rohdecke_dicke_m'], 'dicke_konstant': True,
     'rohdecke_ok_tuer_m': TH['rohdecke_ok_tuer_m'], 'rohdecke_uk_tuer_m': TH['rohdecke_uk_tuer_m'], 'rohdecke_ok_suedrand_y0_m': TH['rohdecke_ok_suedrand_m'], 'rohdecke_uk_suedrand_y0_m': TH['rohdecke_uk_suedrand_m'],
     'rohdecke_ok_aussenkante_y_minus_019_m': round(TH['rohdecke_ok_tuer_m'] - TH['gefaelle_prozent'] / 100 * (KNICK - Y0), 4),
     'hoehen_formel': 'OK(y) = 6,000 - 0,02 x (2,2 - y), UK(y) = OK(y) - 0,28 für y <= 2,2',
     'aufbau_parallel_zur_rohdecke_mm': {'dampfsperre': TH['schichten_ueber_rohdecke_mm']['dampfsperre'], 'pir': TH['schichten_ueber_rohdecke_mm']['pir_konstant'], 'abdichtung': TH['schichten_ueber_rohdecke_mm']['abdichtung_bitumen'], 'schutz_drain': TH['schichten_ueber_rohdecke_mm']['schutz_drainagematte'], 'summe': 128},
     'stelzlager_mm': {'tuer_y2,2': TH['schichten_ueber_rohdecke_mm']['stelzlager_tuer'], 'suedrand_y0': TH['schichten_ueber_rohdecke_mm']['stelzlager_suedrand']},
     'belag_ok_m': TH['belag_ok_m'], 'belag_eben': True, 'belag_dicke_mm': TH['schichten_ueber_rohdecke_mm']['belag'], 'aufbau_hoehe_tuer_m': R['PH']['balkone_terrassen'][0]['aufbau_hoehe_m'],
     'lichte_hoehe_og1_darunter_m': {'tuer': TH['lichte_hoehe_og1_darunter_tuer_m'], 'suedrand': TH['lichte_hoehe_og1_darunter_suedrand_m']},
     'rinne': R['PH']['balkone_terrassen'][0]['rinne'], 'archicad_umsetzung': 'Decke (Slab) mit Neigung/Ebene: Polygon y -0,19 bis 2,2, Neigungskante bei y = 2,2, Dicke 0,28; Aufbau als Verbund oder getrennte Flächen, Belag eben',
     'hinweis': 'v3: Gefälle liegt in der Rohdecke (v2: in der Dämmung); PIR 110 mm konstant, Belag OK +6,168 eben auf Stelzlagern 20 bis 64 mm; Überzug/Unterzug unter PH-Südwand y = 2,2 (Statiker)'},
    {'id': 'PL-DACH', 'name': 'Dachplatte PH', 'geschoss': 'PH', 'archicad_bauteil': 'FD 64 STB-Gruendach', 'polygon': rect(X0, 2.2 - OUT, X1, Y1),
     'rohdecke_uk_m': uk['ueber_PH_dach'], 'rohdecke_ok_m': DK['okrd_dach_m'], 'ok_substrat_m': DK['ok_substrat_m'], 'dachaufbau_m': DK['dachaufbau_m'],
     'attika': {'hoehe_m': DK['attika_h_m'], 'dicke_m': DK['attika_dicke_m'], 'ok_m': DK['ok_attika_m'], 'umlaufend': True}},
]
balkone = []
for b in R['OG1']['balkone_terrassen']:
    x0, y0, x1, y1 = b['rect']
    balkone.append({'id': b['id'], 'wohnung': b['wohnung'], 'geschoss': 'OG1', 'archicad_bauteil': 'BA 37 STB-Kragplatte', 'polygon': rect(x0, y0, x1, -OUT),
                    'geneigt': True, 'neigung_prozent': H['balkon_og1']['gefaelle_prozent'], 'neigung_richtung': 'nach Süden (außen, -y), Fußlinie an der Fassade y = 0', 'dicke_konstant_m': b['kragplatte_cm'] / 100,
                    'kragplatte_ok_anschluss_m': b['kragplatte_ok_m'], 'kragplatte_uk_anschluss_m': b['kragplatte_uk_m'], 'kragplatte_ok_rand_y_minus_2,2_m': b['kragplatte_ok_rand_m'], 'kragplatte_uk_rand_y_minus_2,2_m': b['kragplatte_uk_rand_m'],
                    'hoehen_formel': 'OK(y) = 2,900 + 0,02 x y, UK(y) = OK(y) - 0,20 für y <= 0',
                    'belag_ok_m': b['belag_ok_m'], 'belag_eben': True, 'aufbau_schichten_mm': b['aufbau_schichten_mm'], 'belag_aufbau_anschluss_m': b['belag_aufbau_m'], 'belag_aufbau_rand_m': b['belag_aufbau_rand_m'],
                    'gelaender_hoehe_m': b['gelaender_m'], 'gelaender_ok_m': b['gelaender_ok_m'], 'isokorb': b['isokorb_typ'], 'thermisch_getrennt': b['thermisch_getrennt'],
                    'archicad_umsetzung': 'Decke (Slab) mit Neigung: Polygon y -2,2 bis -0,19, Dicke 0,20, Anschluss OK +2,90, freier Rand OK +2,856; Isokorb nur als Vermerk'})
terrassen_eg = [{'id': b['id'], 'wohnung': b['wohnung'], 'geschoss': 'EG', 'polygon': rect(b['rect'][0], b['rect'][1], b['rect'][2], -OUT - SOCKEL_D), 'auf_gelaende': True, 'gelaende_ok_m': b['gelaende_ok_m'], 'aufbau_m': b['aufbau_m'],
                 'belag_ok_fassade_m': b['belag_ok_m'], 'belag_ok_rand_m': b['belag_ok_rand_m'], 'neigung_prozent': 2.0, 'neigung_richtung': 'von der Fassade weg (parallel zum Gelände)',
                 'lichte_hoehe_unter_kragplatte_m': b['unter_balkon_lichte_hoehe_m'], 'stufe_zur_terrassentuer_m': b['stufe_zur_terrassentuer_m'], 'offen': 'Stufe 0,20 m / Rampe zur Terrassentür offen (Planer)', 'hinweis': b['hinweis']} for b in R['EG']['balkone_terrassen']]

# Gelaende, Sockel, Eingaenge (v3)
HG = GEL['gefaelle_von_fassade_weg']
gx0, gy0, gx1, gy1 = R['grundstueck']['rect']
gelaende = {
    'ok_an_fassade_m': GEL['ok_an_fassade_m'], 'gefaelle_prozent': HG['annahme_prozent'], 'gefaelle_max_prozent': HG['max_prozent'], 'richtung': HG['richtung'],
    'ok_an_grundstuecksgrenze_m': HG['gelaende_ok_an_grundstuecksgrenze_m'], 'annahme': HG['annahme'],
    'formel': 'Gelände-OK(x, y) = -0,30 - 0,02 x Abstand zur Außenkante Fassade (x -0,19 ... 26,19, y -0,19 ... 13,19), haus-lokal; unter dem Haus kein Gelände',
    'grundstueck_lokal': [r3(gx0 - OX), r3(gy0 - OY), r3(gx1 - OX), r3(gy1 - OY)],
    'netz_stuetzpunkte_lokal': [[r3(gx0 - OX), r3(gy0 - OY), r3(HG['gelaende_ok_an_grundstuecksgrenze_m']['West'])], [r3(gx1 - OX), r3(gy0 - OY), r3(HG['gelaende_ok_an_grundstuecksgrenze_m']['Ost'])]],
    'archicad_umsetzung': 'Gelände als Netz (Mesh) oder als Decke (Slab) mit Neigung: Fassadenrand Z = -0,30, nach außen 2 % fallend; einfache Näherung ist eine Decke je Fassadenseite (Süd/West/Ost/Nord) mit Neigung 2 % weg vom Haus, Dicke z. B. 0,30 (Annahme); Nebengebäude und Wege nicht eingearbeitet',
    'sockel': {'abdichtung_ok_m': GEL['sockel']['abdichtung_ok_min_m'], 'wdvs_sockelprofil_ok_m': GEL['sockel']['wdvs_sockelprofil_ok_min_m'], 'perimeter_xps_uk_min_m': GEL['sockel']['perimeter_xps_uk_min_m'], 'perimeter_xps_uk_modelliert_m': BP['xps_uk_m'],
               'hoehe_ueber_gelaende_m': r3(GEL['sockel']['abdichtung_ok_min_m'] - GEL['ok_an_fassade_m']), 'dicke_modelliert_m': SOCKEL_D, 'hinweis': GEL['sockel']['hinweis'],
               'ifc': 'je Fassadenseite ein IfcCovering (CLADDING) z -0,70 ... 0,00'},
    'eingaenge': GEL['eingangsbereiche'],
    'terrassen_eg': GEL['terrassen_eg'],
}
verbund_v3 = {
    'hinweis': 'Kontrollwerte aus raumliste.json (v3). aufbauten/archicad_aufbauten.json ist auf v3 nachgeführt (TD 46 auf geneigter Rohdecke, BA 37 geneigt, BP 100 FBH-WU-XPS 1000 mm); bei Abweichung gilt die Raumliste.',
    'TD 46 STB-Terrasse': {'schichten_oben_unten_mm': [[l['schicht'], l['dicke_mm']] for l in R['PH']['balkone_terrassen'][0]['schichten_aussen_innen']], 'stelzlager_variabel_mm': '20 (Tür) bis 64 (Südrand)',
                           'hinweis': 'v3: PIR konstant 110, Gefälle in der Rohdecke (2 %), Belag eben; in der JSON-Datei steht der Verbund an der Tür (Stelzlager 20), am Südrand 64 mm (Belag/Stelzlager ggf. als eigene ebene Schicht)'},
    'BA 37 STB-Kragplatte': {'kragplatte_mm': 200, 'neigung_prozent': 2.0, 'belag_ok_m': H['balkon_og1']['belag_ok_m'], 'schichten_mm': H['balkon_og1']['schichten_mm'],
                             'hinweis': 'v3: Platte selbst geneigt (2 %), Stelzlager 130 (Anschluss) bis 174 (Rand), Abdichtung/Schutzlage 20, Belag eben; JSON-Verbund 370 mm am Anschluss, 414 mm am Rand'},
}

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
                       'aw_enden_verlaengern_um_m': OUT if w['typ'] == 'AW' else 0.0,
                       'z_bis_bei_y0_m': w.get('z_bis_bei_y0_m'), 'z_bis_hinweis': w.get('z_bis_hinweis'),
                       'abschnitte': seg_json(g, w) if w['typ'] == 'WTW/KW' else None})
    raeume = [{'id': r['id'], 'name': r['name'], 'wohnung': r['wohnung'], 'zone': ('Allgemein (Kern)' if r['wohnung'] == 'Kern' else r['wohnung']), 'rect': r['rect'],
               'flaeche_achsmass_m2': r['flaeche_m2'], 'rect_netto': rect_net(g, r)} for r in G['raeume']]
    tueren = []
    for t in G['tueren']:
        o = 'h' if t['wand_richtung'].startswith('x') else 'v'
        c = t['wand_koordinate']; p = t['position_mitte'][0 if o == 'h' else 1]
        host = next(w['id'] for w in WL if orient(w) == o and covers(w, o, c, p - t['breite_m'] / 2, p + t['breite_m'] / 2))
        a = t['aufschlag']
        tueren.append({'id': t['id'], 'art': t['art'], 'verbindung': t['verbindung'], 'wand_id': host, 'intern_in_wandscheibe': t.get('intern_in_wandscheibe'),
                       'sturz': 'Sturz/Überzug über der Öffnung (Statiker, Annahme)' if t['art'] == 'Öffnung' else None, 'position_mitte': t['position_mitte'], 'breite_m': t['breite_m'], 'hoehe_m': 2.1, 'brüstung_m': 0.0,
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
zuordnung = {}
for g in GESCH:
    for w in elemente[g]['waende']:
        if w['typ'] == 'WTW/KW': zuordnung.setdefault(w['archicad_bauteil'], {}).setdefault(g, []).append(w['id'])
zuordnung_regel = ('Je Raumlisten-Wand WTW/KW werden alle Abschnitte entlang der Achse (Räume beidseits) klassifiziert; die Wand erhält die höchste Klasse: STW (Stiegenhaus <-> Wohnung) > WTW (Wohnung <-> Wohnung; Technik/Lift/Schacht <-> Wohnung) '
                   '> KW (Kern <-> Kern, auch Wand nur innerhalb einer Wohnung). Eine Raumlisten-Wand = eine Archicad-Wand (Anzahl!), Abschnitte stehen nur zur Information in elemente.<Geschoss>.waende[].abschnitte.')

NB = R['nebengebaeude']
loc = lambda r: [r3(r[0] - OX), r3(r[1] - OY), r3(r[2] - OX), r3(r[3] - OY)]
nebengebaeude = {
    'hinweis': 'Koordinaten absolut (Grundstück, Ursprung SW-Ecke Grundstück) und haus-lokal (= absolut - (12, 8)). Wanddicke 0,25 / Wandhöhe 2,60 / Dach 0,20 / Bodenplatte 0,20 sind ANNAHMEN (nicht in raumliste).',
    'garage': {'rect_abs': NB['garage']['rect'], 'rect_lokal': loc(NB['garage']['rect']), 'plaetze': 2, 'tore': 'Nord, 2 Sektionaltore je 2,50 x 2,10 m (Mitte x_abs 42,8 / 45,6)', 'wand_dicke_m': 0.25, 'wand_hoehe_m': 2.6, 'dach_dicke_m': 0.2},
    'muell_fahrradraum': {'rect_abs': NB['muell_fahrradraum']['rect'], 'rect_lokal': loc(NB['muell_fahrradraum']['rect']), 'tuer': 'West, 1,00 x 2,10 m, Mitte y_abs 6,7', 'wand_dicke_m': 0.25, 'wand_hoehe_m': 2.6, 'dach_dicke_m': 0.2},
    'eingang_garage_zugang': {'belag_ok_aussen_m': GEL['eingangsbereiche'][1]['belag_ok_aussen_m'], 'rinne': GEL['eingangsbereiche'][1]['rinne'], 'annahme': GEL['eingangsbereiche'][1]['annahme'],
                              'hinweis': 'Im IFC: Rinnen (Rost-OK -0,02) vor beiden Garagentoren (Nord) und vor der Tür Müll-/Fahrradraum (West); Bodenplatten/Schwellen der Nebengebäude liegen im IFC bei OK 0,00 (Annahme, Höhenlage offen)'},
    'carport': {'rect_abs': NB['carport']['rect'], 'rect_lokal': loc(NB['carport']['rect']), 'plaetze': 4, 'offen': True, 'stuetzen': '6 Stahlstützen 20 x 20 cm, Höhe 2,50 m (Annahme)', 'dach_dicke_m': 0.15, 'dach_ok_m': 2.65},
}

plan = {
    'meta': {
        'projekt': M['projekt'], 'quelle': 'entwurf_final/raumliste.json (v%s), aufbauten/archicad_aufbauten.json, wandtypen.json, entwurf_final/HOEHEN.md' % M['version'],
        'einheit': 'Meter, Höhen bezogen auf OKFF EG = ±0,00', 'koordinaten': M['koordinaten'],
        'koordinatenursprung': 'Haus-lokal (0|0) = Schnittpunkt der Wandachsen SW-Ecke Baukörper; im Archicad-Projekt als Projektnullpunkt (0|0|0) setzen',
        'offset_haus_auf_grundstueck_m': [OX, OY], 'grundstueck_rect_m': R['grundstueck']['rect'],
        'konventionen': {'neigung': 'Geneigte Platten (Terrassen-Rohdecke PH, Balkon-Kragplatten): Dicke vertikal konstant, 2 % nach Süden (-y); Höhenformeln je Platte im Plan', 'wand_linienzug': 'Wandachse; Dicke symmetrisch (siehe wandtypen.referenzlinie)', 'aw_ecken': 'AW-Enden um 0,19 m verlängern (Außenkante), Linienzug-Länge bleibt Achslänge',
                         'raum_rect': 'Raumkante = Wandachse (Achsmaß-Fläche); rect_netto = abzüglich halber Wanddicken', 'tuer_hoehe_m': 2.1, 'aufschlag': 'band = Seite des Türbands entlang der Wandachse (klein = kleineres x bzw. y)'},
        'annahmen': M['annahmen'],
    },
    'geschosse': geschosse,
    'dach_hilfsebene': {'okrd_dach_m': DK['okrd_dach_m'], 'ok_substrat_m': DK['ok_substrat_m'], 'ok_attika_m': DK['ok_attika_m'], 'ok_schachtkopf_m': DK['liftschachtkopf']['ok_m'], 'hinweis': 'optionales Archicad-Geschoss "Dach" bei +9,10 nur falls nötig; sonst Dachplatte im Geschoss PH mit Versatz'},
    'wandtypen': wandtypen,
    'verbundbauteile': verbund, 'verbundbauteile_extra_anzulegen': EXTRA,
    'platten': platten, 'balkone_og1': balkone, 'terrassen_eg': terrassen_eg, 'gelaende': gelaende, 'verbund_v3_kontrolle': verbund_v3,
    'wandzuordnung_wtw_kw': {'regel': zuordnung_regel, 'je_bauteil_und_geschoss': zuordnung},
    'liftschacht': {'raum': 'K:LI', 'rect': next(r for r in R['EG']['raeume'] if r['id'] == 'K:LI')['rect'], 'grube_uk_m': BP['liftgrube_uk_m'], 'schachtkopf_ok_m': DK['liftschachtkopf']['ok_m'], 'schachtkopf_ueber_dach_m': DK['liftschachtkopf']['hoehe_ueber_dach_m'], 'schachtkopf_ueber_attika_m': DK['liftschachtkopf']['ueber_attika_m'], 'hinweis': DK['liftschachtkopf']['annahme']},
    'stiegenhaus': {'raum': 'K:ST', 'treppe': 'zweiläufig, 2 x 9 Steigungen (17,2 cm), Auftritt 28 cm, Laufbreite 1,20 m, Zwischenpodest; Lauf 1 x 11,25-12,45 ab y 8,4; Lauf 2 x 13,55-14,75; Treppenöffnung x 11,125-14,875 / y 8,4-12,875 (schematisch, EG->OG1 und OG1->PH)'},
    'nebengebaeude': nebengebaeude,
    'soll_anzahl': soll,
    'elemente': elemente,
}
out = os.path.join(HERE, 'build_plan.json')
json.dump(plan, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('geschrieben', out, {g: soll[g] for g in soll})
