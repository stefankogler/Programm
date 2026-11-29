#!/usr/bin/env python3
"""IFC4-Modell Wohnanlage St. Veit an der Glan (v2) aus entwurf_final/raumliste.json.

Verbindliche Quelle: entwurf_final/raumliste.json (v2). Alle Koordinaten Haus-lokal (m): x West->Ost, y Sued->Nord,
Ursprung = SW-Ecke Baukoerper = Grundstuecks-Koordinate (12, 8). Hoehen auf OKFF EG = +-0,00.
Neu erzeugen: python3 build_ifc.py    (schreibt wohnhaus.ifc neben das Skript)
"""
import os, re, json
import ifcopenshell, ifcopenshell.api as api, ifcopenshell.guid

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..')
R = json.load(open(os.path.join(D, 'entwurf_final', 'raumliste.json'), encoding='utf-8'))
AUF = {a['name']: a for a in json.load(open(os.path.join(D, 'aufbauten', 'archicad_aufbauten.json'), encoding='utf-8'))}
M = R['meta']; H = M['hoehen']; BPD = H['bodenplatte']
OX, OY = R['nebengebaeude']['haus']['lokal_offset']          # 12, 8
GESCH = ('EG', 'OG1', 'PH')
ELEV = {g: H['okff_m'][g] for g in GESCH}
LONG = {'EG': 'Erdgeschoss', 'OG1': '1. Obergeschoss', 'PH': 'Penthouse'}
WHG = {'Whg 1': 'Wohnung 1', 'Whg 2': 'Wohnung 2', 'Whg 3': 'Wohnung 3', 'Whg 4': 'Wohnung 4', 'PH': 'Penthouse', 'Kern': 'Allgemein (Kern)'}
OUT = 0.19                                                     # halbe AW-Dicke: Achse -> Aussenflaeche
X0, X1, Y0, Y1 = -OUT, 26.0 + OUT, -OUT, 13.0 + OUT            # Aussenabmessung Baukoerper
LICHT = H['lichte_raumhoehe_m']

f = ifcopenshell.file(schema='IFC4')
run = lambda n, **k: api.run(n, f, **k)
proj = run('root.create_entity', ifc_class='IfcProject', name='Wohnanlage St. Veit an der Glan')
run('unit.assign_unit', length={'is_metric': True, 'raw': 'METRE'}, area={'is_metric': True, 'raw': 'SQUARE_METRE'}, volume={'is_metric': True, 'raw': 'CUBIC_METRE'})
ctx = run('context.add_context', context_type='Model')
body = run('context.add_context', context_type='Model', context_identifier='Body', target_view='MODEL_VIEW', parent=ctx)
pctx = run('context.add_context', context_type='Plan')
fprint = run('context.add_context', context_type='Plan', context_identifier='FootPrint', target_view='PLAN_VIEW', parent=pctx)


def P(x, y, z, rel=None):
    return f.createIfcLocalPlacement(rel, f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((float(x), float(y), float(z))), f.createIfcDirection((0., 0., 1.)), f.createIfcDirection((1., 0., 0.))))


def pset(e, name, props):
    props = {k: v for k, v in props.items() if v is not None}
    run('pset.edit_pset', pset=run('pset.add_pset', product=e, name=name), properties=props)


# ------------------------------------------------------------------ Gelaende / Gebaeude / Geschosse
site = run('root.create_entity', ifc_class='IfcSite', name='Grundstück St. Veit an der Glan (Kärnten)')
site.ObjectPlacement = P(0, 0, 0)
site.RefLatitude = (46, 46, 12, 0); site.RefLongitude = (14, 21, 36, 0)      # Naeherung Ortsmitte, keine Vermessung
gs = R['grundstueck']
pset(site, 'Pset_SiteCommon', {'TotalArea': gs['flaeche_m2']})
pset(site, 'Pset_Wohnanlage', {'Grundstück_rect_m': str(gs['rect']), 'GFZ_Grenze': gs['gfz_grenze'], 'BGF_Haus_m2': gs['bgf_haus_m2'],
                                'BGF_Nebengebäude_geschlossen_m2': gs['bgf_nebengebaeude_geschlossen_m2'], 'BGF_gesamt_m2': gs['bgf_gesamt_m2'],
                                'GFZ_gesamt': gs['gfz_gesamt'], 'Lage_geografisch': 'Näherung Ortsmitte St. Veit an der Glan (Annahme, keine Vermessung)'})
gx0, gy0, gx1, gy1 = gs['rect']
site.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(
    fprint, 'FootPrint', 'GeometricCurveSet', [f.createIfcPolyline([f.createIfcCartesianPoint(p) for p in ((gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1), (gx0, gy0))])])])
run('aggregate.assign_object', products=[site], relating_object=proj)
bld = run('root.create_entity', ifc_class='IfcBuilding', name='Mehrparteienhaus')
bld.ObjectPlacement = P(OX, OY, 0, site.ObjectPlacement)
run('aggregate.assign_object', products=[bld], relating_object=site)
pset(bld, 'Pset_BuildingCommon', {'NumberOfStoreys': 3, 'GrossPlannedArea': M['bgf']['summe']})
pset(bld, 'Pset_Wohnanlage_Hoehen', {
    'Bezug': 'm, OKFF EG = ±0,00', 'Geschosshöhe': H['geschosshoehe_m'], 'Lichte_Raumhöhe': LICHT,
    'OKRD_Bodenplatte': BPD['okrd_m'], 'UK_Bodenplatte': BPD['bp_uk_m'], 'OKRD_OG1': H['okrd_m']['OG1'], 'OKRD_PH': H['okrd_m']['PH'],
    'OKRD_Dach': H['dach']['okrd_dach_m'], 'OK_Substrat_Dach': H['dach']['ok_substrat_m'], 'OK_Attika': H['dach']['ok_attika_m'],
    'Gebäudehöhe': H['gebaeudehoehe_m'], 'Gebäudehöhe_mit_Attika': H['gebaeudehoehe_mit_attika_m'], 'Gebäudehöhe_Bezug': H['gebaeudehoehe_bezug']})
ST = {}
for g in GESCH:
    s = run('root.create_entity', ifc_class='IfcBuildingStorey', name=g)
    s.Elevation = ELEV[g]; s.LongName = LONG[g]
    s.ObjectPlacement = P(0, 0, ELEV[g], bld.ObjectPlacement)
    run('aggregate.assign_object', products=[s], relating_object=bld)
    h = R[g]['hoehen']
    pset(s, 'Pset_Wohnanlage_Geschoss', {'OKFF': h['okff_m'], 'OKRD': h['okrd_m'], 'UK_Rohdecke_darüber': h['uk_rohdecke_darueber_m'],
                                         'Lichte_Höhe': h['lichte_hoehe_m'], 'Fußbodenaufbau': h['fussbodenaufbau_m']})
    ST[g] = (s, ELEV[g])


# ------------------------------------------------------------------ Geometrie-Helfer
def box_item(x0, y0, x1, y1, z0, z1):
    prof = f.createIfcRectangleProfileDef('AREA', None, f.createIfcAxis2Placement2D(f.createIfcCartesianPoint(((x0 + x1) / 2, (y0 + y1) / 2)), None), float(x1 - x0), float(y1 - y0))
    return f.createIfcExtrudedAreaSolid(prof, f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0., 0., float(z0))), None, None), f.createIfcDirection((0., 0., 1.)), float(z1 - z0))


def flight_item(x0, width, y0, direction, z0, n, riser, tread, thick):
    """Treppenlauf (gestuft) im y-z-Profil, Breite in +x. direction=+1 steigt nach +y, -1 nach -y."""
    L = (n - 1) * tread
    pts = [(0.0, 0.0)]
    for i in range(1, n + 1):
        pts.append(((i - 1) * tread, i * riser))
        if i < n: pts.append((i * tread, i * riser))
    pts += [(L, n * riser - thick), (0.0, 0.0)]
    poly = f.createIfcPolyline([f.createIfcCartesianPoint((direction * u, v)) for u, v in pts])
    prof = f.createIfcArbitraryClosedProfileDef('AREA', None, poly)
    pos = f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((float(x0), float(y0), float(z0))), f.createIfcDirection((1., 0., 0.)), f.createIfcDirection((0., 1., 0.)))
    return f.createIfcExtrudedAreaSolid(prof, pos, f.createIfcDirection((0., 0., 1.)), float(width))


def mk(cls, name, S, items, predef=None, container=True, objtype=None, **attrs):
    """items: Liste von (x0,y0,x1,y1,z0,z1) in Haus-/Grundstuecks-Koordinaten (z absolut, auf OKFF EG bezogen)."""
    st, elev = S
    sol = [box_item(i[0], i[1], i[2], i[3], i[4] - elev, i[5] - elev) for i in items]
    e = run('root.create_entity', ifc_class=cls, name=name, predefined_type=predef)
    if objtype: e.ObjectType = objtype
    for k, v in attrs.items(): setattr(e, k, v)
    e.ObjectPlacement = P(0, 0, 0, st.ObjectPlacement)
    e.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'SweptSolid', sol)])
    if container: run('spatial.assign_container', products=[e], relating_structure=st)
    return e


_mat = {}
def layers(e, name, lay):
    """IfcMaterialLayerSet (aussen -> innen / oben -> unten) mit [(baustoff, mm)]."""
    if name not in _mat:
        ms = run('material.add_material_set', name=name, set_type='IfcMaterialLayerSet')
        for b, mm in lay:
            m = run('material.add_material', name=b)
            run('material.edit_layer', layer=run('material.add_layer', layer_set=ms, material=m), attributes={'LayerThickness': mm / 1000.0})
        _mat[name] = ms
    run('material.assign_material', products=[e], type='IfcMaterialLayerSet', material=_mat[name])


def qto(e, name, props):
    run('pset.edit_qto', qto=run('pset.add_qto', product=e, name=name), properties=props)


def opening(S, host, name, box):
    op = mk('IfcOpeningElement', name, S, [box], predef='OPENING', container=False)
    run('feature.add_feature', feature=op, element=host)
    return op


def covers(space, cov):
    f.createIfcRelCoversSpaces(ifcopenshell.guid.new(), None, None, None, space, [cov])


def stext(lst):
    return '; '.join(f'{b} {mm:g} mm' for b, mm in lst)


zones = {}
def add_zone(n, e):
    if n not in zones:
        zones[n] = (run('root.create_entity', ifc_class='IfcZone', name=n), [])
    zones[n][1].append(e)


# ------------------------------------------------------------------ Bodenplatte EG mit Schichtaufbau
SE = ST['EG']
bp = mk('IfcSlab', 'Bodenplatte EG (WU-Beton 40, OK -0,16)', SE, [(X0, Y0, X1, Y1, BPD['bp_uk_m'], BPD['bp_ok_m'])], predef='BASESLAB')
pset(bp, 'Pset_SlabCommon', {'IsExternal': False, 'LoadBearing': True, 'Reference': 'BP 80 WU-XPS (Rohbauplatte 40 cm)'})
pset(bp, 'Pset_Wohnanlage', {'OK_m': BPD['bp_ok_m'], 'UK_m': BPD['bp_uk_m'], 'Dicke_m': BPD['bodenplatte_dicke_m'],
                              'Archicad_Bauteil': 'BP 80 WU-XPS',
                              'Aufbau_von_oben': 'Fußbodenaufbau 16 cm (OKRD -0,16 bis OKFF ±0,00) / WU-Beton 40 (-0,16 bis -0,56) / XPS 14 (bis -0,70) / Magerbeton 10 (bis -0,80) / Kies 20 (bis -1,00)',
                              'Liftgrube_UK_m': BPD['liftgrube_uk_m'], 'Liftgrube_Annahme': BPD['liftgrube_annahme']})
qto(bp, 'Qto_SlabBaseQuantities', {'Width': BPD['bodenplatte_dicke_m'], 'GrossArea': round((X1 - X0) * (Y1 - Y0), 3)})
layers(bp, 'WU-Beton-Bodenplatte 40', [('WU-Beton C30/37 (weiße Wanne)', 400)])
for nm, ptype, ot, z0, z1, mat in (('XPS Perimeterdämmung unter Bodenplatte 14 cm', 'INSULATION', None, BPD['xps_uk_m'], BPD['bp_uk_m'], 'XPS Perimeterdämmung'),
                                   ('Sauberkeitsschicht Magerbeton 10 cm', 'USERDEFINED', 'Sauberkeitsschicht', BPD['magerbeton_uk_m'], BPD['xps_uk_m'], 'Magerbeton'),
                                   ('Rollierung/Tragschicht Kies 20 cm', 'USERDEFINED', 'Rollierung', BPD['kies_uk_m'], BPD['magerbeton_uk_m'], 'Kies')):
    c = mk('IfcCovering', nm, SE, [(X0, Y0, X1, Y1, z0, z1)], predef=ptype, objtype=ot)
    pset(c, 'Pset_Wohnanlage', {'Schicht': mat, 'OK_m': z1, 'UK_m': z0, 'Archicad_Bauteil': 'BP 80 WU-XPS'})
    layers(c, mat, [(mat, round((z1 - z0) * 1000))])

lift = next(r for r in R['EG']['raeume'] if r['id'] == 'K:LI')
lx0, ly0, lx1, ly1 = lift['rect']
grube = mk('IfcBuildingElementProxy', 'Liftgrube (Annahme 1,50 m unter OKFF)', SE, [(lx0 - .125, ly0 - .125, lx1 + .125, ly1 + .125, BPD['liftgrube_uk_m'], BPD['bp_uk_m'])], objtype='Liftgrube')
pset(grube, 'Pset_Wohnanlage', {'UK_m': BPD['liftgrube_uk_m'], 'Hinweis': BPD['liftgrube_annahme']})


# ------------------------------------------------------------------ Waende, Raeume, Fenster, Tueren, Moebel je Geschoss
def wall_orient(w):
    (xa, ya), (xb, yb) = w['linienzug']
    return 'h' if abs(ya - yb) < 1e-9 else 'v'


def seg_cover(w, orient, coord, a, b):
    (xa, ya), (xb, yb) = w['linienzug']
    if orient == 'h':
        return abs(ya - coord) < 1e-6 and abs(yb - coord) < 1e-6 and min(xa, xb) <= a + 1e-6 and max(xa, xb) >= b - 1e-6
    return abs(xa - coord) < 1e-6 and abs(xb - coord) < 1e-6 and min(ya, yb) <= a + 1e-6 and max(ya, yb) >= b - 1e-6


def room_at(g, x, y):
    for r in R[g]['raeume']:
        if r['x0'] - 1e-9 <= x <= r['x1'] + 1e-9 and r['y0'] - 1e-9 <= y <= r['y1'] + 1e-9: return r
    return None


def archicad_name(g, w):
    """Wandtyp (raumliste) -> Archicad-Bauteilname (siehe archicad/AUFBAU_ANLEITUNG.md)."""
    t = w['typ']
    if t == 'AW': return 'AW 38 STB-WDVS'
    if t == 'TIW': return 'TIW 20 STB'
    if t == 'NIW': return 'NIW 11,5'
    o = wall_orient(w); (xa, ya), (xb, yb) = w['linienzug']; th = w['dicke_cm'] / 100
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


def rect_net(r, WL):
    """Nettorechteck: Raumkante (Achse) minus halbe Wanddicke der angrenzenden Waende (laengste Ueberdeckung)."""
    out = []
    for coord, orient, lo, hi in ((r['x0'], 'v', r['y0'], r['y1']), (r['x1'], 'v', r['y0'], r['y1']), (r['y0'], 'h', r['x0'], r['x1']), (r['y1'], 'h', r['x0'], r['x1'])):
        best = 0.0; th = 0.0
        for w in WL:
            if wall_orient(w) != orient: continue
            (xa, ya), (xb, yb) = w['linienzug']
            c = xa if orient == 'v' else ya
            if abs(c - coord) > 1e-6: continue
            a, b = sorted((ya, yb) if orient == 'v' else (xa, xb))
            ov = min(hi, b) - max(lo, a)
            if ov > best + 1e-9: best, th = ov, w['dicke_cm'] / 100
        out.append(th / 2)
    return (r['x0'] + out[0], r['y0'] + out[2], r['x1'] - out[1], r['y1'] - out[3])


def hinge_vec(auf):
    ax = re.search(r'\b([xy])\b', auf['angel']).group(1)
    s = -1 if 'kleiner' in auf['angel'] else 1
    return (s, 0) if ax == 'x' else (0, s)


DIR = {'Nord': (0, 1), 'Süd': (0, -1), 'Ost': (1, 0), 'West': (-1, 0)}
FUSS_EG = [('Parkett', 15), ('Heizestrich Zement', 65), ('PE-Folie', 0.2), ('EPS-T Trittschalldämmung', 30), ('EPS-W 20 Heizrohrdämmung', 50)]
FUSS_OG = [('Parkett', 15), ('Heizestrich Zement', 65), ('PE-Folie', 0.2), ('EPS-T Trittschalldämmung', 30), ('EPS-W 20 Heizrohrdämmung', 40), ('Ausgleichsschüttung gebunden', 50)]
MOEBEL_H = {'Küche': .9, 'Insel': .9, 'Sofa': .8, 'Sessel': .8, 'Couchtisch': .4, 'Esstisch': .75, 'Bett': .5, 'Schrank': 2.0, 'Kommode': .8, 'Regal': 2.0,
            'Schreibtisch': .75, 'WC': .4, 'Waschtisch': .85, 'Dusche': .05, 'Wanne': .55, 'Waschmaschine': .85, 'Trockner': .85}
AW_LAY = [(s['baustoff'], s['dicke_mm']) for s in AUF['AW 38 STB-WDVS']['schichten']]
HOST = {}
for g in GESCH:
    G = R[g]; S = ST[g]; hh = G['hoehen']; WL = G['waende']
    # --- Waende (1:1 aus raumliste, Achse = Linienzug)
    for w in WL:
        (xa, ya), (xb, yb) = w['linienzug']; th = w['dicke_cm'] / 100; o = wall_orient(w)
        ext = OUT if w['typ'] == 'AW' else 0.0         # AW-Enden bis Aussenkante (Eckausbildung)
        if o == 'h':
            box = (min(xa, xb) - ext, ya - th / 2, max(xa, xb) + ext, ya + th / 2, w['z_von_m'], w['z_bis_m'])
        else:
            box = (xa - th / 2, min(ya, yb) - ext, xa + th / 2, max(ya, yb) + ext, w['z_von_m'], w['z_bis_m'])
        an = archicad_name(g, w)
        e = mk('IfcWall', f"{w['bezeichnung']} {w['id']} ({an})", S, [box], predef='SOLIDWALL' if w['tragend'] else 'PARTITIONING')
        e.Tag = w['id']
        pset(e, 'Pset_WallCommon', {'IsExternal': w['typ'] == 'AW', 'LoadBearing': bool(w['tragend']), 'Reference': an})
        pset(e, 'Pset_Wohnanlage', {'RaumlisteID': w['id'], 'Wandtyp': w['typ'], 'Archicad_Bauteil': an, 'Dicke_cm': w['dicke_cm'], 'Geschoss': g,
                                    'Linienzug_m': f'({xa:g}|{ya:g}) -> ({xb:g}|{yb:g})', 'Achslänge_m': w['laenge_m'], 'z_von_m': w['z_von_m'], 'z_bis_m': w['z_bis_m'],
                                    'Vorsatzschale': bool(w['vorsatzschale']),
                                    'Dicke_Hinweis': 'Rohbaudicke (Kern) laut raumliste; Achse = Linienzug' + ('; AW-Enden um halbe Dicke zur Eckausbildung verlängert' if ext else '')})
        qto(e, 'Qto_WallBaseQuantities', {'Length': round((box[2] - box[0]) if o == 'h' else (box[3] - box[1]), 3), 'Width': th, 'Height': round(w['z_bis_m'] - w['z_von_m'], 3)})
        if w['typ'] == 'AW': layers(e, 'AW 38 STB-WDVS', AW_LAY)
        if w['vorsatzschale']:
            vs = 0.075
            assert o == 'v'
            px = xa; side = -1 if (room_at(g, px - th / 2 - .1, (ya + yb) / 2) or {}).get('wohnung', 'Kern') != 'Kern' else 1
            y_lo, y_hi = min(ya, yb) + OUT, max(ya, yb) - 0.125
            bx = (px - th / 2 - vs, y_lo, px - th / 2, y_hi, hh['okff_m'], hh['okff_m'] + LICHT) if side < 0 else (px + th / 2, y_lo, px + th / 2 + vs, y_hi, hh['okff_m'], hh['okff_m'] + LICHT)
            seite = 'Westseite (Wohnen/Essen)' if side < 0 else 'Ostseite'
            c = mk('IfcCovering', f"Vorsatzschale {w['id']} (Mineralwolle 50 + GKP 2x12,5)", S, [bx], predef='CLADDING')
            pset(c, 'Pset_Wohnanlage', {'RaumlisteID': w['id'], 'Aufbau': 'Mineralwolle-Dämmplatte 50 mm + Gipskartonplatte 2 x 1,25 cm = 75 mm', 'Seite': seite,
                                        'Archicad_Bauteil': 'WTW 34 STB-VS (Vorsatzschale)'})
            pset(e, 'Pset_Wohnanlage_Vorsatzschale', {'Vorsatzschale': True, 'Dicke_mm': 75, 'Aufbau': 'Mineralwolle 50 + GKP 2 x 12,5', 'Seite': seite})
        HOST[w['id']] = (e, w, th)
    # --- Raeume (IfcSpace, Nettoflaeche) + Bodenaufbau (IfcCovering je Raum)
    for r in G['raeume']:
        nx0, ny0, nx1, ny1 = rect_net(r, WL)
        net = round((nx1 - nx0) * (ny1 - ny0), 3)
        whg = WHG[r['wohnung']]
        nm = f"{whg}: {r['name']}" if r['wohnung'] != 'Kern' else f"Kern: {r['name']}"
        sp = mk('IfcSpace', nm, S, [(nx0, ny0, nx1, ny1, hh['okff_m'], hh['okff_m'] + LICHT)], predef='INTERNAL', container=False)
        sp.LongName = r['name']
        run('aggregate.assign_object', products=[sp], relating_object=S[0])
        pset(sp, 'Pset_SpaceCommon', {'Reference': r['id'], 'IsExternal': False})
        qto(sp, 'Qto_SpaceBaseQuantities', {'NetFloorArea': net, 'GrossFloorArea': round(r['flaeche_m2'], 3), 'Height': LICHT})
        pset(sp, 'Pset_Wohnanlage', {'RaumlisteID': r['id'], 'Wohnung': whg, 'Geschoss': g, 'Nutzung': r['nutzung'], 'Typ': r['typ'],
                                     'Fläche_Achsmaß_m2': r['flaeche_m2'], 'Nettofläche_m2': net,
                                     'Hinweis': 'Fläche_Achsmaß = raumliste (Raumkante = Wandachse); Nettofläche = abzüglich halber Wanddicken'})
        add_zone(whg, sp)
        fb = FUSS_EG if g == 'EG' else FUSS_OG
        fc = mk('IfcCovering', f"Fußbodenaufbau {g} {nm}", S, [(nx0, ny0, nx1, ny1, hh['okrd_m'], hh['okff_m'])], predef='FLOORING')
        pset(fc, 'Pset_Wohnanlage', {'Dicke_m': hh['fussbodenaufbau_m'], 'OKRD_m': hh['okrd_m'], 'OKFF_m': hh['okff_m'], 'Aufbau': stext(fb), 'Raum': r['id'],
                                     'Archicad_Bauteil': 'BP 80 WU-XPS (Fußbodenanteil)' if g == 'EG' else 'GD 49 STB-FBH (Fußbodenanteil)'})
        layers(fc, 'Fußbodenaufbau EG' if g == 'EG' else 'Fußbodenaufbau OG', fb)
        covers(sp, fc)
    # --- Fenster
    for fe in G['fenster']:
        o = 'h' if fe['koordinate_laengs'] == 'x' else 'v'
        a, b, c = fe['position_von'], fe['position_bis'], fe['achse_koordinate']
        hw = [w for w in WL if wall_orient(w) == o and seg_cover(w, o, c, a, b)]
        assert hw, (fe['id'], 'keine Wirtswand')
        wall, wd, th = HOST[hw[0]['id']]
        sill, ht = fe['bruestung_m'], fe['hoehe_m']
        z0 = hh['okff_m'] + sill; z1 = z0 + ht
        ob = (a, c - th / 2 - .05, b, c + th / 2 + .05, z0, z1) if o == 'h' else (c - th / 2 - .05, a, c + th / 2 + .05, b, z0, z1)
        wb = (a, c - .06, b, c + .06, z0, z1) if o == 'h' else (c - .06, a, c + .06, b, z0, z1)
        op = opening(S, wall, f"Öffnung {fe['id']}", ob)
        r = next(x for x in G['raeume'] if x['id'] == fe['raum'])
        art = {'F': 'Fenster', 'FT': 'Fenstertür / Hebeschiebetür', 'EV': 'Eckverglasung / raumhoch'}[fe['art']]
        win = mk('IfcWindow', f"{art} {fe['wand']} {WHG[r['wohnung']]} {r['name']} {fe['id']}", S, [wb], predef='WINDOW', OverallHeight=ht, OverallWidth=round(b - a, 3))
        run('feature.add_filling', opening=op, element=win)
        win.Tag = fe['id']
        pset(win, 'Pset_WindowCommon', {'IsExternal': True, 'Reference': art})
        pset(win, 'Pset_Wohnanlage', {'RaumlisteID': fe['id'], 'Art': fe['art'], 'Art_Text': art, 'Raum': fe['raum'], 'Wand': fe['wand'], 'Wohnung': WHG[r['wohnung']],
                                      'Brüstung_m': sill, 'Höhe_m': ht, 'Breite_m': fe['breite_m'], 'Wirtswand': wd['id'], 'Geschoss': g})
    # --- Tueren
    for t in G['tueren']:
        o = 'h' if t['wand_richtung'].startswith('x') else 'v'
        c = t['wand_koordinate']; p = t['position_mitte'][0 if o == 'h' else 1]; wd_ = t['breite_m']
        hw = [w for w in WL if wall_orient(w) == o and seg_cover(w, o, c, p - wd_ / 2, p + wd_ / 2)]
        assert hw, (t['id'], 'keine Wirtswand')
        wall, wdat, th = HOST[hw[0]['id']]
        ht = 2.1
        z0, z1 = hh['okff_m'], hh['okff_m'] + ht
        ob = (p - wd_ / 2, c - th / 2 - .05, p + wd_ / 2, c + th / 2 + .05, z0, z1) if o == 'h' else (c - th / 2 - .05, p - wd_ / 2, c + th / 2 + .05, p + wd_ / 2, z0, z1)
        db = (p - wd_ / 2, c - .03, p + wd_ / 2, c + .03, z0, z1) if o == 'h' else (c - .03, p - wd_ / 2, c + .03, p + wd_ / 2, z0, z1)
        op = opening(S, wall, f"Öffnung {t['id']}", ob)
        a = t['aufschlag']; vn = list(t['verbindung'])
        if a:
            hv = hinge_vec(a); sd = DIR[a['schwenkt_nach']]; right = (-sd[1], sd[0])
            opt = 'SINGLE_SWING_RIGHT' if (hv[0] * right[0] + hv[1] * right[1]) > 0 else 'SINGLE_SWING_LEFT'
            atext = f"Band {a['angel']}, schwenkt nach {a['schwenkt_nach']} in {a['schwenkt_in_raum']}"
        else:
            opt = 'SLIDING_TO_LEFT' if t['art'] == 'Lift' else 'NOTDEFINED'
            atext = 'Schiebetür (Lift), kein Aufschlag' if t['art'] == 'Lift' else 'Durchgang ohne Türblatt'
        if t['art'] == 'Öffnung':
            door = mk('IfcDoor', f"Öffnung ohne Türblatt {' - '.join(vn)} {t['id']}", S, [db], predef='USERDEFINED', objtype='Öffnung ohne Türblatt', OverallHeight=ht, OverallWidth=wd_)
        else:
            door = mk('IfcDoor', f"{t['art']} {' - '.join(vn)} {t['id']}", S, [db], predef='DOOR', OverallHeight=ht, OverallWidth=wd_)
        door.OperationType = opt if t['art'] != 'Öffnung' else 'NOTDEFINED'
        door.Tag = t['id']
        run('feature.add_filling', opening=op, element=door)
        pset(door, 'Pset_DoorCommon', {'IsExternal': t['art'] == 'Haustür', 'FireExit': t['art'] in ('Wohnungstür', 'Haustür'), 'Reference': f"{t['art']} {wd_:g} x 2,10 m"})
        pset(door, 'Pset_Wohnanlage', {'RaumlisteID': t['id'], 'Art': t['art'], 'Verbindung': ' / '.join(vn), 'Aufschlag': atext, 'Breite_m': wd_, 'Höhe_m': ht,
                                       'Wirtswand': wdat['id'], 'Geschoss': g,
                                       'OperationType_Konvention': 'Betrachter steht auf der Aufschlagseite (Seite, zu der die Tür schwenkt), Blick auf die Tür'})
    # --- Moebel
    for m in G['moebel']:
        x0_, y0_, x1_, y1_ = m['rect']; hz = MOEBEL_H.get(m['art'], 0.8)
        fe_ = mk('IfcFurniture', f"{m['art']} {m['raum']}", S, [(x0_, y0_, x1_, y1_, hh['okff_m'], hh['okff_m'] + hz)])
        pset(fe_, 'Pset_Wohnanlage', {'Art': m['art'], 'Raum': m['raum'], 'Höhe_m': hz, 'Höhe_Hinweis': 'Höhe Annahme (nicht in raumliste)', 'Geschoss': g})

# ------------------------------------------------------------------ Stiegenhaus (schematisch) + Lift
n_r, tread, wf, thick = 9, 0.28, 1.2, 0.18
riser = H['geschosshoehe_m'] / 18
STX0, STX1, STY0, STY1 = 11.125, 14.875, 8.4, 12.875
stair_op = {}
for g, up in (('EG', 'OG1'), ('OG1', 'PH')):
    S = ST[g]; Ht = H['geschosshoehe_m']
    stair = run('root.create_entity', ifc_class='IfcStair', name=f'Treppe {g} -> {up} (schematisch, zweiläufig mit Zwischenpodest)', predefined_type='HALF_TURN_STAIR')
    stair.ObjectPlacement = P(0, 0, 0, S[0].ObjectPlacement)
    run('spatial.assign_container', products=[stair], relating_structure=S[0])
    pset(stair, 'Pset_Wohnanlage', {'Hinweis': 'schematisch: 2 Läufe b = 1,20 m, 9 Steigungen je Lauf (17,2 cm), Auftritt 28 cm, Podest 3,75 m breit; keine Ausführungsplanung',
                                    'Geschoss_von': g, 'Geschoss_nach': up, 'Steigung_m': round(riser, 4), 'Auftritt_m': tread})
    f1 = run('root.create_entity', ifc_class='IfcStairFlight', name=f'Lauf 1 {g}', predefined_type='STRAIGHT')
    f2 = run('root.create_entity', ifc_class='IfcStairFlight', name=f'Lauf 2 {g}', predefined_type='STRAIGHT')
    run_len = (n_r - 1) * tread
    for fl, x0_, y0_, d, zz in ((f1, 11.25, STY0, 1, 0.0), (f2, 13.55, STY0 + run_len, -1, Ht / 2)):
        fl.ObjectPlacement = P(0, 0, 0, S[0].ObjectPlacement)
        fl.NumberOfRisers = n_r; fl.NumberOfTreads = n_r - 1; fl.RiserHeight = round(riser, 4); fl.TreadLength = tread
        fl.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'SweptSolid', [flight_item(x0_, wf, y0_, d, zz, n_r, riser, tread, thick)])])
        run('aggregate.assign_object', products=[fl], relating_object=stair)
    z0 = ELEV[g]
    land = mk('IfcSlab', f'Zwischenpodest {g} -> {up}', S, [(STX0, STY0 + run_len, STX1, STY1, z0 + Ht / 2 - 0.2, z0 + Ht / 2)], predef='LANDING', container=False)
    run('aggregate.assign_object', products=[land], relating_object=stair)
    stair_op[up] = (STX0, STY0, STX1, STY1)

lg = mk('IfcTransportElement', 'Aufzug (Kabine schematisch, Schacht K:LI)', ST['EG'], [(lx0 + .45, ly0 + .55, lx1 - .45, ly1 - .55, 0.0, 2.2)], predef='ELEVATOR')
pset(lg, 'Pset_Wohnanlage', {'Schacht': 'K:LI (x 13-15, y 4-6,5)', 'Haltestellen': 'EG, OG1, PH', 'Grube_UK_m': BPD['liftgrube_uk_m'],
                             'Hinweis': 'Kabine schematisch (1,1 x 1,4 m), Herstellermaße offen; Lift/Technik körperschallentkoppelt planen'})
kopf = mk('IfcBuildingElementProxy', 'Liftschachtkopf über Dach (Annahme 0,8 m)', ST['PH'], [(lx0 - .125, ly0 - .125, lx1 + .125, ly1 + .125, H['dach']['okrd_dach_m'], H['dach']['ok_substrat_m'] + 0.8)], objtype='Liftschachtkopf')
pset(kopf, 'Pset_Wohnanlage', {'Hinweis': 'Schachtkopf ragt ca. 0,6-1,0 m über das Dach (Annahme, Hersteller)', 'OK_m': round(H['dach']['ok_substrat_m'] + 0.8, 3)})


# ------------------------------------------------------------------ Geschossdecken, Terrassendecke, Dach, Balkone
def slab(name, S, box, ptype, props, opens=()):
    e = mk('IfcSlab', name, S, [box], predef=ptype)
    pset(e, 'Pset_SlabCommon', {'IsExternal': ptype == 'ROOF', 'LoadBearing': True, 'Reference': props.get('Archicad_Bauteil')})
    pset(e, 'Pset_Wohnanlage', props)
    qto(e, 'Qto_SlabBaseQuantities', {'Width': round(box[5] - box[4], 3), 'GrossArea': round((box[2] - box[0]) * (box[3] - box[1]), 3)})
    layers(e, 'Stahlbeton 28', [('Stahlbeton C30/37', 280)])
    for i, ob in enumerate(opens, 1):
        opening(S, e, f'Treppenöffnung {i}', (ob[0], ob[1], ob[2], ob[3], box[4] - .05, box[5] + .05))
    return e


okrd = H['okrd_m']; uk = H['uk_rohdecke_m']
GD_AUF = 'Fußbodenaufbau 20 cm (Parkett 15 + Heizestrich 65 + PE + EPS-T 30 + EPS-W 40 + Ausgleich 50) darüber; Deckenputz 10 mm'
slab('Geschossdecke über EG (STB 28)', ST['OG1'], (X0, Y0, X1, Y1, uk['ueber_EG'], okrd['OG1']), 'FLOOR',
     {'UK_m': uk['ueber_EG'], 'OKRD_m': okrd['OG1'], 'Archicad_Bauteil': 'GD 49 STB-FBH', 'Aufbau': GD_AUF}, opens=[stair_op['OG1']])
slab('Geschossdecke über OG1 (STB 28)', ST['PH'], (X0, 2.2 - OUT, X1, Y1, uk['ueber_OG1'], okrd['PH']), 'FLOOR',
     {'UK_m': uk['ueber_OG1'], 'OKRD_m': okrd['PH'], 'Archicad_Bauteil': 'GD 49 STB-FBH', 'Aufbau': GD_AUF}, opens=[stair_op['PH']])
tb = R['PH']['balkone_terrassen'][0]
slab('Terrassendecke über OG1 (STB 28, Rohdecke)', ST['PH'], (X0, Y0, X1, 2.2 - OUT, uk['ueber_OG1'], okrd['PH']), 'ROOF',
     {'UK_m': uk['ueber_OG1'], 'OKRD_m': tb['rohdecke_okrd_m'], 'Archicad_Bauteil': 'TD 46 STB-Terrasse', 'Deckenversprung': False,
      'Entwässerung': tb['rinne'], 'Gefälle': tb['gefaelle'], 'U_Wert_mittel_W_m2K': tb['u_wert_w_m2k'], 'U_Wert_dünnste_Stelle': tb['u_wert_duennste_stelle_w_m2k']})
tauf = [('Feinsteinzeugplatte', 20), ('Stelzlager niedrig (höhenverstellbar, Hochpunkt)', 20), ('Schutz-/Drainagematte', 5), ('Abdichtung Bitumen 2-lagig', 8),
        ('Gefälledämmung PIR (Hochpunkt 110 mm, Ø 132 mm)', 110), ('Dampfsperre Bitumen', 5)]
tcov = mk('IfcCovering', 'Terrassenaufbau PH (Belag-OK 6,168)', ST['PH'], [(0.0, 0.0, 26.0, 2.2 - OUT, okrd['PH'], tb['belag_ok_m'])], predef='FLOORING')
pset(tcov, 'Pset_Wohnanlage', {'Aufbau_von_oben': stext(tauf), 'Aufbauhöhe_m': tb['aufbau_hoehe_m'], 'Belag_OK_m': tb['belag_ok_m'], 'Belag_unter_OKFF_cm': tb['belag_unter_okff_cm'],
                               'Entwässerungsrinne': tb['rinne'], 'Archicad_Bauteil': 'TD 46 STB-Terrasse (Aufbau 0,168 m, siehe HOEHEN.md)'})
layers(tcov, 'Terrassenaufbau PH', tauf)
rb = tb['belag_ok_m']
rl = mk('IfcRailing', 'Geländer Dachterrasse PH (1,00 m, Annahme)', ST['PH'],
        [(X0, Y0, X1, Y0 + .05, rb, rb + 1.0), (X0, Y0, X0 + .05, 2.2 - OUT, rb, rb + 1.0), (X1 - .05, Y0, X1, 2.2 - OUT, rb, rb + 1.0)], predef='GUARDRAIL')
pset(rl, 'Pset_RailingCommon', {'Height': 1.0, 'IsExternal': True}); pset(rl, 'Pset_Wohnanlage', {'Hinweis': 'Absturzsicherung Dachterrasse: Annahme (in raumliste nicht enthalten)', 'OK_m': rb + 1.0})
dk = H['dach']
slab('Dachplatte PH (STB 28)', ST['PH'], (X0, 2.2 - OUT, X1, Y1, uk['ueber_PH_dach'], dk['okrd_dach_m']), 'ROOF',
     {'UK_m': uk['ueber_PH_dach'], 'OKRD_m': dk['okrd_dach_m'], 'Archicad_Bauteil': 'FD 64 STB-Gruendach', 'Dachaufbau_m': dk['dachaufbau_m'], 'OK_Substrat_m': dk['ok_substrat_m']})
fsch = [(s['baustoff'], s['dicke_mm']) for s in AUF['FD 64 STB-Gruendach']['schichten']][:6]
at = dk['attika_dicke_m']
dcov = mk('IfcCovering', 'Dachaufbau Gründach (Warmdach, 34,8 cm)', ST['PH'], [(X0 + at, 2.2 - OUT + at, X1 - at, Y1 - at, dk['okrd_dach_m'], dk['ok_substrat_m'])], predef='ROOFING')
pset(dcov, 'Pset_Wohnanlage', {'Aufbau_von_oben': stext(fsch), 'Dachaufbau_m': dk['dachaufbau_m'], 'OK_Substrat_m': dk['ok_substrat_m'], 'Archicad_Bauteil': 'FD 64 STB-Gruendach'})
layers(dcov, 'Dachaufbau FD', fsch)
att = mk('IfcBuildingElementProxy', 'Attika (H 0,50 über Substrat, d 0,25, Annahme)', ST['PH'], [
    (X0, 2.2 - OUT, X1, 2.2 - OUT + at, dk['okrd_dach_m'], dk['ok_attika_m']), (X0, Y1 - at, X1, Y1, dk['okrd_dach_m'], dk['ok_attika_m']),
    (X0, 2.2 - OUT + at, X0 + at, Y1 - at, dk['okrd_dach_m'], dk['ok_attika_m']), (X1 - at, 2.2 - OUT + at, X1, Y1 - at, dk['okrd_dach_m'], dk['ok_attika_m'])], objtype='Attika')
pset(att, 'Pset_Wohnanlage', {'Höhe_über_Substrat_m': dk['attika_h_m'], 'Dicke_m': at, 'OK_m': dk['ok_attika_m'],
                              'Hinweis': 'Annahme; als IfcBuildingElementProxy, damit die IfcWall-Zählung der Raumliste unverändert bleibt'})
for b in R['OG1']['balkone_terrassen']:
    bx0, by0, bx1, by1 = b['rect']; S = ST['OG1']
    ks = mk('IfcSlab', f"Balkon Kragplatte {b['wohnung']} (STB 20, Isokorb)", S, [(bx0, by0, bx1, -OUT, b['kragplatte_uk_m'], b['kragplatte_ok_m'])], predef='FLOOR')
    pset(ks, 'Pset_SlabCommon', {'IsExternal': True, 'LoadBearing': True})
    pset(ks, 'Pset_Wohnanlage', {'Archicad_Bauteil': 'BA 37 STB-Kragplatte', 'RaumlisteID': b['id'], 'Wohnung': b['wohnung'], 'Kragplatte_cm': b['kragplatte_cm'], 'OK_m': b['kragplatte_ok_m'], 'UK_m': b['kragplatte_uk_m'],
                                 'Isokorb': b['isokorb_typ'], 'Thermisch_getrennt': bool(b['thermisch_getrennt']), 'Tiefe_m': b['tiefe_m'], 'Breite_m': b['breite_m'],
                                 'Fläche_m2': b['flaeche_m2'], 'in_BGF': bool(b['in_bgf'])})
    pset(ks, 'Pset_Isokorb', {'Typ': b['isokorb_typ'], 'Thermisch_getrennt': True, 'Hersteller': 'offen', 'Statik': 'offen'})
    layers(ks, 'Kragplatte STB 20', [('Stahlbeton C30/37', 200)])
    baufb = [('Belag', 20), ('Stelzlager höhenverstellbar', 130), ('Abdichtung/Gefälle', 20)]
    bcov = mk('IfcCovering', f"Balkonbelag {b['wohnung']} (0,17 m)", S, [(bx0, by0, bx1, -OUT, b['kragplatte_ok_m'], b['belag_ok_m'])], predef='FLOORING')
    pset(bcov, 'Pset_Wohnanlage', {'Archicad_Bauteil': 'BA 37 STB-Kragplatte (Belaganteil 0,17 m)', 'Aufbau': stext(baufb), 'Belag_OK_m': b['belag_ok_m'], 'Belag_unter_OKFF_cm': b['belag_unter_okff_cm']})
    layers(bcov, 'Balkonbelag', baufb)
    gl = mk('IfcRailing', f"Balkongeländer {b['wohnung']} (1,00 m)", S,
            [(bx0, by0, bx1, by0 + .05, b['belag_ok_m'], b['gelaender_ok_m']), (bx0, by0, bx0 + .05, -OUT, b['belag_ok_m'], b['gelaender_ok_m']),
             (bx1 - .05, by0, bx1, -OUT, b['belag_ok_m'], b['gelaender_ok_m'])], predef='GUARDRAIL')
    pset(gl, 'Pset_RailingCommon', {'Height': 1.0, 'IsExternal': True}); pset(gl, 'Pset_Wohnanlage', {'Geländer_OK_m': b['gelaender_ok_m'], 'RaumlisteID': b['id']})
for b in R['EG']['balkone_terrassen']:
    bx0, by0, bx1, by1 = b['rect']
    tc = mk('IfcCovering', f"Terrasse auf Gelände {b['wohnung']} (Belag)", ST['EG'], [(bx0, by0, bx1, -OUT, b['belag_ok_m'] - 0.10, b['belag_ok_m'])], predef='FLOORING')
    pset(tc, 'Pset_Wohnanlage', {'RaumlisteID': b['id'], 'Wohnung': b['wohnung'], 'Belag_OK_m': b['belag_ok_m'], 'Belag_Dicke_m': 0.10, 'Belag_Dicke_Hinweis': 'Annahme (in raumliste nicht angegeben)',
                                 'Lichte_Höhe_unter_Kragplatte_m': b['unter_balkon_lichte_hoehe_m'], 'Fläche_m2': b['flaeche_m2'], 'Hinweis': b['hinweis']})

# ------------------------------------------------------------------ Nebengebaeude (Grundstueckskoordinaten, eigenes Gebaeude)
NB = R['nebengebaeude']
nbld = run('root.create_entity', ifc_class='IfcBuilding', name='Nebengebäude (Garage, Müll-/Fahrradraum, Carport)')
nbld.ObjectPlacement = P(0, 0, 0, site.ObjectPlacement)
run('aggregate.assign_object', products=[nbld], relating_object=site)
NS = {}
for k, ln in (('Garage', 'Garage (2 Stellplätze, geschlossen)'), ('Muell-Fahrradraum', 'Müll- und Fahrradraum (geschlossen)'), ('Carport', 'Carport (4 Stellplätze, offen)')):
    s = run('root.create_entity', ifc_class='IfcBuildingStorey', name=k); s.Elevation = 0.0; s.LongName = ln
    s.ObjectPlacement = P(0, 0, 0, nbld.ObjectPlacement); run('aggregate.assign_object', products=[s], relating_object=nbld); NS[k] = (s, 0.0)
WT, WH_, RD = 0.25, 2.6, 0.20      # Wanddicke, Wandhoehe, Dachdicke (Annahmen)


def shed(key, rect, title, tore=None, tuer=None):
    S = NS[key]; x0, y0, x1, y1 = rect
    fl = mk('IfcSlab', f'Bodenplatte {title} (Annahme 20 cm)', S, [(x0, y0, x1, y1, -0.20, 0.0)], predef='BASESLAB')
    pset(fl, 'Pset_Wohnanlage', {'Hinweis': 'Annahme 20 cm (nicht in raumliste)'})
    ws = {}
    for nm, bx in (('Süd', (x0, y0, x1, y0 + WT)), ('Nord', (x0, y1 - WT, x1, y1)), ('West', (x0, y0 + WT, x0 + WT, y1 - WT)), ('Ost', (x1 - WT, y0 + WT, x1, y1 - WT))):
        w = mk('IfcWall', f'Außenwand {nm} {title}', S, [bx + (0.0, WH_)], predef='SOLIDWALL')
        pset(w, 'Pset_WallCommon', {'IsExternal': True, 'LoadBearing': True}); pset(w, 'Pset_Wohnanlage', {'Dicke_cm': 25, 'Höhe_m': WH_, 'Hinweis': 'Wanddicke/Höhe Annahme (STB oder Mauerwerk)'})
        ws[nm] = w
    mk('IfcSlab', f'Flachdach {title} (Annahme 20 cm)', S, [(x0, y0, x1, y1, WH_, WH_ + RD)], predef='ROOF')
    sp = mk('IfcSpace', title, S, [(x0 + WT, y0 + WT, x1 - WT, y1 - WT, 0.0, WH_)], predef='INTERNAL', container=False)
    run('aggregate.assign_object', products=[sp], relating_object=S[0])
    a = round((x1 - x0 - 2 * WT) * (y1 - y0 - 2 * WT), 3)
    qto(sp, 'Qto_SpaceBaseQuantities', {'NetFloorArea': a, 'Height': WH_}); pset(sp, 'Pset_Wohnanlage', {'Fläche_Rect_m2': round((x1 - x0) * (y1 - y0), 3), 'Nettofläche_m2': a})
    for nm, (p, wdt) in (tore or {}).items():
        op = opening(S, ws['Nord'], f'Öffnung {nm}', (p - wdt / 2, y1 - WT - .05, p + wdt / 2, y1 + .05, 0.0, 2.1))
        d = mk('IfcDoor', nm, S, [(p - wdt / 2, y1 - WT / 2 - .04, p + wdt / 2, y1 - WT / 2 + .04, 0.0, 2.1)], predef='GATE', OverallHeight=2.1, OverallWidth=wdt)
        run('feature.add_filling', opening=op, element=d); pset(d, 'Pset_Wohnanlage', {'Hinweis': 'Sektionaltor (Annahme), Tor Nord zum Vorplatz'})
    if tuer:
        p, wdt = tuer
        op = opening(S, ws['West'], 'Öffnung Tür Müll-/Fahrradraum', (x0 - .05, p - wdt / 2, x0 + WT + .05, p + wdt / 2, 0.0, 2.1))
        d = mk('IfcDoor', 'Tür Müll-/Fahrradraum (West)', S, [(x0 + WT / 2 - .03, p - wdt / 2, x0 + WT / 2 + .03, p + wdt / 2, 0.0, 2.1)], predef='DOOR', OverallHeight=2.1, OverallWidth=wdt)
        run('feature.add_filling', opening=op, element=d); pset(d, 'Pset_Wohnanlage', {'Hinweis': 'Tür West zum Fußweg FW-3/FW-4'})
    return sp


gar = NB['garage']
sg = [s for s in NB['stellplaetze'] if s['typ'] == 'Garage']
gsp = shed('Garage', gar['rect'], 'Garage', tore={f"Garagentor {s['id']}": ((s['rect'][0] + s['rect'][2]) / 2, 2.5) for s in sg})
for s_ in sg:
    p = mk('IfcSpace', f"Stellplatz {s_['id']}", NS['Garage'], [(s_['rect'][0] + (WT if s_['id'].endswith('1') else 0), s_['rect'][1] + WT, s_['rect'][2] - (WT if s_['id'].endswith('2') else 0), s_['rect'][3] - WT, 0.0, 0.05)],
           predef='PARKING', container=False)
    run('aggregate.assign_object', products=[p], relating_object=gsp)
mf = NB['muell_fahrradraum']
fw4 = next(x for x in NB['fussweg'] if x['id'].startswith('FW-4'))
shed('Muell-Fahrradraum', mf['rect'], 'Müll-/Fahrradraum', tuer=((fw4['rect'][1] + fw4['rect'][3]) / 2, 1.0))
cp = NB['carport']; cx0, cy0, cx1, cy1 = cp['rect']; SC = NS['Carport']
for i, (px, py) in enumerate([(cx0 + .1, cy0 + .1), (cx1 - .1, cy0 + .1), (cx0 + .1, (cy0 + cy1) / 2), (cx1 - .1, (cy0 + cy1) / 2), (cx0 + .1, cy1 - .1), (cx1 - .1, cy1 - .1)], 1):
    c = mk('IfcColumn', f'Carport-Stütze {i}', SC, [(px - .1, py - .1, px + .1, py + .1, 0.0, 2.5)], predef='COLUMN')
    pset(c, 'Pset_Wohnanlage', {'Hinweis': 'Stahlstütze 20 x 20 cm (Annahme)'})
cd = mk('IfcSlab', 'Carport-Dach (offen, Annahme 15 cm)', SC, [(cx0, cy0, cx1, cy1, 2.5, 2.65)], predef='ROOF')
pset(cd, 'Pset_Wohnanlage', {'Hinweis': 'Flachdach Annahme; offen, nicht in BGF', 'Fläche_m2': cp['flaeche_m2'], 'Stellplätze': cp['plaetze']})
for s_ in (s for s in NB['stellplaetze'] if s['typ'].startswith('Carport')):
    p = mk('IfcSpace', f"Stellplatz {s_['id']}", SC, [tuple(s_['rect'][:4]) + (0.0, 0.05)], predef='PARKING', container=False)
    run('aggregate.assign_object', products=[p], relating_object=SC[0])

# ------------------------------------------------------------------ Zonen (Wohnungen + Kern)
for n, (z, els) in zones.items():
    run('group.assign_group', products=els, group=z)
    qa = 0.0
    for e in els:
        for rel in e.IsDefinedBy:
            d = rel.RelatingPropertyDefinition
            if d.is_a('IfcElementQuantity'):
                qa += sum(q.AreaValue for q in d.Quantities if q.Name == 'NetFloorArea')
    pset(z, 'Pset_ZoneCommon', {'Reference': n})
    pset(z, 'Pset_Wohnanlage', {'Nettofläche_Summe_m2': round(qa, 2), 'Anzahl_Räume': len(els)})

out = os.path.join(HERE, 'wohnhaus.ifc')
f.write(out)
print('geschrieben', out)
