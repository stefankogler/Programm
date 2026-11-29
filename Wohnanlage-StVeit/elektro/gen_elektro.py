# Elektro-Grundplanung (ENTWURF). Raeume/Koordinaten aus gen2.py uebernommen (unveraendert).
import json, os
from collections import OrderedDict
os.chdir(os.path.dirname(os.path.abspath(__file__)))
BW,BD,PHS=26.0,13.0,2.2
bx0,by0=12.0,8.0
def mir(r): n,x0,y0,x1,y1=r; return (n,BW-x1,y0,BW-x0,y1)
west=[('Wohnen/Essen/Küche',0,0,7.5,7.5),('Schlafen',7.5,0,11,5.5),('Bad',7.5,5.5,11,8.5),
      ('Flur',7.5,8.5,11,13),('Kind',0,7.5,4.5,13),('Abstell',4.5,7.5,7.5,9.5),('Arbeiten',4.5,9.5,7.5,13)]
core=[('Technik/Müll',11,0,15,3.5),('Lift/Windfang',11,3.5,15,6.5),('Stiegenhaus',11,6.5,15,13)]
ph=[('Wohnen/Essen/Küche',15,PHS,26,9),('Eltern',0,PHS,6.5,8.5),('Ankleide',6.5,5.5,11,8.5),
    ('Bad en suite',6.5,8.5,11,13),('Kind 1',0,8.5,6.5,13),('Kind 2',6.5,PHS,11,5.5),
    ('Gäste-Bad',15,9,19,13),('Arbeiten',19,9,26,13)]
FL={}
def fl(a,b):
    R=[]
    for n,*c in west: R.append((n,*c,a))
    for r in map(mir,west): R.append((r[0],*r[1:],b))
    for n,*c in core: R.append((n,*c,'Kern'))
    return R
FL['EG']=fl('Whg 1','Whg 2'); FL['OG1']=fl('Whg 3','Whg 4')
FL['PH']=[(n,x0,y0,x1,y1,'Penthouse') for n,x0,y0,x1,y1 in ph]+[(n,x0,max(y0,PHS),x1,y1,'Kern') for n,x0,y0,x1,y1 in core]

# ---- Symbolkatalog: kind -> (Name, Farbe, Form, Label)
SYM=OrderedDict([
 ('L',('Lichtauslass (Decke/Wand)','#d98e00','circ','')),
 ('S',('Schalter / Taster','#1f5fbf','rect','S')),
 ('ST',('Steckdose (Schuko, 1-fach/2-fach je Stelle)','#2a8a3a','circ','')),
 ('H',('Herdanschluss (Kraft 3~)','#c0392b','sq','H')),
 ('SP',('Geschirrspüler-Anschluss','#c0392b','sq','GSP')),
 ('WM',('Waschmaschinen-Anschluss','#c0392b','sq','WM')),
 ('TR',('Trockner-Anschluss','#c0392b','sq','TR')),
 ('D',('Datendose (Cat.-Verkabelung)','#0e8a8a','tri','D')),
 ('TV',('TV/SAT-Dose','#0e8a8a','tri','TV')),
 ('GS',('Gegensprechstelle innen mit Türöffner','#7b3fa0','sq','GS')),
 ('K',('Wohnungsklingel (Taster Stiegenhaus)','#7b3fa0','circ','K')),
 ('GA',('Außensprechstelle / Klingeltableau Haustür','#7b3fa0','sq','GA')),
 ('RM',('Rauchmelder','#d01010','circ','R')),
 ('LF',('Ventilator-/Lüfteranschluss','#3a7ca5','sq','LF')),
 ('BM',('Bewegungsmelder (Stiegenhaus/Windfang)','#c2185b','circ','BM')),
 ('UV',('Wohnungsverteiler (UV)','#111','rect','UV')),
 ('ZV',('Zähler-/Hauptverteiler','#111','rect','ZV')),
 ('HAK',('Hausanschlusskasten (Annahme)','#111','sq','HAK')),
 ('SL',('Steigleitung im Schacht (Annahme: Technik Westecke)','#111','sq','SL')),
 ('LI',('Lift-Anschluss (Steuerung/Schachtkopf bzw. -grube)','#5d6d7e','sq','LI')),
 ('AL',('Außenleuchte','#d98e00','circ','A')),
 ('AS',('Außensteckdose (Terrasse/Garten)','#2a8a3a','circ','A')),
])
def W(*items):  # items: (kind,x,y)
    return list(items)
# ---- Westwohnung (Whg 1/3), Koordinaten lokal (x,y); Ostwohnung gespiegelt ----
WEST={
'Wohnen/Essen/Küche':[('L',3.8,1.8),('L',3.8,4.3),('L',4.5,6.3),('S',7.2,6.9),('S',7.2,4.6),('S',0.35,6.9),
  ('ST',0.4,1.2),('ST',0.4,3.6),('ST',2.5,0.4),('ST',5.5,0.4),('ST',7.1,3.2),
  ('ST',2.9,7.2),('ST',3.7,7.2),('ST',2.1,7.2),('ST',6.9,7.2),('ST',7.1,1.4),
  ('H',5.9,7.2),('SP',4.9,7.2),('TV',0.4,2.4),('D',0.4,3.0)],
'Schlafen':[('L',9.2,2.8),('S',7.7,5.2),('S',10.7,5.2),('ST',7.7,0.8),('ST',7.7,3.5),('ST',10.7,0.8),
  ('ST',10.7,3.5),('ST',9.0,0.3),('ST',10.7,2.2),('TV',9.2,5.1),('RM',9.9,4.0)],
'Bad':[('L',9.2,6.2),('L',8.0,7.9),('S',9.4,8.3),('ST',7.7,7.0),('ST',10.7,7.0),('LF',10.4,6.0)],
'Flur':[('L',9.2,9.8),('L',9.2,12.0),('S',7.9,9.0),('S',10.7,11.4),('GS',10.7,9.6),('UV',10.45,12.5),
  ('RM',9.2,10.9),('ST',7.7,11.6),('D',7.7,12.5)],
'Kind':[('L',2.2,10.2),('S',4.3,7.9),('ST',0.4,8.5),('ST',0.4,11.5),('ST',2.0,12.8),('ST',4.2,10.0),
  ('ST',4.2,12.0),('D',0.4,9.5),('TV',0.4,10.3),('RM',3.2,9.2)],
'Abstell':[('L',6.0,8.5),('S',7.3,8.1),('WM',4.85,7.95),('TR',4.85,9.05),('ST',7.2,9.2)],
'Arbeiten':[('L',6.0,11.3),('S',7.3,9.9),('ST',4.7,10.0),('ST',4.7,12.6),('ST',7.2,12.6),('ST',6.0,12.8),
  ('D',4.7,11.0),('D',4.7,11.8)],
}
PHI={
'Wohnen/Essen/Küche':[('L',17.5,6.2),('L',22.0,6.2),('L',20.0,3.8),('L',24.5,3.9),('L',17.5,3.8),
  ('S',15.3,8.6),('S',25.7,8.6),('S',15.3,2.7),('S',25.7,3.0),
  ('ST',15.3,7.6),('ST',16.5,8.8),('ST',19.0,8.8),('ST',22.0,8.8),('ST',25.7,6.5),('ST',25.7,4.5),
  ('ST',16.5,2.4),('ST',22.0,2.4),('ST',18.5,5.0),
  ('ST',17.5,8.8),('ST',20.5,8.8),('ST',23.5,8.8),('ST',24.8,8.8),
  ('H',21.2,8.8),('SP',22.9,8.8),('TV',25.7,5.5),('TV',25.7,7.5),('D',24.6,2.4),('D',20.0,2.4),
  ('GS',15.3,4.2),('UV',15.45,6.0),('RM',20.5,5.2)],
'Eltern':[('L',3.2,5.2),('L',1.0,5.2),('S',6.2,8.1),('S',0.4,2.7),('ST',0.4,4.0),('ST',0.4,6.5),('ST',2.5,2.4),
  ('ST',4.5,2.4),('ST',6.2,4.0),('ST',6.2,6.5),('ST',3.2,8.2),('ST',1.5,8.2),('TV',6.2,5.2),('D',6.2,5.9),('RM',3.2,6.6)],
'Ankleide':[('L',8.7,7.0),('S',6.8,8.2),('ST',10.7,6.0),('ST',10.7,8.0)],
'Bad en suite':[('L',8.7,10.2),('L',7.5,12.6),('L',9.8,12.6),('S',6.8,8.9),('S',10.7,9.2),('ST',7.0,12.8),('ST',9.2,12.8),
  ('ST',10.7,11.0),('LF',10.4,10.0)],
'Kind 1':[('L',3.2,10.8),('S',6.2,8.9),('ST',0.4,9.6),('ST',0.4,12.0),('ST',2.5,12.8),('ST',4.8,12.8),
  ('ST',6.2,11.0),('ST',3.0,8.7),('D',0.4,10.8),('TV',0.4,11.4),('RM',4.2,9.8)],
'Kind 2':[('L',8.7,3.8),('S',10.7,5.2),('ST',6.7,3.0),('ST',6.7,4.8),('ST',10.7,2.8),('ST',8.0,5.2),
  ('ST',9.6,2.4),('D',6.7,4.0),('TV',6.7,3.6),('RM',9.7,4.6)],
'Gäste-Bad':[('L',17.0,11.0),('L',16.0,12.6),('S',15.3,9.4),('ST',15.3,11.0),('ST',18.7,11.0),('LF',18.4,12.4),
  ('WM',18.6,9.4),('TR',18.6,10.1)],
'Arbeiten':[('L',21.0,11.0),('L',24.0,11.0),('S',19.3,9.4),('S',25.7,9.4),('ST',19.3,10.4),('ST',19.3,12.5),
  ('ST',22.0,12.8),('ST',24.0,12.8),('ST',25.7,10.8),('ST',25.7,12.4),('D',20.5,12.8),('D',22.8,12.8),('D',25.0,12.8)],
'Terrasse Süd':[('AL',4.0,0.9),('AL',22.0,0.9),('AS',13.0,0.9)],
}
SCH=(11.55,2.95)  # Schacht
CORE={
'EG':{'Technik/Müll':[('HAK',12.6,0.35),('ZV',14.45,1.7),('SL',11.6,3.0),('L',12.8,1.8),('S',11.3,3.3),('ST',11.4,0.8),('ST',12.8,3.3)],
 'Lift/Windfang':[('L',12.5,5.0),('L',13.5,5.0),('BM',13.0,4.2),('LI',14.4,6.2),('ST',11.3,4.0)],
 'Stiegenhaus':[('L',12.2,8.2),('L',13.8,10.0),('L',12.2,11.8),('BM',12.2,7.2),('BM',13.8,12.2),('RM',13.0,9.0),
   ('GA',13.0,13.35),('AL',14.4,13.35)]},
'OG1':{'Technik/Müll':[('L',12.8,1.8),('S',11.3,3.3),('SL',11.6,3.0)],
 'Lift/Windfang':[('L',13.0,5.0),('BM',13.0,4.2)],
 'Stiegenhaus':[('L',12.2,8.2),('L',13.8,10.0),('L',12.2,11.8),('BM',12.2,7.2),('BM',13.8,12.2),('RM',13.0,9.0)]},
'PH':{'Technik/Müll':[('L',13.0,2.9),('SL',11.6,3.0)],
 'Lift/Windfang':[('L',13.0,5.0),('BM',13.0,4.2),('LI',14.4,6.2)],
 'Stiegenhaus':[('L',12.2,8.2),('L',13.8,10.0),('L',12.2,11.8),('BM',12.2,7.2),('BM',13.8,12.2),('RM',13.0,9.0)]},
}
def room_of(f,x,y):
    for n,x0,y0,x1,y1,w in FL[f]:
        if x0-1e-6<=x<=x1+1e-6 and y0-1e-6<=y<=y1+1e-6: return n,w
    return None,None
def build(f):
    """returns list of (kind,x,y,roomname,owner)"""
    out=[]
    if f=='PH':
        for rn,its in PHI.items():
            for k,x,y in its:
                out.append((k,x,y,rn,'Penthouse'))
    else:
        a,b=('Whg 1','Whg 2') if f=='EG' else ('Whg 3','Whg 4')
        for rn,its in WEST.items():
            for k,x,y in its:
                out.append((k,x,y,rn,a)); out.append((k,BW-x,y,rn,b))
    for rn,its in CORE[f].items():
        for k,x,y in its: out.append((k,x,y,rn,'Kern'))
    return out
ITEMS={f:build(f) for f in FL}
# Kontrolle: jedes Symbol liegt (ausser Aussen-/Klingelsymbole) im Raum
chk_ok=('GA','AL','AS','K')
for f,L in ITEMS.items():
    for k,x,y,rn,ow in L:
        if k in chk_ok: continue
        ok=any(n==rn and x0-1e-6<=x<=x1+1e-6 and y0-1e-6<=y<=y1+1e-6 for n,x0,y0,x1,y1,w in FL[f])
        assert ok,(f,k,x,y,rn,ow)
# Klingel je Whg-Eingang (EG/OG: aussen im Stiegenhaus an Tuer x=11 bzw. 15)
for f in ('EG','OG1'):
    a,b=('Whg 1','Whg 2') if f=='EG' else ('Whg 3','Whg 4')
    ITEMS[f]+= [('K',11.35,10.0,'Flur(Eingang)',a),('K',BW-11.35,10.0,'Flur(Eingang)',b)]
ITEMS['PH']+=[('K',14.7,4.6,'Wohnen/Essen/Küche(Eingang)','Penthouse')]
# AL/AS Terrasse im PH liegen im Terrassenstreifen y<2.2 (Raumname Terrasse Süd)
# EG: Garten Aussen je Whg
for ow,xs in (('Whg 1',3.0),('Whg 2',BW-3.0)):
    ITEMS['EG']+=[('AL',xs,-0.55,'Garten Süd (Aussen)',ow),('AS',xs+(1.2 if ow=='Whg 1' else -1.2),-0.55,'Garten Süd (Aussen)',ow)]

# ---------------- SVG ----------------
S=30; M=60; H=BD
def Gx(x): return M+x*S
def Gy(y): return M+(H-y)*S
OWNC={'Whg 1':'#fff3cf','Whg 2':'#dcefff','Whg 3':'#fff3cf','Whg 4':'#dcefff','Penthouse':'#ffe0e0','Kern':'#e5e5e5'}
def sym(k,x,y,leg=False):
    n,c,shape,lab=SYM[k]; cx,cy=Gx(x),Gy(y); s=''
    if shape=='circ':
        if k=='L':
            s=f'<circle cx="{cx}" cy="{cy}" r="6" fill="#fff" stroke="{c}" stroke-width="2"/><path d="M{cx-4},{cy-4}L{cx+4},{cy+4}M{cx-4},{cy+4}L{cx+4},{cy-4}" stroke="{c}" stroke-width="1.5"/>'
        elif k=='ST':
            s=f'<circle cx="{cx}" cy="{cy}" r="5" fill="{c}" stroke="#fff" stroke-width="1"/><path d="M{cx-2},{cy-2}v4M{cx+2},{cy-2}v4" stroke="#fff" stroke-width="1.2"/>'
        else:
            s=f'<circle cx="{cx}" cy="{cy}" r="7" fill="{c}" stroke="#fff" stroke-width="1"/><text x="{cx}" y="{cy+3}" text-anchor="middle" fill="#fff" font-size="8" font-weight="bold">{lab}</text>'
    elif shape in('sq','rect'):
        w,h=(16,16) if shape=='sq' else (14,14)
        if k in('UV','ZV'): w,h=(22,14) if (k=='UV' or leg) else (20,46)
        if k=='HAK': w,h=26,13
        s=f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" fill="{c if k not in ("S",) else "#fff"}" stroke="{c}" stroke-width="2"/>'
        col='#fff' if k!='S' else c
        fs=7 if len(lab)>2 else 8
        if k=='ZV' and not leg: s+=f'<text x="{cx}" y="{cy+3}" text-anchor="middle" fill="{col}" font-size="9" font-weight="bold" transform="rotate(-90 {cx} {cy})">ZV/HV</text>'
        else: s+=f'<text x="{cx}" y="{cy+3}" text-anchor="middle" fill="{col}" font-size="{fs}" font-weight="bold">{lab}</text>'
    elif shape=='tri':
        s=f'<path d="M{cx},{cy-7}L{cx+7},{cy+6}L{cx-7},{cy+6}Z" fill="{c}" stroke="#fff" stroke-width="1"/><text x="{cx}" y="{cy+5}" text-anchor="middle" fill="#fff" font-size="6.5" font-weight="bold">{lab}</text>'
    return s
def count(f):
    d=OrderedDict()
    for k,x,y,rn,ow in ITEMS[f]: d[k]=d.get(k,0)+1
    return d
def plan(f):
    R=FL[f]; ys=PHS if f=='PH' else 0
    legend_rows=[k for k in SYM if k in count(f)]
    extra=[]
    pw=Gx(BW)+M
    top=Gy(0)+50
    leg_h=30+((len(legend_rows)+1)//2)*22+120
    inset_h=360 if f=='EG' else 0
    Hh=top+max(leg_h,inset_h)+40
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw}" height="{Hh}" font-family="Arial" font-size="11"><rect width="100%" height="100%" fill="#fff"/>']
    s.append(f'<text x="{M}" y="28" font-size="18" font-weight="bold">Elektro-Grundplanung {f} – ENTWURF (vom Elektroplaner/Elektriker zu prüfen)</text>')
    s.append(f'<text x="{M}" y="46" fill="#a00" font-size="11">Symbolpositionen indikativ; Türen/Küchenzeilen im freigegebenen Grundriss nicht dargestellt (Annahmen), Normbezug ÖVE/ÖNORM E 8015-1 / E 8001 zu prüfen.</text>')
    for n,x0,y0,x1,y1,w in R:
        s.append(f'<rect x="{Gx(x0)}" y="{Gy(y1)}" width="{(x1-x0)*S}" height="{(y1-y0)*S}" fill="#f4f4f4" stroke="#aaa" stroke-width="1.5"/>')
        s.append(f'<text x="{Gx((x0+x1)/2)}" y="{Gy((y0+y1)/2)+4}" text-anchor="middle" fill="#bbb" font-size="12">{n}</text>')
    s.append(f'<rect x="{Gx(0)}" y="{Gy(H)}" width="{BW*S}" height="{(H-ys)*S}" fill="none" stroke="#888" stroke-width="6"/>')
    if f=='PH':
        s.append(f'<rect x="{Gx(0)}" y="{Gy(PHS)}" width="{BW*S}" height="{PHS*S}" fill="#e6f1e2" opacity=".8"/><text x="{Gx(13)}" y="{Gy(PHS/2)+4}" text-anchor="middle" fill="#9a9" font-size="12">Terrasse Süd (Dach 1.OG)</text>')
    if f=='EG':
        s.append(f'<rect x="{Gx(0)}" y="{Gy(0)}" width="{BW*S}" height="26" fill="#eef5e6" opacity=".8"/><text x="{Gx(13)}" y="{Gy(0)+20}" text-anchor="middle" fill="#9a9" font-size="12">Garten Süd</text>')
    # Zuleitung Steigleitung -> UV (strichliert)
    SC=SCH
    def poly(pts,col='#111',dash='6 4',w=2):
        return '<polyline points="'+' '.join(f'{Gx(x)},{Gy(y)}' for x,y in pts)+f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
    if f in('EG','OG1'):
        s.append(poly([SC,(13.0,3.0),(13.0,12.5),(10.45,12.5)]))
        s.append(poly([(13.0,12.5),(BW-10.45,12.5)]))
    else:
        s.append(poly([SC,(13.0,3.0),(13.0,6.0),(15.45,6.0)]))
    if f=='EG':
        s.append(poly([(14.45,1.7),(13.0,1.7),(13.0,3.0)],'#111','2 0',2))  # ZV -> Schacht
    # Symbole
    for k,x,y,rn,ow in ITEMS[f]: s.append(sym(k,x,y))
    s.append(f'<text x="{Gx(13)}" y="{Gy(0)+42}" text-anchor="middle" font-size="10" fill="#555">SÜD ↓ · schwarz strichliert = Zuleitung/Kabeltrasse ab Steigleitung (Annahme) · Raumumrisse grau</text>')
    # Legende
    lx=M; ly=top+16
    s.append(f'<text x="{lx}" y="{ly}" font-size="14" font-weight="bold">Legende (mit Anzahl in diesem Plan)</text>')
    cnt=count(f)
    for i,k in enumerate(legend_rows):
        col=i%2; row=i//2
        x=lx+col*215; y=ly+24+row*22
        s.append(sym_legend(k,x+10,y-4))
        s.append(f'<text x="{x+26}" y="{y}" font-size="10">{SYM[k][0].split(" (")[0]}: <tspan font-weight="bold">{cnt[k]}</tspan></text>')
    yb=ly+24+((len(legend_rows)+1)//2)*22+10
    notes=['Steckdosen: je Stelle gezählt (1-/2-fach siehe elektro.md); FI-/Leitungsschutz je Kreis zu prüfen.',
           'Steigleitung (SL) im Schacht Technik/Müll-Westecke (Annahme); Zähler in EG-Technik.',
           'Alle Mengen indikativ, Entwurf – keine Ausführungsplanung.']
    for i,t in enumerate(notes): s.append(f'<text x="{lx}" y="{yb+i*15}" font-size="10" fill="#444">{t}</text>')
    if f=='EG': s+=inset(Gx(0)+450,top+4)
    s.append('</svg>')
    open(f'elektro_{f}.svg','w').write('\n'.join(s))
def sym_legend(k,x,y):
    # Symbol an Position (x,y) in Pixel: Hilfsumrechnung ueber lokale Koordinaten
    return sym(k,(x-M)/S,H-(y-M)/S,True)
def inset(ox,oy):
    k=6.2  # px/m
    def X(x): return ox+x*k
    def Y(y): return oy+20+(40-y)*k
    s=[f'<text x="{ox}" y="{oy+10}" font-size="14" font-weight="bold">Lageplan-Hinweis (schematisch, nicht maßstäblich)</text>']
    s.append(f'<rect x="{X(0)}" y="{Y(40)}" width="{50*k}" height="{40*k}" fill="#eef5e6" stroke="#000"/>')
    s.append(f'<rect x="{X(0)}" y="{Y(40)}" width="{50*k}" height="{4*k}" fill="#bbb"/><text x="{X(25)}" y="{Y(40)+14}" font-size="9" text-anchor="middle">Straße (Annahme, Netzanschluss Kärnten Netz)</text>')
    s.append(f'<rect x="{X(41)}" y="{Y(40)}" width="{4*k}" height="{14*k}" fill="#999"/><rect x="{X(9)}" y="{Y(35)}" width="{36*k}" height="{5.5*k}" fill="#999"/>')
    for i in range(12):
        s.append(f'<rect x="{X(bx0+i*2.5)}" y="{Y(29.5)}" width="{2.5*k}" height="{5*k}" fill="#ddd" stroke="#555"/><text x="{X(bx0+i*2.5+1.25)}" y="{Y(27)+3}" text-anchor="middle" font-size="7">{i+1}</text>')
    s.append(f'<rect x="{X(bx0)}" y="{Y(by0+BD)}" width="{BW*k}" height="{BD*k}" fill="#f4d9a8" stroke="#000" stroke-width="2"/><text x="{X(bx0+13)}" y="{Y(by0+6)}" text-anchor="middle" font-size="10">Wohnhaus</text>')
    def pl(pts,col,dash,w=2):
        return '<polyline points="'+' '.join(f'{X(x)},{Y(y)}' for x,y in pts)+f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
    # Hausanschluss (Annahme): Strasse -> HAK Technik Suedseite, gemeinsame Kuenette West
    s.append(pl([(9,36),(9,by0-0.8),(13,by0-0.8),(13,by0)],'#111','0'))
    # Leerverrohrung E-Ladung: Abzweig auf y=23.5 entlang Stellplaetze
    s.append(pl([(9,23.5),(43,23.5)],'#2a8a3a','5 3',3))
    for i in range(12): s.append(pl([(bx0+i*2.5+1.25,23.5),(bx0+i*2.5+1.25,24.5)],'#2a8a3a','0',1.5))
    for x in (10,24,41): s.append(f'<circle cx="{X(x)}" cy="{Y(23)}" r="4" fill="#d98e00"/>')
    s.append(f'<circle cx="{X(13)}" cy="{Y(21.5)}" r="4" fill="#d98e00"/>')
    s.append(f'<rect x="{X(12.3)}" y="{Y(by0)-2}" width="{1.4*k}" height="6" fill="#111"/><text x="{X(14.3)}" y="{Y(by0)+14}" font-size="9">HAK/Zähler (Technik EG)</text>')
    ly=Y(0)+22
    items=[('#111','0','Hausanschlusskabel (Annahme, Trasse zu klären)',2),('#2a8a3a','5 3','Leerverrohrung E-Ladung 12 Stellplätze (nur Leerrohr, keine Wallboxen)',3)]
    for i,(c,d,t,w) in enumerate(items):
        s.append(f'<line x1="{ox}" x2="{ox+30}" y1="{ly+i*16}" y2="{ly+i*16}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d}"/><text x="{ox+36}" y="{ly+i*16+4}" font-size="10">{t}</text>')
    s.append(f'<circle cx="{ox+15}" cy="{ly+32}" r="4" fill="#d98e00"/><text x="{ox+36}" y="{ly+36}" font-size="10">Außenleuchte Mast/Wand (4 Stk., Position/Anzahl Annahme)</text>')
    return s
for f in FL: plan(f)

# ---------------- JSON ----------------
def per_room(f):
    rooms=OrderedDict()
    for k,x,y,rn,ow in ITEMS[f]:
        key=f'{ow}: {rn}'
        rooms.setdefault(key,OrderedDict())
        rooms[key][k]=rooms[key].get(k,0)+1
    return rooms
res=OrderedDict()
res['status']='ENTWURF - nicht ausfuehrungsreif, vom Elektroplaner/Elektriker zu pruefen'
res['symbole']={k:v[0] for k,v in SYM.items()}
res['geschosse']=OrderedDict((f,per_room(f)) for f in FL)
perwhg=OrderedDict(); tot=OrderedDict()
for f in FL:
    for k,x,y,rn,ow in ITEMS[f]:
        perwhg.setdefault(ow,OrderedDict()); perwhg[ow][k]=perwhg[ow].get(k,0)+1
        tot[k]=tot.get(k,0)+1
res['je_wohnung_bzw_kern']=perwhg
res['gesamt']=tot
res['lageplan']={'ladeinfrastruktur_leerrohr_stellplaetze':12,'aussenleuchten_masten_annahme':4,'hausanschluss':'Annahme'}
json.dump(res,open('elektro.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(perwhg,ensure_ascii=False)); print(json.dumps(tot,ensure_ascii=False))
