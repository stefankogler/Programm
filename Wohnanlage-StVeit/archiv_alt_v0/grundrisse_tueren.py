#!/usr/bin/env python3
"""Tuerplan: Innentueren + Wohnungseingaenge mit Aufschlag in die Grundrisse.

Raumdaten kommen aus gen2.py (nur der Definitionsteil wird ausgefuehrt, nichts
dort wird veraendert). Basiszeichnung = grundriss_<G>.svg (aus gen2.py); darauf
werden Wandluecke, Tuerblatt (90 Grad geoeffnet) und Schwingbogen gezeichnet.
Erzeugt grundriss_EG_tueren.svg/png, ..._OG1_..., ..._PH_...
Die Raumgeometrie wird NICHT veraendert; die Tueren sitzen in den Raumkanten.

Tuerliste: tueren() -> {Geschoss: [dict]}; wird auch von ifc/build_ifc.py benutzt.
Koordinaten lokal (x West->Ost, y Sued->Nord), Haus-Suedwest = 0/0.
"""
import io, os, contextlib, math, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'gen2.py'), encoding='utf-8').read().split('# ---------- SVG Grundriss')[0]
_ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(_src, _ns)
FL, BW, BD, PHS = _ns['FL'], _ns['BW'], _ns['BD'], _ns['PHS']

# ---- Westwohnung (Whg 1/3); Ostwohnung (Whg 2/4) wird an x = BW/2 gespiegelt.
# (Name, Achse, Wandkoordinate, Position entlang der Wand (Mitte), Breite, Aufschlagseite (dx,dy), Bandseite 'lo'/'hi')
# 'h' = Wand bei y=c (Position = x), 'v' = Wand bei x=c (Position = y); Band 'lo' = Drehpunkt am kleineren Ende.
WEST = [
    ('Zimmertür Kind',         'h', 7.5, 2.2,  0.90, (0, 1),  'lo'),   # Wohnen -> Kind
    ('Tür Abstell (Wohnen)',   'h', 7.5, 6.0,  0.90, (0, 1),  'hi'),   # Wohnen -> Abstell
    ('Zimmertür Schlafen',     'v', 7.5, 4.2,  0.90, (1, 0),  'lo'),   # Wohnen -> Schlafen
    ('Badtür',                 'h', 8.5, 10.2, 0.80, (0, -1), 'hi'),   # Flur -> Bad
    ('Zimmertür Arbeiten',     'v', 7.5, 10.6, 0.90, (-1, 0), 'hi'),   # Flur -> Arbeiten
    ('Tür Abstell (Flur)',     'v', 7.5, 9.0,  0.80, (-1, 0), 'lo'),   # Flur -> Abstell (Wandstueck nur 1,0 m)
    ('Wohnungseingangstür',    'v', 11.0, 10.75, 1.00, (-1, 0), 'lo'), # Stiegenhaus -> Flur
]
PH_TUEREN = [
    ('Wohnungseingangstür Penthouse',      'v', 15.0, 5.0,  1.00, (1, 0),  'lo'),   # Windfang -> Wohnen
    ('Wohnungseingangstür Penthouse West', 'v', 11.0, 7.5,  1.00, (-1, 0), 'lo'),   # Stiegenhaus -> Ankleide (Annahme)
    ('Tür Ankleide',                       'v', 7.5, 7.0,   0.90, (-1, 0), 'lo'),   # Ankleide -> Eltern
    ('Tür Bad en suite',                   'h', 8.5, 9.25,  0.80, (0, 1),  'lo'),   # Ankleide -> Bad en suite
    ('Zimmertür Kind 2',                   'h', 5.5, 9.25,  0.90, (0, -1), 'hi'),   # Ankleide -> Kind 2
    ('Zimmertür Kind 1',                   'h', 8.5, 3.0,   0.90, (0, 1),  'lo'),   # Eltern -> Kind 1
    ('Tür Gäste-Bad',                      'h', 9.0, 18.1,  0.80, (0, 1),  'hi'),   # Wohnen -> Gäste-Bad
    ('Zimmertür Arbeiten',                 'h', 9.0, 19.9,  0.90, (0, 1),  'lo'),   # Wohnen -> Arbeiten
]
WHG = {'EG': ('Whg 1', 'Whg 2'), 'OG1': ('Whg 3', 'Whg 4')}


def _mirror(t):
    n, ax, c, p, w, (dx, dy), h = t
    if ax == 'h':
        return (n, ax, c, BW - p, w, (-dx, dy), 'hi' if h == 'lo' else 'lo')
    return (n, ax, BW - c, p, w, (-dx, dy), h)


def _room_at(f, x, y):
    for n, x0, y0, x1, y1, w in FL[f]:
        if x0 - 1e-9 <= x <= x1 + 1e-9 and y0 - 1e-9 <= y <= y1 + 1e-9:
            return n.split(': ')[-1], w
    return None, None


def _mk(f, t, owner):
    n, ax, c, p, w, sw, hinge = t
    # Raeume beiderseits der Wand bestimmen und Lage pruefen (Tuer muss komplett in der gemeinsamen Raumkante liegen)
    rooms = []
    for side in (-1, 1):
        offs = []
        for s in (-.95, 0.0, .95):
            if ax == 'h': x, y = p + s * w / 2, c + side * 0.25
            else: x, y = c + side * 0.25, p + s * w / 2
            offs.append(_room_at(f, x, y))
        assert all(o[0] is not None and o == offs[0] for o in offs), (f, n, side, offs)
        rooms.append(offs[0])
    # von = Raum auf der der Aufschlag abgewandten Seite, nach = Aufschlagseite
    sgn = (sw[1] if ax == 'h' else sw[0])
    nach = rooms[1] if sgn > 0 else rooms[0]
    von = rooms[0] if sgn > 0 else rooms[1]
    return dict(geschoss=f, name=n, achse=ax, c=c, p=p, breite=w, aufschlag=sw, band=hinge,
                wohnung=owner, von=von[0], nach=nach[0], eingang=('eingang' in n.lower()))


def tueren():
    res = {}
    for f in ('EG', 'OG1'):
        a, b = WHG[f]
        L = [_mk(f, t, a) for t in WEST] + [_mk(f, _mirror(t), b) for t in WEST]
        res[f] = L
    res['PH'] = [_mk('PH', t, 'Penthouse') for t in PH_TUEREN]
    return res


TUEREN = tueren()

# ------------------------------------------------------------------ SVG
S, M = 30, 60


def Gx(x): return M + x * S
def Gy(y): return M + (BD - y) * S


def door_svg(d):
    ax, c, p, w = d['achse'], d['c'], d['p'], d['breite']
    sx, sy = d['aufschlag']
    lo, hi = p - w / 2, p + w / 2
    hing, other = (lo, hi) if d['band'] == 'lo' else (hi, lo)
    if ax == 'h':
        H = (hing, c); J = (other, c)
        gap = f'<rect x="{Gx(lo)+1}" y="{Gy(c)-5}" width="{w*S-2}" height="10" fill="#fff"/>'
    else:
        H = (c, hing); J = (c, other)
        gap = f'<rect x="{Gx(c)-5}" y="{Gy(hi)+1}" width="10" height="{w*S-2}" fill="#fff"/>'
    T = (H[0] + sx * w, H[1] + sy * w)
    hx, hy, tx, ty, jx, jy = Gx(H[0]), Gy(H[1]), Gx(T[0]), Gy(T[1]), Gx(J[0]), Gy(J[1])
    cross = (tx - hx) * (jy - hy) - (ty - hy) * (jx - hx)
    sweep = 1 if cross > 0 else 0
    r = w * S
    col = '#b00020' if d['eingang'] else '#222'
    return (gap +
            f'<line x1="{hx}" y1="{hy}" x2="{tx}" y2="{ty}" stroke="{col}" stroke-width="2.5"/>'
            f'<path d="M{tx},{ty} A{r},{r} 0 0 {sweep} {jx},{jy}" fill="none" stroke="{col}" stroke-width="1" stroke-dasharray="3 2"/>'
            f'<circle cx="{hx}" cy="{hy}" r="1.8" fill="{col}"/>')


def plan(f):
    base = open(os.path.join(HERE, f'grundriss_{f}.svg'), encoding='utf-8').read()
    base = base.replace(f'Grundriss {f} – Entwurf', f'Grundriss {f} mit Türen – Entwurf')
    assert base.rstrip().endswith('</svg>')
    body = base.rstrip()[:-len('</svg>')]
    s = [body]
    for d in TUEREN[f]:
        s.append(door_svg(d))
    s.append(f'<text x="{Gx(13)}" y="{Gy(0)+52}" text-anchor="middle" font-size="10" fill="#444">'
             f'Türen: Blatt (90° geöffnet) + Schwingbogen · 0,90 m Zimmer, 0,80 m Bad/Abstell (Flurseite), 1,00 m Wohnungseingang (rot) · Annahmen, Raumgeometrie unverändert</text>')
    s.append('</svg>')
    out = os.path.join(HERE, f'grundriss_{f}_tueren.svg')
    open(out, 'w', encoding='utf-8').write('\n'.join(s))
    return out


PNG_JS = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
for(const f of JSON.parse(process.argv[process.argv.length-1])){
 const t=fs.readFileSync(f,'utf8');const m=t.match(/<svg[^>]*?width="([\d.]+)"[^>]*?height="([\d.]+)"/);
 const p=await b.newPage({viewport:{width:Math.ceil(+m[1]),height:Math.ceil(+m[2])}});
 await p.goto('file://'+f);await p.screenshot({path:f.replace(/\.svg$/,'.png'),fullPage:false});await p.close();}
await b.close();})();
"""

if __name__ == '__main__':
    files = [plan(f) for f in ('EG', 'OG1', 'PH')]
    env = dict(os.environ)
    try:
        env['NODE_PATH'] = subprocess.check_output(['npm', 'root', '-g'], text=True).strip() + os.pathsep + env.get('NODE_PATH', '')
    except Exception:
        pass
    subprocess.run(['node', '-e', PNG_JS, json.dumps(files)], check=True, env=env, cwd=HERE)
    for f, L in TUEREN.items():
        print(f, len(L), 'Türen')
