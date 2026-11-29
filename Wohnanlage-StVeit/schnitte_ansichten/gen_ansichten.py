#!/usr/bin/env python3
"""Schnitte A-A, B-B und Ansichten Sued/Nord/Ost/West (SVG + PNG).

Liest die freigegebenen Grundrisse (grundriss_*.svg, nur lesend) fuer die
Fensteroeffnungen und verwendet die Raumkoordinaten aus gen2.py (hier
dupliziert, damit gen2.py nicht ausgefuehrt und die Grundrisse nicht
ueberschrieben werden). Schreibt ausschliesslich in den Ordner dieses Skripts.

Aufruf:  python3 gen_ansichten.py
Ausgabe: schnitte_ansichten/*.svg und *.png (PNG per Playwright/Node).
"""
import os, re, subprocess, math, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------------- Gebaeudeparameter (lokale Koordinaten, m) ----------------
BW, BD = 26.0, 13.0
PHS = 2.2                    # Penthouse-Ruecksprung Sued
WAND = 0.38                  # Aussenwand
DECKE = 0.28                 # Rohdecke
AUF = 0.20                   # Fussbodenaufbau 20 cm (aufbauten.json GD: 490 - 280 STB - 10 Putz) -> OKRD = OKFF - 0,20
FF = {'EG': 0.0, 'OG1': 3.0, 'PH': 6.0}
ROOF_OKRD = 9.0 - AUF        # 8,80
ROOF_UK = ROOF_OKRD - DECKE  # 8,52
DACH_OK = ROOF_OKRD + 0.35   # Dachaufbau 0,35 m ueber OKRD (aufbauten.json FD: 638 mm - 280 STB - 10 Putz = 348 mm) -> Gebaeudehoehe 9,15
ATTIKA_H = 0.50
ATTIKA_OK = DACH_OK + ATTIKA_H
ATTIKA_D = 0.25              # Attika-Dicke (ANNAHME)
GELAENDER = 1.00             # Absturzsicherung Terrasse / franz. Balkon
BODENPL = 0.40               # Bodenplatte 40 cm (Tragwerk-Empfehlung, wandtypen.md)
FUND_T, FUND_B = 0.80, 0.95  # Streifenfundament Breite / UK (angedeutet)
IW, IT, KW = 0.115, 0.20, 0.25  # nichttragende Innenwand / tragende Innenwand / Kern- und Trennwand (wandtypen.md)
BR_FENSTER, KOPF = 0.90, 2.25  # Brüstung Fenster, Sturzhöhe ab OKFF

PPM = 50                     # SVG-Einheiten je Meter  -> mm = Einheiten/5 => 1:100
SCALE_NENNER = 100
MM_PER_UNIT = 1000.0 / SCALE_NENNER / PPM   # mm je SVG-Einheit (=0,2)

# ---------------- Raeume (aus gen2.py) ----------------
def mir(r):
    n, x0, y0, x1, y1 = r
    return (n, BW - x1, y0, BW - x0, y1)
west = [('Wohnküche', 0, 0, 7.5, 7.5), ('Schlafen', 7.5, 0, 11, 5.5), ('Bad', 7.5, 5.5, 11, 8.5),
        ('Flur', 7.5, 8.5, 11, 13), ('Kind', 0, 7.5, 4.5, 13), ('Abstell', 4.5, 7.5, 7.5, 9.5),
        ('Arbeiten', 4.5, 9.5, 7.5, 13)]
core = [('Technik/Müll', 11, 0, 15, 3.5), ('Lift/Windfang', 11, 3.5, 15, 6.5), ('Stiegenhaus', 11, 6.5, 15, 13)]
ph = [('Wohnküche', 15, PHS, 26, 9), ('Eltern', 0, PHS, 7.5, 8.5), ('Ankleide', 7.5, 5.5, 11, 8.5),
      ('Bad en suite', 7.5, 8.5, 11, 13), ('Kind 1', 0, 8.5, 7.5, 13), ('Kind 2', 7.5, PHS, 11, 5.5),
      ('Gäste-Bad', 15, 9, 19, 13), ('Arbeiten', 19, 9, 26, 13)]
ROOMS = {'EG': [], 'OG1': [], 'PH': []}
for fl, (a, b) in (('EG', ('Whg 1', 'Whg 2')), ('OG1', ('Whg 3', 'Whg 4'))):
    for r in west:
        ROOMS[fl].append((r[0], r[1], r[2], r[3], r[4], a))
    for r in map(mir, west):
        ROOMS[fl].append((r[0], r[1], r[2], r[3], r[4], b))
    for r in core:
        ROOMS[fl].append((r[0], r[1], r[2], r[3], r[4], 'core'))
for r in ph:
    ROOMS['PH'].append(r + ('Penthouse',))
for r in core:
    ROOMS['PH'].append((r[0], r[1], max(r[2], PHS), r[3], r[4], 'core'))

# ---------------- Fenster aus den freigegebenen Grundrissen ----------------
def parse_windows():
    """liefert WIN[geschoss][seite] = [(a,b),...]; a,b entlang x (S/N) bzw. y (W/E)."""
    W = {}
    for fl in ('EG', 'OG1', 'PH'):
        txt = open(os.path.join(ROOT, f'grundriss_{fl}.svg'), encoding='utf-8').read()
        d = {'S': [], 'N': [], 'W': [], 'E': []}
        ys = PHS if fl == 'PH' else 0.0
        for m in re.finditer(r'<line x1="([\d.]+)" x2="([\d.]+)" y1="([\d.]+)" y2="([\d.]+)" stroke="#39f"', txt):
            x1, x2, y1, y2 = map(float, m.groups())
            if abs(y1 - y2) < 1e-6:          # horizontale Linie = Fenster in S/N-Wand
                a, b = sorted(((x1 - 60) / 30, (x2 - 60) / 30))
                yl = BD - (y1 - 60) / 30
                d['S' if abs(yl - ys) < 0.05 else 'N'].append((round(a, 2), round(b, 2)))
            else:                             # vertikale Linie = Fenster in W/E-Wand
                xl = (x1 - 60) / 30
                ya, yb = sorted((BD - (y1 - 60) / 30, BD - (y2 - 60) / 30))
                d['W' if xl < 1 else 'E'].append((round(ya, 2), round(yb, 2)))
        for k in d:
            d[k].sort()
        W[fl] = d
    return W
WIN = parse_windows()

WOHN_X = [(0, 7.5), (BW - 7.5, BW)]       # Wohnkuechen EG/OG1 (Sued)
def is_door(fl, a, b):
    """Fenstertuer: Suedoeffnung Wohnkueche (EG/OG1) bzw. alle Suedoeffnungen im Penthouse (-> Terrasse)."""
    if fl == 'PH':
        return True
    c = (a + b) / 2
    return any(x0 <= c <= x1 for x0, x1 in WOHN_X)

def opening(fl, side, a, b):
    """(sill_z, head_z, typ)"""
    ff = FF[fl]
    if side == 'S' and is_door(fl, a, b):
        return ff, ff + KOPF, 'tuer'
    return ff + BR_FENSTER, ff + KOPF, 'fenster'

def fmt(v, sign=False):
    s = f'{abs(v):.2f}'.replace('.', ',')
    if sign:
        if abs(v) < 0.005:
            return '±0,00'
        return ('+' if v > 0 else '-') + s
    return ('-' if v < 0 else '') + s

# ---------------- Zeichenhelfer ----------------
class Dwg:
    def __init__(self, W, H, ox, oy):
        self.W, self.H, self.ox, self.oy = W, H, ox, oy
        self.back, self.cutstroke, self.cutfill, self.front = [], [], [], []

    def X(self, u): return self.ox + u * PPM
    def Y(self, z): return self.oy - z * PPM

    def rect(self, u0, z0, u1, z1, layer=None, **st):
        L = layer if layer is not None else self.back
        x0, x1 = sorted((self.X(u0), self.X(u1)))
        y0, y1 = sorted((self.Y(z0), self.Y(z1)))
        a = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in st.items())
        L.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" {a}/>')

    def cut(self, u0, z0, u1, z1):
        if abs(u1 - u0) < 1e-6 or abs(z1 - z0) < 1e-6:
            return
        self.rect(u0, z0, u1, z1, self.cutstroke, fill='#000', stroke='#000', stroke_width=3.2)
        self.rect(u0, z0, u1, z1, self.cutfill, fill='url(#cut)', stroke='none')

    def line(self, x0, y0, x1, y1, layer=None, **st):
        L = layer if layer is not None else self.front
        st.setdefault('stroke', '#000'); st.setdefault('stroke_width', 1)
        a = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in st.items())
        L.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" {a}/>')

    def text(self, x, y, s, size=13, anchor='middle', rot=None, layer=None, **st):
        L = layer if layer is not None else self.front
        st.setdefault('fill', '#111')
        a = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in st.items())
        tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ''
        s = s.replace('&', '&amp;')
        L.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"{tr} {a}>{s}</text>')

    # --- Masse ---
    def tick(self, x, y):
        self.line(x - 4, y + 4, x + 4, y - 4, stroke_width=1.6)

    def chain_h(self, us, py, ext_to, fs=11, ucol=None):
        """horizontale Massenkette; us = Liste von u-Werten (m); Hilfslinien von ext_to bis py."""
        xs = [self.X(u) for u in us]
        self.line(xs[0], py, xs[-1], py, stroke_width=1)
        for x in xs:
            self.line(x, ext_to, x, py + 5, stroke='#777', stroke_width=.6, stroke_dasharray='2 2')
            self.tick(x, py)
        for i in range(len(us) - 1):
            w = us[i + 1] - us[i]
            xm = (xs[i] + xs[i + 1]) / 2
            if w * PPM < 30:
                self.text(xm, py - 4, fmt(w), fs - 2, rot=-90, anchor='start')
            else:
                self.text(xm, py - 4, fmt(w), fs)

    def chain_v(self, zs, px, ext_to, fs=11, labels=None):
        ys = [self.Y(z) for z in zs]
        self.line(px, ys[0], px, ys[-1], stroke_width=1)
        for y in ys:
            self.line(ext_to, y, px + 5, y, stroke='#777', stroke_width=.6, stroke_dasharray='2 2')
            self.tick(px, y)
        for i in range(len(zs) - 1):
            h = zs[i + 1] - zs[i]
            ym = (ys[i] + ys[i + 1]) / 2
            lab = labels[i] if labels else fmt(h)
            self.text(px - 4, ym, lab, fs, rot=-90)

    def kote(self, z, xa, label, below=None, ext_to=None, length=150, side='left', bold=False):
        """Hoehenkote (Dreieck auf Linie); side='left': Text links vom Symbol."""
        y = self.Y(z)
        d = -1 if side == 'left' else 1
        self.line(xa, y, xa + d * length, y, stroke_width=1)
        self.front.append(f'<polygon points="{xa:.1f},{y:.1f} {xa - 6:.1f},{y - 10:.1f} {xa + 6:.1f},{y - 10:.1f}" fill="#000"/>')
        if ext_to is not None:
            self.line(xa, y, ext_to, y, stroke='#888', stroke_width=.7, stroke_dasharray='4 3')
        anc = 'end' if side == 'left' else 'start'
        tx = xa + d * 10
        self.text(tx, y - 4, label, 12, anchor=anc, font_weight='bold' if bold else 'normal')
        if below:
            self.text(tx, y + 13, below, 11, anchor=anc, fill='#444')

    def svg(self, title, sub, legend_lines):
        # Titel
        w_mm = self.W * MM_PER_UNIT
        h_mm = self.H * MM_PER_UNIT
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_mm:.2f}mm" height="{h_mm:.2f}mm" '
               f'viewBox="0 0 {self.W} {self.H}" font-family="Arial, Helvetica, sans-serif">',
               '<defs><pattern id="cut" patternUnits="userSpaceOnUse" width="7" height="7" patternTransform="rotate(45)">'
               '<rect width="7" height="7" fill="#e4e4e4"/><line x1="0" y1="0" x2="0" y2="7" stroke="#555" stroke-width="1.2"/></pattern>'
               '<pattern id="soil" patternUnits="userSpaceOnUse" width="10" height="10" patternTransform="rotate(-45)">'
               '<rect width="10" height="10" fill="#f1ece0"/><line x1="0" y1="0" x2="0" y2="10" stroke="#a89c80" stroke-width="1"/></pattern>'
               '<pattern id="putz" patternUnits="userSpaceOnUse" width="6" height="6">'
               '<rect width="6" height="6" fill="#f3efe7"/><circle cx="2" cy="2" r=".6" fill="#d8d1c2"/></pattern>'
               '</defs>',
               f'<rect width="{self.W}" height="{self.H}" fill="#fff"/>',
               f'<text x="30" y="40" font-size="24" font-weight="bold">{title}</text>',
               f'<text x="30" y="62" font-size="13" fill="#333">{sub}</text>']
        out += self.back + self.cutstroke + self.cutfill + self.front
        # Legende / Hinweise unten links
        ly = self.H - 14 - 15 * (len(legend_lines) - 1)
        for i, s in enumerate(legend_lines):
            out.append(f'<text x="30" y="{ly + 15 * i}" font-size="11" fill="#333">{s.replace("&", "&amp;")}</text>')
        # Massstabsbalken (echte 1:100-Laenge: 1 m = 50 Einheiten)
        bx, by = self.W - 30 - 5 * PPM, self.H - 28
        for i in range(5):
            out.append(f'<rect x="{bx + i * PPM}" y="{by}" width="{PPM}" height="7" fill="{"#000" if i % 2 == 0 else "#fff"}" stroke="#000"/>')
        for i in (0, 1, 2, 5):
            out.append(f'<text x="{bx + i * PPM}" y="{by - 4}" font-size="11" text-anchor="middle">{i}{" m" if i == 5 else ""}</text>')
        out.append('</svg>')
        return '\n'.join(out)


def gelaende(d, u0, u1, zmin=-1.0):
    d.rect(u0, zmin, u1, 0, d.back, fill='url(#soil)', stroke='none')
    d.line(d.X(u0), d.Y(0), d.X(u1), d.Y(0), d.front, stroke_width=2.2)


def pieces(d, u0, u1, zb, zt, opens):
    """Wandstuecke zwischen zb..zt mit Oeffnungen [(sill, head), ...] (geschnitten)."""
    z = zb
    for s, h in sorted(opens):
        d.cut(u0, z, u1, s)
        z = h
    d.cut(u0, z, u1, zt)


def glass_section(d, u, a, b, typ):
    """Verglasung im Schnitt (Linie in Wandmitte, blau)."""
    x = d.X(u)
    d.line(x, d.Y(a), x, d.Y(b), stroke='#2f7fe0', stroke_width=3)


# =====================================================================
#  Schnitte
# =====================================================================
def storey_walls_levels():
    """Liste (geschoss, z_unten(OKRD), z_oben(UK Decke), OKFF)"""
    return [('EG', -AUF, 3.0 - AUF - DECKE, 0.0),
            ('OG1', 3.0 - AUF, 6.0 - AUF - DECKE, 3.0),
            ('PH', 6.0 - AUF, ROOF_UK, 6.0)]


def kotes_and_vchain(d, xa, xchain, ext_building_px, extra_terrasse=True, chain_ext=None):
    """Hoehenkoten links (xa) und Hoehenmasskette rechts (xchain)."""
    ex = ext_building_px
    d.kote(ATTIKA_OK, xa, f'OK Attika  {fmt(ATTIKA_OK, True)}', None, ext_to=None, bold=True)
    d.kote(DACH_OK, xa, f'OK Flachdach  {fmt(DACH_OK, True)}', None, ext_to=None, bold=True)
    for lab, z in (('OKFF PH', 6.0), ('OKFF OG1', 3.0), ('OKFF EG = Gelände (OKRD -0,20)', 0.0)):
        d.kote(z, xa, f'{lab}  {fmt(z, True)}', (f'OKRD {fmt(z - AUF, True)}' if z > 0 else None), ext_to=None, bold=True)
    d.kote(ROOF_OKRD, xa, f'OKRD Dach  {fmt(ROOF_OKRD, True)}', None, ext_to=None)
    d.kote(-BODENPL - AUF, xa, f'UK Bodenplatte  {fmt(-BODENPL - AUF, True)}', None, ext_to=None)
    d.kote(-FUND_B, xa, f'UK Fundament  {fmt(-FUND_B, True)} (angedeutet)', None, ext_to=None)


def wall_t(fl, ax, c, pos, r1, r2):
    """Wanddicke laut wandtypen.md: Kern/Trennwand 25 cm, tragende Innenwand 20 cm, sonst 11,5 cm.
    ax 'v' = Wand bei x=c (Schnitt B-B), 'h' = Wand bei y=c an Schnittlage x=pos (Schnitt A-A)."""
    if r1[5] == 'core' or r2[5] == 'core':
        return KW
    if ax == 'v':
        return IT if (abs(c - 7.5) < .01 or (fl != 'PH' and abs(c - 18.5) < .01)) else IW
    if fl != 'PH':
        return IT if (abs(c - 7.5) < .01 and (pos <= 7.5 or pos >= 18.5)) else IW
    return IT if (abs(c - 9.0) < .01 and pos >= 15) else IW


def section_AA():
    xcut = 3.0     # Schnittlage x (m) durch Wohnkueche Whg 1 (x 0-7,5), schneidet Fenster S+N
    # Zeichenflaeche
    LEFT = 380
    W = LEFT + int(BD * PPM) + 270
    top, zmax, zmin = 100, 10.6, -1.0
    H = int(top + (zmax - zmin) * PPM + 190)
    d = Dwg(W, H, LEFT, int(top + zmax * PPM))
    X, Y = d.X, d.Y
    gelaende(d, -1.6, BD + 1.6)
    # Innen-Aufbau (hell) je Geschoss
    # Bodenplatte + Fundamente (geschnitten, angedeutet)
    d.cut(0, -BODENPL - AUF, BD, -AUF)
    for yc in (WAND / 2, BD - WAND / 2):
        d.cut(yc - FUND_T / 2, -FUND_B, yc + FUND_T / 2, -BODENPL - AUF)
    # Geschossdecken
    d.cut(0, 3.0 - AUF - DECKE, BD, 3.0 - AUF)
    d.cut(0, 6.0 - AUF - DECKE, BD, 6.0 - AUF)            # Decke ueber OG1 = Terrassenplatte
    d.cut(PHS, ROOF_UK, BD, ROOF_OKRD)                     # Dachdecke
    # Fussbodenaufbau (nicht geschnitten dargestellt, hell)
    for ff in (0.0, 3.0):
        d.rect(WAND, ff - AUF, BD - WAND, ff, d.back, fill='#d9cfa8', stroke='#8a7f5a', stroke_width=.8)
    d.rect(PHS + WAND, 6.0 - AUF, BD - WAND, 6.0, d.back, fill='#d9cfa8', stroke='#8a7f5a', stroke_width=.8)
    d.rect(0, 6.0 - AUF, PHS, 6.0, d.back, fill='#c9d9c0', stroke='#6a8a5a', stroke_width=.8)    # Terrasse
    d.rect(PHS, ROOF_OKRD, BD, DACH_OK, d.back, fill='#cfd4d8', stroke='#667', stroke_width=1)     # Dachaufbau
    # Attika (geschnitten)
    d.cut(PHS, DACH_OK, PHS + ATTIKA_D, ATTIKA_OK)
    d.cut(BD - ATTIKA_D, DACH_OK, BD, ATTIKA_OK)
    # Waende
    for fl, zb, zt, ff in storey_walls_levels():
        sy0, sy1 = (0, WAND) if fl != 'PH' else (PHS, PHS + WAND)
        # Sued
        ws = [(a, b) for a, b in WIN[fl]['S'] if a <= xcut <= b]
        ops = []
        for a, b in ws:
            s, h, t = opening(fl, 'S', a, b)
            ops.append((s, h))
            glass_section(d, (sy0 + sy1) / 2, s, h, t)
        pieces(d, sy0, sy1, zb, zt, ops)
        # Nord
        wn = [(a, b) for a, b in WIN[fl]['N'] if a <= xcut <= b]
        ops = []
        for a, b in wn:
            s, h, t = opening(fl, 'N', a, b)
            ops.append((s, h))
            glass_section(d, BD - WAND / 2, s, h, t)
        pieces(d, BD - WAND, BD, zb, zt, ops)
        # Innenwaende entlang der Schnittlinie x = xcut
        rs = sorted([r for r in ROOMS[fl] if r[1] <= xcut < r[3]], key=lambda r: r[2])
        for r1, r2 in zip(rs, rs[1:]):
            yw = r1[4]
            tw = wall_t(fl, 'h', yw, xcut, r1, r2)
            d.cut(yw - tw / 2, zb, yw + tw / 2, zt)
            # Beschriftung Raumnamen
        for r in rs:
            y0, y1 = max(r[2], WAND if fl != 'PH' else PHS + WAND), min(r[4], BD - WAND)
            nm = r[0]
            if fl == 'EG' and nm == 'Wohnküche':
                nm = 'Wohnküche Whg 1'
            d.text(X((y0 + y1) / 2), Y(ff + 1.55), nm, 13, fill='#223')
            d.text(X((y0 + y1) / 2), Y(ff + 1.55) + 15, f'lichte Höhe {fmt(3.0 - AUF - DECKE)}', 10, fill='#555')
    # Gelaender: franz. Balkon OG1 Sued (Wohnkueche) und Terrassengelaender PH
    d.line(X(0.05), Y(6.0), X(0.05), Y(6.0 + GELAENDER), stroke='#2f7fe0', stroke_width=3)
    d.line(X(0.05), Y(6.0 + GELAENDER), X(0.0), Y(6.0 + GELAENDER), stroke='#000', stroke_width=3)
    d.line(X(-0.08), Y(3.0), X(-0.08), Y(3.0 + GELAENDER), stroke='#000', stroke_width=2)
    d.text(X(-0.2), Y(3.0 + GELAENDER) - 6, 'Geländer (franz. Balkon)', 11, anchor='end', fill='#333')
    d.text(X(-0.2), Y(6.0 + GELAENDER) - 6, f'Terrassengeländer H = {fmt(GELAENDER)}', 11, anchor='end', fill='#333')
    # Beschriftungen
    d.text(X(0.2), Y(6.0) - 18, 'Terrasse Penthouse', 13, anchor='start', fill='#245')
    d.text(X(0.2), Y(6.0) - 5, f'{fmt(PHS)} m tief', 11, anchor='start', fill='#245')
    d.text(X(7.5), Y(DACH_OK) - 8 - 2, 'Flachdach, Attika 0,50 m', 12, anchor='middle', fill='#333')
    d.text(X(BD / 2), Y(-0.80), 'Bodenplatte 40 cm / Fundamente (angedeutet)', 11, fill='#443')
    d.text(X(BD + 0.3), Y(0.0) + 15, 'Gelände ±0,00', 12, anchor='start', fill='#443')
    # Himmelsrichtungen
    d.text(X(-0.5), Y(10.45), 'SÜD', 16, anchor='end', font_weight='bold')
    d.text(X(BD + 0.5), Y(10.45), 'NORD', 16, anchor='start', font_weight='bold')
    # Kotenspalte links (OKFF/OKRD)
    xa = X(-1.9) - 5
    kotes_and_vchain(d, xa, 0, X(-1.0))
    # Hoehenmasskette rechts
    xc1 = X(BD) + 45
    xc2 = X(BD) + 95
    d.chain_v([0.0, 3.0, 6.0, DACH_OK, ATTIKA_OK], xc1, X(BD) + 6)
    d.chain_v([0.0, DACH_OK], xc2, X(BD) + 6, labels=[f'Gebäudehöhe {fmt(DACH_OK)}'])
    d.chain_v([0.0, ATTIKA_OK], X(BD) + 145, X(BD) + 6, labels=[f'mit Attika {fmt(ATTIKA_OK)}'])
    # Horizontale Masse (unten)
    pyb = Y(zmin) + 28
    us = [0, WAND, 7.5 - IT / 2, 7.5 + IT / 2, BD - WAND, BD]
    d.chain_h(us, pyb, Y(-FUND_B) + 4)
    d.chain_h([0, PHS, BD], pyb + 34, Y(-FUND_B) + 4)
    d.chain_h([0, BD], pyb + 68, Y(-FUND_B) + 4)
    d.text(X(BD / 2), pyb + 88, 'Hinweis: EG/OG1 Wohnküche–Kind-Trennwand bei y = 7,50 m; Penthouse (Eltern/Kind 1) bei y = 8,50 m, in der Kette nur EG/OG1.', 10, fill='#555')
    # Schnittmarke
    d.text(X(BD / 2), Y(zmax) + 6, 'Blickrichtung West', 11, fill='#555')
    title = 'Schnitt A–A  –  Nord-Süd durch Wohnküche Whg 1 (Westseite, x = 3,00 m)'
    sub = f'Mehrparteienhaus St. Veit an der Glan · M 1:{SCALE_NENNER} (bei Druck 100 %: 1 m = 10 mm) · Maße in m · Entwurf'
    leg = ['Schraffur = geschnittene Bauteile (Stahlbeton / Mauerwerk). Blau = Verglasung (Fenster / Fenstertür), Fenster aus freigegebenen Grundrissen abgeleitet.',
           f'Annahmen: Außenwand {fmt(WAND)} m, Decke {fmt(DECKE)} m, Fußbodenaufbau {fmt(AUF)} m (OKRD = OKFF − {fmt(AUF)}), Dachaufbau {fmt(DACH_OK - ROOF_OKRD)} m, Attika {fmt(ATTIKA_D)} m dick, tragende Innenwand {fmt(IT)} m, nichttragende Innenwand 0,115 m.',
           'Bodenplatte ' + fmt(BODENPL) + ' m und Streifenfundamente nur angedeutet (Tiefe/Frostgrenze statisch festzulegen). ±0,00 = OKFF EG = Gelände.']
    return d.svg(title, sub, leg), W, H


def section_BB():
    ycut = 10.0
    LEFT = 380
    W = LEFT + int(BW * PPM) + 250
    top, zmax, zmin = 100, 10.6, -1.0
    H = int(top + (zmax - zmin) * PPM + 190)
    d = Dwg(W, H, LEFT, int(top + zmax * PPM))
    X, Y = d.X, d.Y
    gelaende(d, -1.6, BW + 1.6)
    d.cut(0, -BODENPL - AUF, BW, -AUF)
    for xc in (WAND / 2, BW - WAND / 2):
        d.cut(xc - FUND_T / 2, -FUND_B, xc + FUND_T / 2, -BODENPL - AUF)
    for ff in (0.0, 3.0, 6.0):
        d.rect(WAND, ff - AUF, BW - WAND, ff, d.back, fill='#d9cfa8', stroke='#8a7f5a', stroke_width=.8)
    d.cut(0, 3.0 - AUF - DECKE, BW, 3.0 - AUF)
    d.cut(0, 6.0 - AUF - DECKE, BW, 6.0 - AUF)
    d.cut(0, ROOF_UK, BW, ROOF_OKRD)
    d.rect(0, ROOF_OKRD, BW, DACH_OK, d.back, fill='#cfd4d8', stroke='#667', stroke_width=1)
    d.cut(0, DACH_OK, ATTIKA_D, ATTIKA_OK)
    d.cut(BW - ATTIKA_D, DACH_OK, BW, ATTIKA_OK)
    # sichtbare Nordfenster (hinter der Schnittebene, Blick nach Norden): Innenansicht Nordwand
    for fl, zb, zt, ff in storey_walls_levels():
        for a, b in WIN[fl]['N']:
            s, h, t = opening(fl, 'N', a, b)
            d.rect(a, s, b, h, d.back, fill='#e3f0fc', stroke='#6a9bd0', stroke_width=1)
    for fl, zb, zt, ff in storey_walls_levels():
        # Aussenwaende W/E mit Fenstern
        for side, (u0, u1) in (('W', (0, WAND)), ('E', (BW - WAND, BW))):
            ops = []
            for a, b in WIN[fl][side]:
                if a <= ycut <= b:
                    s, h, t = opening(fl, side, a, b)
                    ops.append((s, h))
                    glass_section(d, (u0 + u1) / 2, s, h, t)
            pieces(d, u0, u1, zb, zt, ops)
        # Innenwaende / Kernwaende entlang y = ycut
        rs = sorted([r for r in ROOMS[fl] if r[2] <= ycut < r[4]], key=lambda r: r[1])
        for r1, r2 in zip(rs, rs[1:]):
            xw = r1[3]
            t = wall_t(fl, 'v', xw, ycut, r1, r2)
            d.cut(xw - t / 2, zb, xw + t / 2, zt)
        for r in rs:
            x0, x1 = max(r[1], WAND), min(r[3], BW - WAND)
            nm = r[0]
            if r[5] == 'core':
                nm = 'Stiegenhaus'
            d.text(X((x0 + x1) / 2), Y(ff + 1.55), nm, 12 if x1 - x0 > 2.5 else 10, fill='#223')
            d.text(X((x0 + x1) / 2), Y(ff + 1.55) + 14, f'lichte H. {fmt(3.0 - AUF - DECKE)}', 9, fill='#555')
    # Treppe: nicht in den Grundrissen -> nur Hinweis
    for ff in (0.0, 3.0, 6.0):
        pass
    d.text(X(BW + 0.3), Y(0.0) + 15, 'Gelände ±0,00', 12, anchor='start', fill='#443')
    d.text(X(BW / 2), Y(-0.80), 'Bodenplatte 40 cm / Fundamente (angedeutet)', 11, fill='#443')
    d.text(X(-0.5), Y(10.45), 'WEST', 16, anchor='end', font_weight='bold')
    d.text(X(BW + 0.5), Y(10.45), 'OST', 16, anchor='start', font_weight='bold')
    d.text(X(BW / 2), Y(zmax) + 6, 'Blickrichtung Nord · Schnittlage y = 10,00 m durch Stiegenhaus', 11, fill='#555')
    xa = X(-1.9) - 5
    kotes_and_vchain(d, xa, 0, X(-1.0))
    xc1 = X(BW) + 45
    d.chain_v([0.0, 3.0, 6.0, DACH_OK, ATTIKA_OK], xc1, X(BW) + 6)
    d.chain_v([0.0, DACH_OK], X(BW) + 95, X(BW) + 6, labels=[f'Gebäudehöhe {fmt(DACH_OK)}'])
    d.chain_v([0.0, ATTIKA_OK], X(BW) + 145, X(BW) + 6, labels=[f'mit Attika {fmt(ATTIKA_OK)}'])
    pyb = Y(zmin) + 28
    us = [0, WAND, 4.5 - IW / 2, 4.5 + IW / 2, 7.5 - IT / 2, 7.5 + IT / 2, 11 - KW / 2, 11 + KW / 2,
          15 - KW / 2, 15 + KW / 2, 18.5 - IT / 2, 18.5 + IT / 2, 21.5 - IW / 2, 21.5 + IW / 2, BW - WAND, BW]
    # Kette nur mit EG/OG1-Wandachsen; Details in zweiter Kette (Kern)
    d.chain_h([0, 11, 15, BW], pyb, Y(-FUND_B) + 4)
    d.chain_h([0, WAND, 11 - KW / 2, 11 + KW / 2, 15 - KW / 2, 15 + KW / 2, BW - WAND, BW], pyb + 34, Y(-FUND_B) + 4)
    d.chain_h([0, BW], pyb + 68, Y(-FUND_B) + 4)
    d.text(X(BW / 2), pyb + 90, 'Kernmaße: Stiegenhaus-/Liftkern x = 11,00–15,00 m (Achsmaße, Kernwand 0,25 m angenommen).', 10, fill='#555')
    title = 'Schnitt B–B  –  West-Ost durch Stiegenhaus (y = 10,00 m)'
    sub = f'Mehrparteienhaus St. Veit an der Glan · M 1:{SCALE_NENNER} (bei Druck 100 %: 1 m = 10 mm) · Maße in m · Entwurf'
    leg = ['Schraffur = geschnittene Bauteile. Blau = Verglasung (Fenster West/Ost aus Grundrissen). Hell hinterlegte Fenster = Nordfenster in Ansicht hinter der Schnittebene.',
           f'Annahmen: Außenwand {fmt(WAND)} m, Decke {fmt(DECKE)} m, Fußbodenaufbau {fmt(AUF)} m, Kernwand {fmt(KW)} m, tragende Innenwand {fmt(IT)} m, nichttragende Innenwand 0,115 m, Dachaufbau {fmt(DACH_OK - ROOF_OKRD)} m, Attika {fmt(ATTIKA_D)} m dick.',
           'Treppenlauf und Liftschacht (Lift/Windfang y = 3,50–6,50 m, südlich der Schnittebene) sind in den Grundrissen nicht gezeichnet und hier nicht dargestellt. ±0,00 = OKFF EG = Gelände.']
    return d.svg(title, sub, leg), W, H


# =====================================================================
#  Ansichten
# =====================================================================
def elevation(name):
    """name in S, N, E, W."""
    horiz_len = BW if name in 'SN' else BD
    LEFT = 380
    W = LEFT + int(horiz_len * PPM) + 270
    top, zmax, zmin = 100, 10.6, -1.0
    H = int(top + (zmax - zmin) * PPM + 175)
    d = Dwg(W, H, LEFT, int(top + zmax * PPM))
    X, Y = d.X, d.Y

    # Abbildung Modellkoordinate -> horizontale Zeichenkoordinate u
    if name == 'S':   hmap = lambda x, y: x
    elif name == 'N': hmap = lambda x, y: BW - x
    elif name == 'E': hmap = lambda x, y: y
    else:             hmap = lambda x, y: BD - y
    L = horiz_len
    gelaende(d, -1.6, L + 1.6)

    putz = dict(fill='url(#putz)', stroke='#222', stroke_width=1.6)
    # Baukoerper-Silhouette
    if name in 'SN':
        # EG + OG1 ueber volle Breite, PH: Sued zurueckgesetzt (in Ansicht Sued dahinter, hellere Tonung)
        d.rect(0, 0, L, 6.0, d.back, **putz)
        phfill = dict(fill='#ece7dc', stroke='#222', stroke_width=1.6) if name == 'S' else putz
        d.rect(0, 6.0, L, DACH_OK, d.back, **phfill)
        d.rect(0, DACH_OK, L, ATTIKA_OK, d.back, fill='#c9c4b8', stroke='#222', stroke_width=1.6)
    else:
        # Ost/West: Sued-Ende (y=0) liegt bei E links, bei W rechts
        s_u = 0 if name == 'E' else BD            # u-Wert der Suedkante
        n_u = BD - s_u
        ph_u = hmap(0, PHS)
        d.rect(0, 0, L, 6.0, d.back, **putz)
        a, b = sorted((ph_u, n_u))
        d.rect(a, 6.0, b, DACH_OK, d.back, **putz)
        d.rect(a, DACH_OK, b, ATTIKA_OK, d.back, fill='#c9c4b8', stroke='#222', stroke_width=1.6)
    # Geschossfugen (Deckenstirn)
    for z in (3.0, 6.0):
        d.rect(0, z - AUF - DECKE, L, z - AUF, d.back, fill='#e1dccf', stroke='#999', stroke_width=.6)

    # Fenster
    def face_windows(fl, side):
        return WIN[fl][side]
    sides = {'S': ('S',), 'N': ('N',), 'E': ('E',), 'W': ('W',)}[name]
    for fl in ('EG', 'OG1', 'PH'):
        for a, b in WIN[fl][name]:
            s, h, t = opening(fl, name, a, b)
            if name in 'SN':
                u0, u1 = sorted((hmap(a, 0), hmap(b, 0)))
            else:
                u0, u1 = sorted((hmap(0, a), hmap(0, b)))
            d.rect(u0, s, u1, h, d.back, fill='#cfe6fb', stroke='#1b3a5c', stroke_width=1.8)
            # Rahmen / Flügel: mittig geteilt
            um = (u0 + u1) / 2
            nfl = max(1, int(round((u1 - u0) / 0.9)))
            for i in range(1, nfl):
                uu = u0 + (u1 - u0) * i / nfl
                d.line(X(uu), Y(s), X(uu), Y(h), d.front, stroke='#1b3a5c', stroke_width=1)
            if t == 'tuer':
                # Griff-/Schwellenmarkierung und Kennzeichnung
                d.line(X(u0), Y(s), X(u1), Y(s), d.front, stroke='#1b3a5c', stroke_width=2.4)
                if fl == 'OG1':   # franz. Balkon: Gelaender im Oeffnungsbereich
                    d.line(X(u0), Y(s + GELAENDER), X(u1), Y(s + GELAENDER), d.front, stroke='#000', stroke_width=2.2)
                    for i in range(0, nfl + 1):
                        uu = u0 + (u1 - u0) * i / nfl
                        d.line(X(uu), Y(s), X(uu), Y(s + GELAENDER), d.front, stroke='#000', stroke_width=1)
            else:
                d.line(X(u0 - .05), Y(s), X(u1 + .05), Y(s), d.front, stroke='#1b3a5c', stroke_width=3)   # Fensterbank
    # Terrassengelaender (Ansicht S, E, W: Gelaender auf Decke OG1, Penthouse-Terrasse)
    if name == 'S':
        gz0, gz1 = 6.0, 6.0 + GELAENDER
        d.line(X(0), Y(gz1), X(L), Y(gz1), d.front, stroke='#000', stroke_width=2.6)
        n = int(L / 0.5)
        for i in range(n + 1):
            uu = L * i / n
            d.line(X(uu), Y(gz0), X(uu), Y(gz1), d.front, stroke='#99a', stroke_width=.5)
        d.text(X(12.9), Y(gz1) + 22, f'Terrasse Penthouse · Geländer H = {fmt(GELAENDER)}', 12, fill='#245')
    elif name in 'EW':
        s_u = 0 if name == 'E' else BD
        ph_u = hmap(0, PHS)
        a, b = sorted((s_u, ph_u))
        d.rect(a, 6.0, b, 6.0 + GELAENDER, d.front, fill='#cfe6fb', fill_opacity='.6', stroke='#000', stroke_width=1.8)
        d.text(X((a + b) / 2), Y(6.0 + GELAENDER) - 6, 'Terrassengel.', 11, fill='#245')
        d.text(X((a + b) / 2), Y(6.0 + GELAENDER) - 19, 'H 1,00', 11, fill='#245')
    # Ostteil/Westteil: Rücksprung
    # Beschriftungen Bauteile
    d.text(X(L / 2), Y(DACH_OK + 0.15), f'Attika (H = {fmt(ATTIKA_H)}) · Flachdach', 12, fill='#333') if name in 'SN' else \
        d.text(X(L / 2 + (PHS / 2 if name == 'E' else -PHS / 2)), Y(ATTIKA_OK) - 5, f'Attika H = {fmt(ATTIKA_H)} · Flachdach', 12, fill='#333')
    # Himmelsrichtung / Orientierung
    lab_l, lab_r = {'S': ('WEST', 'OST'), 'N': ('OST', 'WEST'), 'E': ('SÜD', 'NORD'), 'W': ('NORD', 'SÜD')}[name]
    d.text(X(-0.5), Y(10.45), lab_l, 16, anchor='end', font_weight='bold')
    d.text(X(L + 0.5), Y(10.45), lab_r, 16, anchor='start', font_weight='bold')
    d.text(X(L + 0.3), Y(0.0) + 15, 'Gelände ±0,00', 12, anchor='start', fill='#443')
    # Koten
    xa = X(-1.9) - 5
    kotes_and_vchain(d, xa, 0, X(-1.0))
    # Terrassenkote
    if name in 'SEW':
        d.kote(6.0 + GELAENDER, xa, f'OK Geländer Terrasse  {fmt(6.0 + GELAENDER, True)}', None)
    xc1 = X(L) + 45
    d.chain_v([0.0, 3.0, 6.0, DACH_OK, ATTIKA_OK], xc1, X(L) + 6)
    d.chain_v([0.0, DACH_OK], X(L) + 95, X(L) + 6, labels=[f'Gebäudehöhe {fmt(DACH_OK)}'])
    d.chain_v([0.0, ATTIKA_OK], X(L) + 145, X(L) + 6, labels=[f'mit Attika {fmt(ATTIKA_OK)}'])
    # horizontale Massketten
    pyb = Y(zmin) + 28
    us = {0.0, L}
    for fl in ('EG', 'OG1', 'PH'):
        for a, b in WIN[fl][name]:
            if name in 'SN':
                us.update((hmap(a, 0), hmap(b, 0)))
            else:
                us.update((hmap(0, a), hmap(0, b)))
    us = sorted(round(u, 2) for u in us)
    d.chain_h(us, pyb, Y(0) + 2)
    if name in 'EW':
        pu = hmap(0, PHS)
        marks = sorted({0.0, L, round(pu, 2)})
        d.chain_h(marks, pyb + 34, Y(0) + 2)
        d.chain_h([0.0, L], pyb + 68, Y(0) + 2)
    else:
        d.chain_h([0.0, L], pyb + 34, Y(0) + 2)
    names = {'S': 'Ansicht Süd (Hauptfassade)', 'N': 'Ansicht Nord', 'E': 'Ansicht Ost', 'W': 'Ansicht West'}
    title = names[name]
    sub = f'Mehrparteienhaus St. Veit an der Glan · M 1:{SCALE_NENNER} (bei Druck 100 %: 1 m = 10 mm) · Maße in m · Entwurf'
    leg = ['Fenster- und Türöffnungen aus den freigegebenen Grundrissen abgeleitet (blau markierte Linien). Fenster: Brüstung 0,90 m, Sturz 2,25 m über OKFF; Fenstertüren: Schwelle = OKFF, Sturz 2,25 m.',
           f'Gebäudehöhe {fmt(DACH_OK)} m (OK Flachdach über OKFF EG), mit Attika {fmt(ATTIKA_OK)} m. Penthouse im Süden {fmt(PHS)} m zurückgesetzt (Terrasse auf Decke OG1).',
           f'Annahmen: Dachaufbau {fmt(DACH_OK - ROOF_OKRD)} m, Fußbodenaufbau {fmt(AUF)} m (OKRD = OKFF − {fmt(AUF)}), Geländer {fmt(GELAENDER)} m; Fensterbreiten/Teilungen schematisch. ±0,00 = OKFF EG = Gelände.']
    return d.svg(title, sub, leg), W, H


# =====================================================================
JOBS = {
    'schnitt_AA': section_AA,
    'schnitt_BB': section_BB,
    'ansicht_sued': lambda: elevation('S'),
    'ansicht_nord': lambda: elevation('N'),
    'ansicht_ost': lambda: elevation('E'),
    'ansicht_west': lambda: elevation('W'),
}

PNG_JS = r"""
const {chromium}=require('playwright');
const jobs=JSON.parse(process.argv[process.argv.length-1]);
(async()=>{
  const b=await chromium.launch();
  for(const j of jobs){
    const p=await b.newPage({viewport:{width:j.w,height:j.h},deviceScaleFactor:2});
    await p.goto('file://'+j.svg);
    await p.screenshot({path:j.png,fullPage:false});
    await p.close();
  }
  await b.close();
})();
"""


def main():
    jobs = []
    for name, fn in JOBS.items():
        svg, W, H = fn()
        sp = os.path.join(HERE, name + '.svg')
        with open(sp, 'w', encoding='utf-8') as f:
            f.write(svg)
        # Seitengroesse im Browser: mm -> CSS-px (96 dpi)
        wpx = math.ceil(W * MM_PER_UNIT / 25.4 * 96)
        hpx = math.ceil(H * MM_PER_UNIT / 25.4 * 96)
        jobs.append(dict(svg=sp, png=os.path.join(HERE, name + '.png'), w=wpx, h=hpx))
        print(name, f'{W}x{H} Einheiten -> Viewport {wpx}x{hpx}px')
    env = dict(os.environ)
    try:
        groot = subprocess.check_output(['npm', 'root', '-g'], text=True).strip()
        env['NODE_PATH'] = groot + os.pathsep + env.get('NODE_PATH', '')
    except Exception:
        pass
    subprocess.run(['node', '-e', PNG_JS, json.dumps(jobs)], check=True, env=env, cwd=HERE)
    print(f'Gebäudehöhe {DACH_OK:.2f} m (OK Flachdach), mit Attika {ATTIKA_OK:.2f} m')


if __name__ == '__main__':
    main()
