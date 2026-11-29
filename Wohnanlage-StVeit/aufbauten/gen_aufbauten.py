#!/usr/bin/env python3
"""Aufbauten v3 (Höhensystem entwurf_final/HOEHEN.md, Korrekturrunde v3: geneigte Terrassen-Rohdecke, geneigte Balkon-Kragplatte): rechnet U-Werte nach EN ISO 6946 neu,
schreibt aufbauten.json, archicad_aufbauten.json, die Schichtdiagramme (SVG) und gleicht die Tabellen in
aufbauten.md ab. PNG: render_png.js (Playwright). Der Lauf ist idempotent (Änderungen werden per ID gesetzt).
Alle Werte ANNAHME ([A]) bzw. Vorentwurf, zu prüfen."""
import json, re, html, os
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
d = json.load(open(P('aufbauten.json'), encoding='utf-8'))
A = {a['id']: a for a in d['aufbauten']}

def L(nr, material, dicke, lam, kat, in_u=True, anm='', rho=None, **kw):
    s = {'nr': nr, 'material': material, 'dicke_mm': float(dicke), 'lambda_': lam, 'rho': rho,
         'kategorie': kat, 'in_u_wert_enthalten': in_u, 'anmerkung': anm}
    s.update(kw)
    return s

# --- v2-Änderungen ------------------------------------------------------------------------------
# Wandtypen laut wandtypen.md (idempotent)
for a in d['aufbauten']:
    for s in a['schichten']:
        if a['id'] in ('WTW', 'STW') and s['material'] == 'Stahlbeton':
            s['dicke_mm'] = 250.0
        if a['id'] == 'BP' and s['material'].startswith('WU-Beton-Bodenplatte'):
            s['dicke_mm'] = 400.0
            s['material'] = 'WU-Beton-Bodenplatte 40 (weiße Wanne)'

# GD: Wärmestrom nach oben (Wohnung unten -> oben), konservativ: Rsi = Rse = 0,10 (EN ISO 6946 Tab. 7); bisher 0,17/0,17
A['GD'].update(rsi=0.10, rse=0.10)
A['GD']['name'] = 'Geschossdecke EG/1.OG mit Fußbodenheizung (Fußbodenaufbau 20 cm)'
A['GD']['hoehen'] = {'bezug': 'OKFF EG = ±0,00 m', 'z_ok_tragschicht_m': 2.90, 'okff_m': 3.10, 'uk_tragschicht_m': 2.62,
                     'lichte_hoehe_m': 2.61, 'hinweis': 'Beispiel Decke über EG: OKRD +2,90 = OKFF OG1 − 0,20; UK Rohdecke +2,62; Putz bis +2,61'}
A['BP']['name'] = 'Bodenplatte gegen Erdreich (EG, Fußbodenaufbau 16 cm auf der Platte)'
A['BP']['hoehen'] = {'bezug': 'OKFF EG = ±0,00 m', 'z_ok_tragschicht_m': -0.16, 'okff_m': 0.0, 'uk_tragschicht_m': -0.56,
                     'hinweis': 'Fußbodenaufbau 15+65+30+50 mm = 0,16 m, OKRD −0,16; XPS UK −0,70; Magerbeton UK −0,80; Kies UK −1,00'}
A['FD']['hoehen'] = {'bezug': 'OKFF EG = ±0,00 m', 'z_ok_tragschicht_m': 9.10, 'hinweis': 'OKRD Dach +9,10; Dachaufbau 0,348; OK Substrat +9,448; OK Attika +9,948 (H 0,50 über Substrat)'}

TD = {
    'id': 'TD', 'name': 'Terrasse Penthouse auf Dach 1.OG (Warmdach, Plattenbelag, PIR, Rohdecke 2 % geneigt)',
    'richtung': 'außen (oben) -> innen (unten)', 'rsi': 0.10, 'rse': 0.04,
    'schichten': [
        L(1, 'Feinsteinzeugplatte, eben', 20, 1.3, 'belag', rho=2300),
        L(2, 'Stelzlager höhenverstellbar (Luft)', 20, None, 'luft', False, 'Höhe 20 mm an der Tür, 64 mm am Südrand (Belag eben)', dicke_rand_mm=64.0),
        L(3, 'Schutz-/Drainagematte', 5, None, 'drain', False, 'nicht angerechnet'),
        L(4, 'Abdichtung Bitumen 2-lagig', 8, 0.17, 'abd', rho=1200),
        L(5, 'Dämmung PIR [A], konstant 110 mm, parallel zur Rohdecke', 110, 0.022, 'daemm',
          anm='[A] Herstellerwert zu prüfen; Dicke überall 110 mm', rho=32),
        L(6, 'Dampfsperre Bitumen', 5, 0.17, 'abd', rho=1200),
        L(7, 'Stahlbeton-Rohdecke, 2 % geneigt (Dicke konstant)', 280, 2.5, 'beton', rho=2400, anm='OK 6,000 an der Tür, 5,956 am Südrand'),
        L(8, 'Spachtel/Deckenputz', 10, 0.7, 'putz', rho=1400)],
    'oib_rl6': {'u_max': 0.2, 'bauteil': 'Decke gegen Außenluft (Terrasse)', 'eingehalten': True, 'status': 'nicht verifiziert'},
    'archicad_hinweis': 'Verbund auf geneigter Rohdecke (2 % nach Süd, Plattendicke 280 konstant); Schichten parallel zur Rohdecke; Belag eben auf Stelzlagern 20 bis 64 mm',
    'hoehen': {'bezug': 'OKFF EG = ±0,00 m', 'z_ok_tragschicht_m': 6.00, 'z_ok_tragschicht_rand_m': 5.956, 'okff_m': 6.20,
               'gefaelle_prozent': 2.0, 'gefaelle_mm': 44, 'rohdecke_geneigt': True,
               'rohdecke_ok_tuer_m': 6.000, 'rohdecke_ok_suedrand_m': 5.956, 'rohdecke_uk_tuer_m': 5.720, 'rohdecke_uk_suedrand_m': 5.676,
               'aufbau_ueber_rohdecke_tuer_mm': 168, 'aufbau_ueber_rohdecke_suedrand_mm': 212,
               'stelzlager_mm': [20, 64], 'belag_eben': True,
               'belag_ok_m': 6.168, 'belag_unter_okff_cm': 3.2,
               'lichte_hoehe_darunter_tuer_m': 2.61, 'lichte_hoehe_darunter_suedrand_m': 2.566,
               'hinweis': 'Rohdecke 28 cm mit 2 % Gefälle nach Süden (OK 6,000 → 5,956, UK 5,720 → 5,676), PIR 110 mm konstant, Belag eben OK 6,168 auf Stelzlagern 20 → 64 mm. '
                          'Aufbau über Rohdecke 168 mm (Tür) bzw. 212 mm (Südrand). Lichte Höhe OG1 darunter 2,61 m (Tür) bzw. 2,566 m (Südrand, ≥ 2,55).'},
}
BA = {
    'id': 'BA', 'name': 'Balkon OG1 (Kragplatte 20 cm, 2 % geneigt, Isokorb K [A])',
    'richtung': 'außen (oben) -> unten (Kragplatte, kalt/unbeheizt)', 'rsi': 0.0, 'rse': 0.0, 'u_nicht_erforderlich': True,
    'schichten': [
        L(1, 'Feinsteinzeugplatte, eben', 20, 1.3, 'belag', rho=2300),
        L(2, 'Stelzlager höhenverstellbar (Luft, Gefälleausgleich)', 130, None, 'luft', False, 'Höhe 130 mm am Anschluss, 174 mm am freien Rand [A]', dicke_rand_mm=174.0),
        L(3, 'Abdichtung/Schutzlage (Bitumen/Flüssigkunststoff)', 20, 0.17, 'abd', anm='[A] Abdichtung + Schutzlage zusammen 20 mm, parallel zur Kragplatte'),
        L(4, 'Stahlbeton-Kragplatte 20 cm, 2 % geneigt (Isokorb K [A])', 200, 2.5, 'beton', rho=2400, anm='OK 2,900 am Anschluss, 2,856 am freien Rand')],
    'oib_rl6': None,
    'archicad_hinweis': 'Auskragende Platte, 2 % nach außen geneigt (Plattendicke 200 konstant), thermisch getrennt (Isokorb K [A], Dämmkörper ca. 80 mm, Herstellerwert zu prüfen); U-Wert nicht erforderlich',
    'anschluss': {'isokorb': 'Typ K (Annahme), Dämmkörper ca. 80 mm, in der Dämmebene (Herstellerangaben zu prüfen)',
                  'psi_annahme_w_mk': 0.15, 'psi_status': 'Annahme [A], Herstellerwert/Energieausweis',
                  'detail': 'siehe DETAILS.md, Detail Balkon-Isokorb (detail_balkon.svg)'},
    'hoehen': {'bezug': 'OKFF EG = ±0,00 m', 'z_ok_tragschicht_m': 2.90, 'z_ok_tragschicht_rand_m': 2.856, 'okff_m': 3.10,
               'uk_tragschicht_m': 2.70, 'uk_tragschicht_rand_m': 2.656,
               'gefaelle_prozent': 2.0, 'gefaelle_mm': 44, 'kragplatte_geneigt': True,
               'belag_eben': True, 'belag_ok_m': 3.07, 'belag_unter_okff_cm': 3.0, 'gelaender_ok_m': 4.07,
               'aufbau_anschluss_mm': 170, 'aufbau_rand_mm': 214,
               'hinweis': 'Kragplatte 20 cm konstant, 2 % (44 mm) nach außen geneigt: OK +2,900 → +2,856, UK +2,700 → +2,656; Belag eben OK +3,07 (3 cm unter OKFF OG1); '
                          'Aufbau 170 mm (Belag 20 + Stelzlager 130 + Abdichtung/Schutz 20) am Anschluss bis 214 mm (Stelzlager 174) am Rand; 2 Balkone je 2,2 x 11 m'},
}
d['aufbauten'] = [a for a in d['aufbauten'] if a['id'] not in ('TD', 'BA')]
d['aufbauten'].insert([a['id'] for a in d['aufbauten']].index('BP'), TD)   # Reihenfolge ... FD, TD, BP
d['aufbauten'].append(BA)
A = {a['id']: a for a in d['aufbauten']}

ARCH = {'AW': 'AW 38 STB-WDVS', 'WTW': 'WTW 34 STB-VS', 'STW': 'STW 37 STB-MW', 'GD': 'GD 49 STB-FBH',
        'FD': 'FD 64 STB-Gruendach', 'TD': 'TD 46 STB-Terrasse', 'BP': 'BP 100 FBH-WU-XPS', 'BA': 'BA 37 STB-Kragplatte'}
ROHBAU = {'AW': 'Rohbau 20 cm STB (Wandtyp AW 38)', 'WTW': 'Rohbau 25 cm STB (Wandtyp WTW/KW 25)',
          'STW': 'Rohbau 25 cm STB (Wandtyp WTW/KW 25)', 'GD': 'Rohdecke 28 cm STB (Wandtyp GD 28)',
          'FD': 'Rohdecke 28 cm STB', 'TD': 'Rohdecke 28 cm STB (2 % geneigt)', 'BP': 'Bodenplatte 40 cm WU-STB (Wandtyp BP 40)',
          'BA': 'Kragplatte 20 cm STB (2 % geneigt)'}

def fmt(x, n=1):
    return f"{x:.{n}f}".replace('.', ',')
def r2(x): return float(Decimal(x).quantize(Decimal('0.01'), ROUND_HALF_UP))
def dh(s): return s['dicke_mm']   # Dicke für Höhen/Gesamtdicke (variable Schichten: Wert an Tür/Anschluss, Rand in dicke_rand_mm)

# --- Rechnung (EN ISO 6946: R_T = Rsi + Σ d/λ + Rse) -------------------------------------------
for a in d['aufbauten']:
    a['archicad_name'] = ARCH[a['id']]
    a['gesamtdicke_mm'] = round(sum(dh(s) for s in a['schichten'] if s['kategorie'] != 'folie'), 1)   # v3: Kies (erde) zählt mit, BP = 1000 mm
    if any('dicke_rand_mm' in s for s in a['schichten']):
        a['gesamtdicke_rand_mm'] = round(sum(s.get('dicke_rand_mm', dh(s)) for s in a['schichten'] if s['kategorie'] != 'folie'), 1)
    if a.get('u_nicht_erforderlich'):
        for k in ('R_schichten', 'R_T', 'U', 'U_2stellig'):
            a.pop(k, None)
        continue
    R = sum(s['dicke_mm'] / 1000 / s['lambda_'] for s in a['schichten'] if s['in_u_wert_enthalten'])
    a['R_schichten'] = round(R, 3)
    a['R_T'] = round(a['rsi'] + R + a['rse'], 3)
    a['U'] = round(1 / (a['rsi'] + R + a['rse']), 3)
    a['U_2stellig'] = r2(1 / (a['rsi'] + R + a['rse']))
    a['oib_rl6']['eingehalten'] = a['U'] <= a['oib_rl6']['u_max']
    if a['id'] == 'BP':
        a['erdreichwirkung'] = 'nicht berücksichtigt (Rse = 0, Bauteil-U-Wert ohne Erdreich; Nachweis nach EN ISO 13370 zu prüfen)'

def u_of(a, lam_pir=None):
    R = 0.0
    for s in a['schichten']:
        if not s['in_u_wert_enthalten']: continue
        ll = lam_pir if (lam_pir is not None and s['kategorie'] == 'daemm') else s['lambda_']
        R += s['dicke_mm'] / 1000 / ll
    return 1 / (a['rsi'] + R + a['rse'])

# TD: PIR konstant 110 mm -> U überall gleich; Empfindlichkeit gegen λ
td = A['TD']
r_ohne_pir = sum(s['dicke_mm'] / 1000 / s['lambda_'] for s in td['schichten'] if s['in_u_wert_enthalten'] and s['kategorie'] != 'daemm')
pir = [s for s in td['schichten'] if s['kategorie'] == 'daemm'][0]
td['U_varianten'] = {
    'pir_110mm_lambda_0022': round(u_of(td), 3),
    'pir_110mm_lambda_0023': round(u_of(td, 0.023), 3),
    'pir_110mm_lambda_0025': round(u_of(td, 0.025), 3),
    'dicke_fuer_u_020_bei_lambda_0022_mm': round(((1 / 0.20) - td['rsi'] - td['rse'] - r_ohne_pir) * 0.022 * 1000, 1),
    'lambda_grenze_u_020_bei_110mm': round(0.110 / ((1 / 0.20) - td['rsi'] - td['rse'] - r_ohne_pir), 4),
    'u_grenze': 0.20,
    'hinweis': 'EN ISO 6946, nur Schichten mit λ; PIR 110 mm konstant, daher U überall gleich (v2: Dämmung 110 bis 154 mm, Mittel 0,157). Korrekturen nach Anhang F (Befestiger) und Alterung PIR nicht berücksichtigt; λ 0,022 [A] Herstellerwert.'}
td['zusatz'] = (f"U überall {fmt(td['U'],3)} (PIR 110 mm konstant; λ 0,023: {fmt(td['U_varianten']['pir_110mm_lambda_0023'],3)}) | Rohdecke 2 % geneigt "
                f"(OK 6,000 → 5,956), Belag eben 6,168 | Stelzlager 20 bis 64 mm")
A['BA']['zusatz'] = 'Kragplatte 20 cm, 2 % (44 mm) geneigt: OK 2,900 → 2,856 | Belag eben OK 3,07 | Aufbau 170 (Anschluss) bis 214 mm (Rand)'

# Höhen je Schicht (Oberkante), vom Tragschicht-Niveau ausgehend
for a in d['aufbauten']:
    h = a.get('hoehen')
    if not h or 'z_ok_tragschicht_m' not in h: continue
    sl = a['schichten']
    si = [i for i, s in enumerate(sl) if s['kategorie'] == 'beton' and s['dicke_mm'] >= 200 and 'Stahlbeton' in s['material'] + 'Stahlbeton' and 'Magerbeton' not in s['material']][0]
    z0 = h['z_ok_tragschicht_m']
    for i, s in enumerate(sl):
        if i < si:
            z = z0 + sum(dh(sl[j]) * (0 if sl[j]['kategorie'] == 'folie' else 1) for j in range(i, si)) / 1000
        else:
            z = z0 - sum(dh(sl[j]) for j in range(si, i)) / 1000
        s['ok_m'] = round(z, 4)
        # v3: Schichten unterhalb der variablen Stelzlager (parallel zur geneigten Platte) liegen am Rand um das Gefälle tiefer
        if 'z_ok_tragschicht_rand_m' in h:
            var_i = [j for j, t in enumerate(sl) if 'dicke_rand_mm' in t][0]
            s.pop('ok_rand_m', None)
            if i > var_i:
                s['ok_rand_m'] = round(z + h['z_ok_tragschicht_rand_m'] - z0, 4)
            else:
                s['ok_rand_m'] = round(z, 4)

d['stand'] = '2026-11-29'
d['bezug'] = ('Höhensystem v3 (entwurf_final/HOEHEN.md): BP Fußbodenaufbau 16 cm (OKRD −0,16), GD 20 cm, Terrasse TD mit 2 % geneigter Rohdecke (PIR 110 mm konstant, λ 0,022 [A], '
              'U 0,187, Belag eben auf Stelzlagern 20 bis 64 mm), Balkon BA mit 2 % geneigter Kragplatte (Aufbau 170 bis 214 mm), lichte Höhe 2,61 m (Terrasse Südrand OG1 2,566 m); '
              'Wandtypen laut ../wandtypen.md. [A] = Annahme.')
json.dump(d, open(P('aufbauten.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# --- archicad_aufbauten.json -------------------------------------------------------------------
arch = []
for a in d['aufbauten']:
    e = {'name': a['archicad_name'], 'beschreibung': a['name'], 'richtung': a['richtung'], 'gesamtdicke_mm': a['gesamtdicke_mm'],
         'schichten': [], 'u_wert': a.get('U')}
    sm = round(sum(dh(s) for s in a['schichten'] if s['kategorie'] != 'folie'), 1)
    assert abs(sm - a['gesamtdicke_mm']) < 0.05
    for s in a['schichten']:
        x = {'baustoff': s['material'], 'dicke_mm': dh(s), 'lambda': s['lambda_']}
        if 'ok_m' in s: x['ok_m'] = s['ok_m']
        if 'dicke_rand_mm' in s:
            x['dicke_rand_mm'] = s['dicke_rand_mm']; x['hinweis'] = 'variabel: Wert an Tür/Anschluss, am Rand dicke_rand_mm (Belag eben)'
        if 'ok_rand_m' in s and s['ok_rand_m'] != s['ok_m']: x['ok_rand_m'] = s['ok_rand_m']
        e['schichten'].append(x)
    if 'gesamtdicke_rand_mm' in a: e['gesamtdicke_rand_mm'] = a['gesamtdicke_rand_mm']
    if a['id'] == 'BP':
        e['hinweis'] = ('U-Wert ohne Erdreichwirkung (Rse = 0); OK Platte −0,16, Fußbodenaufbau 0,16. Gesamtdicke 1000 mm = Fußbodenaufbau 160 + Bodenplatte-Rohbau 400 + Unterbau 440 '
                        '(XPS 140 + Magerbeton 100 + Kies 200); Name BP 100 stimmt mit der Schichtsumme überein (v3, vorher "BP 80" mit 800 mm ohne Kies). '
                        'Alternativ als getrennte Bauteile siehe Einträge „Fussbodenaufbau EG 160“, „Bodenplatte-Rohbau 400“, „Unterbau 440“ (nicht zusätzlich zum Gesamtverbund verwenden).')
    if a['id'] == 'GD': e['hinweis'] = 'Wärmestrom nach oben, Rsi = Rse = 0,10; OK Rohdecke = OKFF − 0,20'
    if a['id'] == 'TD':
        e['geneigt'] = {'gefaelle_prozent': 2.0, 'richtung': 'nach Süden (y = 0)', 'rohdecke_ok_tuer_m': 6.000, 'rohdecke_ok_suedrand_m': 5.956, 'plattendicke_mm': 280,
                        'belag_ok_m': 6.168, 'belag_eben': True, 'stelzlager_mm': [20, 64]}
        e['u_wert_lambda_0023'] = a['U_varianten']['pir_110mm_lambda_0023']
        e['hinweis'] = ('Verbund auf geneigter Rohdecke (2 % nach Süd, Dicke 280 konstant, OK 6,000 Tür → 5,956 Südrand); Schichten 2 bis 8 parallel zur Rohdecke, PIR 110 mm konstant; '
                        'Gesamtdicke 458 mm an der Tür (Stelzlager 20), 502 mm am Südrand (Stelzlager 64). Belag eben OK +6,168 = 3,2 cm unter OKFF PH, Stelzlager 20 bis 64 mm '
                        '(in Archicad Belag + Stelzlager als eigene ebene Schicht/Platte führen, wenn die Ebenheit dargestellt werden soll); Rinne vor den Türen; U 0,187 überall')
    if a['id'] == 'BA':
        e['geneigt'] = {'gefaelle_prozent': 2.0, 'richtung': 'nach außen (Süd)', 'kragplatte_ok_anschluss_m': 2.900, 'kragplatte_ok_rand_m': 2.856,
                        'plattendicke_mm': 200, 'belag_ok_m': 3.07, 'belag_eben': True, 'stelzlager_mm': [130, 174], 'aufbau_mm': [170, 214]}
        e['hinweis'] = ('Kragplatte 20 cm konstant, 2 % (44 mm) nach außen geneigt (OK 2,900 → 2,856); Belag eben OK +3,07; Aufbau 170 mm am Anschluss (Belag 20 + Stelzlager 130 + Abdichtung/Schutz 20) '
                        'bis 214 mm am freien Rand (Stelzlager 174); Gesamtdicke 370 bzw. 414 mm; U-Wert nicht erforderlich; Isokorb K [A]; Geländer 1,00 m; Details DETAILS.md')
        e['anschluss'] = a['anschluss']
    arch.append(e)
# BP: Alternative als getrennte Bauteile (Namen = Schichtsummen)
bp = A['BP']; bps = bp['schichten']
fuss = [s for s in bps[:5]]; rohbau = [bps[5]]; unter = [s for s in bps[6:]]
def teil(name, besch, sl):
    t = round(sum(dh(s) for s in sl if s['kategorie'] != 'folie'), 1)
    return {'name': name, 'beschreibung': besch, 'teil_von': 'BP 100 FBH-WU-XPS (Alternative zum Gesamtverbund, nicht zusätzlich verwenden)',
            'gesamtdicke_mm': t, 'schichten': [{'baustoff': s['material'], 'dicke_mm': dh(s), 'lambda': s['lambda_'], 'ok_m': s['ok_m']} for s in sl], 'u_wert': None}
for nm, be, sl, z in (('Fussbodenaufbau EG 160', 'Fußbodenaufbau auf der Bodenplatte EG (OK ±0,00, UK −0,16)', fuss, 160.0),
                      ('Bodenplatte-Rohbau 400', 'WU-Stahlbeton-Bodenplatte 40 cm (OK −0,16, UK −0,56)', rohbau, 400.0),
                      ('Unterbau 440', 'XPS 140 + Sauberkeitsschicht Magerbeton 100 + Rollierung Kies 200 (OK −0,56, UK −1,00)', unter, 440.0)):
    t = teil(nm, be, sl); assert t['gesamtdicke_mm'] == z, (nm, t['gesamtdicke_mm'])
    arch.append(t)
assert abs(160 + 400 + 440 - bp['gesamtdicke_mm']) < 0.05
json.dump(arch, open(P('archicad_aufbauten.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# --- SVG ---------------------------------------------------------------------------------------
COL = {'putz': '#efe6d6', 'daemm': '#f2d95c', 'beton': '#b8b8b8', 'gk': '#e4eef2', 'belag': '#c79b6a',
       'estrich': '#d2d2c0', 'folie': '#7fb3d5', 'trittschall': '#f0b770', 'schuett': '#c9c2a8',
       'gruen': '#7fbf5f', 'drain': '#4f9a8a', 'abd': '#2f2f2f', 'beton2': '#9a9a9a', 'erde': '#9c7a52', 'luft': '#ffffff'}
E_ = lambda t: html.escape(t, quote=True)
def lam(s): return f" | λ {s['lambda_']:.3f}".replace('.', ',') if s['in_u_wert_enthalten'] else ''
def fz(z):
    t = f"{z:+.3f}"
    if abs(round(z, 2) - z) < 0.0006: t = f"{z:+.2f}"
    return ('±0,00' if abs(z) < 0.0006 else t).replace('.', ',').replace('-', '−')

def svg(a):
    wall = a['id'] in ('AW', 'WTW', 'STW')
    ba = a.get('u_nicht_erforderlich')
    if ba:
        l2 = 'U-Wert nicht erforderlich (auskragend, thermisch getrennt) | Isokorb K [A] | Belag eben OK +3,07 = 3 cm unter OKFF OG1'
        l3 = 'Kein OIB-RL-6-Richtwert für dieses Bauteil angesetzt; Anschluss siehe DETAILS.md (Balkon-Isokorb), ψ nur Annahme, zu prüfen'
    else:
        l2 = f'U = {fmt(a["U_2stellig"],2)} W/(m²K)  |  R_T = {fmt(a["R_T"],2)} m²K/W  |  Rsi {fmt(a["rsi"],2)} / Rse {fmt(a["rse"],2)}'
        l3 = (f'OIB-RL 6 Richtwert U ≤ {fmt(a["oib_rl6"]["u_max"],2)} ({E_(a["oib_rl6"]["bauteil"])}): '
              f'{"erfüllt" if a["oib_rl6"]["eingehalten"] else "NICHT erfüllt"} - Wert nicht verifiziert, zu prüfen')
    head = (f'<text x="30" y="36" font-size="20" font-weight="bold">{E_(a["name"])}</text>'
            f'<text x="30" y="62" font-size="14">{E_(l2)}</text>'
            f'<text x="30" y="84" font-size="13" fill="#333">{E_(l3)}</text>'
            f'<text x="30" y="106" font-size="12" fill="#a00">ANNAHME [A]/Richtwert, Vorentwurf. Schichtdarstellung nicht maßstäblich. Gestrichelt = nicht in U-Wert angerechnet.'
            f'{" Bodenplatte: U ohne Erdreichwirkung (Rse = 0)." if a["id"]=="BP" else ""}</text>')
    if a.get('zusatz'):
        head += f'<text x="30" y="126" font-size="12.5" fill="#064">{E_(a["zusatz"])}</text>'
    body = ''
    tot = fmt(a['gesamtdicke_mm'] / 10)
    if 'gesamtdicke_rand_mm' in a: tot += ' bis ' + fmt(a['gesamtdicke_rand_mm'] / 10)
    ends = a['richtung'].replace(' -> ', '|').split('|')
    if wall:
        x = 60.0; n_ = len(a['schichten'])
        for i, s in enumerate(a['schichten']):
            w = max(16, 4.5 * s['dicke_mm'] / 10); ly = 360 + 28 * (n_ - 1 - i)
            cx = x + w / 2
            body += (f'<rect x="{x:g}" y="160" width="{w:g}" height="170" fill="{COL[s["kategorie"]]}" stroke="#222" stroke-width="1"/>'
                     f'<polyline points="{cx:g},330 {cx:g},{ly} 512,{ly}" fill="none" stroke="#555" stroke-width="0.8"/>'
                     f'<text x="520" y="{ly+4}" font-size="13" fill="#111">{s["nr"]}. {E_(s["material"])} - {fmt(s["dicke_mm"]/10)} cm{lam(s)}</text>')
            x += w
        first = ends[0].replace(' (unbeheizt angenommen)', ''); last = ends[1].replace(' (unbeheizt angenommen)', '')
        body += (f'<text x="60" y="148" font-size="13" fill="#333">{E_(first)}</text>'
                 f'<text x="{x:g}" y="148" font-size="13" text-anchor="end" fill="#333">{E_(last)}</text>'
                 f'<line x1="60" y1="344" x2="{x:g}" y2="344" stroke="#222"/>'
                 f'<text x="{(60+x)/2:g}" y="126" font-size="14" text-anchor="middle" font-weight="bold">Gesamt {tot} cm</text>')
        H = 552
    else:
        y = 160.0
        for s in a['schichten']:
            dc = dh(s) / 10
            h = 14 if dc < 0.1 else min(110, max(26, 4.2 * dc))
            if dc < 1.0 and dc >= 0.1: h = max(h, 18)
            cy = y + h / 2; dash = '' if s['in_u_wert_enthalten'] else ' stroke-dasharray="4 3"'
            t = f"{s['nr']}. {E_(s['material'])} - {fmt(s['dicke_mm']/10, 2 if s['dicke_mm']/10<0.1 else 1)} cm{lam(s)}"
            if 'dicke_rand_mm' in s:
                t = f"{s['nr']}. {E_(s['material'])} - {fmt(s['dicke_mm']/10)} cm (bis {fmt(s['dicke_rand_mm']/10)} cm am Rand)"
            body += (f'<rect x="70" y="{y:g}" width="230" height="{h:g}" fill="{COL[s["kategorie"]]}" stroke="#222" stroke-width="1"{dash}/>'
                     f'<line x1="300" y1="{cy:g}" x2="382" y2="{cy:g}" stroke="#555" stroke-width="0.8"/>'
                     f'<text x="390" y="{cy+4:g}" font-size="13" fill="#111">{t}</text>')
            if 'ok_m' in s and s['kategorie'] != 'folie':
                body += f'<text x="304" y="{y+h/2-3 if h>=18 else y+h-2:g}" font-size="10.5" fill="#06c">OK {fz(s["ok_m"])}</text>'
            y += h
        # Unterkante
        sl = a['schichten']
        if 'ok_m' in sl[-1]:
            ukz = sl[-1]['ok_m'] - dh(sl[-1]) / 1000
            body += f'<text x="304" y="{y+13:g}" font-size="10.5" fill="#06c">UK {fz(ukz)} (m, Bezug OKFF EG)</text>'
        body += (f'<text x="70" y="148" font-size="13" fill="#333">{E_(ends[0])}</text>'
                 f'<text x="70" y="{y+22:g}" font-size="13" fill="#333">{E_(ends[1])}</text>'
                 f'<text x="58" y="{(160+y)/2:g}" font-size="14" font-weight="bold" text-anchor="middle" transform="rotate(-90 58 {(160+y)/2:g})">Gesamt {tot} cm</text>')
        H = round(y + 22 + 66)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="980" height="{H}" viewBox="0 0 980 {H}" font-family="Arial, Helvetica, sans-serif">'
            f'<rect width="980" height="{H}" fill="#fff"/>{head}{body}</svg>'), H

sizes = {}
for a in d['aufbauten']:
    s, H = svg(a)
    open(P(f'aufbau_{a["id"]}.svg'), 'w', encoding='utf-8').write(s)
    sizes[a['id']] = [980, H]
json.dump(sizes, open(P('.svg_sizes.json'), 'w'))

# --- aufbauten.md: Tabellen, U-Zeilen, Archicad-Zeilen und Abschnitt 6 abgleichen -----------------------
md = open(P('aufbauten.md'), encoding='utf-8').read()
cm = lambda mm: fmt(mm / 10) if mm >= 1 else fmt(mm / 10, 2)

def rows(a):
    out = []
    for s in a['schichten']:
        an = s['anmerkung']
        dd = cm(s['dicke_mm'])
        if 'dicke_rand_mm' in s: dd += f" (bis {cm(s['dicke_rand_mm'])} am Rand)"
        if a.get('u_nicht_erforderlich'):
            lm = fmt(s['lambda_'], 3) if s['lambda_'] else '-'
            nm = s['material'] if s['lambda_'] else f"*{s['material']}* - nicht angerechnet"
            out.append(f"| {s['nr']} | {nm}{f' ({an})' if an else ''} | {dd} | {lm} | - |")
        elif s['in_u_wert_enthalten']:
            out.append(f"| {s['nr']} | {s['material']}{f' ({an})' if an else ''} | {dd} | {fmt(s['lambda_'],3)} | {fmt(s['dicke_mm']/1000/s['lambda_'],3)} |")
        else:
            out.append(f"| {s['nr']} | *{s['material']}* - nicht angerechnet{f' ({an})' if an and an != 'nicht angerechnet' else ''} | {dd} | - | - |")
    return out

for a in d['aufbauten']:
    tag = f"![{a['id']}](aufbau_{a['id']}.png)"
    if tag not in md:
        print('WARN md ohne Abschnitt', a['id']); continue
    i = md.index(tag)
    t0 = md.index('| Nr |', i); t1 = md.index('| | **Summe**', t0); t2 = md.index('\n', t1) + 1
    hdr = md[t0:md.index('\n', t0) + 1]
    sep = '|---|---|---:|---:|---:|\n'
    if a.get('u_nicht_erforderlich'):
        tab = hdr + sep + '\n'.join(rows(a)) + f"\n| | **Summe** | **{fmt(a['gesamtdicke_mm']/10)}**{' (Rand ' + fmt(a['gesamtdicke_rand_mm']/10) + ')' if 'gesamtdicke_rand_mm' in a else ''} | | U nicht erforderlich |\n"
    else:
        ri = f"| | Rsi / Rse (EN ISO 6946) | | | {fmt(a['rsi'],2)} / {fmt(a['rse'],2)} |\n"
        tab = hdr + sep + ri + '\n'.join(rows(a)) + f"\n| | **Summe** | **{fmt(a['gesamtdicke_mm']/10)}**{' (Südrand ' + fmt(a['gesamtdicke_rand_mm']/10) + ')' if 'gesamtdicke_rand_mm' in a else ''} | | **R_T = {fmt(a['R_T'],2)}** |\n"
    md = md[:t0] + tab + md[t2:]
    if not a.get('u_nicht_erforderlich'):
        j = md.index('**U = 1 / R_T', t0); je = md.index('**', j + 4) + 2
        md = md[:j] + f"**U = 1 / R_T = 1 / {fmt(a['R_T'],2)} = {fmt(a['U_2stellig'],2)} W/(m²K)**" + md[je:]
    m = re.search(r'Archicad-Bauteilbezeichnung: \*\*`[^`]*`\*\*', md[t0:])
    if m and md.index('### ', t0) > t0 + m.start():
        md = md[:t0 + m.start()] + f"Archicad-Bauteilbezeichnung: **`{a['archicad_name']}`**" + md[t0 + m.end():]

dirs = {'AW': 'von außen nach innen', 'WTW': 'von Wohnung A nach Wohnung B', 'STW': 'von Wohnung nach Stiegenhaus',
        'GD': 'von oben (Wohnung oben) nach unten', 'FD': 'von außen (oben) nach innen (unten)', 'TD': 'von außen (oben) nach innen (unten)',
        'BP': 'von innen (oben) nach Erdreich (unten)', 'BA': 'von oben (Belag) nach unten (Kragplatte)'}
sec = ("## 6. Archicad-Aufbauten\n\n"
       "Verbundbauteile für die lokale Archicad-Sitzung (Tapir/Python). Schichtfolge wie im Diagramm, Dicken in mm, Baustoff wie in `archicad_aufbauten.json`. "
       "Alle Werte Vorentwurfsannahmen [A]. Schichten mit λ \"-\" sind in Archicad als Skin ohne Wärmeleitfähigkeit anzulegen (nicht in U angerechnet). "
       "Die PE-Folie (0,2 mm) ist keine eigene Skin-Dicke von Belang, Umgang in Archicad (eigene Skin oder weglassen) ist **zu prüfen**. "
       "Bodenplatte: U-Wert ohne Erdreichwirkung. Die Gesamtdicke der Wandverbundbauteile ist die Rohbaudicke aus `wandtypen.md` plus Putz/WDVS/Vorsatzschale; Bodenplatte BP 100: Gesamtdicke 1000 mm inkl. Kies 200 (v3, vorher Name „BP 80“ mit 800 mm ohne Kies), alternativ getrennt „Fussbodenaufbau EG 160“ + „Bodenplatte-Rohbau 400“ + „Unterbau 440“. "
       "TD und BA sind geneigte Platten (2 %): Dicke/OK gelten an der Tür bzw. am Anschluss, Spalte „Rand“ am Südrand bzw. freien Rand (Belag bleibt eben, Stelzlager gleichen aus). "
       "Spalte OK: Oberkante der Schicht in m über OKFF EG (nur Schichten mit Höhenbezug, Höhensystem v3).\n")
for a in d['aufbauten']:
    u = '' if a.get('u_nicht_erforderlich') else f"; U = {fmt(a['U_2stellig'],2)} W/(m²K){' (ohne Erdreichwirkung)' if a['id']=='BP' else ''}"
    sec += f"\n### {a['archicad_name']} - {a['name']}\n\nSchichtfolge {dirs[a['id']]}{u}; Gesamtdicke {fmt(a['gesamtdicke_mm'])} mm{' an Tür/Anschluss, ' + fmt(a['gesamtdicke_rand_mm']) + ' mm am Rand' if 'gesamtdicke_rand_mm' in a else ''}.\n\n| Nr | Baustoff | Dicke [mm] | λ [W/mK] | OK [m] | OK Rand [m] | Hinweis |\n|---|---|---:|---:|---:|---:|---|\n"
    for s_ in a['schichten']:
        hin = s_['anmerkung'] if (s_['in_u_wert_enthalten'] or a.get('u_nicht_erforderlich') and s_['lambda_']) else ('nicht angerechnet' + (f"; {s_['anmerkung']}" if s_['anmerkung'] and s_['anmerkung'] != 'nicht angerechnet' else ''))
        dm = f"{dh(s_):g}".replace('.', ',')
        if 'dicke_rand_mm' in s_: dm += f" (Rand {s_['dicke_rand_mm']:g})".replace('.', ',')
        okr = fz(s_['ok_rand_m']) if ('ok_rand_m' in s_ and s_['ok_rand_m'] != s_['ok_m']) else '-'
        sec += f"| {s_['nr']} | {s_['material']} | {dm} | {fmt(s_['lambda_'],3) if s_['lambda_'] else '-'} | {fz(s_['ok_m']) if 'ok_m' in s_ else '-'} | {okr} | {hin} |\n"
sec += ("\n### Alternative BP getrennt: Fussbodenaufbau EG 160 / Bodenplatte-Rohbau 400 / Unterbau 440\n\n"
        "Statt des Gesamtverbunds „BP 100 FBH-WU-XPS“ (nicht zusätzlich verwenden); die Summe 160 + 400 + 440 = 1000 mm entspricht dem Gesamtverbund.\n\n"
        "| Name | Schichten | Summe [mm] | OK [m] | UK [m] |\n|---|---|---:|---:|---:|\n")
for e_ in arch[-3:]:
    ok_ = e_['schichten'][0]['ok_m']; uk_ = e_['schichten'][-1]['ok_m'] - e_['schichten'][-1]['dicke_mm'] / 1000
    sec += f"| {e_['name']} | " + '; '.join(f"{x['baustoff']} {x['dicke_mm']:g}".replace('.', ',') for x in e_['schichten']) + f" | {e_['gesamtdicke_mm']:g} | {fz(ok_)} | {fz(uk_)} |\n"
k = md.index('## 6. Archicad-Aufbauten')
md = md[:k] + sec
open(P('aufbauten.md'), 'w', encoding='utf-8').write(md)
for a in d['aufbauten']:
    print(a['id'], a['archicad_name'], a['gesamtdicke_mm'], a.get('R_T'), a.get('U'))
print(json.dumps(td['U_varianten'], ensure_ascii=False, indent=1))
print('gesamtdicke_rand', {a['id']: a.get('gesamtdicke_rand_mm') for a in d['aufbauten'] if 'gesamtdicke_rand_mm' in a})
