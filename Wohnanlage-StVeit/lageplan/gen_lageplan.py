#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lageplan v3 (M 1:200 bei 96 dpi) aus lageplan.json (erzeugt von ../entwurf_final/gen_final.py)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'lageplan.json'), encoding='utf-8'))
N = D['nebengebaeude']; G = D['grundstueck']
S = 96 / 25.4 * 1000 / 200          # px je m bei 1:200 (96 dpi) = 18.9
MX, MT = 70, 140
PW = 54                              # Grundstueck 50 + Weg 4
W = int(MX + PW * S + 90); H = int(MT + 40 * S + 215)
X = lambda x: MX + x * S
Y = lambda y: MT + (40 - y) * S
fm = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
     '<rect width="100%" height="100%" fill="#fff"/>',
     '<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="#c00"/></marker>'
     '<marker id="ag" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="#555"/></marker></defs>']

def rect(r, **kw):
    a = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<rect x="{X(r[0]):.1f}" y="{Y(r[3]):.1f}" width="{(r[2]-r[0])*S:.1f}" height="{(r[3]-r[1])*S:.1f}" {a}/>'
def text(x, y, t, fs=11, anchor='middle', fill='#222', bold=False, rot=None):
    tr = f' transform="rotate({rot} {X(x):.1f} {Y(y):.1f})"' if rot else ''
    return f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="{fs}" text-anchor="{anchor}" fill="{fill}"{" font-weight=\'bold\'" if bold else ""}{tr}>{t}</text>'

o.append(f'<text x="{MX}" y="34" font-size="22" font-weight="bold">Lageplan v3 – Wohnanlage St. Veit an der Glan (M 1:200)</text>')
o.append(f'<text x="{MX}" y="58" font-size="13" fill="#333">Grundstück 50 × 40 m = 2000 m² · Haus 26 × 13 m (BGF {fm(G["bgf_haus_m2"])} m²) + Garage/Müll-Fahrrad {fm(G["bgf_nebengebaeude_geschlossen_m2"],2)} m² = {fm(G["bgf_gesamt_m2"],2)} m² · GFZ {fm(G["gfz_gesamt"],4)} ≤ 0,5</text>')
o.append(f'<text x="{MX}" y="80" font-size="13" font-weight="bold" fill="#b00000">ANNAHME: Der öffentliche Weg liegt an der OSTGRENZE (Nord–Süd). Die Lage ist vom Auftraggeber zu bestätigen!</text>')
o.append(f'<text x="{MX}" y="98" font-size="11" fill="#555">Anfahrt aus Norden: rechts auf das Grundstück abbiegen (nach Westen), dann links (Süden) in die Garage. Abstände 5 m (Haus) bzw. 3 m (Garage/Carport) sind Annahmen.</text>')
# Weg + Grundstueck
o.append(rect(N['weg']['rect'], fill='#c9c9c9', stroke='#888'))
o.append(text(53.3, 12, 'Öffentlicher Weg (Annahme, Ostgrenze)', 11, fill='#333', rot=-90))
o.append(rect(G['rect'], fill='#eef5e6', stroke='#000', stroke_width=2.5))
# Abstandsflaechen
o.append(rect(N['abstandsflaechen']['haus_rect'], fill='none', stroke='#c00', stroke_width=1.5, stroke_dasharray='8 5'))
o.append(rect(N['abstandsflaechen']['garage_rect'], fill='none', stroke='#e08a00', stroke_width=1.2, stroke_dasharray='2 4'))
# Flaechen befestigt
o.append(rect(N['vorplatz']['rect'], fill='#d2d2d2', stroke='#888'))
o.append(rect(N['fahrgasse_nord']['rect'], fill='#d2d2d2', stroke='#888'))
o.append(rect(N['zufahrt']['rect'], fill='#bdbdbd', stroke='#777', stroke_width=1.5))
for f in N['fussweg']: o.append(rect(f['rect'], fill='#f1e4c2', stroke='#b8a060'))
# Stellplaetze
for sp in N['stellplaetze']:
    r = sp['rect']
    fill = '#fff' if sp['typ'] == 'offen' else ('#e6efe0' if sp['typ'].startswith('Carport') else '#fff')
    o.append(rect(r, fill=fill, stroke='#555', stroke_width=1))
    if sp['typ'] != 'Garage': o.append(text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2 - 0.25, sp['id'].replace('SP-', ''), 9, fill='#444'))
# Carport Dach
c = N['carport']['rect']
o.append(rect(c, fill='none', stroke='#2a7a2a', stroke_width=2, stroke_dasharray='10 3'))
o.append(text((c[0] + c[2]) / 2, c[3] + 1.6, 'Carport offen (4 Pl.)', 10, fill='#2a7a2a'))
# Garage / Muell
ga = N['garage']['rect']; mu = N['muell_fahrradraum']['rect']
o.append(rect(ga, fill='#f4d9a8', stroke='#000', stroke_width=3))
o.append(rect(mu, fill='#e8e0c8', stroke='#000', stroke_width=3))
for sp in N['stellplaetze']:
    if sp['typ'] == 'Garage':
        r = sp['rect']; o.append(rect(r, fill='none', stroke='#555', stroke_width=1, stroke_dasharray='4 3'))
        o.append(text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, sp['id'].replace('SP-', ''), 10, fill='#444'))
o.append(f'<line x1="{X(ga[0]+0.2)}" x2="{X(ga[2]-0.2)}" y1="{Y(ga[3])}" y2="{Y(ga[3])}" stroke="#fff" stroke-width="5"/><line x1="{X(ga[0]+0.2)}" x2="{X(ga[2]-0.2)}" y1="{Y(ga[3])}" y2="{Y(ga[3])}" stroke="#444" stroke-width="2" stroke-dasharray="14 4"/>')
o.append(text((ga[0] + ga[2]) / 2, ga[3] + 0.45, 'Garage 2 Pl. (Tore Nord)', 10, bold=True))
o.append(text((mu[0] + mu[2]) / 2, (mu[1] + mu[3]) / 2 - 0.1, f'Müll/Fahrrad {fm(N["muell_fahrradraum"]["flaeche_m2"])} m²', 9.5, bold=True))
# Haus
h = N['haus']['rect']; ph = N['haus']['ph_rect']
o.append(rect(h, fill='#f4d9a8', stroke='#000', stroke_width=3))
o.append(rect(ph, fill='#f0c0c0', stroke='#000', stroke_width=1.5, stroke_dasharray='6 3', fill_opacity='.45'))
for x0, x1 in ((0, 11), (15, 26)):
    o.append(rect((h[0] + x0, h[1] - 2.2, h[0] + x1, h[1]), fill='#d9eccf', stroke='#6a6', stroke_width=1))
o.append(text(25, 14.2, 'Wohnhaus 26 × 13 m', 15, bold=True))
o.append(text(25, 12.7, 'EG · 1.OG · Penthouse (Rücksprung Süd 2,2 m)', 11))
o.append(text(25, 11.4, f'BGF {fm(G["bgf_haus_m2"])} m²', 11))
o.append(text(17.5, 6.9, 'Terrasse/Balkon', 9, fill='#264')); o.append(text(32.5, 6.9, 'Terrasse/Balkon', 9, fill='#264'))
# Haustuer
hx, hy = N['haus']['haustuer_abs']
o.append(f'<rect x="{X(hx-0.6):.1f}" y="{Y(hy)-3:.1f}" width="{1.2*S:.1f}" height="6" fill="#c00"/>')
o.append(text(hx, hy + 2.3 + 0.0, 'Haustür (Nord)', 10, fill='#a00', bold=True))
# Weg-/Fussweg-Beschriftung
o.append(text(33, 22.75 - 0.2, 'Fußweg 1,5 m', 9.5, fill='#7a6420'))
o.append(text(39.2, 17, 'Fußweg 1,2 m', 9, fill='#7a6420', rot=-90))
tor = N['fussweg_tor_ostgrenze_abs']
o.append(f'<line x1="{X(tor[0]):.1f}" x2="{X(tor[0]):.1f}" y1="{Y(tor[1]+0.75)}" y2="{Y(tor[1]-0.75)}" stroke="#7a6420" stroke-width="5"/>')
o.append(text(tor[0] - 0.4, tor[1] - 1.5, 'Fußgängertor', 9, anchor='end', fill='#7a6420'))
o.append(text(42.3, 19.8, 'Vorplatz / Rangierfläche', 10, bold=True))
o.append(text(42.3, 18.9, '(Garagenzufahrt)', 9))
o.append(text(42.25, 31, 'Fahrgasse 5,5 m', 10, rot=-90))
# Zufahrt Beschriftung
z = N['zufahrt']['rect']
o.append(text(47.5, 15.9, 'Zufahrt 4,0 m', 10, bold=True))
# Fahrpfeile (rot): Weg Richtung Sued -> rechts abbiegen -> links in Garage
path = f'M{X(52):.1f} {Y(30):.1f} L{X(52):.1f} {Y(20.5):.1f} Q{X(52):.1f} {Y(16):.1f} {X(48):.1f} {Y(16):.1f} L{X(43.5):.1f} {Y(16):.1f} Q{X(41.8):.1f} {Y(16):.1f} {X(41.8):.1f} {Y(14.2):.1f} L{X(41.8):.1f} {Y(11):.1f}'
o.append(f'<path d="{path}" fill="none" stroke="#c00" stroke-width="2.5" stroke-dasharray="9 5" marker-end="url(#ar)"/>')
o.append(text(52.9, 33, 'Anfahrt aus Norden', 10, fill='#c00', rot=-90))
o.append(text(50.2 + 0.0, 12.0, '', 8))
# Masse
o.append(f'<g font-size="10" fill="#333"><line x1="{X(0)}" x2="{X(50)}" y1="{Y(40)-12}" y2="{Y(40)-12}" stroke="#333"/><text x="{X(25)}" y="{Y(40)-16}" text-anchor="middle">Grundstück 50,00 m (Nordgrenze)</text></g>')
o.append(text(1.0, 20, 'Grundstück 40,00 m', 10, rot=-90, anchor='middle'))
o.append(text(25, 2.2, 'Garten Süd (Südgrenze)', 11, fill='#272'))
# Nordpfeil
nx, ny = X(54) + 45, MT + 20
o.append(f'<g transform="translate({nx:.1f},{ny:.1f})"><path d="M0 44 L0 0 M0 0 l-8 14 m8 -14 l8 14" stroke="#000" fill="none" stroke-width="2.5"/><text x="-5" y="62" font-size="16" font-weight="bold">N</text></g>')
# Legende + Massstab
ly = MT + 40 * S + 34
o.append(f'<g transform="translate({MX},{ly:.1f})" font-size="11" fill="#222">')
o.append(f'<line x1="0" y1="0" x2="{5*S:.1f}" y2="0" stroke="#000" stroke-width="3"/><line x1="{5*S:.1f}" y1="0" x2="{10*S:.1f}" y2="0" stroke="#999" stroke-width="3"/><text x="0" y="16">0</text><text x="{5*S:.1f}" y="16" text-anchor="middle">5</text><text x="{10*S:.1f}" y="16" text-anchor="middle">10 m</text><text x="{12*S:.1f}" y="4">Maßstab 1:200 (bei 96 dpi / A3 quer)</text>')
items = [('#fff', '#000', 'Grundstücksgrenze (Rand dick)'), ('none', '#c00', 'Abstandsfläche Haus 5 m (Annahme)'), ('none', '#e08a00', 'Abstand Garage/Carport 3 m (Annahme)'),
         ('#f4d9a8', '#000', 'Gebäude (Haus, Garage, Müll/Fahrrad)'), ('#d2d2d2', '#888', 'Vorplatz/Zufahrt/Fahrgasse'), ('#f1e4c2', '#b8a060', 'Fußweg'),
         ('#fff', '#555', 'Stellplatz 2,5 × 5,0 m'), ('#e6efe0', '#2a7a2a', 'Carport (offen)'), ('#c9c9c9', '#888', 'Öffentlicher Weg (Annahme)')]
for i, (f, s_, t) in enumerate(items):
    cx = (i % 3) * 300; cy = 34 + (i // 3) * 20
    o.append(f'<rect x="{cx}" y="{cy-10}" width="22" height="13" fill="{f}" stroke="{s_}" stroke-width="1.5"/><text x="{cx+30}" y="{cy}">{t}</text>')
o.append(f'<text x="0" y="104" font-size="11" fill="#333">Stellplätze gesamt {N["stellplaetze_gesamt"]}: 2 Garage + 4 Carport + 6 offen. Haus-lokale Koordinaten = Grundstück − (12 | 8). Alle Maße Entwurfsannahmen, Bauordnung (K-BV, Bebauungsplan) zu prüfen.</text></g>')
o.append('</svg>')
open(os.path.join(HERE, 'lageplan_v3.svg'), 'w', encoding='utf-8').write('\n'.join(o))
print('lageplan_v3.svg', W, H)
