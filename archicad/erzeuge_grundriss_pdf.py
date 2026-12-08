import math, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Arc, Rectangle
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
S=1.64; OFF=868            # px(200dpi) -> cm
def c(p): return (p[0]/S, -p[1]/S)
def B(x0,y0,x1,y1,bot=False):
    o=OFF if bot else 0
    return [(x0,y0+o),(x1,y0+o),(x1,y1+o),(x0,y1+o)]
def PB(pts): return [(x,y+OFF) for x,y in pts]
R={}
R['Zimmer 1']      =dict(p=B(190,180,700,952),a=14.95,h=300,n=[B(350,75,532,180)],win=[(350,75,532,75)])
R['Wohnen']        =dict(p=[(749,180),(1453,172),(1453,952),(1148,952),(1148,745),(749,745)],a=18.71,h=300,
                         n=[B(749,80,927,180),B(1126,75,1308,172)],win=[(749,80,927,80),(1126,75,1308,75)])
R['Küche']         =dict(p=B(749,760,1130,952),a=2.82,h=260,n=[],win=[])
R['Durchgang']     =dict(p=B(957,83,1120,180,True),a=None,h=None,n=[],win=[])
R['Zimmer 2']      =dict(p=B(188,182,561,693,True),a=7.13,h=260,n=[],win=[])
R['Zimmer 3']      =dict(p=PB([(611,158),(858,158),(858,445),(935,445),(935,690),(575,690),(575,545),(560,545),(560,520),(590,520),(590,490),(611,490)]),
                         a=3.96,h=260,n=[B(604,690,905,725,True)],win=[(604,725+OFF,905,725+OFF)])
R['Vorraum']       =dict(p=PB([(905,180),(1132,180),(1132,690),(951,690),(951,420),(905,420)]),a=3.81,h=260,n=[],win=[])
R['WC']            =dict(p=B(1148,180,1307,425,True),a=1.44,h=269,n=[],win=[])
R['Bad']           =dict(p=PB([(1148,450),(1307,450),(1307,630),(1275,630),(1275,690),(1148,690)]),a=1.40,h=269,n=[],win=[])
R['Zimmer 4']      =dict(p=PB([(1333,178),(1520,158),(1650,320),(1333,312)]),a=1.95,h=269,n=[],win=[])
R['Zimmer 5']      =dict(p=B(1390,330,1743,920,True),a=7.74,h=300,n=[],win=[])
for k,v in R.items():
    v['g']=Polygon([c(p) for p in v['p']]).union(unary_union([Polygon([c(p) for p in n]) for n in v['n']]) if v['n'] else Polygon())
fills={'Zimmer 1':'#eef1f4','Wohnen':'#f3efe6','Küche':'#f3efe6','Durchgang':'#fafafa','Zimmer 2':'#eef1f4','Zimmer 3':'#eef1f4',
       'Vorraum':'#fafafa','WC':'#e6eef2','Bad':'#e6eef2','Zimmer 4':'#eef1f4','Zimmer 5':'#eef1f4'}
walls=unary_union([v['g'] for v in R.values()]).buffer(14,join_style=2).buffer(-0.01)
# Oeffnungen / Tueren (px, y roh) : (x0,y0,x1,y1) Wandausschnitt, Drehpunkt, Blattende
doors=[ # hinge, leaf end, opening rect (px)
 ((775,752),(925,752),(775,738,925,770)),           # Wohnen <-> Küche
 ((1140,230),(1140,345),(1128,230,1152,345)),       # Vorraum -> WC
 ((1140,1388-OFF+OFF-868+520+868-868) ,(1140,635),(1128,520,1152,635)),
]
# einfacher: Türen explizit in cm-Koordinaten
def door(hx,hy,wx,wy,swing_dir,w=80):
    pass
fig=plt.figure(figsize=(11.69,16.54))
AXW,AXH=1050/50/2.54,1105/50/2.54
ax=fig.add_axes([1.6/11.69,5.9/16.54,AXW/11.69*1.0,AXH/16.54]); ax.axis('off')
ax.set_xlim(50,1100); ax.set_ylim(-1110,-5)
def poly(g,**kw):
    gs=[g] if g.geom_type=='Polygon' else list(g.geoms)
    for q in gs:
        ax.add_patch(MPoly(list(q.exterior.coords),closed=True,**kw))
        for i in q.interiors: ax.add_patch(MPoly(list(i.coords),closed=True,fc='white',ec='none',zorder=kw.get('zorder',1)+0.1))
poly(walls,fc='#2b2f33',ec='none',zorder=1)
for k,v in R.items(): poly(v['g'],fc=fills[k],ec='none',zorder=2)
# Durchgang offen: Wand zwischen Küche/Durchgang wegnehmen
op=lambda x0,y0,x1,y1:ax.add_patch(Rectangle((x0/S,-y1/S),(x1-x0)/S,(y1-y0)/S,fc='#fafafa',ec='none',zorder=3))
op(975,944,1105,964)
def door(x,y,orient,w=80,sw=1):
    """x,y in cm (Wandmitte). orient 'v' = Tür in senkrechter Wand, 'h' = in waagrechter Wand."""
    if orient=='v':
        ax.add_patch(Rectangle((x-12,y-w/2),24,w,fc='#fafafa',ec='none',zorder=3))
        h=(x,y+w/2); l=(x+sw*w,y+w/2); cl=(x,y-w/2)
    else:
        ax.add_patch(Rectangle((x-w/2,y-12),w,24,fc='#fafafa',ec='none',zorder=3))
        h=(x-w/2,y); l=(x-w/2,y+sw*w); cl=(x+w/2,y)
    ax.plot([h[0],l[0]],[h[1],l[1]],color='#444',lw=1.3,zorder=5)
    a1=math.degrees(math.atan2(l[1]-h[1],l[0]-h[0])); a2=math.degrees(math.atan2(cl[1]-h[1],cl[0]-h[0]))
    if (a2-a1)%360>180: a1,a2=a2,a1
    ax.add_patch(Arc(h,2*w,2*w,theta1=a1,theta2=a1+((a2-a1)%360),color='#888',lw=0.7,zorder=5))
op(975,944,1105,964)
door(518,-458.5,'h',80,-1)      # Wohnen -> Küche
door(695,-689,'v',70,1)         # Vorraum -> WC
door(695,-878,'v',70,1)         # Vorraum -> Bad
door(357,-762,'v',80,-1)        # Zimmer 3 -> Zimmer 2
door(575,-854,'v',80,-1)        # Vorraum -> Zimmer 3
# Fenster
for k,v in R.items():
    for (x0,y0,x1,y1) in v['win']:
        ax.add_patch(Rectangle((x0/S,-y0/S-3),(x1-x0)/S if x1!=x0 else 3,6,fc='white',ec='#2b2f33',lw=0.6,zorder=4))
        ax.plot([x0/S,x1/S],[-y0/S,-y0/S],color='#4a90b8',lw=2.2,zorder=5)
# Raumlabels
for k,v in R.items():
    g=v['g']; p=g.representative_point(); x,y=p.x,p.y
    if k=='Durchgang': ax.text(x,y,k,ha='center',va='center',fontsize=7,color='#777',zorder=6); continue
    sm=v['a']<4.5
    ax.text(x,y+(10 if not sm else 6),k,ha='center',va='center',fontsize=7.5 if sm else 10,weight='bold',color='#1c1f23',zorder=6)
    ax.text(x,y-(12 if not sm else 9),f"{v['a']:.2f} m²",ha='center',va='center',fontsize=6 if sm else 8,color='#555',zorder=6)
# Bemaßung
def dim(p,q,off,txt,rot=0):
    (x0,y0),(x1,y1)=p,q
    dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
    a=(x0+nx*off,y0+ny*off); b=(x1+nx*off,y1+ny*off)
    ax.plot([x0+nx*(off*.3),a[0]+nx*6*(1 if off>0 else -1)],[y0+ny*(off*.3),a[1]+ny*6*(1 if off>0 else -1)],color='#777',lw=.5,zorder=7)
    ax.plot([x1+nx*(off*.3),b[0]+nx*6*(1 if off>0 else -1)],[y1+ny*(off*.3),b[1]+ny*6*(1 if off>0 else -1)],color='#777',lw=.5,zorder=7)
    ax.plot([a[0],b[0]],[a[1],b[1]],color='#333',lw=.7,zorder=7)
    for t in (a,b): ax.plot(*t,marker='|',ms=5,color='#333',zorder=7)
    ax.text((a[0]+b[0])/2,(a[1]+b[1])/2,txt,fontsize=6.5,ha='center',va='bottom' if rot==0 else 'center',rotation=rot,
            bbox=dict(fc='white',ec='none',pad=0.8),zorder=8,color='#333')
dim(c((190,952)),c((700,952)),-40,'314')           # Zimmer 1 Breite (über Wand)
dim(c((190,180)),c((190,952)),-45,'476',90)
dim(c((749,180)),c((1453,172)),95,'427')
dim(c((188,1050)),c((561,1050)),-0,'230') if False else None
dim(c((561,1561)),c((188,1561)),42,'230')
dim(c((188,1050)),c((188,1561)),-45,'310',90)
dim(c((1390,1198)),c((1743,1198)),0,'215') if False else None
# Maßstabsbalken
ax.plot([120,220],[-1085]*2,color='k',lw=2); ax.text(170,-1075,'1 m',ha='center',fontsize=7)
# Nordpfeil entfällt (keine Angabe im Plan)
# Titelblock
fig.text(1.6/11.69,15.55/16.54,'Wohnung Top 31 · Wien',fontsize=26,weight='bold',color='#1c1f23')
fig.text(1.6/11.69,15.2/16.54,'Grundriss Dachgeschoss · Maßstab 1:50 (A3) · alle Maße in cm',fontsize=11,color='#666')
fig.text(1.6/11.69,4.95/16.54,'Raumprogramm',fontsize=12,weight='bold')
rows=[(k,v) for k,v in R.items() if v['a']]
tot=sum(v['a'] for k,v in rows)
for i,(k,v) in enumerate(rows):
    col,row=divmod(i,6)
    y=(4.55-row*0.3)/16.54; x=(1.6+col*3.4)/11.69
    fig.text(x,y,k,fontsize=9,color='#222'); fig.text(x+1.9/11.69,y,f"{v['a']:.2f} m²",fontsize=9,color='#222',ha='left'); fig.text(x+2.7/11.69,y,f"RH {v['h']}",fontsize=7,color='#888')
fig.text(1.6/11.69,2.5/16.54,f'Summe: {tot:.2f} m²',fontsize=10,weight='bold')
fig.text(1.6/11.69,1.2/16.54,'Hinweis: Raumnamen und Türpositionen sind Annahmen (im Aufmaß nicht angegeben). Geometrie nach Aufmaß-Skizze,\nRaum „Zimmer 4/5“ am Rand der Vorlage abgeschnitten – dort ergänzt bzw. aus Fläche abgeleitet.',fontsize=7.5,color='#777')
with PdfPages('/home/user/Programm/archicad/Wohnungsgrundriss_Top_31.pdf') as pdf: pdf.savefig(fig)
fig.savefig('/tmp/claude-0/s/532832830042/scratchpad/p2.png',dpi=70)
