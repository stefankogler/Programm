import json
S=14  # px per m
W,H=50,40
b=dict(x0=14,x1=36,y0=11,y1=21)  # Baukoerper 22x10, y=0 Sued, y=40 Nord
def X(x): return 40+x*S
def Y(y): return 40+(H-y)*S
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{X(W)+40}" height="{Y(0)+60}" font-family="Arial" font-size="12">',
f'<rect width="100%" height="100%" fill="#fff"/>',
f'<rect x="{X(0)}" y="{Y(H)}" width="{W*S}" height="{H*S}" fill="#eef5e6" stroke="#000" stroke-width="2"/>',
# Abstandsflaeche 5m
f'<rect x="{X(5)}" y="{Y(H-5)}" width="{(W-10)*S}" height="{(H-10)*S}" fill="none" stroke="#c00" stroke-dasharray="6 4"/>',
# Strasse Nord
f'<rect x="{X(0)}" y="{Y(H)-30}" width="{W*S}" height="26" fill="#bbb"/><text x="{X(20)}" y="{Y(H)-12}">Erschliessungsstrasse (Annahme)</text>',
# Zufahrt
f'<rect x="{X(40)}" y="{Y(H)}" width="{4*S}" height="{(H-10)*S}" fill="#999"/>',
# Fahrgasse + Stellplaetze
f'<rect x="{X(24)}" y="{Y(H-9)}" width="{20*S}" height="{5.5*S}" fill="#999"/>',
]
for i in range(10):
    x=14+i*2.5
    svg.append(f'<rect x="{X(x)}" y="{Y(30.5)}" width="{2.5*S}" height="{5*S}" fill="#ddd" stroke="#555"/>')
svg.append(f'<text x="{X(14)}" y="{Y(25)+4}">10 Stellplaetze (2 je Wohnung)</text>')
# Baukoerper
svg.append(f'<rect x="{X(b["x0"])}" y="{Y(b["y1"])}" width="{22*S}" height="{10*S}" fill="#f4d9a8" stroke="#000" stroke-width="3"/>')
svg.append(f'<text x="{X(17)}" y="{Y(16)}" font-weight="bold">Wohnhaus 22 x 10 m (EG, 1.OG, Penthouse)</text>')
# Terrasse Sued
svg.append(f'<rect x="{X(14)}" y="{Y(11)}" width="{22*S}" height="{2*S}" fill="#c9a" opacity=".5"/><text x="{X(20)}" y="{Y(10)+4}">Balkone/Terrassen Sued</text>')
svg.append(f'<text x="{X(20)}" y="{Y(4)}" fill="#272">Garten Sued</text>')
# Nordpfeil
svg.append(f'<text x="{X(W)-10}" y="{Y(H)+20}" font-weight="bold">N ↑</text>')
svg.append(f'<text x="{X(0)}" y="{Y(0)+30}">Grundstueck 50 x 40 m = 2000 m2 · rot gestrichelt: 5 m Abstand (Annahme) · Massstab 1:{int(1000/S*1)}0</text></svg>')
open('lageplan_variante1.svg','w').write('\n'.join(svg))
geo=dict(grundstueck=dict(breite=50,tiefe=40,sued=0),baukoerper=b,geschosse=3,
 hoehen=dict(EG=3.0,OG1=3.0,PH=3.0,attika=0.5),wand_aussen=0.38,decke=0.28)
json.dump(geo,open('geruest.json','w'),indent=1)
