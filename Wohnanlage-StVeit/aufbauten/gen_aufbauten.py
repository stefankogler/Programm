#!/usr/bin/env python3
"""Rechnet die U-Werte der Aufbauten neu (EN ISO 6946) und erzeugt aufbauten.json,
archicad_aufbauten.json, aufbauten.md (Tabellen/Zahlen) und die Schichtdiagramme (SVG).
PNG: render_png.js (Playwright). Hinweis: der Markdown-Teil patcht die Fassung vom 2026-11-29 (vor Angleichung) einmalig; JSON/SVG/Archicad-JSON sind beliebig oft reproduzierbar. Vorgabe: ../wandtypen.md (WTW/STW 25 cm STB, BP 40 cm)."""
import json, re, html, os
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
d = json.load(open(P('aufbauten.json'), encoding='utf-8'))

# --- Änderungen nach wandtypen.md ------------------------------------------------
for a in d['aufbauten']:
    for s in a['schichten']:
        if a['id'] in ('WTW', 'STW') and s['material'] == 'Stahlbeton':
            s['dicke_mm'] = 250.0
        if a['id'] == 'BP' and s['material'].startswith('WU-Beton-Bodenplatte'):
            s['dicke_mm'] = 400.0
            s['material'] = 'WU-Beton-Bodenplatte 40 (weiße Wanne)'

ARCH = {  # Bauteilbezeichnung in Archicad
    'AW': 'AW 38 STB-WDVS', 'WTW': 'WTW 34 STB-VS', 'STW': 'STW 37 STB-MW',
    'GD': 'GD 49 STB-FBH', 'FD': 'FD 64 STB-Gruendach', 'TD': 'TD 53 STB-Terrasse',
    'BP': 'BP 80 WU-XPS'}
ROHBAU = {'AW': 'Rohbau 20 cm STB (Wandtyp AW 38)', 'WTW': 'Rohbau 25 cm STB (Wandtyp WTW/KW 25)',
          'STW': 'Rohbau 25 cm STB (Wandtyp WTW/KW 25)', 'GD': 'Rohdecke 28 cm STB (Wandtyp GD 28)',
          'FD': 'Rohdecke 28 cm STB', 'TD': 'Rohdecke 28 cm STB', 'BP': 'Bodenplatte 40 cm WU-STB (Wandtyp BP 40)'}

def fmt(x, n=1):
    return f"{x:.{n}f}".replace('.', ',')

for a in d['aufbauten']:
    R = sum(s['dicke_mm'] / 1000 / s['lambda_'] for s in a['schichten'] if s['in_u_wert_enthalten'])
    a['gesamtdicke_mm'] = round(sum(s['dicke_mm'] for s in a['schichten'] if s['kategorie'] not in ('folie', 'erde')), 1)  # wie bisher: ohne PE-Folie und Erdreich/Kies
    a['R_schichten'] = round(R, 3)
    a['R_T'] = round(a['rsi'] + R + a['rse'], 3)
    a['U'] = round(1 / (a['rsi'] + R + a['rse']), 3)
    a['_U2'] = float(Decimal(1 / (a['rsi'] + R + a['rse'])).quantize(Decimal('0.01'), ROUND_HALF_UP))  # Anzeige 2 Stellen
    a['oib_rl6']['eingehalten'] = a['U'] <= a['oib_rl6']['u_max']
    a['archicad_name'] = ARCH[a['id']]
    if a['id'] == 'BP':
        a['erdreichwirkung'] = 'nicht berücksichtigt (Rse = 0, Bauteil-U-Wert ohne Erdreich; Nachweis nach EN ISO 13370 zu prüfen)'
d['stand'] = '2026-11-29'
d['bezug'] = 'Angeglichen an ../wandtypen.md: WTW/STW Stahlbeton 25 cm, Bodenplatte 40 cm, Dach (FD 63,8 cm) und Fußboden (GD 20 cm Aufbau) unverändert laut Wandtypen'
for a in d['aufbauten']:
    U2 = a.pop('_U2'); a['U_2stellig'] = U2
json.dump(d, open(P('aufbauten.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# --- archicad_aufbauten.json -------------------------------------------------------
arch = [{'name': a['archicad_name'], 'beschreibung': a['name'], 'richtung': a['richtung'],
         'gesamtdicke_mm': a['gesamtdicke_mm'],
         'schichten': [{'baustoff': s['material'], 'dicke_mm': s['dicke_mm'], 'lambda': s['lambda_']} for s in a['schichten']],
         'u_wert': a['U']} for a in d['aufbauten']]
for x in arch:
    if x['name'].startswith('BP'):
        x['hinweis'] = 'U-Wert ohne Erdreichwirkung (Rse = 0)'
json.dump(arch, open(P('archicad_aufbauten.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# --- SVG ----------------------------------------------------------------------------
COL = {'putz': '#efe6d6', 'daemm': '#f2d95c', 'beton': '#b8b8b8', 'gk': '#e4eef2', 'belag': '#c79b6a',
       'estrich': '#d2d2c0', 'folie': '#7fb3d5', 'trittschall': '#f0b770', 'schuett': '#c9c2a8',
       'gruen': '#7fbf5f', 'drain': '#4f9a8a', 'abd': '#2f2f2f', 'beton2': '#9a9a9a', 'erde': '#9c7a52', 'luft': '#ffffff'}
E_ = lambda t: html.escape(t, quote=True)

def lam(s): return f" | λ {s['lambda_']:.3f}".replace('.', ',') if s['in_u_wert_enthalten'] else ''

def svg(a):
    wall = a['id'] in ('AW', 'WTW', 'STW')
    head = (f'<text x="30" y="36" font-size="20" font-weight="bold">{E_(a["name"])}</text>'
            f'<text x="30" y="62" font-size="14">U = {fmt(a["U_2stellig"],2)} W/(m²K)  |  R_T = {fmt(a["R_T"],2)} m²K/W  |  Rsi {fmt(a["rsi"],2)} / Rse {fmt(a["rse"],2)}</text>'
            f'<text x="30" y="84" font-size="13" fill="#333">OIB-RL 6 Richtwert U ≤ {fmt(a["oib_rl6"]["u_max"],2)} ({E_(a["oib_rl6"]["bauteil"])}): {"erfüllt" if a["oib_rl6"]["eingehalten"] else "NICHT erfüllt"} - Wert nicht verifiziert, zu prüfen</text>'
            f'<text x="30" y="106" font-size="12" fill="#a00">ANNAHME/Richtwert, Vorentwurf. Schichtdarstellung nicht maßstäblich. Gestrichelt = nicht in U-Wert angerechnet.'
            f'{" Bodenplatte: U ohne Erdreichwirkung (Rse = 0)." if a["id"]=="BP" else ""}</text>')
    body = ''
    tot = fmt(a['gesamtdicke_mm'] / 10)
    ends = a['richtung'].replace(' -> ', '|').split('|')
    if wall:
        x = 60.0; n = len(a['schichten'])
        for i, s in enumerate(a['schichten']):
            w = max(16, 4.5 * s['dicke_mm'] / 10); ly = 360 + 28 * (n - 1 - i)
            cx = x + w / 2
            body += (f'<rect x="{x:g}" y="160" width="{w:g}" height="170" fill="{COL[s["kategorie"]]}" stroke="#222" stroke-width="1"/>'
                     f'<polyline points="{cx:g},330 {cx:g},{ly} 512,{ly}" fill="none" stroke="#555" stroke-width="0.8"/>'
                     f'<text x="520" y="{ly+4}" font-size="13" fill="#111">{s["nr"]}. {E_(s["material"])} - {fmt(s["dicke_mm"]/10)} cm{lam(s)}</text>')
            x += w
        first = ends[0].replace(' (unbeheizt angenommen)', '')
        last = ends[1].replace(' (unbeheizt angenommen)', '')
        body += (f'<text x="60" y="148" font-size="13" fill="#333">{E_(first)}</text>'
                 f'<text x="{x:g}" y="148" font-size="13" text-anchor="end" fill="#333">{E_(last)}</text>'
                 f'<line x1="60" y1="344" x2="{x:g}" y2="344" stroke="#222"/>'
                 f'<text x="{(60+x)/2:g}" y="126" font-size="14" text-anchor="middle" font-weight="bold">Gesamt {tot} cm</text>')
        H = 552
    else:
        y = 160.0
        for s in a['schichten']:
            dc = s['dicke_mm'] / 10
            h = 14 if dc < 0.1 else min(110, max(26, 4.2 * dc))
            cy = y + h / 2; dash = '' if s['in_u_wert_enthalten'] else ' stroke-dasharray="4 3"'
            lbl = E_(s['material'])
            body += (f'<rect x="70" y="{y:g}" width="230" height="{h:g}" fill="{COL[s["kategorie"]]}" stroke="#222" stroke-width="1"{dash}/>'
                     f'<line x1="300" y1="{cy:g}" x2="382" y2="{cy:g}" stroke="#555" stroke-width="0.8"/>'
                     f'<text x="390" y="{cy+4:g}" font-size="13" fill="#111">{s["nr"]}. {lbl} - {fmt(dc, 2 if dc<0.1 else 1)} cm{lam(s)}</text>')
            y += h
        body += (f'<text x="70" y="148" font-size="13" fill="#333">{E_(ends[0])}</text>'
                 f'<text x="70" y="{y+22:g}" font-size="13" fill="#333">{E_(ends[1])}</text>'
                 f'<text x="58" y="{(160+y)/2:g}" font-size="14" font-weight="bold" text-anchor="middle" transform="rotate(-90 58 {(160+y)/2:g})">Gesamt {tot} cm</text>')
        H = round(y + 22 + 88 - 22)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="980" height="{H}" viewBox="0 0 980 {H}" font-family="Arial, Helvetica, sans-serif">'
            f'<rect width="980" height="{H}" fill="#fff"/>{head}{body}</svg>'), H

sizes = {}
for a in d['aufbauten']:
    s, H = svg(a)
    open(P(f'aufbau_{a["id"]}.svg'), 'w', encoding='utf-8').write(s)
    sizes[a['id']] = [980, H]
json.dump(sizes, open(P('.svg_sizes.json'), 'w'))

# --- Markdown -----------------------------------------------------------------------
md = open(P('aufbauten.md'), encoding='utf-8').read()
A = {a['id']: a for a in d['aufbauten']}
cm = lambda mm: fmt(mm / 10) if mm >= 1 else fmt(mm / 10, 2)

def rows(a):
    out = []
    for s in a['schichten']:
        an = s['anmerkung']
        if s['in_u_wert_enthalten']:
            out.append(f"| {s['nr']} | {s['material']}{f' ({an})' if an else ''} | {cm(s['dicke_mm'])} | {fmt(s['lambda_'],3)} | {fmt(s['dicke_mm']/1000/s['lambda_'],3)} |")
        else:
            out.append(f"| {s['nr']} | *{s['material']}* - nicht angerechnet{f' ({an})' if an else ''} | {cm(s['dicke_mm'])} | - | - |")
    return out

for a in d['aufbauten']:
    i = md.index(f"![{a['id']}](aufbau_{a['id']}.png)")
    t0 = md.index('| Nr |', i); t1 = md.index('| | **Summe**', t0); t2 = md.index('\n', t1) + 1
    hdr = md[t0:md.index('\n', t0) + 1]
    sep = '|---|---|---:|---:|---:|\n'
    ri = f"| | Rsi / Rse (EN ISO 6946) | | | {fmt(a['rsi'],2)} / {fmt(a['rse'],2)} |\n"
    tab = hdr + sep + ri + '\n'.join(rows(a)) + f"\n| | **Summe** | **{fmt(a['gesamtdicke_mm']/10)}** | | **R_T = {fmt(a['R_T'],2)}** |\n"
    md = md[:t0] + tab + md[t2:]
    # U-Zeile
    j = md.index('**U = 1 / R_T', t0)
    je = md.index('**', j + 4) + 2
    u = f"**U = 1 / R_T = 1 / {fmt(a['R_T'],2)} = {fmt(a['U_2stellig'],2)} W/(m²K)**"
    md = md[:j] + u + md[je:]
    # Archicad-Zeile direkt nach der U-Zeile (Absatzende)
    pe = md.index('\n', j)
    zeile = f"\n\nArchicad-Bauteilbezeichnung: **`{a['archicad_name']}`** (Verbundbauteil, Schichtfolge siehe Abschnitt 6; Rohbau-Tragschicht: {ROHBAU[a['id']]})."
    md = md[:pe] + zeile + md[pe:]

# Übersicht
def ov(a, label, lim):
    return f"| {label} | {fmt(a['gesamtdicke_mm']/10)} | **{fmt(a['U_2stellig'],2)}** | ≤ {fmt(lim,2)} | ok |"
lines = md.split('\n')
for k, l in enumerate(lines):
    for aid, key in (('WTW', '| Wohnungstrennwand (Stahlbeton + Vorsatzschale) |'), ('STW', '| Stiegenhauswand (Wohnung zu Stiegenhaus) |'),
                     ('BP', '| Bodenplatte gegen Erdreich')):
        if l.startswith(key) and 'ok |' in l and '**' in l:
            a = A[aid]; lines[k] = f"{l.split('|')[1].join(['|','|'])} {fmt(a['gesamtdicke_mm']/10)} | **{fmt(a['U_2stellig'],2)}** | ≤ {fmt(a['oib_rl6']['u_max'],2)} | ok |"
    m = re.match(r'\| (AW|WTW|STW|GD|FD|TD|BP) (.*) \| (\d,\d+) \| ([\d,]+) \| ≤ ([\d,]+) \| ([\d,]+) \|$', l)
    if m:
        a = A[m.group(1)]
        lines[k] = f"| {m.group(1)} {m.group(2)} | {fmt(a['U_2stellig'],2)} | ≤ {m.group(5)} | {fmt(a['oib_rl6']['u_max']-a['U_2stellig'],2)} |"
md = '\n'.join(lines)

def rep(old, new):
    global md
    assert old in md, old
    md = md.replace(old, new)
rep("Grundlage: `../geruest.json`", "Abgeglichen mit `../wandtypen.md` (verbindlich): Wohnungstrenn-/Stiegenhauswand Stahlbeton 25 cm, Bodenplatte WU-Beton 40 cm, Dach FD 63,8 cm und Geschossdecke/Fußboden (Aufbau 20 cm) unverändert. Skript: `gen_aufbauten.py` (Rechnung, JSON, SVG, Tabellen) + `render_png.js` (PNG).\nGrundlage: `../geruest.json`")
rep("ca. 528 kg/m² (22 cm Stahlbeton", "ca. 600 kg/m² (25 cm Stahlbeton")
rep("ca. 2,56 W/m²K", "ca. 2,49 W/m²K")
rep("Bodenplatte als WU-Beton (weiße Wanne) mit", "Plattendicke 40 cm laut `wandtypen.md` (Tragwerk-Empfehlung Plattengründung, Statik bestätigt noch nicht, zu prüfen). U-Wert ohne Erdreichwirkung (Rse = 0), kein Nachweis nach EN ISO 13370. Bodenplatte als WU-Beton (weiße Wanne) mit")
rep("Bauteilstärken 38 cm Außenwand / 28 cm Decke bestätigen", "Bauteilstärken 38 cm Außenwand / 25 cm Wohnungstrenn- und Stiegenhauswand / 28 cm Decke / 40 cm Bodenplatte bestätigen")
rep("- `aufbauten.json` - maschinenlesbar", "- `archicad_aufbauten.json` - Liste für die Archicad-Sitzung (name, schichten [baustoff, dicke_mm, lambda], u_wert)\n- `gen_aufbauten.py`, `render_png.js` - Rechnung/Diagramme reproduzierbar erzeugen\n- `aufbauten.json` - maschinenlesbar")
dirs = {'AW': 'von außen nach innen', 'WTW': 'von Wohnung A nach Wohnung B', 'STW': 'von Wohnung nach Stiegenhaus',
        'GD': 'von oben (Wohnung oben) nach unten', 'FD': 'von außen (oben) nach innen (unten)', 'TD': 'von außen (oben) nach innen (unten)',
        'BP': 'von innen (oben) nach Erdreich (unten)'}
sec = ("\n## 6. Archicad-Aufbauten\n\n"
       "Verbundbauteile für die lokale Archicad-Sitzung (Tapir/Python). Schichtfolge wie im Diagramm, Dicken in mm, Baustoff wie in `archicad_aufbauten.json`. "
       "Alle Werte Vorentwurfsannahmen. Schichten mit λ \"-\" sind in Archicad als Skin ohne Wärmeleitfähigkeit anzulegen (nicht in U angerechnet). "
       "Die PE-Folie (0,2 mm) ist keine eigene Skin-Dicke von Belang, Umgang in Archicad (eigene Skin oder weglassen) ist **zu prüfen**. "
       "Bodenplatte: U-Wert ohne Erdreichwirkung. Die Gesamtdicke der Wandverbundbauteile ist die Rohbaudicke aus `wandtypen.md` plus Putz/WDVS/Vorsatzschale; Kies unter der Bodenplatte ist in der Gesamtdicke nicht enthalten.\n")
for a in d['aufbauten']:
    sec += f"\n### {a['archicad_name']} - {a['name']}\n\nSchichtfolge {dirs[a['id']]}; U = {fmt(a['U_2stellig'],2)} W/(m²K){' (ohne Erdreichwirkung)' if a['id']=='BP' else ''}; Gesamtdicke {fmt(a['gesamtdicke_mm'])} mm.\n\n| Nr | Baustoff | Dicke [mm] | λ [W/mK] | Hinweis |\n|---|---|---:|---:|---|\n"
    for s_ in a['schichten']:
        hin = s_['anmerkung'] if s_['in_u_wert_enthalten'] else ('nicht angerechnet' + (f"; {s_['anmerkung']}" if s_['anmerkung'] and s_['anmerkung'] != 'nicht angerechnet' else ''))
        dm = f"{s_['dicke_mm']:g}".replace('.', ',')
        sec += f"| {s_['nr']} | {s_['material']} | {dm} | {fmt(s_['lambda_'],3) if s_['lambda_'] else '-'} | {hin} |\n"
md = md.rstrip('\n') + '\n' + sec
open(P('aufbauten.md'), 'w', encoding='utf-8').write(md)
for a in d['aufbauten']:
    print(a['id'], a['archicad_name'], a['gesamtdicke_mm'], a['R_T'], a['U'])
