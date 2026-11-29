import json
# ---------- Gemeinsames Geruest ----------
BW,BD=26.0,13.0          # Baukoerper EG/OG
PHS=2.2                  # Penthouse-Ruecksprung Sued (Terrasse)
bx0,by0=12.0,8.0         # Lage auf Grundstueck (x West->Ost, y Sued->Nord)
GFZ_LIMIT=0.5; PLOT=2000
bgf=dict(EG=BW*BD,OG1=BW*BD,PH=BW*(BD-PHS))
tot=sum(bgf.values()); print('BGF',bgf,tot,'GFZ',tot/PLOT)
# ---------- Raeume (lokale Koordinaten, Haus-Sued-West = 0/0) ----------
def mir(r): n,x0,y0,x1,y1=r; return (n,BW-x1,y0,BW-x0,y1)
west=[('Wohnen/Essen/Küche',0,0,7.5,7.5),('Schlafen',7.5,0,11,5),('Abstell',7.5,5,11,7.5),
      ('Flur',0,7.5,11,9),('Kind',0,9,4.5,13),('Arbeiten',4.5,9,7.5,13),('Bad',7.5,9,11,13)]
core=[('Technik/Müll',11,0,15,3.5),('Lift/Windfang',11,3.5,15,6.5),('Stiegenhaus',11,6.5,15,13)]
def apt(prefix,rooms): return [(prefix+n,)+r[1:] for r,n in [(r,r[0]) for r in rooms]]
EG=[('W1 ',)+r for r in []]
def floor(tag,a,b): 
    R=[]
    for n,*c in west: R.append((f'{a}: {n}',*c,a))
    for r in map(mir,west): R.append((f'{b}: {r[0]}',*r[1:],b))
    for n,*c in core: R.append((n,*c,'core'))
    return R
FL={'EG':floor('EG','Whg 1','Whg 2'),'OG1':floor('OG1','Whg 3','Whg 4')}
ph=[('Wohnen/Essen/Küche',15,PHS,26,9),('Flur',0,5,11,6.5),('Kind 2',0,PHS,7.5,5),('Büro/Abstell',7.5,PHS,11,5),
    ('Eltern',0,6.5,7.5,10.5),('Bad en suite',0,10.5,4,13),('Garderobe',4,10.5,7.5,13),('Kind 1',7.5,6.5,11,13),
    ('Gäste-Bad',15,9,19,13),('Arbeiten',19,9,26,13)]
phcore=[('Diele/Lift',11,PHS,15,6.5),('Stiegenhaus',11,6.5,15,13)]
FL['PH']=[(n,x0,y0,x1,y1,'Penthouse') for n,x0,y0,x1,y1 in ph]+[(n,x0,y0,x1,y1,'core') for n,x0,y0,x1,y1 in phcore]
nutz={}
for f,R in FL.items():
    for n,x0,y0,x1,y1,w in R:
        if w!='core': nutz[w]=nutz.get(w,0)+(x1-x0)*(y1-y0)
print({k:round(v,1) for k,v in nutz.items()}, 'Summe',round(sum(nutz.values()),1))
# ---------- SVG Grundriss ----------
S=30; M=60
def Gx(x): return M+x*S
def Gy(y,h): return M+(h-y)*S
cols={'core':'#e5e5e5','Whg 1':'#fff3cf','Whg 2':'#dcefff','Whg 3':'#fff3cf','Whg 4':'#dcefff','Penthouse':'#ffe0e0'}
def plan(f):
    R=FL[f]; h=BD
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Gx(BW)+M}" height="{Gy(0,h)+90}" font-family="Arial" font-size="11"><rect width="100%" height="100%" fill="#fff"/>']
    s.append(f'<text x="{M}" y="30" font-size="18" font-weight="bold">Grundriss {f} – Entwurf</text>')
    for n,x0,y0,x1,y1,w in R:
        s.append(f'<rect x="{Gx(x0)}" y="{Gy(y1,h)}" width="{(x1-x0)*S}" height="{(y1-y0)*S}" fill="{cols[w]}" stroke="#222" stroke-width="3"/>')
        a=(x1-x0)*(y1-y0)
        s.append(f'<text x="{Gx((x0+x1)/2)}" y="{Gy((y0+y1)/2,h)}" text-anchor="middle">{n.split(": ")[-1]}</text><text x="{Gx((x0+x1)/2)}" y="{Gy((y0+y1)/2,h)+13}" text-anchor="middle" fill="#555">{a:.0f} m²</text>')
    ys=0 if f!='PH' else PHS
    # Aussenwand
    s.append(f'<rect x="{Gx(0)}" y="{Gy(h,h)}" width="{BW*S}" height="{(h-ys)*S}" transform="translate(0,0)" fill="none" stroke="#000" stroke-width="9"/>' if f!='PH' else f'<rect x="{Gx(0)}" y="{Gy(h,h)}" width="{BW*S}" height="{(h-ys)*S}" fill="none" stroke="#000" stroke-width="9"/>')
    # Fenster Sued, West, Ost, Nord (an Raeumen die an der Aussenkante liegen)
    for n,x0,y0,x1,y1,w in R:
        if w=='core': continue
        if abs(y0-ys)<.01: s.append(f'<line x1="{Gx(x0+.8)}" x2="{Gx(x1-.8)}" y1="{Gy(y0,h)}" y2="{Gy(y0,h)}" stroke="#39f" stroke-width="7"/>')
        if abs(y1-h)<.01: s.append(f'<line x1="{Gx(x0+.8)}" x2="{Gx(x1-.8)}" y1="{Gy(y1,h)}" y2="{Gy(y1,h)}" stroke="#39f" stroke-width="7"/>')
        if x0==0: s.append(f'<line x1="{Gx(0)}" x2="{Gx(0)}" y1="{Gy(y0+.8,h)}" y2="{Gy(y1-.8,h)}" stroke="#39f" stroke-width="7"/>')
        if abs(x1-BW)<.01: s.append(f'<line x1="{Gx(BW)}" x2="{Gx(BW)}" y1="{Gy(y0+.8,h)}" y2="{Gy(y1-.8,h)}" stroke="#39f" stroke-width="7"/>')
    if f=='PH':
        s.append(f'<rect x="{Gx(0)}" y="{Gy(PHS,h)}" width="{BW*S}" height="{PHS*S}" fill="#cfe8c8" opacity=".7"/><text x="{Gx(13)}" y="{Gy(PHS/2,h)+4}" text-anchor="middle">Terrasse Süd (Dach 1.OG)</text>')
    s.append(f'<text x="{Gx(13)}" y="{Gy(0,h)+35}" text-anchor="middle">SÜD ↓ · Außenwand 38 cm (Annahme) · blau = Fenster</text></svg>')
    open(f'grundriss_{f}.svg','w').write('\n'.join(s))
for f in FL: plan(f)
# ---------- Lageplan v2 ----------
S2=14
def X(x): return 40+x*S2
def Y(y): return 40+(40-y)*S2
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{X(50)+40}" height="{Y(0)+60}" font-family="Arial" font-size="12"><rect width="100%" height="100%" fill="#fff"/>',
f'<rect x="{X(0)}" y="{Y(40)}" width="{50*S2}" height="{40*S2}" fill="#eef5e6" stroke="#000" stroke-width="2"/>',
f'<rect x="{X(5)}" y="{Y(35)}" width="{40*S2}" height="{30*S2}" fill="none" stroke="#c00" stroke-dasharray="6 4"/>',
f'<rect x="{X(0)}" y="{Y(40)-30}" width="{50*S2}" height="26" fill="#bbb"/><text x="{X(18)}" y="{Y(40)-12}">Erschließungsstraße (Annahme)</text>',
f'<rect x="{X(41)}" y="{Y(40)}" width="{4*S2}" height="{14*S2}" fill="#999"/>',
f'<rect x="{X(9)}" y="{Y(35)}" width="{36*S2}" height="{5.5*S2}" fill="#999"/>']
for i in range(12): s.append(f'<rect x="{X(bx0+i*2.5)}" y="{Y(29.5)}" width="{2.5*S2}" height="{5*S2}" fill="#ddd" stroke="#555"/>')
s.append(f'<text x="{X(bx0)}" y="{Y(24)+4}">12 Stellplätze</text>')
s.append(f'<rect x="{X(bx0)}" y="{Y(by0+BD)}" width="{BW*S2}" height="{BD*S2}" fill="#f4d9a8" stroke="#000" stroke-width="3"/>')
s.append(f'<rect x="{X(bx0)}" y="{Y(by0+BD)}" width="{BW*S2}" height="{(BD-PHS)*S2}" fill="#f0c0c0" stroke="#000" stroke-width="2" opacity=".6"/>' if False else '')
s.append(f'<text x="{X(bx0+2)}" y="{Y(by0+6)}" font-weight="bold">Wohnhaus 26 x 13 m (EG, 1.OG, Penthouse)</text>')
s.append(f'<text x="{X(bx0+2)}" y="{Y(by0+4.5)}">BGF gesamt {tot:.0f} m² · GFZ {tot/PLOT:.2f}</text>')
s.append(f'<text x="{X(20)}" y="{Y(3)}" fill="#272">Garten Süd</text><text x="{X(48)}" y="{Y(40)+20}" font-weight="bold">N ↑</text>')
s.append(f'<text x="{X(0)}" y="{Y(0)+30}">Grundstück 50 x 40 m = 2000 m² · rot gestrichelt: 5 m Abstand (Annahme)</text></svg>')
open('lageplan_variante2.svg','w').write('\n'.join(s))
json.dump(dict(grundstueck=[50,40],baukoerper=dict(x0=bx0,y0=by0,breite=BW,tiefe=BD),ph_ruecksprung_sued=PHS,
  bgf=bgf,bgf_summe=tot,gfz=tot/PLOT,wnf={k:round(v,1) for k,v in nutz.items()},
  hoehen=dict(EG=3.0,OG1=3.0,PH=3.0),wand_aussen=0.38,decke=0.28,stellplaetze=12),open('geruest.json','w'),indent=1)
