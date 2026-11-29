#!/usr/bin/env python3
"""Tragwerks-Vorbemessung Wohnanlage St. Veit - ENTWURF, keine Statik.
Liest ../geruest.json (nur lesend), rechnet, schreibt tragwerk.json, tragwerk.md, tragwerk_*.svg.
Koordinaten lokal in m (x West->Ost, y Sued->Nord), wie gen2.py."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, '..', 'geruest.json')))
BW, BD = G['baukoerper']['breite'], G['baukoerper']['tiefe']
PHS = G['ph_ruecksprung_sued']
H = G['hoehen']['EG']            # Geschosshoehe 3.0
T_DECKE = G['decke']             # 0.28
T_AW = G['wand_aussen']          # 0.38
GAM = 25.0                       # kN/m3 Stahlbeton

# ---------------------------------------------------------------- Raeume (aus gen2.py)
def mir(r): n, x0, y0, x1, y1 = r; return (n, BW-x1, y0, BW-x0, y1)
west = [('Wohnen/Essen/Küche',0,0,7.5,7.5),('Schlafen',7.5,0,11,5.5),('Bad',7.5,5.5,11,8.5),
        ('Flur',7.5,8.5,11,13),('Kind',0,7.5,4.5,13),('Abstell',4.5,7.5,7.5,9.5),('Arbeiten',4.5,9.5,7.5,13)]
core = [('Technik/Müll',11,0,15,3.5),('Lift/Windfang',11,3.5,15,6.5),('Stiegenhaus',11,6.5,15,13)]
ph = [('Wohnen/Essen/Küche',15,PHS,26,9),('Eltern',0,PHS,6.5,8.5),('Ankleide',6.5,5.5,11,8.5),
      ('Bad en suite',6.5,8.5,11,13),('Kind 1',0,8.5,6.5,13),('Kind 2',6.5,PHS,11,5.5),
      ('Gäste-Bad',15,9,19,13),('Arbeiten',19,9,26,13)]
ROOMS = {}
for f in ('EG', 'OG1'):
    ROOMS[f] = [r for r in west] + [mir(r) for r in west]
ROOMS['PH'] = list(ph)
CORE_ROOMS = {'EG': core, 'OG1': core, 'PH': [(n, x0, max(y0, PHS), x1, y1) for n, x0, y0, x1, y1 in core]}
YS = {'EG': 0.0, 'OG1': 0.0, 'PH': PHS}

# ---------------------------------------------------------------- Waende
SH_X = 12.875   # Liftschacht-Westwand (Vorschlag), Schacht lichte ca. 1,88 x 2,75 m
def W(f, x0, y0, x1, y1, t, tr, typ, rolle='', aussteifend=None):
    return dict(geschoss=f, von=[x0, y0], nach=[x1, y1], dicke_m=t, tragend=tr, typ=typ,
                rolle=rolle, aussteifend=tr if aussteifend is None else aussteifend,
                laenge_m=round(abs(x1-x0)+abs(y1-y0), 3))

def walls(f):
    ys = YS[f]; out = []
    # Aussenwand 0,38 m (Annahme: 20 cm Stahlbeton-Tragschale + 18 cm WDVS/Putz)
    out += [W(f, 0, ys, BW, ys, T_AW, True, 'Aussenwand', 'Süd'),
            W(f, 0, BD, BW, BD, T_AW, True, 'Aussenwand', 'Nord'),
            W(f, 0, ys, 0, BD, T_AW, True, 'Aussenwand', 'West'),
            W(f, BW, ys, BW, BD, T_AW, True, 'Aussenwand', 'Ost')]
    # Kern / Wohnungstrennwand 0,25 m
    out += [W(f, 11, ys, 11, BD, .25, True, 'Wohnungstrennwand/Kern', 'Kernwand West'),
            W(f, 15, ys, 15, BD, .25, True, 'Wohnungstrennwand/Kern', 'Kernwand Ost')]
    for y in (3.5, 6.5):
        if y > ys: out.append(W(f, 11, y, 15, y, .25, True, 'Kern', f'Kern-Querwand y={y}'))
    out.append(W(f, SH_X, 3.5, SH_X, 6.5, .25, True, 'Liftschacht', 'Schachtwand West (Vorschlag)'))
    if f in ('EG', 'OG1'):
        for xb in (7.5, BW-7.5):
            out.append(W(f, xb, 0, xb, BD, .20, True, 'tragende Innenwand', f'x={xb}'))
        out.append(W(f, 0, 7.5, 7.5, 7.5, .20, True, 'tragende Innenwand', 'y=7,5 West (Plattenlagerung)'))
        out.append(W(f, BW-7.5, 7.5, BW, 7.5, .20, True, 'tragende Innenwand', 'y=7,5 Ost (Plattenlagerung)'))
        for (a, b, c, d) in [(4.5,7.5,4.5,13),(4.5,9.5,7.5,9.5),(7.5,5.5,11,5.5),(7.5,8.5,11,8.5)]:
            out.append(W(f, a, b, c, d, .10, False, 'Trennwand', 'nichttragend'))
            out.append(W(f, BW-a, b, BW-c, d, .10, False, 'Trennwand', 'nichttragend'))
    else:
        out.append(W(f, 6.5, ys, 6.5, BD, .20, True, 'tragende Innenwand', 'x=6,5 (Versatz zu OG1 x=7,5!)'))
        out.append(W(f, 15, 9, BW, 9, .20, True, 'tragende Innenwand', 'y=9 Ost (Wandscheibe)'))
        for (a, b, c, d) in [(0,8.5,11,8.5),(6.5,5.5,11,5.5),(19,9,19,13)]:
            out.append(W(f, a, b, c, d, .10, False, 'Trennwand', 'nichttragend'))
    return out

WALLS = {f: walls(f) for f in ('EG', 'OG1', 'PH')}

# Fensteroeffnungen in Aussenwaenden (Logik wie gen2.py: Raumkante +-0,8 m)
def openings(f):
    ys = YS[f]; o = []
    for n, x0, y0, x1, y1 in ROOMS[f]:
        y0 = max(y0, ys)
        if abs(y0-ys) < .01: o.append(('Süd', x0+.8, x1-.8, n))
        if abs(y1-BD) < .01: o.append(('Nord', x0+.8, x1-.8, n))
        if x0 == 0: o.append(('West', y0+.8, y1-.8, n))
        if abs(x1-BW) < .01: o.append(('Ost', y0+.8, y1-.8, n))
    return o
OPEN = {f: openings(f) for f in WALLS}

def piers(f):
    """Pfeilersegmente der Aussenwaende (Laenge, Position) nach Abzug der Oeffnungen."""
    ys = YS[f]; res = []
    for side, (lo, hi, c) in {'Süd': (0, BW, ys), 'Nord': (0, BW, BD), 'West': (ys, BD, 0), 'Ost': (ys, BD, BW)}.items():
        ops = sorted((a, b) for s, a, b, n in OPEN[f] if s == side)
        cur = lo
        for a, b in ops:
            if a-cur > .01: res.append((side, cur, a, c))
            cur = b
        if hi-cur > .01: res.append((side, cur, hi, c))
    return res
PIERS = {f: piers(f) for f in WALLS}

# ---------------------------------------------------------------- Lasten (Annahmen)
fck, fyk = 30.0, 500.0
fcd = .85*fck/1.5; fyd = fyk/1.15
L = dict(
    g_decke=T_DECKE*GAM, g2_wohn=1.8+1.2+0.2,          # Estrich/Belag/Trittschall + Trennwandzuschlag + Installation
    q_wohn=2.0, q_treppe=3.0, q_terrasse=4.0, q_dachH=0.4,
    g2_dach=2.5)
L['g_wohn'] = L['g_decke']+L['g2_wohn']
L['g_dach'] = L['g_decke']+L['g2_dach']
A_SEEH = 480.0
def sk_alpen(Z): return (0.642*Z+0.009)*(1+(A_SEEH/728)**2)
sk = 2.0                                    # gewaehlt (Z=2 -> 1,86; aufgerundet)
mu1 = .8
s_dach = mu1*sk
# Schneeanhaeufung an Hoehenversprung (EN 1991-1-3, 5.3.6): PH-Wand 3,0 m ueber Terrasse
hs, gam_s = 3.0, 2.0
mu_w = min((BW+PHS)/(2*hs), gam_s*hs/sk, 4.0); mu_w = max(mu_w, .8)
ls = min(max(2*hs, 5.0), 15.0)
s_wand = mu_w*sk
s_terr_mittel = (s_wand + (s_wand+(mu1*sk-s_wand)*min(PHS/ls, 1.0)))/2
s_terr_ende = s_wand+(mu1*sk-s_wand)*min(PHS/ls, 1.0)
qb = .5*1.25*25.0**2/1000        # kN/m2, vb,0=25 m/s Annahme
ce = 1.9                         # Gelaendekategorie III, z~9,5 m (Annahme)
qp = ce*qb
q_d_wohn = 1.35*L['g_wohn']+1.5*L['q_wohn']
q_d_terr = 1.35*(L['g_decke']+L['g2_dach'])+1.5*L['q_terrasse']
q_d_dach = 1.35*L['g_dach']+1.5*s_dach
q_qp_wohn = L['g_wohn']+.3*L['q_wohn']

# ---------------------------------------------------------------- Decke
def ld_limit(rho=.005, K=1.3):
    rho0 = math.sqrt(fck)*1e-3
    return K*(11+1.5*math.sqrt(fck)*rho0/rho+3.2*math.sqrt(fck)*(rho0/rho-1)**1.5)
def h_req(leff, K=1.3):
    lim = ld_limit(K=K)
    if leff > 7: lim *= 7/leff            # EN 1992-1-1 7.4.2(2) (Trennwaende)
    return leff/lim+.035, lim
Ecm = 33000.0                               # N/mm2 C30/37
phi = 2.5
Eeff = Ecm/(1+phi)*1000                    # kN/m2
def plate_w(a, b, q, h, kappa=.65, cr=1.8):
    """Naeherung vierseitig gelagerte Platte (Eckfeld, 2 Raender durchlaufend), b = kurze Seite."""
    r = max(a, b)/min(a, b)
    aSS = {1.0: .00406, 1.2: .00564, 1.4: .00705, 1.6: .00830, 2.0: .01013}
    ks = sorted(aSS);
    for i in range(len(ks)-1):
        if ks[i] <= r <= ks[i+1]:
            al = aSS[ks[i]]+(aSS[ks[i+1]]-aSS[ks[i]])*(r-ks[i])/(ks[i+1]-ks[i]); break
    else: al = aSS[2.0]
    D = Eeff*h**3/(12*(1-.2**2))
    return kappa*al*q*min(a, b)**4/D*cr
def w1(l, q, h, fac=1/185., cr=1.8):
    return fac*q*l**4/(Eeff*h**3/12)*cr

FELDER = {}
def feld(name, geschoss, x0, y0, x1, y1, rich, l, l2=None, K=1.3, bem=''):
    h, lim = h_req(l, K)
    d = dict(name=name, rect=[x0, y0, x1, y1], richtung=rich, spannweite_m=l, spannweite2_m=l2,
             ld_grenz=round(lim, 1), h_erf_einachsig_m=round(h, 3), bemerkung=bem)
    if rich == 'xy':
        a, b = l, l2
        d['w_qp_mm'] = round(plate_w(a, b, q_qp_wohn, T_DECKE)*1000, 1)
        d['l_durch_w'] = round(min(a, b)*1000/d['w_qp_mm'])
    else:
        d['w_qp_mm'] = round(w1(l, q_qp_wohn, T_DECKE)*1000, 1)
        d['l_durch_w'] = round(l*1000/d['w_qp_mm'])
    FELDER.setdefault(geschoss, []).append(d)

for f in ('EG', 'OG1'):
    for tag, mirrored in (('West', False), ('Ost', True)):
        def R(x0, y0, x1, y1): return (BW-x1, y0, BW-x0, y1) if mirrored else (x0, y0, x1, y1)
        feld(f'Whg {tag}: Wohnen 7,5 x 7,5', f, *R(0, 0, 7.5, 7.5), 'xy', 7.5, 7.5, bem='vierseitig (x=0, y=0, x=7,5, y=7,5)')
        feld(f'Whg {tag}: Kind/Abstell/Arbeiten 7,5 x 5,5', f, *R(0, 7.5, 7.5, 13), 'xy', 7.5, 5.5, bem='vierseitig')
        feld(f'Whg {tag}: Schlafen/Bad/Flur', f, *R(7.5, 0, 11, 13), 'x', 3.5, K=1.5, bem='einachsig, Streifen 3,5 m')
    feld('Kern: Technik/Lift/Stiegenhaus', f, 11, 0, 15, 13, 'x', 4.0, K=1.5, bem='einachsig 4,0 m (Podeste/Treppenläufe separat)')
feld('PH West: Eltern/Kind 1', 'PH', 0, PHS, 6.5, BD, 'x', 6.5, bem='Dach, einachsig x, Wand x=6,5')
feld('PH West: Kind 2/Ankleide/Bad', 'PH', 6.5, PHS, 11, BD, 'x', 4.5, K=1.5, bem='Dach')
feld('PH Kern', 'PH', 11, PHS, 15, BD, 'x', 4.0, K=1.5, bem='Dach')
feld('PH Ost: Wohnen', 'PH', 15, PHS, BW, 9, 'y', 6.8, bem='Dach, einachsig y; Auflager Überzug Süd + Wand y=9')
feld('PH Ost: Gäste-Bad/Arbeiten', 'PH', 15, 9, BW, BD, 'y', 4.0, K=1.5, bem='Dach')

# Biegung einachsig (konservative Obergrenze) fuer 7,5 m-Streifen: Endfeld 1/11, Stuetzmoment 1/8 (Einspannung)
l = 7.5
M_sup = q_d_wohn*l**2/8; M_fld = q_d_wohn*l**2/11
dd = T_DECKE-.035
def as_erf(M):
    mu = M/(1.0*dd**2*fcd*1000)
    om = 1-math.sqrt(1-2*mu)
    return om*dd*fcd*1000/fyd/1000*1e4  # cm2/m  (fcd N/mm2 -> kN/m2: *1000; fyd N/mm2)
as_sup, as_fld = as_erf(M_sup), as_erf(M_fld)
V_ed = .6*q_d_wohn*l
kk = min(1+math.sqrt(.2/dd), 2.0); rho_l = min(as_sup*1e-4/dd, .02)
v_rdc = max((.18/1.5)*kk*(100*rho_l*fck)**(1/3), .035*kk**1.5*fck**.5)*1000*dd  # kN/m
# Plattenschub kein Problem -> nur Kontrolle

# ---------------------------------------------------------------- Waende / Aussteifung
def eff_len(f, d):
    """Summe tragende/aussteifende Wandlaenge (m) und t*l (m2) in Richtung d ('x' = Wand parallel zur x-Achse)."""
    S = 0; Sk = 0
    for w in WALLS[f]:
        if not w['aussteifend']: continue
        (x0, y0), (x1, y1) = w['von'], w['nach']
        par = 'x' if abs(y1-y0) < 1e-9 else 'y'
        if par != d: continue
        if w['typ'] == 'Aussenwand':
            continue            # werden ueber Pfeiler gerechnet
        S += w['laenge_m']
    return S
def stiff(f, d):
    """Steifigkeitsmittelpunkt (t*l^3) der Waende parallel zur Achse d; liefert (sum_len, sum_tl, centre, sumk)."""
    items = []
    TA = .20  # Tragschale Aussenwand
    for side, a, b, c in PIERS[f]:
        par = 'x' if side in ('Süd', 'Nord') else 'y'
        if par == d: items.append((TA, b-a, c))
    for w in WALLS[f]:
        if not w['aussteifend'] or w['typ'] == 'Aussenwand': continue
        (x0, y0), (x1, y1) = w['von'], w['nach']
        par = 'x' if abs(y1-y0) < 1e-9 else 'y'
        if par != d: continue
        items.append((w['dicke_m'], w['laenge_m'], y0 if d == 'x' else x0))
    # Tuer-/Durchgangsoeffnungen in Innenwaenden nicht abgezogen (Annahme: <=1 Tuer je Wand, siehe Bericht)
    sl = sum(l for t, l, c in items); stl = sum(t*l for t, l, c in items)
    k = sum(t*l**3 for t, l, c in items)
    cen = sum(t*l**3*c for t, l, c in items)/k
    return sl, stl, cen, k
AUS = {}
for f in WALLS:
    ys = YS[f]
    d = {}
    for dr in ('x', 'y'):
        sl, stl, cen, k = stiff(f, dr)
        d[dr] = dict(summe_laenge_m=round(sl, 1), summe_t_l_m2=round(stl, 2), steifigkeitsmitte=round(cen, 2))
    d['masse_mitte'] = [BW/2, (ys+BD)/2]
    d['ex_m'] = round(d['y']['steifigkeitsmitte']-BW/2, 2)
    d['ey_m'] = round(d['x']['steifigkeitsmitte']-(ys+BD)/2, 2)
    AUS[f] = d

# Gewichte (charakteristisch) je Geschoss
def wall_weight(f):
    wsum = 0
    for w in WALLS[f]:
        if not w['tragend']: wsum += w['laenge_m']*w['dicke_m']*(H-T_DECKE)*GAM*0.5 / 1.0  # Trennwand ~ Ziegel/GK, halbes STB-Gewicht
        elif w['typ'] == 'Aussenwand': pass
        else: wsum += w['laenge_m']*w['dicke_m']*(H-T_DECKE)*GAM
    for side, a, b, c in PIERS[f]:
        wsum += (b-a)*.20*(H-T_DECKE)*GAM
    # Fenster/Brüstung/Sturz-Anteile: Fassade ~ Oeffnungsflaeche * 0.5 kN/m2 vernachlaessigt; Aussenwand ueber Oeffnungen (Sturz/Bruestung):
    for side, a, b, n in OPEN[f]:
        wsum += (b-a)*.9*.20*GAM       # Sturz+Decke ueber Oeffnung ca. 0,9 m hoch (Annahme)
    return wsum
areaEG = BW*BD; areaPH = BW*(BD-PHS)
GK = {}
GK['EG'] = areaEG*(L['g_wohn']) + wall_weight('EG')              # Decke ueber EG + Waende EG
GK['OG1'] = (areaEG-BW*PHS)*L['g_wohn'] + BW*PHS*(L['g_decke']+L['g2_dach']) + wall_weight('OG1')
GK['PH'] = areaPH*L['g_dach'] + wall_weight('PH')
QK = dict(EG=areaEG*L['q_wohn']*.3, OG1=((areaEG-BW*PHS)*L['q_wohn']+BW*PHS*L['q_terrasse'])*.3, PH=0.0)
W_EQ = {f: GK[f]+QK[f] for f in GK}
W_tot = sum(W_eq for W_eq in W_EQ.values())
# Wind
hg = 3*H+.6
cpe_sum = 1.3
F_wind_y = cpe_sum*qp*BW*hg            # Wind auf lange Fassade (Richtung +y) -> Waende parallel x
F_wind_x = cpe_sum*qp*BD*hg            # Wind auf Giebel (Richtung +x) -> Waende parallel y
# Erdbeben (vereinfachtes Ersatzkraftverfahren, EN 1998-1 4.3.3.2)
agR = 1.0            # m/s2 Platzhalter (ca. 0,10 g), aus Erdbebenzonenkarte ONORM B 1998-1 zu entnehmen
S_eq = 1.5; q_eq = 1.5; gamI = 1.0
Ct = .05; T1 = Ct*(3*H)**.75
Sd = agR*gamI*S_eq*2.5/q_eq           # m/s2 (Plateau, T1 zwischen TB und TC)
Sd_g = Sd/9.81
Fb = Sd_g*W_tot*.85
# Schubspannung (Mittel) in EG: Fb / Sum(t*l)
EGx, EGy = AUS['EG']['x'], AUS['EG']['y']
tau_EQ_x = Fb/EGx['summe_t_l_m2']/1000   # N/mm2 (Kraft in x -> Waende parallel x)
tau_EQ_y = Fb/EGy['summe_t_l_m2']/1000
tau_wind_x = F_wind_y/EGx['summe_t_l_m2']/1000
tau_wind_y = F_wind_x/EGy['summe_t_l_m2']/1000
# Wandbeanspruchung vertikal (Beispielwaende, EG-Fuss)
def Nrd(t, e0, l0=.85*(H-T_DECKE)):
    ee = e0+l0/400
    phi_ = min(1.14*(1-2*ee/t)-.02*l0/t, 1-2*ee/t)
    return phi_*t*1.0*.8*fck/1.5*1000, phi_
wall_samples = []
def wall_check(name, t, RW, RD, nwalls=3, e0=.02, wt=None):
    N = 2*RW + RD + 1.35*nwalls*(wt or t)*(H-T_DECKE)*GAM
    nrd, ph_ = Nrd(t, e0)
    wall_samples.append(dict(wand=name, t_m=t, N_Ed_kN_m=round(N), N_Rd_kN_m=round(nrd), phi=round(ph_, 2), ausn=round(N/nrd, 2)))
wall_check('Außenwand West x=0 (Tragschale 20 cm)', .20, q_d_wohn*.4*7.5, q_d_dach*.4*6.5, e0=.03)
wall_check('Innenwand x=7,5 (20 cm), PH-Wand auf x=7,5 angenommen', .20, q_d_wohn*1.15*(7.5+3.5)/2, q_d_dach*1.15*(7.5+3.5)/2)
wall_check('Kern-/Trennwand x=11 (25 cm)', .25, q_d_wohn*1.1*(3.5+4.0)/2, q_d_dach*1.1*(3.5+4.0)/2)

# Ueberzug Glasfront PH (Dach)
R_roof = .4*q_d_dach*6.8
b_uz, h_uz = .40, .50
sw_uz = 1.35*b_uz*h_uz*GAM
w_uz = R_roof+sw_uz+1.35*1.5     # +Fassade/Attika ~1,5 kN/m
l_uz = 9.4+.5
M_uz = w_uz*l_uz**2/8
d_uz = T_DECKE+h_uz-.05
As_uz = M_uz/(.9*d_uz*fyd*1000)*1e4
V_uz = w_uz*l_uz/2
Pfeiler_R = V_uz
# Liftschacht / Stiegenhaus
shaft = dict(lichte_breite_m=round((15-.125)-(SH_X+.125), 3), lichte_tiefe_m=round((6.5-.125)-(3.5+.125), 3))
treppe = dict(steigungen=17, steigung_m=round(3.0/17, 3), lauflaenge_m=round(8*.28, 2))
# Gruendung
t_bp = .40
A_bp = (BW+1.0)*(BD+1.0)
G_bp = A_bp*t_bp*GAM
QKc = areaEG*L['q_wohn']+(areaEG-BW*PHS)*L['q_wohn']+BW*PHS*L['q_terrasse']+areaPH*s_dach*.5   # char. Nutzlast+Schnee (Begleit)
Nk_total = sum(GK.values())+QKc+G_bp
sig_mean = Nk_total/A_bp
Nd_total = 1.35*(sum(GK.values())+G_bp)+1.5*QKc
sig_d = Nd_total/A_bp
sigR_ann = 250.0       # kN/m2 Bemessungswert Sohlwiderstand (Annahme!)
Es = (20.0, 50.0)
setz = [sig_mean*BD*(1-.3**2)*.9/(e*1000)*1000 for e in Es]  # mm (grobe Groessenordnung)
frost = 1.0

R = dict(sk_Z2=sk_alpen(2), sk_Z3=sk_alpen(3), sk=sk, s_dach=s_dach, mu_w=mu_w, s_wand=s_wand, s_terr_ende=s_terr_ende,
         s_terr_mittel=s_terr_mittel, qb=qb, qp=qp, q_d_wohn=q_d_wohn, q_d_dach=q_d_dach, q_d_terr=q_d_terr,
         q_qp=q_qp_wohn, M_sup=M_sup, M_fld=M_fld, as_sup=as_sup, as_fld=as_fld, V_ed=V_ed, v_rdc=v_rdc,
         F_wind_y=F_wind_y, F_wind_x=F_wind_x, T1=T1, Sd=Sd, Sd_g=Sd_g, Fb=Fb, W_tot=W_tot,
         tau_EQ_x=tau_EQ_x, tau_EQ_y=tau_EQ_y, tau_wind_x=tau_wind_x, tau_wind_y=tau_wind_y,
         w_uz=w_uz, M_uz=M_uz, As_uz=As_uz, V_uz=V_uz, sig_mean=sig_mean, sig_d=sig_d, setz=setz, Nk_total=Nk_total,
         GK=GK, QK=QK)

# ---------------------------------------------------------------- Ueberzuege / Sonderelemente fuer Plaene
SONDER = {
 'EG': [],
 'OG1': [
   dict(art='abfangung', von=[6.5, PHS], nach=[6.5, BD], label='PH-Wand x=6,5 ohne Wand darunter (Versatz 1,0 m)'),
   dict(art='wandscheibe', von=[15, 9], nach=[BW, 9], label='PH-Wand y=9 als Wandscheibe auf Wänden x=15 / 18,5 / 26'),
   dict(art='ueberzug', von=[15.8, PHS], nach=[25.2, PHS], label='Auflager Überzug PH (Pfeiler 0,8 m, Last s. Text)', nur_marker=True),
 ],
 'PH': [
   dict(art='ueberzug', von=[15.8, PHS], nach=[25.2, PHS], label=f'Überzug 40/50 über Dach, l=9,4 m (Glasfront)'),
 ],
}
# Stuerze: Oeffnungen > 2,5 m ausser Glasfront
STUERZE = {}
for f in WALLS:
    st = []
    for side, a, b, n in OPEN[f]:
        if b-a > 2.5 and not (f == 'PH' and side == 'Süd' and abs(a-15.8) < .01):
            st.append(dict(seite=side, von=round(a, 2), bis=round(b, 2), breite=round(b-a, 2), raum=n))
    STUERZE[f] = st

# ---------------------------------------------------------------- SVG
S = 34; MX = 70; MT = 90
def gx(x): return MX+x*S
def gy(y): return MT+(BD-y)*S
COL = dict(aussen='#1d1d1d', innen='#3a3a3a', kern='#0e6b6b', nicht='#bdbdbd', arrow='#1f6fb2',
           ueberzug='#e8710a', unterzug='#c62828', sturz='#7b1fa2', abf='#d81b60', scheibe='#f4a460')
def wall_rect(w, f):
    (x0, y0), (x1, y1) = w['von'], w['nach']; t = w['dicke_m']; ys = YS[f]
    horiz = abs(y1-y0) < 1e-9
    if w['typ'] == 'Aussenwand':
        if horiz:
            ya = y0 if abs(y0-ys) < .01 else y0-t
            return gx(x0), gy(ya+t), (x1-x0)*S, t*S
        xa = x0 if abs(x0) < .01 else x0-t
        return gx(xa), gy(y1), t*S, (y1-y0)*S
    if horiz: return gx(min(x0, x1)), gy(y0+t/2), abs(x1-x0)*S, t*S
    return gx(x0-t/2), gy(max(y0, y1)), t*S, abs(y1-y0)*S
def wcol(w):
    if not w['tragend']: return COL['nicht']
    if w['typ'] in ('Kern', 'Liftschacht', 'Wohnungstrennwand/Kern'): return COL['kern']
    if w['typ'] == 'Aussenwand': return COL['aussen']
    return COL['innen']
def arrow(x0, y0, x1, y1, col=COL['arrow'], w=2.2):
    return (f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="{w}" '
            f'marker-start="url(#ah)" marker-end="url(#ah)"/>')
PANELS = {}
for f in ('EG', 'OG1'):
    p = []
    for d in FELDER[f]:
        x0, y0, x1, y1 = d['rect']; p.append((x0, y0, x1, y1, d['richtung'], d['spannweite_m'], d['spannweite2_m']))
    PANELS[f] = p
PANELS['PH'] = [(d['rect'][0], d['rect'][1], d['rect'][2], d['rect'][3], d['richtung'], d['spannweite_m'], d['spannweite2_m']) for d in FELDER['PH']]

def fmt(v): return f'{v:.1f}'.replace('.', ',')
def plan(f):
    ys = YS[f]
    Wd = int(gx(BW)+MX); Hd = int(gy(0)+190)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}" font-family="Arial, Helvetica, sans-serif" font-size="11">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0,0 L10,5 L0,10 z" fill="{COL["arrow"]}"/></marker></defs>',
         f'<rect width="100%" height="100%" fill="#fff"/>']
    titel = {'EG': 'Tragwerk EG – Wände EG, Decke über EG', 'OG1': 'Tragwerk 1.OG – Wände 1.OG, Decke über 1.OG (Boden PH / Terrasse)',
             'PH': 'Tragwerk Penthouse – Wände PH, Dachdecke über PH'}[f]
    s.append(f'<text x="{MX}" y="30" font-size="18" font-weight="bold">{titel}</text>')
    s.append(f'<text x="{MX}" y="50" fill="#b00020" font-weight="bold">VORBEMESSUNG – ENTWURF. Keine Statik im rechtlichen Sinn; Prüfung/Bemessung durch Ziviltechniker/Statiker erforderlich.</text>')
    s.append(f'<text x="{MX}" y="66" fill="#555">Lokale Koordinaten (x West→Ost, y Süd→Nord), Außenwand 0,38 m (Annahme: 20 cm Stahlbeton + 18 cm WDVS), Decke 0,28 m. Maßstab 1 m = {S} px.</text>')
    # Raeume
    for n, x0, y0, x1, y1 in ROOMS[f]+CORE_ROOMS[f]:
        y0 = max(y0, ys)
        iscore = (n, x0) in [(c[0], c[1]) for c in core]
        s.append(f'<rect x="{gx(x0)}" y="{gy(y1)}" width="{(x1-x0)*S}" height="{(y1-y0)*S}" fill="{"#e3f0f0" if iscore else "#fbfbf7"}" stroke="#ddd" stroke-width="1"/>')
    # Terrasse im PH
    if f == 'PH':
        s.append(f'<rect x="{gx(0)}" y="{gy(PHS)}" width="{BW*S}" height="{PHS*S}" fill="#dff0d8" opacity=".8"/>')
        s.append(f'<text x="{gx(13)}" y="{gy(PHS/2)+4}" text-anchor="middle" fill="#2e6b2e">Terrasse auf Dach 1.OG (Decke über 1.OG, Spannrichtung wie 1.OG-Plan)</text>')
    # Raumnamen klein
    for n, x0, y0, x1, y1 in ROOMS[f]+CORE_ROOMS[f]:
        y0 = max(y0, ys)
        s.append(f'<text x="{gx((x0+x1)/2)}" y="{gy(y1)+27}" text-anchor="middle" fill="#8a8a8a" font-size="10">{n}</text>')
    # Geisterwaende (Geschoss darunter) im PH und OG1 (Gegenueberstellung)
    if f in ('OG1', 'PH'):
        below = 'OG1' if f == 'PH' else 'EG'
        for w in WALLS[below]:
            if not w['tragend'] or w['typ'] == 'Aussenwand': continue
            if f == 'PH': pass
            x, y, wd, ht = wall_rect(w, below)
            s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{wd:.1f}" height="{ht:.1f}" fill="none" stroke="#7a8fa6" stroke-width="1.2" stroke-dasharray="4 3"/>')
    # Deckenfelder: Pfeile
    for x0, y0, x1, y1, rich, l1, l2 in PANELS[f]:
        cx, cy = gx((x0+x1)/2), gy((y0+y1)/2)
        if x0 == 11 and x1 == 15: cy = gy(10.0 if f != 'PH' else 10.5)      # Kern: Pfeil im Stiegenhaus
        if rich in ('x', 'xy'):
            half = min(l1/2-.5, (x1-x0)/2-.4)*S
            s.append(arrow(cx-half, cy+12, cx+half, cy+12))
        if rich in ('y', 'xy'):
            l = l1 if rich == 'y' else (l2 if l2 else l1)
            half = min(l/2-.5, (y1-y0)/2-.6)*S
            off = 14 if rich == 'xy' else 0
            s.append(arrow(cx+off, cy-half, cx+off, cy+half))
        lbl = (f'l = {fmt(l1)} × {fmt(l2)} m (2-achsig)' if rich == 'xy' else f'l = {fmt(l1)} m')
        s.append(f'<text x="{cx}" y="{cy-4}" text-anchor="middle" fill="{COL["arrow"]}" font-weight="bold" font-size="10">{lbl}</text>')
    if f == 'PH':
        s.append(arrow(gx(3), gy(PHS/2)-10, gx(23), gy(PHS/2)-10, col='#2e6b2e'))
    # Waende
    for w in sorted(WALLS[f], key=lambda w: (w['tragend'], w['typ'] == 'Aussenwand')):
        x, y, wd, ht = wall_rect(w, f)
        s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{wd:.1f}" height="{ht:.1f}" fill="{wcol(w)}"/>')
    # Oeffnungen in Aussenwaenden
    for side, a, b, n in OPEN[f]:
        t = T_AW
        if side == 'Süd': x, y, wd, ht = gx(a), gy(ys+t), (b-a)*S, t*S
        elif side == 'Nord': x, y, wd, ht = gx(a), gy(BD), (b-a)*S, t*S
        elif side == 'West': x, y, wd, ht = gx(0), gy(b), t*S, (b-a)*S
        else: x, y, wd, ht = gx(BW-t), gy(b), t*S, (b-a)*S
        s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{wd:.1f}" height="{ht:.1f}" fill="#fff"/>')
        if side in ('Süd', 'Nord'):
            s.append(f'<line x1="{x:.1f}" x2="{x+wd:.1f}" y1="{y+ht/2:.1f}" y2="{y+ht/2:.1f}" stroke="#39f" stroke-width="2"/>')
        else:
            s.append(f'<line y1="{y:.1f}" y2="{y+ht:.1f}" x1="{x+wd/2:.1f}" x2="{x+wd/2:.1f}" stroke="#39f" stroke-width="2"/>')
    # Stuerze (violett) > 2,5 m
    for st in STUERZE[f]:
        a, b, side = st['von'], st['bis'], st['seite']
        o = 5
        if side == 'Süd': s.append(f'<line x1="{gx(a)}" x2="{gx(b)}" y1="{gy(ys)+o}" y2="{gy(ys)+o}" stroke="{COL["sturz"]}" stroke-width="4"/>')
        if side == 'Nord': s.append(f'<line x1="{gx(a)}" x2="{gx(b)}" y1="{gy(BD)-o}" y2="{gy(BD)-o}" stroke="{COL["sturz"]}" stroke-width="4"/>')
        if side == 'West': s.append(f'<line y1="{gy(a)}" y2="{gy(b)}" x1="{gx(0)-o}" x2="{gx(0)-o}" stroke="{COL["sturz"]}" stroke-width="4"/>')
        if side == 'Ost': s.append(f'<line y1="{gy(a)}" y2="{gy(b)}" x1="{gx(BW)+o}" x2="{gx(BW)+o}" stroke="{COL["sturz"]}" stroke-width="4"/>')
    # Sonderelemente
    for e in SONDER[f]:
        (x0, y0), (x1, y1) = e['von'], e['nach']
        if e['art'] == 'ueberzug':
            if e.get('nur_marker'):
                s.append(f'<rect x="{gx(15)}" y="{gy(PHS)-3}" width="{.8*S}" height="8" fill="none" stroke="{COL["ueberzug"]}" stroke-width="2"/>')
                s.append(f'<rect x="{gx(25.2)}" y="{gy(PHS)-3}" width="{.8*S}" height="8" fill="none" stroke="{COL["ueberzug"]}" stroke-width="2"/>')
                continue
            s.append(f'<line x1="{gx(x0)}" y1="{gy(y0)-8}" x2="{gx(x1)}" y2="{gy(y1)-8}" stroke="{COL["ueberzug"]}" stroke-width="8" stroke-linecap="butt"/>')
            s.append(f'<text x="{gx((x0+x1)/2)}" y="{gy(y0)-16}" text-anchor="middle" fill="{COL["ueberzug"]}" font-weight="bold">{e["label"]}</text>')
        elif e['art'] == 'abfangung':
            s.append(f'<line x1="{gx(x0)}" y1="{gy(y0)}" x2="{gx(x1)}" y2="{gy(y1)}" stroke="{COL["abf"]}" stroke-width="5" stroke-dasharray="9 5"/>')
            s.append(f'<text x="{gx(x0)-6}" y="{gy(BD)+(-10)}" text-anchor="middle" fill="{COL["abf"]}" font-weight="bold" font-size="10" transform="rotate(-90 {gx(x0)-6} {gy(8)})">{e["label"]}</text>')
        elif e['art'] == 'wandscheibe':
            s.append(f'<line x1="{gx(x0)}" y1="{gy(y0)}" x2="{gx(x1)}" y2="{gy(y1)}" stroke="{COL["scheibe"]}" stroke-width="6" stroke-dasharray="3 4"/>')
            s.append(f'<text x="{gx((x0+x1)/2)}" y="{gy(y0)+14}" text-anchor="middle" fill="#a0561c" font-weight="bold" font-size="10">{e["label"]}</text>')
    # Mass- / Steifigkeitsmitte
    d = AUS[f]
    s.append(f'<circle cx="{gx(BW/2)}" cy="{gy(d["masse_mitte"][1])}" r="5" fill="none" stroke="#000" stroke-width="1.5"/><text x="{gx(BW/2)+8}" y="{gy(d["masse_mitte"][1])-6}" font-size="10">M</text>')
    cxs = d['y']['steifigkeitsmitte']; cys = d['x']['steifigkeitsmitte']
    s.append(f'<path d="M{gx(cxs)-6},{gy(cys)-6} l12,12 m0,-12 l-12,12" stroke="#c00" stroke-width="2"/><text x="{gx(cxs)+8}" y="{gy(cys)+16}" font-size="10" fill="#c00">S</text>')
    # Legende
    ly = gy(0)+34
    items = [(COL['aussen'], 'tragende Außenwand 0,38 m (Tragschale 20 cm)'), (COL['kern'], 'Kern / Wohnungstrennwand 25 cm, Liftschacht (Stahlbeton)'),
             (COL['innen'], 'tragende Innenwand 20 cm'), (COL['nicht'], 'nichttragende Trennwand (10 cm, leicht)')]
    for i, (c, t) in enumerate(items):
        s.append(f'<rect x="{MX}" y="{ly+i*17-9}" width="30" height="9" fill="{c}"/><text x="{MX+38}" y="{ly+i*17}">{t}</text>')
    x2 = MX+360
    s.append(arrow(x2, ly-4, x2+34, ly-4)); s.append(f'<text x="{x2+42}" y="{ly}">Spannrichtung der Decke (zweiachsig = 2 Pfeile)</text>')
    s.append(f'<line x1="{x2}" y1="{ly+13}" x2="{x2+34}" y2="{ly+13}" stroke="{COL["ueberzug"]}" stroke-width="8"/><text x="{x2+42}" y="{ly+17}">Überzug (nach oben, im Dach/Aufbau)</text>')
    s.append(f'<line x1="{x2}" y1="{ly+30}" x2="{x2+34}" y2="{ly+30}" stroke="{COL["sturz"]}" stroke-width="4"/><text x="{x2+42}" y="{ly+34}">Sturz/Wandträger über Öffnung &gt; 2,5 m</text>')
    s.append(f'<line x1="{x2}" y1="{ly+47}" x2="{x2+34}" y2="{ly+47}" stroke="{COL["abf"]}" stroke-width="5" stroke-dasharray="9 5"/><text x="{x2+42}" y="{ly+51}">Abfangung nötig (Lastversatz) – Empfehlung: Wand verschieben</text>')
    x3 = MX+0
    s.append(f'<rect x="{x3}" y="{ly+62}" width="30" height="9" fill="none" stroke="#7a8fa6" stroke-dasharray="4 3"/><text x="{x3+38}" y="{ly+70}">tragende Wand im Geschoss darunter (Lastabtrag)</text>')
    s.append(f'<circle cx="{x3+15}" cy="{ly+86}" r="5" fill="none" stroke="#000" stroke-width="1.5"/><text x="{x3+38}" y="{ly+90}">M = Massenmittelpunkt; rotes Kreuz S = Steifigkeitsmittelpunkt (nur Wände, ohne Türen)</text>')
    s.append(f'<text x="{x2}" y="{ly+70}" fill="#a0561c">Orange gepunktet = PH-Wand als Wandscheibe über darunterliegenden Wänden</text>')
    s.append(f'<text x="{MX}" y="{Hd-12}" fill="#555">Süd ↓ · blau = Fensteröffnung · Maße/Annahmen siehe tragwerk.md · Stand Entwurf {{HEUTE}}</text>')
    s.append('</svg>')
    return '\n'.join(s).replace('{HEUTE}', '2026-11-29')

for f in WALLS:
    open(os.path.join(HERE, f'tragwerk_{f}.svg'), 'w').write(plan(f))

# ---------------------------------------------------------------- JSON
def jr(v, n=2):
    return round(v, n)
out = dict(
    _hinweis='ENTWURF / Vorbemessung – keine Statik im rechtlichen Sinn. Alle Werte sind Annahmen und vom Ziviltechniker/Statiker zu prüfen. Quelle der Geometrie: geruest.json/gen2.py (unverändert).',
    koordinaten='lokal in m, x West→Ost, y Süd→Nord, Haus-Südwest = 0/0',
    bauweise='Stahlbeton-Massivbau, tragende Wände + wandgestützte Flachdecken (Platten), Kern aus Stahlbeton',
    baustoffe=dict(beton='C30/37 (Annahme), XC1 innen / XC4,XF1 außen', betonstahl='B500B', expositionsklasse_bodenplatte='XC2'),
    geschosshoehe_m=H,
    decken=dict(
        EG=dict(staerke_m=T_DECKE, empfohlen_m=0.28, bemerkung='Decke über EG, vierseitig gelagerte Felder 7,5 m; 28 cm ausreichend mit Nachweis, Reserve: 30 cm im Wohnbereich', felder=FELDER['EG']),
        OG1=dict(staerke_m=T_DECKE, empfohlen_m=0.28, bemerkung='Decke über 1.OG = Boden Penthouse + Terrassendach (Süd, 2,2 m)', felder=FELDER['OG1']),
        PH=dict(staerke_m=T_DECKE, empfohlen_m=0.28, bemerkung='Dachdecke; Feld 6,8 m (PH Ost) und 6,5 m (PH West) grenzwertig nach l/d, Nachweis nötig; Überzug Glasfront', felder=FELDER['PH']),
        bodenplatte=dict(staerke_m=t_bp, bemerkung='Annahme Plattengründung 40 cm, Überstand 0,5 m'),
    ),
    waende={f: WALLS[f] for f in WALLS},
    aussenwand_aufbau=dict(gesamt_m=T_AW, tragschale_stahlbeton_m=0.20, daemmung_putz_m=0.18, bemerkung='Annahme; U-Wert ca. 0,17 W/m²K mit 18 cm EPS-F (λ=0,032)'),
    oeffnungen_aussenwand={f: [dict(seite=a, von=round(b, 2), bis=round(c, 2), breite=round(c-b, 2), raum=n) for a, b, c, n in OPEN[f]] for f in OPEN},
    stuerze_wandtraeger=STUERZE,
    ueberzuege_unterzuege=[
        dict(id='UZ-PH-1', art='Überzug (nach oben)', geschoss='PH', von=[15.8, PHS], nach=[25.2, PHS], querschnitt_b_h_m=[b_uz, h_uz], gesamthoehe_inkl_decke_m=T_DECKE+h_uz,
             spannweite_m=9.4, w_Ed_kN_m=jr(w_uz, 1), M_Ed_kNm=round(M_uz), As_erf_cm2=jr(As_uz, 1), bemerkung='Glasfront Wohnen PH, trägt Dachdecke (Spannrichtung y)'),
        dict(id='UNTERZUG', art='Unterzüge', bemerkung='Keine vorgesehen (wandgestützte Flachdecke); Unterzug nur falls PH-Wand y=9 nicht als Wandscheibe nachweisbar'),
    ],
    sonderpunkte=[
        dict(id='SP1', ort='PH-Wand x=6,5 / OG1-Wand x=7,5', problem='Lastversatz 1,0 m, keine Wand darunter', empfehlung='PH-Wand x=6,5 auf x=7,5 verschieben (Grundrissänderung PH Eltern/Kind 2) oder Abfangung nachweisen'),
        dict(id='SP2', ort='PH-Wand y=9 (x 15–26)', problem='liegt über Decke OG1 Whg 4 (Wände dort bei y=8,5 / 9,5)', empfehlung='als Wandscheibe über Wänden x=15/18,5/26 ausbilden, Öffnungen begrenzen'),
        dict(id='SP3', ort='Liftüberfahrt', problem='Kern muss ca. 0,6–1,0 m über Dach (Annahme Überfahrt ca. 3,6 m über PH-Fußboden)', empfehlung='mit Liftlieferant/Architektur klären'),
    ],
    kern=dict(lage='x 11–15, y 0–13 (zentral, durchgehend EG bis Dach)', wandstaerke_m=0.25, bodenplatte_gruben_m=1.5,
              liftschacht=dict(wand_west_x_m=SH_X, lichte_maße_m=shaft, bemerkung='Vorschlag, mit Liftlieferant (EN 81-20/-50) abstimmen; Schachtgrube ca. 1,5 m'),
              treppe=dict(**treppe, bemerkung='zweiläufig, Läufe/Podeste Stahlbeton 20 cm, schallentkoppelt (Tronsole)')),
    lasten_kN_m2=dict(decke_28cm=L['g_decke'], ausbau_wohn_g2=L['g2_wohn'], g_wohn=L['g_wohn'], dach_aufbau_g2=L['g2_dach'], g_dach=L['g_dach'],
                      nutzlast_A_wohnen=L['q_wohn'], nutzlast_treppe=L['q_treppe'], nutzlast_terrasse=L['q_terrasse'], nutzlast_dach_H=L['q_dachH'],
                      schnee_sk=sk, schnee_dach_s=jr(s_dach), schnee_verwehung_wandfuss=jr(s_wand), qp_wind=jr(qp, 2), bemessung_decke_wohn=jr(q_d_wohn), bemessung_dach=jr(q_d_dach)),
    aussteifung={f: AUS[f] for f in AUS},
    wind_kN=dict(quer_zur_langen_fassade_y=round(F_wind_y), quer_zur_giebelfassade_x=round(F_wind_x)),
    erdbeben=dict(agR_m_s2_platzhalter=agR, S=S_eq, q=q_eq, T1_s=round(T1, 2), Sd_g=round(Sd_g, 3), Fb_kN=round(Fb), W_kN=round(W_tot), status='Platzhalter – Zone/agR aus ÖNORM B 1998-1 entnehmen'),
    gruendung=dict(art='Plattengründung (Empfehlung) auf Frostschürze, alternativ Streifenfundamente unter tragenden Wänden', platte_t_m=t_bp, frosttiefe_m=frost,
                   sohldruck_mittel_kN_m2=round(sig_mean), sohlwiderstand_annahme_kN_m2=sigR_ann, setzung_mm_Es20_Es50=[round(z) for z in setz], bemerkung='Baugrundgutachten zwingend'),
    wandproben=wall_samples,
    empfehlungen=['Deckenstärke 28 cm beibehalten (Nachweis im 7,5 m-Feld grenzwertig; Option 30 cm im Wohnbereich)',
                  'PH-Wand x=6,5 auf x=7,5 verschieben', 'Außenwand 38 cm = 20 cm Stahlbeton + 18 cm WDVS; keine Änderung an geruest.json nötig',
                  'Wohnungstrennwände x=11/x=15 mit 25 cm Stahlbeton (Schallschutz)'],
)
json.dump(out, open(os.path.join(HERE, 'tragwerk.json'), 'w'), indent=1, ensure_ascii=False)
json.dump({k: (v if not isinstance(v, dict) else v) for k, v in R.items()}, open(os.path.join(HERE, '_rechenwerte.json'), 'w'), indent=1, default=str)
print(json.dumps(R, indent=1, default=lambda o: round(o, 3) if isinstance(o, float) else str(o)))
for f in AUS: print(f, AUS[f])
print(json.dumps(FELDER, indent=0, ensure_ascii=False)[:3500])
print(wall_samples, shaft, STUERZE)
