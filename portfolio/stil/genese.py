"""Entwurfsgenese in 6 Schritten als SVG. Geometrie in Metern; für eigene Projekte nur den Block ENTWURF ersetzen."""
import base64, math, random, sys
from pathlib import Path

HIER = Path(__file__).parent
ROT, BLAU, TINTE, GRAU = "#b63a37", "#27379a", "#222", "#a9a9a9"

# ---------------- ENTWURF (Beispiel, kein reales Projekt) ----------------
ZONEN = [("PRIVAT", 0, 0, 15, 4.6), ("GEMEINSAM", 0, 4.6, 8, 12), ("SERVICE", 11, 4.6, 15, 9), ("HOF", 8, 4.6, 11, 12)]
RAEUME = [("ZIMMER", 0, 0, 3.6, 3.2, "parkett"), ("ZIMMER", 3.6, 0, 7.2, 3.2, "parkett"), ("BAD", 7.2, 0, 9.6, 3.2, "waben"),
          ("SCHLAFEN", 9.6, 0, 15, 3.2, "parkett"), ("GANG", 0, 3.2, 15, 4.6, "parkett"), ("KOCHEN", 0, 4.6, 8, 7.8, "fliese"),
          ("WOHNEN / ESSEN", 0, 7.8, 8, 12, "parkett"), ("EINGANG", 11, 4.6, 15, 6.6, "fliese"), ("WC", 11, 6.6, 13, 9, "waben"),
          ("ABSTELL", 13, 6.6, 15, 9, "fliese"), ("", 8, 4.6, 11, 12, "hof")]
# Wände: (x1, y1, x2, y2, Stärke)
A, I = .32, .14
WAENDE = [(0,0,15,0,A),(0,0,0,12,A),(15,0,15,5,A),(15,6.2,15,9,A),(11,9,15,9,A),(0,12,8,12,A),
          (3.6,0,3.6,3.2,I),(7.2,0,7.2,3.2,I),(9.6,0,9.6,3.2,I),
          (0,3.2,2.4,3.2,I),(3.4,3.2,6,3.2,I),(7,3.2,7.9,3.2,I),(8.9,3.2,9.9,3.2,I),(10.9,3.2,15,3.2,I),
          (11,6.6,11.6,6.6,I),(12.5,6.6,13.4,6.6,I),(14.3,6.6,15,6.6,I),(13,6.6,13,9,I),(11,6.6,11,9,I)]
GLAS = [(8,4.6,8,12),(11,4.6,11,6.6),(8,4.6,11,4.6)]
TUEREN = [(2.4,3.2,1,-1,1),(6,3.2,1,-1,1),(7.9,3.2,1,-1,1),(9.9,3.2,1,-1,1),(11.6,6.6,.9,1,1),(13.4,6.6,.9,1,1)]  # x,y,Breite,Richtung y,x
# Möbel: ("r", x, y, b, h) Rechteck, ("k", x, y, r) Kreis
def bett(x, y, b=1.6): return [("r",x,y,b,2.05),("r",x+.12,y+.1,b/2-.18,.4),("r",x+b/2+.06,y+.1,b/2-.18,.4),("r",x,y+.65,b,1.4)]
def stuhl(x, y): return [("r",x-.22,y-.22,.44,.44)]
MOEBEL = (bett(.95,.22,1.4) + [("r",.25,2.2,.55,.9)] + bett(4.55,.22,1.4) + [("r",6.5,2.0,.55,1.0)] +
  [("r",7.4,.2,1.9,.85),("r",7.55,.32,1.6,.6),("r",7.4,1.5,.5,.9),("k",7.65,1.95,.18),("r",8.8,1.4,.5,.4),("k",9.05,1.95,.22)] +
  bett(11.6,.22,1.8) + [("r",10.9,.22,.55,.5),("r",13.55,.22,.55,.5),("r",14.2,1.0,.62,2.0)] +
  [("r",.2,4.8,.65,2.8),("r",.2,4.8,5.4,.65),("r",.3,5.7,.45,.55),("k",2.1,5.12,.17),("k",2.55,5.12,.17),("r",2.4,6.3,2.8,.9),("r",3.0,6.55,.7,.4)] +
  [("r",1.2,9.0,1.1,2.2)] + sum([stuhl(.85,y)+stuhl(2.65,y) for y in (9.35,10.1,10.85)], []) +
  [("r",4.3,10.7,3.2,.85),("r",6.65,8.6,.85,2.1),("r",4.9,9.3,1.0,.7),("r",4.3,11.35,3.2,.2),("r",7.3,8.6,.2,2.95)] +
  [("r",14.2,4.8,.6,.3),("r",11.2,7.2,.55,.45),("k",11.75,7.42,.22),("r",11.25,8.4,.55,.4),("r",13.3,8.3,1.5,.5),("r",14.3,7.0,.5,1.2)] +
  [("k",9.5,9.9,.55)] + [("k",9.5+.95*math.cos(a), 9.9+.95*math.sin(a), .24) for a in (0,1.26,2.51,3.77,5.03)])
BAUM = (9.5, 6.4, 1.1)
FIGUREN = [(2.0,2.3,20),(12.9,1.5,-65),(3.6,5.9,180),(1.0,10.1,90),(5.5,11.0,-20),(12.4,5.6,95),(9.2,8.3,40)]
# -------------------------------------------------------------------------

M, OX, OY, W, H = 40, 100, 190, 800, 900
X = lambda x: OX + x*M
Y = lambda y: OY + y*M
rnd = random.Random(7)
FONT = base64.b64encode((HIER/"handschrift.woff2").read_bytes()).decode()

def text(x, y, s, farbe=ROT, g=30, rot=0):
    return f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="{g}" fill="{farbe}" text-anchor="middle" transform="rotate({rot} {X(x):.1f} {Y(y):.1f})">{s}</text>'

def hand(x1, y1, x2, y2, farbe=ROT, w=4, dash=""):
    """leicht zittrige Linie, Koordinaten in Metern"""
    a, b, c, d = X(x1), Y(y1), X(x2), Y(y2)
    n = max(2, int(math.hypot(c-a, d-b)//40))
    j = lambda: rnd.uniform(-1.3, 1.3)
    p = f"M{a+j():.1f},{b+j():.1f} " + " ".join(f"L{a+(c-a)*i/n+j():.1f},{b+(d-b)*i/n+j():.1f}" for i in range(1, n+1))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{p}" fill="none" stroke="{farbe}" stroke-width="{w}" stroke-linecap="round" opacity=".88"{da}/>'

def kasten(x1, y1, x2, y2, **k):
    return hand(x1,y1,x2,y1,**k)+hand(x2,y1,x2,y2,**k)+hand(x2,y2,x1,y2,**k)+hand(x1,y2,x1,y1,**k)

def pfeil(x1, y1, x2, y2, dash=""):
    a = math.atan2(y2-y1, x2-x1)
    spitze = "".join(hand(x2,y2,x2-.35*math.cos(a+s),y2-.35*math.sin(a+s),farbe=BLAU,w=3.8) for s in (.55,-.55))
    return hand(x1,y1,x2,y2,farbe=BLAU,w=4.4,dash=dash)+spitze

def zonen():
    out = ""
    for n, x1, y1, x2, y2 in ZONEN:
        out += kasten(x1+.07,y1+.07,x2-.07,y2-.07, dash="7 6" if n=="HOF" else "")
    return out

def zonentext(): return "".join(text((a+c)/2, (b+d)/2+.15, n) for n,a,b,c,d in ZONEN)

def wege():
    return (pfeil(16.6,5.6,9.6,5.6)+pfeil(9.6,5.6,9.6,3.9)+pfeil(14,3.9,.7,3.9)+pfeil(9.6,5.6,6.6,6.2)+
            "".join(pfeil(x,3.9,x,2.2,"6 6") for x in (1.8,5.4,8.4,12))+pfeil(9.6,6.2,9.6,11,"6 6"))

def tuer(x, y, b, ry, rx, farbe, w):
    ex, ey = X(x), Y(y)
    r = b*M
    return (f'<path d="M{ex},{ey} L{ex},{ey+ry*r} A{r},{r} 0 0 {1 if ry*rx<0 else 0} {ex+rx*r},{ey}" fill="none" stroke="{farbe}" stroke-width="{w}"/>')

def skizze():
    out = "".join(hand(x1,y1,x2,y2,w=8 if t==A else 4) for x1,y1,x2,y2,t in WAENDE)
    out += "".join(hand(*g,w=1.3) for g in GLAS)
    out += hand(8,12,11,12,w=1.6,dash="8 7")+hand(11,12,11,9,w=1.6,dash="8 7")
    for m in MOEBEL:
        if m[0]=="r": _,x,y,b,h = m; out += kasten(x,y,x+b,y+h,w=1.9)
        else: _,x,y,r = m; out += f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{r*M:.1f}" fill="none" stroke="{ROT}" stroke-width="1.9"/>'
    out += f'<circle cx="{X(BAUM[0])}" cy="{Y(BAUM[1])}" r="{BAUM[2]*M}" fill="none" stroke="{ROT}" stroke-width="1.3" stroke-dasharray="3 5"/>'
    return out + "".join(tuer(*t,ROT,1.2) for t in TUEREN)

def baum():
    cx, cy, r = BAUM
    out = f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="{r*M}" fill="#fff" fill-opacity=".55" stroke="{TINTE}" stroke-width=".8"/>'
    for i in range(70):
        a, d = rnd.uniform(0, 6.283), rnd.uniform(.15, .95)*r
        x, y = X(cx+d*math.cos(a)), Y(cy+d*math.sin(a))
        out += f'<path d="M{X(cx):.1f},{Y(cy):.1f} Q{(x+X(cx))/2+rnd.uniform(-8,8):.1f},{(y+Y(cy))/2+rnd.uniform(-8,8):.1f} {x:.1f},{y:.1f}" fill="none" stroke="#555" stroke-width=".35"/>'
    return out

def plan(schatten=False, figuren=False):
    out = ""
    if schatten:
        o = 1.5
        P = [(0,0),(15,0),(15,9),(11,9),(11,6),(8,6),(8,12),(0,12)]
        out += "".join(f'<polygon points="{" ".join(f"{X(x+o*k):.0f},{Y(y+o*k):.0f}" for x,y in P)}" fill="#000" opacity=".025"/>' for k in (.3,.5,.7,.9,1))
    for _,x1,y1,x2,y2,boden in RAEUME:
        out += f'<rect x="{X(x1)}" y="{Y(y1)}" width="{(x2-x1)*M:.1f}" height="{(y2-y1)*M:.1f}" fill="url(#{boden})"/>'
    out += f'<path d="M{X(8)},{Y(12)} H{X(11)} V{Y(9)}" fill="none" stroke="{TINTE}" stroke-width=".8" stroke-dasharray="7 5"/>'
    for m in MOEBEL:
        if m[0]=="r": _,x,y,b,h = m; out += f'<rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{b*M:.1f}" height="{h*M:.1f}" rx="3" fill="#fbfbf9" stroke="{TINTE}" stroke-width=".8"/>'
        else: _,x,y,r = m; out += f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{r*M:.1f}" fill="#fbfbf9" stroke="{TINTE}" stroke-width=".8"/>'
    out += baum() + "".join(tuer(*t,TINTE,.7) for t in TUEREN)
    for x1,y1,x2,y2 in GLAS:
        dx, dy = (3,0) if x1==x2 else (0,3)
        out += "".join(f'<line x1="{X(x1)+s*dx}" y1="{Y(y1)+s*dy}" x2="{X(x2)+s*dx}" y2="{Y(y2)+s*dy}" stroke="{TINTE}" stroke-width=".7"/>' for s in (-1,0,1))
    for farbe, extra in ((TINTE, 2.4), (GRAU, 0)):
        for x1,y1,x2,y2,t in WAENDE:
            g = t*M + extra
            out += f'<rect x="{min(X(x1),X(x2))-g/2:.1f}" y="{min(Y(y1),Y(y2))-g/2:.1f}" width="{abs(X(x2)-X(x1))+g:.1f}" height="{abs(Y(y2)-Y(y1))+g:.1f}" fill="{farbe}"/>'
    if figuren:
        for x,y,a in FIGUREN:
            out += (f'<g transform="translate({X(x):.0f} {Y(y):.0f}) rotate({a})" fill="{ROT}"><ellipse rx="13" ry="7"/>'
                    f'<path d="M-11,1 q-2,11 6,13 M11,1 q2,11 -6,13" stroke="{ROT}" stroke-width="3.6" fill="none" stroke-linecap="round"/><circle cy="1" r="6.2" stroke="#fff" stroke-width="1"/></g>')
    return out

DEFS = f'''<defs><style>@font-face{{font-family:H;src:url(data:font/woff2;base64,{FONT})}} text{{font-family:H;letter-spacing:1.5px}}</style>
<pattern id="papier" width="7" height="11" patternUnits="userSpaceOnUse"><rect width="7" height="11" fill="#f1f1ef"/><rect width="2.4" height="11" fill="#e9e9e7"/><circle cx="5" cy="3" r=".6" fill="#fbfbfa"/><circle cx="4" cy="8" r=".5" fill="#dededc"/></pattern>
<pattern id="parkett" width="16" height="8" patternUnits="userSpaceOnUse"><rect width="16" height="8" fill="#d2d2cf"/><path d="M0,8L8,0M8,0L16,8M0,4L4,0M12,0L16,4" stroke="#f4f4f2" stroke-width="1.1"/></pattern>
<pattern id="fliese" width="22" height="22" patternUnits="userSpaceOnUse"><rect width="22" height="22" fill="#cbcbc8"/><path d="M22,0H0V22" fill="none" stroke="#f4f4f2" stroke-width="1.2"/></pattern>
<pattern id="waben" width="12" height="10" patternUnits="userSpaceOnUse"><rect width="12" height="10" fill="#c3c3c0"/><path d="M3,0H9L12,5L9,10H3L0,5Z" fill="none" stroke="#ededeb" stroke-width=".9"/></pattern>
<pattern id="hof" width="9" height="9" patternUnits="userSpaceOnUse"><rect width="9" height="9" fill="#e6e6e3"/><circle cx="2" cy="3" r=".7" fill="#999"/><circle cx="7" cy="7" r=".5" fill="#aaa"/></pattern></defs>'''

def blatt(inhalt):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{DEFS}<rect width="{W}" height="{H}" fill="url(#papier)"/>{inhalt}</svg>'

def schritte():
    unter = "".join(hand(a,b,c,b,w=2.4,dash="9 8") if h else hand(a,b,a,c,w=2.4,dash="9 8") for a,b,c,h in ((0,3.2,15,True),(0,7.8,8,True),(11,6.6,15,True),(9.6,0,3.2,False),(3.6,0,3.2,False),(7.2,0,3.2,False),(13,6.6,9,False)))
    namen = "".join(text((a+c)/2,(b+d)/2+.15,n.replace("WOHNEN / ESSEN","WOHNEN"),g=14) for n,a,b,c,d,_ in RAEUME if n)
    return [zonen()+zonentext(), zonen()+wege(), zonen()+unter+namen, skizze(), plan(), plan(True, True)]

if __name__ == "__main__":
    ziel = Path(sys.argv[1]); ziel.mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(schritte(), 1):
        (ziel/f"schritt{i}.svg").write_text(blatt(s), encoding="utf-8")
