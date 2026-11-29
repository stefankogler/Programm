#!/usr/bin/env python3
"""Erzeugt die SVG-Detailskizzen detail_*.svg (Prinzipskizzen, ANNAHME [A], zu prüfen). PNG: render_details.js.
Koordinaten: cm; Schnitte mit z nach oben (Bezug siehe Titel), Grundrisse mit y nach unten. Maße/Höhen aus
../entwurf_final/raumliste.json (meta.hoehen) und aufbauten.json. Nicht zur Ausführung."""
import json, html, os
HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda t: html.escape(str(t), quote=True)

DEFS = '''<defs>
<pattern id="pStb" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="#d4d4d4"/><line x1="0" y1="0" x2="0" y2="9" stroke="#8c8c8c" stroke-width="1"/></pattern>
<pattern id="pWu" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="#c4c9d6"/><line x1="0" y1="0" x2="0" y2="9" stroke="#6f7a99" stroke-width="1.2"/></pattern>
<pattern id="pMw" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#f4dd6a"/><path d="M0 3 Q2.5 0 5 3 T10 3 M0 8 Q2.5 5 5 8 T10 8" fill="none" stroke="#b79a10" stroke-width="0.8"/></pattern>
<pattern id="pXps" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#a9d6ee"/><path d="M0 0 L8 8 M8 0 L0 8" stroke="#5f9fc0" stroke-width="0.6"/></pattern>
<pattern id="pPir" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#f5c58a"/><path d="M0 8 L8 0" stroke="#c98a3c" stroke-width="0.7"/></pattern>
<pattern id="pErde" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#b08b5e"/><circle cx="2" cy="3" r="0.9" fill="#6f5233"/><circle cx="7" cy="7" r="0.9" fill="#6f5233"/></pattern>
<pattern id="pKies" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#ddd6bd"/><circle cx="3" cy="3" r="1.8" fill="none" stroke="#8d866c" stroke-width="0.7"/><circle cx="8" cy="7" r="1.5" fill="none" stroke="#8d866c" stroke-width="0.7"/></pattern>
<marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="#333"/></marker>
<marker id="arb" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="#c0392b"/></marker>
</defs>'''
FILL = {'stb': 'url(#pStb)', 'wu': 'url(#pWu)', 'mw': 'url(#pMw)', 'xps': 'url(#pXps)', 'pir': 'url(#pPir)', 'erde': 'url(#pErde)',
        'kies': 'url(#pKies)', 'putz': '#efe6d6', 'abd': '#222', 'mager': '#9a9a9a', 'estrich': '#d2d2c0', 'parkett': '#c79b6a',
        'tritt': '#f0b770', 'eps': '#f6f1a8', 'gk': '#e4eef2', 'alu': '#7d8a93', 'glas': '#bfe3f2', 'rahmen': '#5d5d5d',
        'belag': '#c79b6a', 'luft': '#ffffff', 'drain': '#4f9a8a', 'subst': '#7fbf5f', 'blech': '#4a6f8a', 'schaum': '#e9a0c4',
        'rost': '#8a8a8a', 'brand': '#e67e22', 'weiss': '#ffffff', 'folie': '#2e86c1'}

class Fig:
    def __init__(s, name, W, H, title, sub, note):
        s.name, s.W, s.H, s.title, s.sub, s.note = name, W, H, title, sub, note
        s.parts, s.calls, s.legend = [], [], []
    def add(s, x): s.parts.append(x)
    def text(s, x, y, t, size=12, fill='#111', anchor='start', weight='normal', halo=False, rot=None):
        extra = ' paint-order="stroke" stroke="#fff" stroke-width="3.5" stroke-linejoin="round"' if halo else ''
        tr = f' transform="rotate({rot} {x:g} {y:g})"' if rot is not None else ''
        s.add(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{extra}{tr}>{E(t)}</text>')
    def call(s, px, py, text): s.calls.append((px, py, text))
    def render(s, callx):
        # Auto-Layout der Beschriftungen rechts (Leader-Linien), nach py sortiert
        cs = sorted(s.calls, key=lambda c: c[1]); y_prev = -1e9; out = []
        for px, py, t in cs:
            lines = t.split('\n'); h = 15 * len(lines)
            ty = max(py, y_prev + 8)
            out.append((px, py, ty, lines)); y_prev = ty + h - 8 + 8
        g = ''
        for px, py, ty, lines in out:
            g += f'<circle cx="{px:g}" cy="{py:g}" r="2.2" fill="#c0392b"/><polyline points="{px:g},{py:g} {callx-34:g},{py:g} {callx-14:g},{ty:g} {callx-6:g},{ty:g}" fill="none" stroke="#c0392b" stroke-width="0.8"/>'
            for i, l in enumerate(lines):
                g += f'<text x="{callx:g}" y="{ty+4+15*i:g}" font-size="12" fill="#111">{E(l)}</text>'
        if s.legend:
            y0 = s.H - 40 - 16 * len(s.legend) - 22
            g += f'<text x="30" y="{y0:g}" font-size="13" font-weight="bold">Legende</text>'
            for i, l in enumerate(s.legend):
                g += f'<text x="30" y="{y0+20+16*i:g}" font-size="12" fill="#111">{E(l)}</text>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.W}" height="{s.H}" viewBox="0 0 {s.W} {s.H}" font-family="Arial, Helvetica, sans-serif">{DEFS}'
                f'<rect width="{s.W}" height="{s.H}" fill="#fff"/>'
                f'<text x="30" y="34" font-size="20" font-weight="bold">{E(s.title)}</text>'
                f'<text x="30" y="58" font-size="13" fill="#333">{E(s.sub)}</text>'
                f'<text x="30" y="78" font-size="12" fill="#a00">ANNAHME [A] / Prinzipskizze, nicht zur Ausführung, Maße in cm. Alle Werte und Normbezüge zu prüfen.</text>'
                + ''.join(s.parts) + g +
                f'<text x="30" y="{s.H-22}" font-size="11.5" fill="#555">{E(s.note)}</text></svg>')

class Panel:
    def __init__(s, fig, ox, oy, sc, zup=True):
        s.f, s.ox, s.oy, s.sc, s.zup = fig, ox, oy, sc, zup
    def X(s, x): return s.ox + x * s.sc
    def Y(s, y): return s.oy + (-y if s.zup else y) * s.sc
    def r(s, x0, a, x1, b, kind, stroke='#222', sw=0.9, dash=False, op=None):
        """Rechteck: x0..x1, a..b (z oder y); kind=Füllung."""
        ya, yb = s.Y(a), s.Y(b)
        x, y = s.X(min(x0, x1)), min(ya, yb)
        w, h = abs(s.X(x1) - s.X(x0)), abs(yb - ya)
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
        da = ' stroke-dasharray="4 3"' if dash else ''
        o = f' opacity="{op}"' if op else ''
        s.f.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{FILL.get(kind, kind)}"{st}{da}{o}/>')
    def poly(s, pts, kind, stroke='#222', sw=0.9, close=True):
        p = ' '.join(f'{s.X(x):g},{s.Y(y):g}' for x, y in pts)
        tag = 'polygon' if close else 'polyline'
        fill = FILL.get(kind, kind) if kind else 'none'
        s.f.add(f'<{tag} points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def ln(s, x0, a, x1, b, stroke='#222', sw=1, dash=False, arrow=None):
        da = ' stroke-dasharray="5 3"' if dash else ''
        mk = f' marker-end="url(#{arrow})"' if arrow else ''
        s.f.add(f'<line x1="{s.X(x0):g}" y1="{s.Y(a):g}" x2="{s.X(x1):g}" y2="{s.Y(b):g}" stroke="{stroke}" stroke-width="{sw}"{da}{mk}/>')
    def t(s, x, a, txt, size=11.5, fill='#111', anchor='start', halo=True, weight='normal'):
        s.f.text(s.X(x), s.Y(a), txt, size, fill, anchor, weight, halo)
    def dimv(s, x, z0, z1, txt, tx=6, ext=None, color='#0a58ca'):
        px, y0, y1 = s.X(x), s.Y(z0), s.Y(z1)
        s.f.add(f'<line x1="{px:g}" y1="{y0:g}" x2="{px:g}" y2="{y1:g}" stroke="{color}" stroke-width="1" marker-end="url(#ar)" marker-start="url(#ar)"/>')
        s.f.add(f'<line x1="{px-4:g}" y1="{y0:g}" x2="{px+4:g}" y2="{y0:g}" stroke="{color}" stroke-width="1"/><line x1="{px-4:g}" y1="{y1:g}" x2="{px+4:g}" y2="{y1:g}" stroke="{color}" stroke-width="1"/>')
        s.f.text(px + tx, (y0 + y1) / 2 + 4, txt, 11.5, color, 'start' if tx >= 0 else 'end', 'normal', True)
    def dimh(s, x0, x1, z, txt, ty=-6, color='#0a58ca', anchor='middle'):
        py, a, b = s.Y(z), s.X(x0), s.X(x1)
        s.f.add(f'<line x1="{a:g}" y1="{py:g}" x2="{b:g}" y2="{py:g}" stroke="{color}" stroke-width="1" marker-end="url(#ar)" marker-start="url(#ar)"/>')
        s.f.add(f'<line x1="{a:g}" y1="{py-4:g}" x2="{a:g}" y2="{py+4:g}" stroke="{color}"/><line x1="{b:g}" y1="{py-4:g}" x2="{b:g}" y2="{py+4:g}" stroke="{color}"/>')
        s.f.text((a + b) / 2 if anchor == 'middle' else (a if anchor == 'start' else b), py + ty, txt, 11.5, color, anchor, 'normal', True)
    def level(s, x0, x1, z, txt, color='#0a58ca', right=True):
        s.ln(x0, z, x1, z, color, 0.9, True)
        s.f.text(s.X(x1) + 4 if right else s.X(x0) - 4, s.Y(z) + 4, txt, 11, color, 'start' if right else 'end', 'normal', True)
    def mark(s, x, a, n, dx=0, dy=0):
        px, py = s.X(x) + dx, s.Y(a) + dy
        s.f.add(f'<circle cx="{px:g}" cy="{py:g}" r="8.5" fill="#fff" stroke="#c0392b" stroke-width="1.2"/><text x="{px:g}" y="{py+4:g}" font-size="11" font-weight="bold" fill="#c0392b" text-anchor="middle">{n}</text>')
    def call(s, x, a, txt): s.f.call(s.X(x), s.Y(a), txt)
    def pt(s, x, a): return s.X(x), s.Y(a)

# Bauteilmaße (cm) --------------------------------------------------------------------------------
PUTZ, WD, STB, IP = 0.5, 16.0, 20.0, 1.5
X0, X1, X2, X3 = 0.5, 16.5, 36.5, 38.0          # Außenputz-Innenkante, WDVS-/STB-Außenkante, STB-Innenkante, Innenputz-Innenkante
FUSS = [('eps', 5.0), ('tritt', 3.0), ('estrich', 6.5), ('parkett', 1.5)]   # BP: 15+65+30+50 mm (von unten)

def floor_layers(p, xa, xb, z0):
    z = z0
    for k, d in FUSS:
        p.r(xa, z, xb, z + d, k); z += d
    return z

figs = []

# 1. SOCKEL --------------------------------------------------------------------------------------
f = Fig('sockel', 980, 800, 'Detail Sockel (Außenwand EG, Wandfuß)',
        'Schnitt, Außen links. Bezug OKFF EG = ±0,00; Gelände = OKFF EG (Annahme laut HOEHEN.md).',
        'Maßstab ca. 1:30 (nicht für Ausführung). Wärmebrücke Wandfuß: Perimeterdämmung bündig mit WDVS, ψ nur Annahme (siehe bauphysik.md).')
p = Panel(f, 215, 386, 3.2); figs.append((f, 640))
p.r(-35, 0, 0, -100, 'erde', stroke=None)                       # Erdreich außen
p.r(-35, -100, 120, -80, 'kies')                                # Kies 20 (UK −1,00)
p.r(0, -80, 120, -70, 'mager')                                  # Magerbeton 10
p.r(0, -70, 120, -56, 'xps')                                    # XPS unter Platte 14
p.r(X1, -56, 120, -16, 'wu')                                    # WU-Platte 40
p.r(X1, -16, X2, 80, 'stb')                                     # Außenwand STB 20
p.r(X2, -16, X3, 80, 'putz')                                    # Innenputz
p.r(X0, -56, X1, 30, 'xps')                                     # Sockel-/Perimeterdämmung XPS 16 [A]
p.r(0, -56, X0, 0, '#222', stroke=None)                          # Noppenbahn unter Gelände (dünn)
p.r(0, 0, X0, 30, 'putz')                                       # Sockelputz
p.r(X0, 30, X1, 80, 'mw')                                       # WDVS Mineralwolle 16
p.r(0, 30, X0, 80, 'putz')                                      # Außenputz
p.r(0, 29, X1, 30.7, 'alu', sw=0.6)                             # Sockelprofil
p.r(X1, -16, X1 + 0.9, 30, 'abd', stroke=None)                  # Sockelabdichtung auf STB
p.ln(-35, 0, 120, 0, '#2a7a2a', 1.4)                            # Gelände (außen) – im Innenraum OKFF
fl = floor_layers(p, X3, 120, -16)
p.r(X3, -11, X3 + 1.2, 0, 'eps', sw=0.5)                        # Randdämmstreifen
p.ln(X3, -16, 120, -16, '#222', 0.6)
p.level(-35, 118, 0, 'Gelände außen = OKFF ±0,00 (A)', '#2a7a2a', right=False) if False else None
p.t(-33, 3.5, 'Gelände ±0,00 (A)', 11, '#2a7a2a', halo=True)
p.t(84, 3.5, 'OKFF ±0,00', 11, '#0a58ca', halo=True)
p.t(84, -13, 'OKRD −0,16', 11, '#0a58ca', halo=True)
p.t(60, -60, 'UK Platte −0,56', 11, '#0a58ca', halo=True)
p.dimv(-24, 0, -30, '≥ 30 Perimeter\nunter Gelände'.split('\n')[0], 4)
p.t(-22, -36, 'unter Gelände', 10.5, '#0a58ca')
p.dimv(-24, 0, 30, '≥ 30 Sockelabdichtung', -4)
p.dimv(-30, -56, 0, '', 2)
p.dimv(60, -56, -16, '40', 4)
p.call(8, 62, '1 Außenputz 0,5 auf Mineralwolle-WDVS 16 (A1),\n   oberhalb Sockelprofil')
p.call(8, 30, '2 WDVS-Sockelprofil Alu mit Tropfkante, UK\n   Mineralwolle ≥ 30 cm über Gelände')
p.call(8, 14, '3 Sockelputz auf XPS-Sockelplatte 16 [A] (Spritzwasser-\n   zone ≥ 30 cm über Gelände, kein Mineralwolle-WDVS)')
p.call(8, -20, '4 Perimeterdämmung XPS 16 [A], bündig zum WDVS,\n   ≥ 30 cm unter Gelände, hier bis UK Platte (−0,70)')
p.call(0.5, -45, '5 Noppenbahn/Filtervlies [A] vor XPS')
p.call(17, 12, '6 Sockelabdichtung (bit. Dickbeschichtung/Flüssigkunststoff)\n   ≥ 30 cm über Gelände, an Wand-/Plattenabdichtung')
p.call(28, 50, '7 Stahlbeton-Außenwand 20 cm, Innenputz 1,5')
p.call(60, -36, '8 WU-Bodenplatte 40 (weiße Wanne), OK −0,16')
p.call(60, -63, '9 XPS unter Platte 14, Magerbeton 10, Kies 20')
p.call(70, -8, '10 Fußbodenaufbau 16 (Parkett 1,5 / Estrich 6,5 /\n    Trittschall 3 / Dämmung 5), Randdämmstreifen')
p.call(-20, -70, '11 Erdreich/Kies (Frostschutz-/Rollierung, A)')
open(os.path.join(HERE, 'detail_sockel.svg'), 'w', encoding='utf-8').write(f.render(640))

# 2. FENSTERANSCHLUSS ---------------------------------------------------------------------------
f = Fig('fenster', 980, 840, 'Detail Fensteranschluss (Einbau in der Dämmebene)',
        'Links Horizontalschnitt Laibung (Außen oben), rechts Vertikalschnitt Brüstung/Fensterbank (Außen links). Außenwand 38: Putz 0,5 + WDVS 16 + STB 20 + Innenputz 1,5.',
        'Maßstab ca. 1:10 (nicht für Ausführung). Fensterprofil, Uw, Montagesystem und ψ_Einbau sind nicht festgelegt (B6), alle Maße [A].')
figs.append((f, 0))
pa = Panel(f, 50, 130, 5.0, zup=False)       # Plan: x = Wandtiefe (nach rechts), y nach unten = entlang der Wand
# Grundriss rotiert: Wandtiefe horizontal (x), Öffnung nach unten (y>0)
pa.r(X1, -22, X2, 0, 'stb')
pa.r(X2, -22, X3, 1.5, 'putz'); pa.r(X1, 0, X2, 1.5, 'putz')
pa.r(X0, -22, X1, -2.5, 'mw'); pa.r(0, -22, X0, 2.0, 'putz')
pa.r(X0, -2.5, 3.5, 2.0, 'mw')                                   # Laibungsdämmung 3 cm / Überdeckung Rahmen
pa.r(3.5, -2.5, 11.0, 7.0, 'rahmen')                             # Fensterrahmen 7,5 tief
pa.r(11.0, -2.5, X1, 0, 'schaum')                                # Dämmung/PU-Schaum Fuge
pa.r(5.0, 7.0, 9.5, 40, 'glas', sw=0.6)                          # Verglasung
pa.ln(11.0, -2.5, 11.0, 0, '#0a58ca', 2.2)                      # innen: luftdichtes Band
pa.ln(11.0, 0, X1 + 1, 0, '#0a58ca', 2.2)
pa.ln(3.5, 2.0, 0.5, 2.0, '#2a7a2a', 2.2)                        # außen: Kompriband/Anputzleiste
pa.t(0, -26, 'Horizontalschnitt', 12, '#333', halo=False, weight='bold')
pa.t(-1, -24.5, 'außen', 10.5, '#555', halo=False)
pa.mark(X1 + 10, -10, 1); pa.mark(8, -10, 2); pa.mark(7.2, 3.8, 3); pa.mark(2, 8.5, 4); pa.mark(14, -1.2, 5, dy=-14)
pa.mark(7.2, 25, 6); pa.mark(26, 10, 10)
pa.dimh(X0, 3.5, 11, '3', -5, anchor='middle') if False else None
pa.dimv(-0.5, -2.5, 2.0, '', 0) if False else None
pa.t(14, 12, 'Rahmenüberdeckung ≥ 2', 10.5, '#0a58ca')
pb = Panel(f, 480, 330, 5.0)                                    # Schnitt, z nach oben (Brüstung)
pb.r(X1, -40, X2, 0, 'stb'); pb.r(X2, -40, X3, 0, 'putz')
pb.r(X0, -40, X1, 0, 'mw'); pb.r(0, -40, X0, 0, 'putz')
pb.r(X0, 0, X1, 1.7, 'pir')                                     # Unterbau Fensterbank gedämmt
pb.r(3.5, 1.7, 11.0, 9.2, 'rahmen')                              # Rahmen unten
pb.r(5.0, 9.2, 9.5, 36, 'glas', sw=0.6)
pb.poly([(-3.5, 0.7), (11.0, 2.1), (11.0, 2.7), (-3.5, 1.3)], 'alu')   # Außenfensterbank Alu (Gefälle ≥ 5°)
pb.r(11.0, 0, X3 + 3, 2.0, '#d8c9a8')                            # Innenfensterbank
pb.ln(11.0, 1.7, 11.0, 0, '#0a58ca', 2.2); pb.ln(11.0, 0, X1 + 1, 0, '#0a58ca', 2.2)
pb.t(0, 40, 'Vertikalschnitt Brüstung', 12, '#333', halo=False, weight='bold')
pb.mark(X1 + 9, -20, 1); pb.mark(8, -20, 2); pb.mark(7.2, 5.5, 3); pb.mark(-6, 5, 7, dx=-6); pb.mark(8, 0.4, 8, dy=18)
pb.mark(X3 + 10, 1, 9); pb.mark(X3 - 4, -20, 10); pb.mark(7.2, 25, 6)
pb.dimh(-3.5, X0, -4, '≥ 3', -5, anchor='start') if False else None
pb.dimh(-3.5, X0, -6, 'Überstand ≥ 3', 14, anchor='start')
pb.t(14, 5, 'Gefälle ≥ 5° (A)', 10.5, '#0a58ca')
f.legend = ['1 Stahlbeton-Außenwand 20 cm, Laibung/Brüstung mit Innenputz 1,5          6 Verglasung 3-fach [A]',
            '2 WDVS Mineralwolle 16 + Außenputz 0,5 (3 cm Laibungsdämmung vor dem Rahmen,       7 Außenfensterbank Alu, ≥ 5° Gefälle, Überstand ≥ 3 cm, Tropfkante,',
            '   überdeckt den Rahmen ≥ 2 cm; Rahmenmitte in der Dämmebene)                          seitlich aufgekantet, Anputzleiste',
            '3 Fensterrahmen 7,5 tief [A], auf Montagekonsolen/-winkeln vor dem STB             8 Unterbau Fensterbank gedämmt (PIR/XPS 2 cm [A])',
            '4 Laibungsdämmung 3 cm [A]                                                      9 Innenfensterbank (Holz/Stein, A) auf Brüstung',
            '5 Dichtebenen: innen luftdichtes Anschlussband (blau), Mitte Dämmung/PU-Schaum (rosa),   10 Innenputz 1,5',
            '   außen Kompriband/Anputzleiste schlagregendicht (grün)']
open(os.path.join(HERE, 'detail_fenster.svg'), 'w', encoding='utf-8').write(f.render(640))

# 3. SCHWELLE / RINNE ---------------------------------------------------------------------------
f = Fig('schwelle', 980, 760, 'Detail Fenstertür-/Terrassenschwelle mit Rinne (Penthouse-Terrasse TD)',
        'Vertikalschnitt, Außen (Terrasse) links. Bezug OKFF PH = ±0,00 (= +6,20 über OKFF EG); OKRD Terrasse = Rohdecke −0,20.',
        'Maßstab ca. 1:10. Barrierefreie Schwelle (Absatz 3,2 cm) und Anschlusshöhe der Abdichtung sind Ausnahmen, ÖNORM B 7220/B 1600 und Flachdachrichtlinie zu prüfen.')
p = Panel(f, 290, 330, 5.2); figs.append((f, 640))
p.r(-45, -48, 50, -20, 'stb')                                   # Rohdecke 28
p.r(-45, -20, -45, -19.5, 'abd', stroke=None)
# Terrassenaufbau (von unten): Dampfsperre 0,5, PIR 11, Abdichtung 0,8, Drän 0,5, Stelz 2, Belag 2
p.r(-45, -20, 3.5, -19.5, 'abd')
p.r(-45, -19.5, 3.5, -8.5, 'pir')
p.r(-45, -8.5, 3.5, -7.7, 'abd')
p.r(-45, -7.7, 3.5, -7.2, 'drain')
p.r(-45, -7.2, 3.5, -5.2, 'luft', dash=True)
p.r(-45, -5.2, 3.5, -3.2, 'belag')
# Rinne: Körper 10 breit, Tiefe 7,8; Abdichtung umlaufend; Rost = Belag-OK
p.r(-14.5, -11.0, -3.5, -3.2, 'luft', sw=0.5)
p.poly([(-14.5, -3.2), (-14.5, -11.0), (-3.5, -11.0), (-3.5, -3.2)], None, '#222', 1.6, close=False)
p.r(-14.5, -3.7, -3.5, -3.2, 'rost', sw=0.6)
p.r(-14.5, -19.5, -3.5, -11.0, 'pir', op=0.6)                    # reduzierte Dämmung unter Rinne (Wärmebrücke)
# Schwellenprofil und Tür
p.r(3.5, -20, 16.5, -6, 'pir')                                   # Schwellen-Unterbau druckfest gedämmt
p.r(3.5, -6, 11, 2, 'rahmen')
p.r(5, 2, 9.5, 40, 'glas', sw=0.6)
p.r(3.0, -8.5, 3.6, -0.2, 'abd', stroke=None)                     # Abdichtung am Schwellenprofil hochgezogen
# Innen: Fußbodenaufbau 20
z = -20
for k, d in [('schuett', 5), ('eps', 4), ('tritt', 3), ('estrich', 6.5), ('parkett', 1.5)]:
    kind = '#c9c2a8' if k == 'schuett' else k
    p.r(11, z, 50, z + d, kind); z += d
p.r(X3, -48, 50, -48, 'stb')
p.ln(-45, -3.2, 3.5, -3.2, '#0a58ca', 0.8, True)
p.level(-45, -16, 0, '', '#0a58ca', right=True)
p.t(-58, 3, 'OKFF PH ±0,00', 11, '#0a58ca')
p.t(-58, -0.8, '', 10)
p.t(-58, -1.6 - 2.0, 'Belag-OK −0,032 (6,168)', 11, '#0a58ca') if False else None
p.dimv(-40, -20, -3.2, '16,8', -4)
p.dimv(-27, -3.2, 0, '3,2', -4)
p.dimv(22, -20, 0, '20 Fußbodenaufbau', 4)
p.dimh(-14.5, -3.5, -22.5, 'Rinne ≈ 10', 12, anchor='middle')
p.dimv(-9, -3.2, -11, '', 5) if False else None
p.t(-70, -36, 'Rohdecke 28 (OKRD −0,20, UK −0,48)', 11, '#333', halo=True) if False else None
p.call(-40, -5.0, '1 Feinsteinzeug 2 auf Stelzlager 2, Belag-OK −3,2\n  (Belag mit Gefälle 2 % zur Rinne)')
p.call(-40, -8.1, '2 Abdichtung 2-lagig Bitumen 0,8, um die Rinne geführt')
p.call(-40, -14, '3 Gefälledämmung PIR λ 0,022 [A], an der Tür 11,0\n  (dünnste Stelle, U ≈ 0,19), zur Rinne tiefster Punkt')
p.call(-9, -7.5, '4 Entwässerungsrinne mit Gitterrost ≈ 10 breit [A],\n  Rost-OK = Belag-OK, Anschluss Ablauf/Notüberlauf')
p.call(-9, -15, '5 PIR unter Rinne lokal reduziert (Wärmebrücke,\n  Rinnentiefe ≈ 8 [A])')
p.call(3.3, -4.5, '6 Abdichtung am Schwellenprofil hochgezogen, nur ca. 3 cm über\n  Belag (statt 15 cm; Ausnahme mit Rinne, zu prüfen)')
p.call(7.2, -2.5, '7 Schwellenprofil/Rahmen unten thermisch getrennt, druckfeste\n  PIR-Leiste (Unterbau) darunter')
p.call(60, -34, '8 Stahlbeton-Rohdecke 28, Dampfsperre auf Rohdecke 0,5')
p.call(60, -10, '9 Fußbodenaufbau 20 (Parkett 1,5, Estrich 6,5, Trittschall 3,\n  Dämmung 4, Ausgleich 5), Randdämmstreifen')
p.call(7.2, 28, '10 Fenstertür/Hebeschiebetür (Rahmen in Dämmebene)')
open(os.path.join(HERE, 'detail_schwelle.svg'), 'w', encoding='utf-8').write(f.render(640))

# 4. ATTIKA ---------------------------------------------------------------------------------------
f = Fig('attika', 980, 820, 'Detail Attika (Flachdach Penthouse, Gründach)',
        'Vertikalschnitt, Außen links. Bezug OKRD Dach (+9,10 über OKFF EG) = 0; OK Substrat +34,8 (9,448), OK Attika +84,8 (9,948).',
        'Maßstab ca. 1:15. Anschlusshöhe/Notüberlauf/Absturzsicherung/PV-Aufständerung nach ÖNORM B 7220, B 3691, L 1131 und Flachdachrichtlinie: zu prüfen.')
p = Panel(f, 150, 640, 3.6); figs.append((f, 640))
AX0 = 41.5
p.r(X1, -80, X2, -28, 'stb'); p.r(X2, -80, X3, -28, 'putz')      # Wand darunter
p.r(X0, -80, X1, 84.8, 'mw'); p.r(0, -80, X0, 84.8, 'putz')       # WDVS bis OK Attika
p.r(X1, -28, 140, 0, 'stb')                                       # Rohdecke 28
p.r(X1, 0, AX0, 84.8, 'stb')                                      # Attika 25
p.r(X2, -80, X2, -28, 'stb', stroke=None)
# Dachaufbau (Dampfsperre 0,5, EPS 20, Abdichtung 0,8, Wurzelschutz 0,5, Drän 3, Substrat 10)
DX = 47.5
p.r(AX0, 0, 140, 0.5, 'abd'); p.r(DX, 0.5, 140, 20.5, 'mw'); p.r(DX, 20.5, 140, 21.3, 'abd')
p.r(DX, 21.3, 140, 21.8, '#c0d8c0'); p.r(DX, 21.8, 140, 24.8, 'drain'); p.r(DX, 24.8, 140, 34.8, 'subst')
p.r(DX, 24.8, DX + 50, 34.8, 'kies')                              # Kiesstreifen 50
p.r(AX0, 0.5, DX, 82.0, 'pir')                                    # Attika-Innendämmung 6
p.r(DX, 20.5, DX + 0.8, 82.0, 'abd', stroke=None)                 # Abdichtung hochgezogen
p.poly([(DX, 82.0), (DX + 0.8, 82.0), (DX + 0.8, 85.6), (-3.5, 85.6), (-3.5, 84.8), (AX0, 84.8)], 'abd', sw=0.5, close=False) if False else None
p.r(AX0, 84.8, DX + 0.8, 85.6, 'abd', stroke=None)               # Abdichtung über Attikakrone unter Blech
p.poly([(-4.0, 84.2), (-4.0, 86.4), (DX + 2, 86.9), (DX + 2, 85.7), (X1 - 4, 85.7), (X1 - 4, 84.2)], 'blech', sw=0.8)   # Abdeckung (Gefälle nach innen)
# Notüberlauf (Schnitt durch Hülse), UK = Abdichtung + 5
p.r(-6, 26.3, DX + 0.8, 31.3, 'luft', stroke='#c0392b', sw=1.2, dash=True)
p.r(-6, 26.3, 0, 31.3, '#e8e8e8', stroke='#c0392b', sw=1.2)
p.ln(-80 * 0 + AX0 + 22, 15, AX0 + 22, 15, '#000', 0)
p.dimv(DX + 56, 34.8, 84.8, '50 (Attika-H über Substrat)', 6)
p.ln(DX + 8, 49.8, DX + 52, 49.8, '#c0392b', 1, True)
p.t(DX + 10, 51.5, 'min. Anschlusshöhe 15 cm', 10.5, '#c0392b')
p.dimv(DX + 66, 0, 34.8, 'Dachaufbau 34,8', 6)
p.dimh(X1, AX0, 90.0, 'd 25', -5)
p.dimh(0, X0 + 16, 94, 'WDVS 16', -5, anchor='start') if False else None
p.t(-6, 90.5, 'OK Attika +9,948', 11, '#0a58ca', anchor='start')
p.t(DX + 60, 36.5, 'OK Substrat +9,448', 11, '#0a58ca')
p.t(DX + 56, -3, 'OKRD Dach +9,10', 11, '#0a58ca')
p.call(2, 85.5, '1 Attikaabdeckung Alu, Gefälle nach innen, Überstand ≥ 4,\n  Tropfkante, getrennt von Befestigung (A)')
p.call(8, 60, '2 WDVS Mineralwolle 16 + Außenputz, bis OK Attika\n  (Attika außen gedämmt, Wärmebrücke minimiert)')
p.call(30, 70, '3 Stahlbeton-Attika d 25 / H 50 über Substrat (A)')
p.call(44, 50, '4 Attika-Innendämmung PIR 6 [A], durchgehend zur\n  Dachdämmung (Wärmebrückenfreie Dämmebene)')
p.call(48.5, 42, '5 Dachabdichtung hochgezogen bis unter Abdeckung (≥ 15 cm\n  über Substrat), Klemmschiene/Verwahrung (A)')
p.call(-3, 28.8, '6 Notüberlauf (Speier) ≈ 10 x 5 [A], UK ≈ 5 über Abdichtungs-\n  ebene, Kiesfang; Bemessung/Anstauhöhe zu prüfen')
p.call(DX + 30, 29.8, '7 Kiesstreifen 50 [A] am Rand (Funkenflug,\n  Wartung), Gründach: Substrat 10, Drän 3, Wurzelschutz')
p.call(DX + 40, 12, '8 Gefälledämmung EPS 14 bis 26 (Mittel 20), 2 %\n  Gefälle, Abdichtung 0,8 bitumen, Dampfsperre 0,5')
p.call(X1 + 10, -14, '9 Stahlbeton-Rohdecke 28 (OKRD +9,10),\n  Attika monolithisch betoniert (Arbeitsfuge: zu prüfen)')
p.call(25, -60, '10 AW 38: Stahlbeton 20, Innenputz 1,5')
open(os.path.join(HERE, 'detail_attika.svg'), 'w', encoding='utf-8').write(f.render(640))

# 5. BALKON / ISOKORB -------------------------------------------------------------------------------
f = Fig('balkon', 980, 780, 'Detail Balkon OG1 mit Isokorb K [A] (Kragplatte 20 cm)',
        'Vertikalschnitt an der Wand, Außen links. Bezug OKFF OG1 = ±0,00 (+3,10); Kragplatte OK −0,20 (+2,90), UK −0,40 (+2,70); Belag-OK −0,03 (+3,07).',
        'Maßstab ca. 1:15. Isokorb-Typ, Bewehrung, Brandschutz (R 90 [A]) und Gegengewicht/Durchbiegung durch Statik/Hersteller: zu prüfen. ψ nur Annahme.')
p = Panel(f, 280, 400, 3.5); figs.append((f, 640))
p.r(X1, -120, X2, -48, 'stb'); p.r(X2, -120, X3, 90, 'putz')
p.r(X1, -20, X2, 90, 'stb'); p.r(X2, -20, X3, 90, 'putz')
p.r(X1, -48, 140, -20, 'stb')                                    # Decke OG1 28
p.r(X0, -120, X1, -40, 'mw'); p.r(0, -120, X0, -40, 'putz')      # WDVS unter der Kragplatte
p.r(X0, -8, X1, 90, 'mw'); p.r(0, -8, X0, 90, 'putz')            # WDVS über Belag (ab ≥ 15 über Belag-OK -3 -> +12)
p.r(X0, -20, X1, 12, 'xps'); p.r(0, -20, X0, 12, 'putz')         # Sockelzone Balkon: XPS
p.r(0, 11, X1, 12.8, 'alu', sw=0.6)                              # Sockelprofil
p.r(8.5, -40, X1, -20, 'xps'); p.r(8.5, -40, 8.5, -20, 'xps')     # Isokorb Dämmkörper 8
for zz in (-38, -33, -28, -23):
    p.ln(8.5, zz, X1, zz, '#c0392b', 2.2)                        # Bewehrungsstäbe/Druckelemente
p.r(-70, -40, 8.5, -20, 'stb')                                   # Kragplatte
p.r(-70, -20, X1, -18.8, 'estrich'); p.r(-70, -18.8, X1, -18.0, 'abd'); p.r(-70, -18.0, X1, -5.0, 'luft', dash=True); p.r(-70, -5.0, X1, -3.0, 'belag')
p.r(X1, -18.8, X1 + 0.8, 11.0, 'abd', stroke=None)               # Abdichtung an Wand hochgezogen ≥ 15 über Belag
p.r(X3, -20, 140, -20, 'stb')
z = -20
for k, d in [('schuett', 5), ('eps', 4), ('tritt', 3), ('estrich', 6.5), ('parkett', 1.5)]:
    p.r(X3, z, 140, z + d, '#c9c2a8' if k == 'schuett' else k); z += d
p.r(-67, -40, -64, 97, 'rost', sw=0.6)                           # Geländerpfosten (Stirn)
p.ln(-70, 97, -60, 97, '#444', 2.2)
p.level(-70, -50, 97, '', '#0a58ca') if False else None
p.t(-100, 99.5, 'Geländer OK +97 (1,00 über Belag)', 11, '#0a58ca')
p.dimv(-80, -40, -20, '20', -4)
p.dimv(-45, -20, -3, '17 Belagaufbau', 5) if False else None
p.dimv(-52, -20, -3.0, '17', 4)
p.dimh(8.5, X1, -45, '8', 14, anchor='middle')
p.dimv(24, -3.0, 12.0, '≥ 15 über Belag', 6)
p.t(-100, 0.5, 'OKFF OG1 ±0,00', 11, '#0a58ca', halo=True)
p.t(-100, -22.5, 'OKRD +2,90 (−0,20)', 11, '#0a58ca', halo=True)
p.t(-100, -42.5, 'UK Kragplatte +2,70', 11, '#0a58ca', halo=True)
p.t(-69, -2.2, 'Belag-OK +3,07', 11, '#0a58ca', halo=True) if False else None
p.t(70, -50.5, 'UK Decke +2,62', 11, '#0a58ca', halo=True)
p.call(-40, -4.0, '1 Feinsteinzeug 2 auf höhenverstellbaren Stelzlagern 13,\n  Belag-OK −3 (3 cm unter OKFF), Gefälle 2 % vom Haus weg')
p.call(-40, -18.4, '2 Abdichtung 0,8 auf Gefälleschicht 1,2 [A]; Gefälle-Detail\n  (44 mm über 2,2 m) in Kragplatte/Stelzhöhe zu klären')
p.call(-40, -30, '3 Stahlbeton-Kragplatte 20 (auskragend 2,20 m),\n  Betondeckung/Rissbreite/Durchbiegung Statik')
p.call(13, -30, '4 Isokorb K [A], Dämmkörper ≈ 8, in der Dämmebene,\n  Zug-/Querkraftstäbe Edelstahl (Hersteller prüfen)')
p.call(30, -34, '5 Geschossdecke OG1 28, Rand mit Wärmedämmung')
p.call(8, 52, '6 WDVS Mineralwolle ab ≥ 15 über Belag; darunter XPS-\n  Sockelplatte 16 [A] (Spritzwasser), Sockelprofil')
p.call(X1 + 0.5, 6, '7 Abdichtung ≥ 15 cm über Belag-OK an der Wand,\n  Abschluss Klemmschiene/Blech (Fenstertür: Schwelle\n  mit Rinne wie detail_schwelle, Ausnahme zu prüfen)')
p.call(-66, 60, '8 Geländer Stahl/Glas 1,00 über Belag, an der Stirn der\n  Kragplatte (Absturzsicherung OIB-RL 4, zu prüfen)')
p.call(-20, -75, '9 WDVS unter der Kragplatte, Untersicht Kragplatte\n  (Sichtbeton/Anstrich, A), Tropfkante/Wasserablauf')
p.call(50, -10, '10 Fußbodenaufbau 20 innen, Randdämmstreifen')
open(os.path.join(HERE, 'detail_balkon.svg'), 'w', encoding='utf-8').write(f.render(640))

# 6. DACHDURCHDRINGUNG / LIFTSCHACHTKOPF ----------------------------------------------------------
f = Fig('dach_lift', 980, 940, 'Detail Dachdurchdringung und Liftschachtkopf (Flachdach Gründach)',
        'Links Liftschachtkopf (Vertikalschnitt), rechts Rohrdurchdringung (z. B. Entlüftung DN 100 [A]). Bezug OKRD Dach (+9,10) = 0, OK Substrat +34,8.',
        'Maßstab ca. 1:20. Schachtkopfhöhe 0,6 bis 1,0 m über Dach nach Liftherstellerangaben (Annahme 0,80 über Substrat); Rauchabzug/Brandschutz zu prüfen.')
figs.append((f, 0))
pl = Panel(f, 330, 590, 2.9)
SW = 25.0
pl.r(-110, -28, 0, 0, 'stb'); pl.r(0, -45, SW, 115, 'stb')       # Rohdecke + Schachtwand 25
pl.r(0, 95, 95, 115, 'stb')                                      # Schachtkopfdecke 20 [A]
pl.r(-110, 0, -16.8, 0.5, 'abd'); pl.r(-110, 0.5, -16.8, 20.5, 'mw'); pl.r(-110, 20.5, -16.8, 21.3, 'abd')
pl.r(-110, 21.3, -16.8, 21.8, '#c0d8c0'); pl.r(-110, 21.8, -16.8, 24.8, 'drain'); pl.r(-110, 24.8, -16.8, 34.8, 'subst')
pl.r(-66.8, 24.8, -16.8, 34.8, 'kies')
pl.r(-16, 0.5, 0, 49.8, 'xps')                                    # Anschlussdämmung/Sockelplatte XPS 16
pl.r(-16, 49.8, 0, 115, 'mw'); pl.r(-16.8, 49.8, -16, 115, 'putz')   # WDVS MW
pl.r(-16.8, 0.5, -16, 49.8, 'putz')
pl.r(-16.8, 20.5, -16, 49.8, 'abd', stroke=None)
pl.r(-17.5, 49.0, -15, 51.6, 'blech', sw=0.6)                     # Klemmschiene/Verwahrblech
pl.r(-16.8, 105, 0, 115, 'mw') if False else None
pl.poly([(-18, 115), (-18, 117), (SW + 3, 117), (SW + 3, 115)], 'blech', sw=0.7)   # Abdeckblech Schachtkopf
pl.r(SW, 0, 95, 95, 'luft', sw=0.0, stroke=None)
pl.t(40, 50, 'Lift-Schacht', 12, '#555', halo=False)
pl.t(40, 44, '(lichte Maße Hersteller)', 10.5, '#555', halo=False)
pl.r(55, 102, 70, 115, 'luft', stroke='#c0392b', sw=1.2, dash=True)    # Rauchabzug/Entlüftung
pl.t(30, 118.5, 'Entlüftung/Rauchabzug Schachtkopf (zu prüfen)', 10.5, '#c0392b', halo=True) if False else None
pl.dimv(-100, 34.8, 114.8 + 0, '', 0) if False else None
pl.dimv(-96, 34.8, 114.8, '≈ 80 über Substrat (A)', 5)
pl.ln(-86, 49.8, -50, 49.8, '#c0392b', 1, True)
pl.t(-85, 52.5, 'min. 15 über Substrat', 10.5, '#c0392b')
pl.t(-108, 117, 'OK Schachtkopf ≈ +9,10 + 1,148', 10.5, '#0a58ca', halo=True) if False else None
pl.t(5, 119.5, 'OK Schachtkopf ≈ +10,25 (A)', 10.5, '#0a58ca')
pl.t(-108, -33, 'Rohdecke 28 (OKRD +9,10)', 10.5, '#333', halo=False)
pl.t(-108, 120, 'Liftschachtkopf', 13, '#333', halo=False, weight='bold')
pl.mark(12.5, 60, 1); pl.mark(-8, 82, 2); pl.mark(-8, 30, 3); pl.mark(-8, 49.8, 4, dx=-12, dy=-14)
pl.mark(-60, 12, 5); pl.mark(-60, 29, 6); pl.mark(47, 105, 7); pl.mark(-55, -14, 8)
pr = Panel(f, 760, 590, 2.9)
pr.r(-50, -28, 50, 0, 'stb')
pr.r(-5.0, -45, 5.0, 66, 'luft', sw=0.0, stroke=None)
pr.r(-50, 0, -6, 0.5, 'abd'); pr.r(6, 0, 50, 0.5, 'abd')
pr.r(-50, 0.5, -6, 20.5, 'mw'); pr.r(6, 0.5, 50, 20.5, 'mw')
pr.r(-50, 20.5, -6, 21.3, 'abd'); pr.r(6, 20.5, 50, 21.3, 'abd')
pr.r(-50, 21.3, -6, 24.8, 'drain'); pr.r(6, 21.3, 50, 24.8, 'drain')
pr.r(-50, 24.8, -6, 34.8, 'subst'); pr.r(6, 24.8, 50, 34.8, 'subst')
pr.r(-34, 24.8, -6, 34.8, 'kies'); pr.r(6, 24.8, 34, 34.8, 'kies')
pr.r(-5.0, -45, -4.0, 66, 'rahmen'); pr.r(4.0, -45, 5.0, 66, 'rahmen')   # Rohr Wand
pr.r(-6.8, 20.5, -5.0, 50, 'abd', stroke=None); pr.r(5.0, 20.5, 6.8, 50, 'abd', stroke=None)   # Manschette/Abdichtung
pr.r(-8.5, 49.0, -4.0, 51.5, 'blech', sw=0.6); pr.r(4.0, 49.0, 8.5, 51.5, 'blech', sw=0.6)       # Klemmring
pr.r(-6.5, -28, -5.0, 0, 'brand'); pr.r(5.0, -28, 6.5, 0, 'brand')         # Brandschutzmanschette
pr.r(-9, -28, -6.5, 0, 'mw'); pr.r(6.5, -28, 9, 0, 'mw')                    # Mineralwolle-Schallentkopplung
pr.dimv(-46, 34.8, 66, '', 0) if False else None
pr.ln(-46, 49.8, -12, 49.8, '#c0392b', 1, True)
pr.t(-46, 52.5, 'min. 15 über Substrat', 10.5, '#c0392b')
pr.t(-50, 71, 'Rohrdurchdringung', 13, '#333', halo=False, weight='bold')
pr.mark(0, 30, 9, dy=0); pr.mark(-30, 12, 5); pr.mark(-15, 45, 10, dy=-8); pr.mark(8.5, -14, 11, dx=24); pr.mark(30, 30, 6)
f.legend = ['1 Stahlbeton-Schachtwand 25 (Kernwand), Schachtkopfdecke 20 [A]       7 Entlüftungs-/Rauchabzugsöffnung Schachtkopf (Brandschutz/Hersteller)',
            '2 Mineralwolle-WDVS 16 + Putz am Schachtkopf (nichtbrennbar A1), Abdeckblech         8 Rohdecke 28: Schachtwand durchlaufend, Dachabdichtung nur außen',
            '3 Anschlussdämmung XPS 16 [A] an der Schachtwand bis ≥ 15 über Substrat            9 Rohr Stahl/PE DN 100 [A], gedämmt, Kondensat/Körperschall beachten',
            '4 Klemmschiene/Verwahrblech, Dachabdichtung hochgezogen (≥ 15 über Substrat)      10 Klemmring/Manschette (Bitumen/Kunststoffbahn) am Rohr, Anschlusshöhe ≥ 15',
            '5 Gefälledämmung EPS 14 bis 26 + Dampfsperre + Abdichtung (wie FD)                  11 Brandschutzmanschette Rohrdurchführung Rohdecke (EI 90 [A]) + Mineralwolle',
            '6 Gründach (Drän 3, Substrat 10) mit Kiesstreifen 50 [A] am Anschluss']
open(os.path.join(HERE, 'detail_dach_lift.svg'), 'w', encoding='utf-8').write(f.render(640))

# 7. WOHNUNGSTRENNWAND AN AUSSENWAND (Grundriss) -------------------------------------------------------
f = Fig('wtw_aw', 980, 700, 'Detail Wohnungstrennwand an Außenwand (Schallflanke)',
        'Horizontalschnitt (Grundriss), Außen oben. WTW Stahlbeton 25 mit einseitiger Vorsatzschale (Whg A), Außenwand 38.',
        'Maßstab ca. 1:15. Bauakustik nach OIB-RL 5 (DnT,w ≥ 55 dB [zu prüfen]) mit Flankenübertragung nach ÖNORM EN ISO 12354-1 nachzuweisen; Schallwerte nur Annahme.')
p = Panel(f, 330, 120, 3.5, zup=False); figs.append((f, 640))
p.r(-75, 0, 75, 0.5, 'putz'); p.r(-75, 0.5, 75, 16.5, 'mw'); p.r(-75, 16.5, 75, 36.5, 'stb')
p.r(-75, 36.5, -20, 38, 'putz'); p.r(14, 36.5, 75, 38, 'putz')
p.r(-12.5, 36.5, 12.5, 125, 'stb')
p.r(-12.4, 35.9, 12.4, 37.1, 'stb', stroke=None)                     # monolithischer Anschluss
p.r(12.5, 38, 14, 125, 'putz')
p.r(-17.5, 38, -12.5, 125, 'mw'); p.r(-20, 38, -17.5, 125, 'gk')    # Vorsatzschale MW 5 + GK 2 x 1,25
p.r(-20.3, 36.5, -20, 39, 'abd', stroke=None)                        # elastische Fuge Schale/AW
p.ln(-45, 60, -45, 28, '#c0392b', 1.6, True)
p.ln(-45, 28, 45, 28, '#c0392b', 1.6, True)
p.ln(45, 28, 45, 60, '#c0392b', 1.6, True, 'arb')
p.ln(-33, 80, -18, 80, '#c0392b', 1.6, True); p.ln(-18, 80, 18, 80, '#c0392b', 1.6, True); p.ln(18, 80, 33, 80, '#c0392b', 1.6, True, 'arb')
p.t(-70, -3.5, 'außen', 11, '#555', halo=False)
p.t(-72, 112, 'Wohnung A', 12, '#333', halo=False, weight='bold'); p.t(40, 112, 'Wohnung B', 12, '#333', halo=False, weight='bold')
p.dimh(-12.5, 12.5, 140, '25', 14) if False else None
p.dimh(-20, 14, 128, '34 (Putz 1,5 + STB 25 + MW 5 + GK 2,5)', 14)
p.call(30, 8, '1 AW: Außenputz 0,5, Mineralwolle-WDVS 16 (A1)')
p.call(55, 27, '2 Stahlbeton-Außenwand 20, starr mit WTW\n  verbunden (Bewehrungsanschluss) = Flankenweg')
p.call(60, 37.2, '3 Innenputz AW 1,5; Putzschnitt/Kellenschnitt an\n  der WTW-Achse (geringe Wirkung, A)')
p.call(0, 95, '4 WTW Stahlbeton 25, durchlaufend durch alle Geschosse\n  (m\' ≈ 600 kg/m²)')
p.call(-15, 110, '5 Vorsatzschale: Federschiene, Mineralwolle 5, GK 2 x 1,25;\n  umlaufend elastisch entkoppelt (Fuge zur AW/Decke)')
p.call(13, 100, '6 Innenputz 1,5 (Whg B)')
p.call(-20.2, 37.7, '7 elastische Anschlussfuge Schale – Außenwand')
p.call(-45, 28, '8 Flankenweg über Außenwand (rot gestrichelt) und\n  direkter Weg durch die WTW (K_ij, Rw zu berechnen)')
open(os.path.join(HERE, 'detail_wtw_aw.svg'), 'w', encoding='utf-8').write(f.render(640))

# 8. BODENPLATTE / WAND (weiße Wanne) -------------------------------------------------------------------
f = Fig('bodenplatte', 980, 800, 'Detail Bodenplatte/Wand-Anschluss (weiße Wanne, Fugenband)',
        'Schnitt, Außen links. Bezug OKFF EG = ±0,00; OKRD Platte −0,16; WU-Platte 40 (UK −0,56).',
        'Maßstab ca. 1:30. WU-Konzept (Beanspruchungsklasse, Rissbreite, Fugenabdichtung) nach ÖBV-Richtlinie Weiße Wannen/ÖNORM B 4710-1: zu prüfen; Baugrund/Grundwasser offen.')
p = Panel(f, 215, 370, 3.2); figs.append((f, 640))
p.r(-35, 0, 0, -100, 'erde', stroke=None)
p.r(-35, -100, 130, -80, 'kies'); p.r(0, -80, 130, -70, 'mager'); p.r(0, -70, 130, -56, 'xps')
p.r(X1, -56, 130, -16, 'wu')
p.ln(X1, -80, 130, -80, '#2e86c1', 1.6, True)                       # Gleitfolie PE unter Platte
p.r(X1, -16, X2, 70, 'wu'); p.r(X2, -16, X3, 70, 'putz')
p.r(X0, -56, X1, 30, 'xps'); p.r(0, -56, X0, 0, '#222', stroke=None); p.r(0, 0, X0, 30, 'putz')
p.r(X0, 30, X1, 70, 'mw'); p.r(0, 30, X0, 70, 'putz'); p.r(0, 29, X1, 30.7, 'alu', sw=0.6)
p.r(X1, -16, X1 + 0.9, 30, 'abd', stroke=None)
floor_layers(p, X3, 130, -16)
p.r(X3, -11, X3 + 1.2, 0, 'eps', sw=0.5)
p.ln(X1, 0, X2, 0, '#c0392b', 1.4, True)                               # Arbeitsfuge
p.r(26.0, -16, 27.0, 14, '#1b4f72', sw=0.5)                          # Fugenblech/-band
p.r(X1 - 0.6, -56, X1, -16, 'abd', stroke=None) if False else None
p.r(70, -56, 78, -16, 'luft', sw=0.7)                                  # Rohrdurchführung mit Mauerkragen/Flansch
p.r(66, -37, 82, -35, 'alu', sw=0.6)
p.ln(-35, 0, 12, 0, '#2a7a2a', 1.4)
p.t(-33, 3.5, 'Gelände ±0,00 (A)', 11, '#2a7a2a', halo=True)
p.t(95, 3.5, 'OKFF ±0,00', 11, '#0a58ca', halo=True)
p.t(95, -13, 'OKRD −0,16', 11, '#0a58ca', halo=True)
p.dimv(110, -56, -16, '40', 5)
p.dimv(56, -16, 0, '16 Aufkantung', 5) if False else None
p.dimv(44, -16, 0, '16', 4)
p.dimv(-26, 0, 30, '≥ 30', -4)
p.call(26.5, 40, '1 WU-Stahlbeton-Außenwand 20 (C30/37 [A]), Rissbreite\n  w_k ≤ 0,2 mm [A], Wandfuß mit Aufkantung 16')
p.call(26.5, 7, '2 Fugenband/Fugenblech beschichtet in der Arbeitsfuge\n  Wand/Platte, Fuge ≥ 15 über OKRD (hier +0,00), System offen')
p.call(70, -30, '3 WU-Bodenplatte 40 (weiße Wanne), Bewehrung Statik;\n  Plattenstoß/Pressfuge mit Fugenband oder Injektionsschlauch')
p.call(74, -45, '4 Rohrdurchführung: Mauerkragen/Dichtflansch (wasserdicht,\n  in der WU-Platte), keine Leitungen ohne Flansch')
p.call(8, -63, '5 XPS 14 unter Platte (druckfest, Zulassung Lastabtrag)')
p.call(60, -75, '6 Sauberkeitsschicht Magerbeton 10, PE-Gleitfolie\n  (blau gestrichelt), Rollierung Kies 20')
p.call(8, 14, '7 Sockelabdichtung ≥ 30 cm über Gelände, XPS-Sockel/\n  Perimeterdämmung 16 [A] bündig zum WDVS (siehe Sockel)')
p.call(100, -8, '8 Fußbodenaufbau 16 auf der Platte, Randdämmstreifen')
p.call(-20, -92, '9 Liftgrube: Platte lokal vertieft (UK ≈ −1,50, A),\n  Anschluss Grubenwand mit Fugenband, Statik/Hersteller')
open(os.path.join(HERE, 'detail_bodenplatte.svg'), 'w', encoding='utf-8').write(f.render(640))

json.dump({f'detail_{f.name}': [f.W, f.H] for f, _ in figs} | {'detail_fenster': [980, 840], 'detail_dach_lift': [980, 940]},
          open(os.path.join(HERE, '.detail_sizes.json'), 'w'))
print('ok', [f.name for f, _ in figs])
