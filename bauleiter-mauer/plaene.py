#!/usr/bin/env python3
"""Schalungs- und Bewehrungspläne A3, Mauer 2 (Ost). Aufruf: python3 plaene.py [ziel.pdf]"""
import math
import sys
from collections import Counter

from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS = "/usr/share/fonts/truetype/dejavu/"
try:
    pdfmetrics.registerFont(TTFont("F", FONTS + "DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("FB", FONTS + "DejaVuSans-Bold.ttf"))
    FN, FB = "F", "FB"
except Exception:  # Windows ohne DejaVu
    FN, FB = "Helvetica", "Helvetica-Bold"

# ---------------- Geometrie [m] ----------------
L, T = 15.90, 0.25            # Außenlänge, Dicke
TOP = 2.00                    # OK Mauer (±0,00 = OK Sockel Nord)
S0 = -0.205                   # OK Sockel Süd
ANG = 80.0                    # Innenwinkel Südecke
LEG = 1.00                    # Südschenkel, Außenmaß ab Ecke
JOINTS = [5.30, 10.60]
COVER = 0.045
GOK_S, GOK_N = -0.35, -0.11
BASES = [(0.0, 5.7, -0.26), (5.7, 11.1, -0.19), (11.1, L, -0.11)]  # UK Elemente


def sockel(x):
    return S0 * (1 - x / L)


def gok(x):
    return GOK_S + (GOK_N - GOK_S) * x / L


D = (math.cos(math.radians(ANG)), math.sin(math.radians(ANG)))   # Richtung Schenkel
N = (D[1], -D[0])                                                # nach innen
XI = N[0] * T + D[0] * ((T - N[1] * T) / D[1])                   # Innenecke x


def legpt(s, off):
    """Punkt am Schenkel: s ab Außenecke entlang, off nach innen."""
    return (D[0] * s + N[0] * off, D[1] * s + N[1] * off)


# ---------------- Bewehrung ----------------
def frange(a, b, st):
    out, x = [], a
    while x <= b + 1e-9:
        out.append(round(x, 4))
        x += st
    return out


VX = frange(0.08, L - 0.07, 0.15)
if L - 0.06 - VX[-1] > 0.05:
    VX.append(L - 0.06)
VLEN = [math.floor((TOP - 0.05 - sockel(x)) / 0.05 + 1e-6) * 0.05 for x in VX]
LEGV = [0.35, 0.50, 0.65, 0.80, 0.94]
DX = frange(0.10, L - 0.10, 0.25)
LEGD = [0.45, 0.70, 0.93]
LEVELS = [round(TOP - 0.05 - 0.15 * i, 2) for i in range(13)]     # 1,95 ... 0,15
PIECES_A = [(0.05, 6.05), (5.45, 11.45), (10.85, 15.85)]
PIECES_B = [(0.05, 5.25), (5.35, 10.55), (10.65, 15.85)]
PIECES_P = [(0.05, 5.25), (5.35, 8.15)]
ROWS = len(LEVELS) + 2                                             # + schräg + Teillage

nA = len(LEVELS[0::2]) + 1
nB = len(LEVELS[1::2])
vc = Counter(round(v, 2) for v in VLEN)
BARS = []  # pos, d, n, l, form, text


def add(pos, d, n, l, form, text):
    BARS.append((pos, d, n, l, form, text))


for i, (ln, c) in enumerate(sorted(vc.items(), reverse=True)):
    add("1" + "abcdefgh"[i], 8, 2 * c, ln, ("g", ln), "Vertikal Wand, beide Seiten")
add("2", 8, 2 * len(LEGV), 2.15, ("g", 2.15), "Vertikal Schenkel")
add("3", 10, nA * 2 * 2, 6.00, ("g", 6.00), "Horizontal, durchlaufend")
add("4", 10, nA * 1 * 2, 5.00, ("g", 5.00), "Horizontal, durchlaufend (Endstück)")
add("5", 10, nB * 3 * 2 + 2, 5.20, ("g", 5.20), "Horizontal, an Fugen getrennt")
add("6", 10, 2, 2.80, ("g", 2.80), "Horizontal Teillage Süd")
add("7", 10, ROWS, 1.70, ("L", 0.90, 0.80, "80°"), "Eckwinkel außen")
add("8", 10, ROWS, 1.15, ("L", 0.90, 0.25, "90°"), "Schenkel innen mit Haken")
add("9", 8, len(VX) + len(LEGV), 0.86, ("U", 0.35, 0.16), "Steckbügel oben")
add("10", 8, 2 * ROWS, 1.06, ("U", 0.45, 0.16), "Steckbügel Wandenden")
add("11", 10, 2 * (len(DX) + len(LEGD)), 0.80, ("g", 0.80), "Anschlussdübel 20 cm eingeklebt")
add("12", 8, 36, 0.30, ("S", 0.16), "S-Haken Abstand Lagen")


def kg(d, n, l):
    return n * l * d * d * 0.006165


TOTAL = sum(kg(b[1], b[2], b[3]) for b in BARS)


def n_of(pos):
    return sum(b[2] for b in BARS if b[0] == pos)


# ---------------- Zeichenhilfen (Koordinaten in mm) ----------------
W, H = landscape(A3)


class View:
    def __init__(self, x0, y0, scale):
        self.x0, self.y0, self.k = x0, y0, 1000.0 / scale   # mm Papier je m

    def p(self, x, y):
        return (self.x0 + x * self.k) * mm, (self.y0 + y * self.k) * mm


def style(c, w=0.25, col=(0, 0, 0), dash=None):
    c.setLineWidth(w * mm)
    c.setStrokeColorRGB(*col)
    c.setDash([d * mm for d in dash] if dash else [])


def line(c, v, a, b, w=0.25, col=(0, 0, 0), dash=None):
    style(c, w, col, dash)
    c.line(*v.p(*a), *v.p(*b))


def poly(c, v, pts, w=0.5, col=(0, 0, 0), fill=None, close=True, dash=None):
    style(c, w, col, dash)
    p = c.beginPath()
    p.moveTo(*v.p(*pts[0]))
    for q in pts[1:]:
        p.lineTo(*v.p(*q))
    if close:
        p.close()
    if fill:
        c.setFillColorRGB(*fill)
    c.drawPath(p, stroke=1, fill=1 if fill else 0)
    c.setFillColorRGB(0, 0, 0)


def text(c, x, y, s, size=2.5, anchor="l", bold=False, rot=0, col=(0, 0, 0)):
    """x,y in mm Papier; size = Schrifthöhe in mm."""
    c.saveState()
    c.translate(x * mm, y * mm)
    c.rotate(rot)
    c.setFillColorRGB(*col)
    c.setFont(FB if bold else FN, size * mm)
    {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[anchor](0, 0, s)
    c.restoreState()


def vtext(c, v, x, y, s, size=2.2, anchor="c", dx=0, dy=0, **kw):
    px, py = v.p(x, y)
    text(c, px / mm + dx, py / mm + dy, s, size, anchor, **kw)


def num(x):
    return f"{x:.2f}".replace(".", ",")


def dimh(c, v, xs, y, off=0, labels=None, size=2.1):
    """Maßkette waagrecht; off = Versatz in mm gegen y."""
    py = v.p(0, y)[1] / mm + off
    px = [v.p(x, 0)[0] / mm for x in xs]
    style(c, 0.13)
    c.line((px[0] - 1.5) * mm, py * mm, (px[-1] + 1.5) * mm, py * mm)
    for p in px:
        c.line((p - 1) * mm, (py - 1) * mm, (p + 1) * mm, (py + 1) * mm)
        c.line(p * mm, (py - 1.6) * mm, p * mm, (py + 1.6) * mm)
    for i in range(len(xs) - 1):
        s = labels[i] if labels else num(xs[i + 1] - xs[i])
        text(c, (px[i] + px[i + 1]) / 2, py + 0.8, s, size, "c")


def dimv(c, v, ys, x, off=0, labels=None, size=2.1):
    px = v.p(x, 0)[0] / mm + off
    py = [v.p(0, y)[1] / mm for y in ys]
    style(c, 0.13)
    c.line(px * mm, (py[0] - 1.5) * mm, px * mm, (py[-1] + 1.5) * mm)
    for p in py:
        c.line((px - 1) * mm, (p - 1) * mm, (px + 1) * mm, (p + 1) * mm)
        c.line((px - 1.6) * mm, p * mm, (px + 1.6) * mm, p * mm)
    for i in range(len(ys) - 1):
        s = labels[i] if labels else num(ys[i + 1] - ys[i])
        text(c, px - 0.8, (py[i] + py[i + 1]) / 2, s, size, "c", rot=90)


def kote(c, v, x, z, label, dx=0):
    px, py = v.p(x, z)
    px, py = px / mm + dx, py / mm
    style(c, 0.18)
    p = c.beginPath()
    p.moveTo(px * mm, py * mm)
    p.lineTo((px - 1.3) * mm, (py + 2) * mm)
    p.lineTo((px + 1.3) * mm, (py + 2) * mm)
    p.close()
    c.setFillColorRGB(0, 0, 0)
    c.drawPath(p, fill=1)
    text(c, px + 1.8, py + 1.4, label, 2.2)


def notes(c, x, y, title, lines, size=2.4, step=3.9):
    text(c, x, y, title, 3.2, bold=True)
    for i, s in enumerate(lines):
        text(c, x, y - 5 - i * step, s, size)


def table(c, x, y, widths, rows, rh=4.3, size=2.3):
    style(c, 0.13)
    tw = sum(widths)
    for i in range(len(rows) + 1):
        c.line(x * mm, (y - i * rh) * mm, (x + tw) * mm, (y - i * rh) * mm)
    xx = x
    for w in widths + [0]:
        c.line(xx * mm, y * mm, xx * mm, (y - len(rows) * rh) * mm)
        xx += w
    for i, r in enumerate(rows):
        xx = x
        for w, s in zip(widths, r):
            text(c, xx + 1, y - (i + 1) * rh + 1.3, str(s), size, bold=(i == 0))
            xx += w


def frame(c, nr, title, scale):
    style(c, 0.6)
    c.rect(20 * mm, 7 * mm, 393 * mm, 283 * mm)
    x, y, w, h = 253, 7, 160, 40
    c.setFillColorRGB(1, 1, 1)
    c.rect(x * mm, y * mm, w * mm, h * mm, fill=1)
    c.setFillColorRGB(0, 0, 0)
    style(c, 0.2)
    for yy in (y + 9, y + 18, y + 30):
        c.line(x * mm, yy * mm, (x + w) * mm, yy * mm)
    c.line((x + 105) * mm, y * mm, (x + 105) * mm, (y + 30) * mm)
    text(c, x + 2, y + 36, "STB-Einfriedungsmauer Ostgrenze (Mauer 2), Liebenfels", 3.3, bold=True)
    text(c, x + 2, y + 32, "Gst. 94/2, KG 74503 · Bauherr und Grundlage lt. Einreichplan 2603-400.01", 2.3)
    text(c, x + 2, y + 25.5, "Planinhalt:", 1.9)
    text(c, x + 2, y + 20.8, title, 3.6, bold=True)
    text(c, x + 2, y + 14.5, "Gezeichnet: Claude (Entwurf), 22.12.2026", 2.2)
    text(c, x + 2, y + 11, "Geprüft Statik: ______________________", 2.2)
    text(c, x + 2, y + 5.5, "VORABZUG – NICHT ZUR AUSFÜHRUNG FREIGEGEBEN", 3.0, bold=True, col=(0.75, 0, 0))
    text(c, x + 2, y + 2, "Freigabe erst nach Statikprüfung, Baubescheid und Naturmaß", 2.0)
    text(c, x + 107, y + 25.5, "Plan-Nr.:", 1.9)
    text(c, x + 107, y + 20.8, nr, 5.0, bold=True)
    text(c, x + 107, y + 14.5, f"Maßstab: {scale}", 2.3)
    text(c, x + 107, y + 11, "Format A3 · Maße in m", 2.3)
    text(c, x + 107, y + 5.5, "Index: 0", 2.3)
    text(c, x + 107, y + 2, "Druck: 100 % (ohne Anpassen)", 2.0)


def plan_outline():
    lo = legpt(LEG, 0)
    li = legpt(LEG, T)
    return [(0, 0), (L, 0), (L, T), (XI, T), li, lo]


GREY, CONC, FORM = (0.55, 0.55, 0.55), (0.9, 0.9, 0.9), (0.98, 0.85, 0.55)
RED, BLUE, GREEN = (0.8, 0, 0), (0, 0.25, 0.75), (0, 0.45, 0.2)


def elevation(c, v, dims=True):
    poly(c, v, [(0, S0), (L, 0), (L, TOP), (0, TOP)], 0.5)
    poly(c, v, [(0, gok(0)), (L, gok(L)), (L, 0), (0, S0)], 0.25, GREY, CONC)
    line(c, v, (-0.4, gok(-0.4)), (L + 0.4, gok(L + 0.4)), 0.5)
    poly(c, v, [(0, gok(0)), (0, gok(0) - 1), (L, gok(L) - 1), (L, gok(L))], 0.2, GREY, close=False, dash=(2, 1.5))


# ================= Blätter =================
def sheet_schalplan(c):
    frame(c, "SCH-01", "Schalplan (Rohbaumaße)", "1:50 / 1:30")
    v = View(48, 252, 50)
    text(c, 25, 283, "GRUNDRISS 1:50", 3.5, bold=True)
    poly(c, v, plan_outline(), 0.5, fill=CONC)
    for j in JOINTS:
        line(c, v, (j, -0.12), (j, T + 0.12), 0.35, RED)
        vtext(c, v, j, T, "Scheinfuge", dy=4, col=RED)
    line(c, v, (-0.6, -0.15), (L + 0.6, -0.15), 0.25, RED, (6, 1.5, 1, 1.5))
    vtext(c, v, 12.5, -0.15, "Grundstücksgrenze (15 cm vor Außenkante)", dy=-3, col=RED)
    poly(c, v, [(L + 0.02, 0), (L + 0.9, 0), (L + 0.9, 1.2), (L + 0.02, 1.2)], 0.25, GREY, CONC)
    vtext(c, v, L + 0.46, 0.55, "Garage", dy=0)
    dimh(c, v, [0, JOINTS[0], JOINTS[1], L], 0, off=-12)
    dimh(c, v, [0, L], 0, off=-18)
    dimh(c, v, [0, XI, L], T, off=13, labels=[num(XI), num(L - XI)])
    vtext(c, v, 1.2, 0.75, f"Schenkel außen {num(LEG)} · Ecke {ANG:.0f}° · d = 25", anchor="l")
    vtext(c, v, 8, 0.55, "Grundstück (West)  ·  N →")
    vtext(c, v, 3.0, -0.15, "Straße / Parkstreifen (Ost)", dy=-3)

    v = View(48, 165, 50)
    text(c, 25, 224, "ANSICHT STRASSENSEITE (OST) 1:50", 3.5, bold=True)
    elevation(c, v)
    for j in JOINTS:
        line(c, v, (j, sockel(j)), (j, TOP), 0.35, RED)
    for x in (0, JOINTS[0], JOINTS[1], L):
        dimv(c, v, [sockel(x), TOP], x, off=-2.5 if x < L else 4)
        vtext(c, v, x, gok(x) - 0.3, f"OKS {num(sockel(x))}", dy=-1)
        vtext(c, v, x, gok(x) - 0.3, f"GOK {num(gok(x))}", dy=-4.5)
    kote(c, v, 8.0, TOP, f"OK Mauer +{num(TOP)} (waagrecht)")
    vtext(c, v, 8, 1.0, "Sichtbeton, Scheinfugen mit Dreikantleiste beidseitig", 2.6)
    vtext(c, v, 8, -0.75, "Sockel und Frostschürze Bestand (Tiefe lt. Plan 1,00 – durch Schurf prüfen)", 2.2)

    v = View(62, 52, 30)
    text(c, 25, 134, "SCHNITT A-A 1:30 (bei x = 8,00)", 3.5, bold=True)
    z, g = sockel(8), gok(8)
    poly(c, v, [(0, z), (T, z), (T, TOP), (0, TOP)], 0.5, fill=CONC)
    poly(c, v, [(0, g - 1), (T, g - 1), (T, z), (0, z)], 0.35, GREY, (0.75, 0.75, 0.75))
    line(c, v, (-0.7, g), (0, g), 0.5)
    line(c, v, (T, g), (1.0, g), 0.5)
    line(c, v, (-0.15, g - 1.05), (-0.15, TOP + 0.1), 0.25, RED, (6, 1.5, 1, 1.5))
    dimv(c, v, [g - 1, g, z, TOP], T, off=8)
    dimh(c, v, [-0.15, 0, T], TOP, off=5, labels=["15", "25"])
    kote(c, v, T, TOP, f"+{num(TOP)}", dx=3)
    kote(c, v, T, z, f"{num(z)} OKS", dx=12)
    vtext(c, v, -0.2, 0.9, "Straße", anchor="r")
    vtext(c, v, 0.55, 0.9, "Grundstück", anchor="l")
    vtext(c, v, 0.55, -0.7, "Bestand", anchor="l")

    notes(c, 140, 129, "Baustoffe", [
        "Beton C25/30, XC4/XD1/XF2, GK 16, F45",
        "Sichtbeton nach ÖVBB-Richtlinie „Geschalte Betonflächen“",
        "Deckung 45 mm, Stahl B550B",
        f"Betonvolumen ca. {num((L * T * (TOP + (TOP - S0)) / 2) + 0.4)} m³, Bestellung 9,5 m³",
        "Kanten mit Dreikantleiste 15/15"])
    notes(c, 140, 95, "Höhen", [
        "±0,00 = OK Bestandssockel am Nordende (Garage)",
        "Sockelgefälle linear angenommen: 20,5 cm auf 15,90 m",
        "Vor Schalungsbau alle 2 m nivellieren"])
    notes(c, 140, 72, "Vor Freigabe klären", [
        "1. OK +2,00 (Ansicht) oder +2,12 (Schnitt A-A Einreichplan)?",
        "2. Länge 15,87 / 15,90 / 15,93 – Naturmaß nehmen",
        "3. Eckwinkel Süd (ca. 80°) in der Natur messen",
        "4. Fugen im Bestandssockel in die Mauer übernehmen",
        "5. Fundament: Tiefe, Breite, Zustand (Schurf)"])


ELEMS_OUT = [0.30] + [0.90] * 17 + [0.30]   # ab x = 0
ELEMS_IN = [0.90] * 17                      # ab Innenecke x = 0,30
TIES_X = [0.30 + 0.9 * i for i in range(18)]


def base_at(x):
    for a, b, z in BASES:
        if x < b - 1e-6:
            return z
    return BASES[-1][2]


def sheet_einsatz(c):
    frame(c, "SCH-02", "Schalungseinsatzplan", "1:50")
    ft = 0.12
    v = View(48, 250, 50)
    text(c, 25, 283, "GRUNDRISS SCHALUNG 1:50", 3.5, bold=True)
    poly(c, v, plan_outline(), 0.35, fill=CONC)
    x = 0.0
    for w in ELEMS_OUT:
        poly(c, v, [(x, -ft), (x + w, -ft), (x + w, 0), (x, 0)], 0.25, fill=FORM)
        vtext(c, v, x + w / 2, -ft, str(int(round(w * 100))), 1.8, dy=-2.6)
        x += w
    x = XI
    for w in ELEMS_IN:
        poly(c, v, [(x, T), (x + w, T), (x + w, T + ft), (x, T + ft)], 0.25, fill=FORM)
        vtext(c, v, x + w / 2, T + ft, str(int(round(w * 100))), 1.8, dy=0.8)
        x += w
    for (a, b, off) in [(0, 0.90, -ft), (0.90, 1.00, -ft), (0.298, 0.748, T)]:
        poly(c, v, [legpt(a, off), legpt(b, off), legpt(b, off + ft), legpt(a, off + ft)], 0.25, fill=FORM)
    poly(c, v, [(L - 0.0, 0), (L + 0.03, 0), (L + 0.03, T), (L, T)], 0.25, fill=(0.6, 0.8, 1))
    for tx in TIES_X:
        line(c, v, (tx, -ft - 0.03), (tx, T + ft + 0.03), 0.3, RED)
    for tx in TIES_X[::2]:
        line(c, v, (tx, T + ft), (tx, T + 0.95), 0.3, BLUE)
        line(c, v, (tx - 0.12, T + 0.95), (tx + 0.12, T + 0.95), 0.8, BLUE)
    vtext(c, v, 8.5, 1.35, "Richtstützen nur grundstücksseitig, Abstand 1,80 · Fußplatten verdübeln/erdnageln", 2.2, col=BLUE)
    vtext(c, v, L, T + 0.45, "Garage: 2–3 cm XPS", 2.0, anchor="l", dx=1)
    vtext(c, v, 1.2, -0.55, "Schenkel: außen 90+10, innen Innenecke + 45", 2.0, anchor="l")

    v = View(48, 165, 50)
    text(c, 25, 233, "ANSICHT ELEMENTE (Blick von der Straße) 1:50 · Elementhöhe 2,70", 3.5, bold=True)
    x = 0.0
    for i, w in enumerate(ELEMS_OUT):
        zb = base_at(x + w / 2)
        poly(c, v, [(x, zb), (x + w, zb), (x + w, zb + 2.70), (x, zb + 2.70)], 0.3, fill=(1, 0.95, 0.82))
        vtext(c, v, x + w / 2, zb + 2.70, f"A{i + 1}", 1.9, dy=0.8)
        x += w
    poly(c, v, [(0, S0), (L, 0), (L, TOP), (0, TOP)], 0.25, BLUE, dash=(1.5, 1))
    line(c, v, (0, gok(0)), (L, gok(L)), 0.5)
    for tx in TIES_X:
        for dz in (0.45, 1.75):
            px, py = v.p(tx, base_at(tx - 0.01) + dz)
            style(c, 0.3, RED)
            c.circle(px, py, 0.9 * mm)
    for a, b, zb in BASES:
        vtext(c, v, (a + b) / 2, zb, f"UK Element {num(zb)}", 2.2, dy=-10)
    dimh(c, v, [0, 5.7, 11.1, L], -0.36, off=-12)
    kote(c, v, 7.6, TOP, "OK Beton +2,00 – Leiste in Schalung nageln")
    vtext(c, v, 8, 1.1, "○ Spannstellen (DW 15) auf +0,45 und +1,75 über UK Element", 2.4, col=RED)

    text(c, 25, 122, "STÜCKLISTE SCHALUNG (Rahmenschalung, System lt. Verleiher)", 3.5, bold=True)
    table(c, 25, 118, [78, 16, 70], [
        ["Teil", "Stk", "Verwendung"],
        ["Element 2,70 × 0,90", 35, "Außen 17, innen 17, Schenkel 1"],
        ["Element 2,70 × 0,45", 1, "Schenkel innen"],
        ["Element 2,70 × 0,30", 2, "Außen Süd und Nord"],
        ["Innenecke 0,30 × 0,30, gelenkig", 1, "80° – beim Verleiher anfragen"],
        ["Außenecke gelenkig", 1, "Südecke"],
        ["Passholz 10 cm × 2,70", 1, "Schenkelende außen"],
        ["Stirnschalung 25 cm (Schaltafel + Riegel)", 1, "Schenkelende"],
        ["Spannstäbe DW 15 + 2 Flügelmuttern", len(TIES_X) * 2 + 2, "inkl. Schenkel"],
        ["Spannrohr 25 cm + 2 Konen", len(TIES_X) * 2 + 2, "Verschlussstopfen dazu"],
        ["Richtstützen mit Fußplatte", len(TIES_X[::2]) + 1, "innen, inkl. Schenkel"],
        ["Elementschlösser", "ca. 80", "3 je Stoß"],
        ["Betonierkonsolen mit Geländer", 9, "innen, Belag 0,60 breit"]])
    notes(c, 200, 122, "Aufbau-Reihenfolge", [
        "1. Fluchten anreißen, Bohlen und Kanthölzer in 3 Stufen nivellieren",
        "2. Dichtband beidseitig an die Sockelflanke kleben",
        "3. Außenschalung ab Südecke stellen, provisorisch abstützen",
        "4. Bewehrung abnehmen lassen, Spannrohre setzen",
        "5. Innenschalung schließen, spannen, Stützen ausrichten",
        "6. Stirnschalung, Leisten, OK-Leiste, Lot und Flucht prüfen",
        "Schalfläche Beton ca. 73 m², Elementfläche ca. 92 m²",
        "Frischbetondruck bis 56 kN/m²: Elemente mind. 60 kN/m²"], step=4.4)


def sheet_details(c):
    frame(c, "SCH-03", "Schalungsschnitt und Details", "1:20 / 1:5")
    v = View(75, 62, 20)
    text(c, 25, 283, "QUERSCHNITT SCHALUNG 1:20 (bei x = 8,00)", 3.5, bold=True)
    z, g, zb, ft = sockel(8), gok(8), -0.19, 0.12
    poly(c, v, [(0, z), (T, z), (T, TOP), (0, TOP)], 0.5, fill=CONC)
    poly(c, v, [(0, g - 0.45), (T, g - 0.45), (T, z), (0, z)], 0.35, GREY, (0.75, 0.75, 0.75))
    line(c, v, (-0.55, g), (-ft, g), 0.6)
    line(c, v, (T + ft, g), (2.0, g), 0.6)
    for x0 in (-ft, T):
        poly(c, v, [(x0, zb), (x0 + ft, zb), (x0 + ft, zb + 2.7), (x0, zb + 2.7)], 0.35, fill=FORM)
        poly(c, v, [(x0 - 0.02, g), (x0 + ft + 0.02, g), (x0 + ft + 0.02, zb), (x0 - 0.02, zb)], 0.2, fill=(0.7, 0.5, 0.3))
    for dz in (0.45, 1.75):
        line(c, v, (-ft - 0.1, zb + dz), (T + ft + 0.1, zb + dz), 0.7, RED)
        vtext(c, v, -ft - 0.12, zb + dz, f"DW15 {num(zb + dz)}", 2.2, anchor="r", col=RED)
    line(c, v, (T + ft, 1.55), (1.45, g), 0.8, BLUE)
    line(c, v, (T + ft, 0.35), (1.45, g), 0.6, BLUE)
    line(c, v, (1.35, g + 0.02), (1.65, g + 0.02), 1.5, BLUE)
    vtext(c, v, 1.05, 0.55, "Richtstütze 2-teilig", anchor="l", col=BLUE)
    # Bühne
    line(c, v, (T + ft, 1.05), (T + ft + 0.6, 1.05), 1.2, GREEN)
    line(c, v, (T + ft, 0.65), (T + ft + 0.55, 1.05), 0.5, GREEN)
    line(c, v, (T + ft + 0.6, 1.05), (T + ft + 0.6, 2.15), 0.7, GREEN)
    for zz in (1.55, 2.10):
        line(c, v, (T + ft + 0.56, zz), (T + ft + 0.64, zz), 1.0, GREEN)
    vtext(c, v, T + ft + 0.68, 1.95, "Geländer 1,00 + Mittel- und Fußwehr", anchor="l", col=GREEN)
    vtext(c, v, T + ft + 0.68, 1.05, "Betonierbühne 60 cm", anchor="l", col=GREEN)
    line(c, v, (-0.15, g - 0.5), (-0.15, TOP + 0.55), 0.25, RED, (6, 1.5, 1, 1.5))
    vtext(c, v, -0.17, 2.6, "Grundgrenze", anchor="r", col=RED)
    dimv(c, v, [zb, z, TOP, zb + 2.7], -0.5, off=0)
    dimh(c, v, [-ft, 0, T, T + ft], g - 0.45, off=-4, labels=["12", "25", "12"])
    vtext(c, v, 0.5, g - 0.12, "Kanthölzer/Keile · Sockel 5–12 cm übergreifen · Dichtband", anchor="l", dy=-2)

    # Detail Scheinfuge
    v = View(250, 221, 5)
    text(c, 215, 283, "DETAIL D1 – SCHEINFUGE 1:5", 3.5, bold=True)
    poly(c, v, [(0, 0), (0.135, 0), (0.15, 0.02), (0.165, 0), (0.30, 0), (0.30, 0.25), (0.165, 0.25),
                (0.15, 0.23), (0.135, 0.25), (0, 0.25)], 0.5, fill=CONC)
    for yy in (0.05, 0.20):
        line(c, v, (0, yy), (0.10, yy), 0.9, RED)
        line(c, v, (0.20, yy), (0.30, yy), 0.9, RED)
    line(c, v, (0, 0.065), (0.30, 0.065), 0.5, BLUE, (2, 1))
    line(c, v, (0, 0.185), (0.30, 0.185), 0.5, BLUE, (2, 1))
    dimv(c, v, [0, 0.25], 0.30, off=6, labels=["25"])
    notes(c, 320, 270, "", ["Dreikantleiste 20/20 beidseitig", "rot: Pos 5 an der Fuge", "getrennt (Lücke 10 cm)",
                            "blau: Pos 3 läuft durch", "Fuge später elastisch", "schließen"], step=4.2)

    text(c, 215, 209, "DETAIL D2 – SÜDECKE 1:20", 3.5, bold=True)
    v = View(245, 152, 20)
    cut = [(0, 0), (1.2, 0), (1.2, T), (XI, T), legpt(LEG, T), legpt(LEG, 0)]
    poly(c, v, cut, 0.5, fill=CONC)
    ft = 0.12
    poly(c, v, [(0, -ft), (1.2, -ft), (1.2, 0), (0, 0)], 0.3, fill=FORM)
    poly(c, v, [(XI, T), (1.2, T), (1.2, T + ft), (XI + 0.03, T + ft)], 0.3, fill=FORM)
    poly(c, v, [legpt(0, -ft), legpt(LEG, -ft), legpt(LEG, 0), legpt(0, 0)], 0.3, fill=FORM)
    poly(c, v, [legpt(0.32, T), legpt(LEG, T), legpt(LEG, T + ft), legpt(0.34, T + ft)], 0.3, fill=FORM)
    poly(c, v, [legpt(LEG, -ft), legpt(LEG + 0.05, -ft), legpt(LEG + 0.05, T + ft), legpt(LEG, T + ft)], 0.3, fill=(0.7, 0.5, 0.3))
    vtext(c, v, 1.25, 0.1, "→ Nord", anchor="l")
    vtext(c, v, 0.55, -0.27, "Außenecke gelenkig · Innenecke 80°", anchor="l")
    vtext(c, v, 0.55, 0.75, "Schenkel außen an Nachbargrenze:", anchor="l")
    vtext(c, v, 0.55, 0.60, "Zustimmung vor dem Schalen", anchor="l", col=RED)

    notes(c, 215, 135, "Betonierplan", [
        "Menge 9,5 m³, Pumpe, Schlauch in die Schalung (Fallhöhe ≤ 1,5 m)",
        "5 Lagen à ca. 45 cm, Start Südecke, Richtung Norden",
        "Steiggeschwindigkeit ≤ 1,0 m/h → Dauer ca. 2,5 h",
        "Rüttler ⌀40, Einstiche alle 30–40 cm, 10 cm in untere Lage",
        "Oberste 30 cm nach 20–30 min nachverdichten",
        "Sockelfuge vorher mattfeucht, erste Lage mit GK 8 oder weicher",
        "Schalung mind. 3 Tage, Nachbehandlung mind. 7 Tage",
        "Außentemperatur +5 bis +25 °C"], step=4.4)
    notes(c, 215, 90, "Sicherheit", [
        "Elemente nie ungesichert stehen lassen (Stütze sofort)",
        "Aufstieg zur Bühne über gesicherte Leiter, Helm tragen",
        "Außenseite: Absperrung am Parkstreifen, keine Lasten darüber"], step=4.4)


def rebar_elevation(c, v):
    elevation(c, v)
    for x in VX:
        line(c, v, (x, sockel(x)), (x, TOP - 0.05), 0.18, BLUE)
    for i, z in enumerate(LEVELS):
        for a, b in (PIECES_A if i % 2 == 0 else PIECES_B):
            off = 0.012 if i % 2 == 0 and a > 1 else 0
            line(c, v, (a, z - off), (b, z - off), 0.3, RED)
    for a, b in PIECES_A:
        line(c, v, (a, sockel(a) + 0.05), (b, sockel(b) + 0.05), 0.3, RED)
    for a, b in PIECES_P:
        line(c, v, (a, 0.0), (b, 0.0), 0.3, RED)
    for j in JOINTS:
        line(c, v, (j, sockel(j) - 0.1), (j, TOP + 0.1), 0.25, (0, 0, 0), (4, 1, 1, 1))


def marke(c, v, x, y, tx, ty, label):
    line(c, v, (x, y), (tx, ty), 0.13)
    px, py = v.p(tx, ty)
    px, py = px / mm, py / mm
    w = pdfmetrics.stringWidth(label, FB, 2.4 * mm) / mm + 2
    c.setFillColorRGB(1, 1, 1)
    style(c, 0.2)
    c.roundRect((px - w / 2) * mm, (py - 1.6) * mm, w * mm, 4 * mm, 1.8 * mm, fill=1)
    c.setFillColorRGB(0, 0, 0)
    text(c, px, py - 0.5, label, 2.4, "c", bold=True)


def sheet_bew_ansicht(c):
    frame(c, "BEW-01", "Bewehrungsplan Ansicht + Dübelplan", "1:50")
    v = View(48, 196, 50)
    text(c, 25, 283, "ANSICHT 1:50 – beide Lagen gleich (innen = außen)", 3.5, bold=True)
    rebar_elevation(c, v)
    marke(c, v, VX[20], 1.0, VX[20] + 0.4, 2.45, f"Pos 1a–1{'abcdefgh'[len(vc) - 1]} ⌀8/15")
    marke(c, v, 2.0, TOP - 0.05, 0.9, 2.45, f"Pos 3 ⌀10")
    marke(c, v, 13.5, TOP - 0.05, 13.8, 2.45, "Pos 4 ⌀10")
    marke(c, v, 7.0, LEVELS[1], 7.2, 2.45, "Pos 5 ⌀10")
    marke(c, v, 6.8, 0.0, 6.8, -0.75, "Pos 6 ⌀10")
    marke(c, v, 11.8, TOP, 11.0, 2.45, f"Pos 9 ⌀8/15 ({n_of('9')} St)")
    marke(c, v, L - 0.1, 0.4, L + 0.45, 0.4, "Pos 10")
    marke(c, v, 0.1, 1.0, -0.4, 1.2, "Pos 7/8/10")
    dimh(c, v, [0.05, 5.45, 6.05, 10.85, 11.45, 15.85], -0.75, off=-3,
         labels=["5,40", "Stoß 60", "4,80", "Stoß 60", "4,40"])
    dimv(c, v, [LEVELS[-1], LEVELS[0]], L, off=24, labels=["12 × 15 cm = 1,80"])

    text(c, 25, 154, "DÜBEL- / BOHRPLAN AUF DEM BESTANDSSOCKEL 1:50 (Draufsicht)", 3.5, bold=True)
    v = View(48, 125, 50)
    poly(c, v, plan_outline(), 0.4, fill=CONC)
    for x in DX:
        for y in (0.06, T - 0.06):
            px, py = v.p(x, y)
            c.circle(px, py, 0.45 * mm, fill=1)
    for s in LEGD:
        for o in (0.06, T - 0.06):
            px, py = v.p(*legpt(s, o))
            c.circle(px, py, 0.45 * mm, fill=1)
    vtext(c, v, 1.2, 0.55, "Erstes Lochpaar 10 cm ab Südecke, dann alle 25 cm; Schenkel: 45 / 70 / 93 cm ab Ecke", anchor="l")
    dimh(c, v, [DX[0], DX[-1]], 0, off=-6, labels=[f"{len(DX) - 1} × 25 cm, 2 Reihen, Achse 6 cm vom Rand"])
    notes(c, 25, 108, f"Pos 11: {n_of('11')} Löcher ⌀14, Tiefe 20 cm (bei Arbeitsfuge Sockel/Schürze: ca. 50 cm, Stab länger)", [
        "Injektionsmörtel mit ETA für nachträgliche Bewehrungsanschlüsse · Bestandseisen vorher orten",
        "Ausblasen 2× – bürsten 2× – ausblasen 2× · vom Lochgrund verfüllen · Stab drehend einschieben",
        "Aushärtezeit lt. Datenblatt, Stäbe nicht belasten · 3 Auszugproben empfohlen"], step=4.4)
    notes(c, 25, 80, "Verlegeregeln", [
        "Horizontal (rot) außen, Vertikal (blau) innen · Deckung 45 mm · Abstandhalter 4 St/m² je Seite",
        "Lagen abwechselnd Pos 3+4 (durchlaufend) und Pos 5 (an den Fugen getrennt); Stöße ≥ 60 cm",
        "Unterste Lage parallel zum Sockel, alle anderen waagrecht, von oben (+1,95) abmessen",
        "Vertikalstäbe stehen auf dem Sockel, Länge von Süd nach Nord abgestuft (siehe BEW-03)",
        "Abnahme durch Statiker/Bauleiter VOR dem Schließen der Schalung, Fotodokumentation"], step=4.4)


def dot(c, v, x, y, r=0.7, col=RED):
    px, py = v.p(x, y)
    c.setFillColorRGB(*col)
    c.circle(px, py, r * mm, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0)


def sheet_bew_details(c):
    frame(c, "BEW-02", "Bewehrung Schnitte und Details", "1:10")
    v = View(75, 63, 10)
    text(c, 25, 283, "REGELSCHNITT 1:10", 3.5, bold=True)
    z = sockel(8)
    poly(c, v, [(0, z), (T, z), (T, TOP), (0, TOP)], 0.5, fill=CONC)
    poly(c, v, [(0, z - 0.32), (T, z - 0.32), (T, z), (0, z)], 0.35, GREY, (0.78, 0.78, 0.78))
    for x in (0.059, T - 0.059):
        line(c, v, (x, z), (x, TOP - 0.05), 0.6, BLUE)
    for x in (0.068, T - 0.068):
        line(c, v, (x, z - 0.20), (x, z + 0.60), 0.7, GREEN)
    for x in (0.050, T - 0.050):
        for lz in LEVELS:
            dot(c, v, x, lz)
        dot(c, v, x, z + 0.05)
    poly(c, v, [(0.045, TOP - 0.35), (0.045, TOP - 0.045), (T - 0.045, TOP - 0.045), (T - 0.045, TOP - 0.35)],
         0.6, (0.5, 0, 0.6), close=False)
    line(c, v, (0.050, 1.05), (T - 0.050, 1.05), 0.5, (0.5, 0, 0.6))
    dimv(c, v, [z - 0.20, z, z + 0.60, TOP], 0, off=-8, labels=["20", "60", num(TOP - z - 0.60)])
    dimh(c, v, [0, 0.045, T - 0.045, T], TOP, off=5, labels=["4,5", "16", "4,5"])
    for (yy, s) in [(1.85, "Pos 9  Steckbügel ⌀8/15"), (1.50, "Pos 3/4/5  horizontal ⌀10/15"),
                    (1.20, "Pos 1  vertikal ⌀8/15"), (1.05, "Pos 12  S-Haken ~1/m²"),
                    (0.25, "Pos 11  Dübel ⌀10/25, Stoß 60 cm"), (-0.35, "Bestandssockel, aufgeraut ≥ 3 mm")]:
        line(c, v, (T - 0.05, yy), (0.45, yy), 0.13)
        vtext(c, v, 0.46, yy, s, 2.5, anchor="l", dy=-0.8)

    text(c, 185, 283, "ECKE SÜD – GRUNDRISS 1:10", 3.5, bold=True)
    v = View(205, 150, 10)
    poly(c, v, [(0, 0), (1.15, 0), (1.15, T), (XI, T), legpt(LEG, T), legpt(LEG, 0)], 0.5, fill=CONC)
    a = 0.05
    xo = a * (1 - N[1]) / 1  # Näherung Eckpunkt außen
    corner = (N[0] * a + D[0] * ((a - N[1] * a) / D[1]), a)
    poly(c, v, [legpt(0.955, a), corner, (corner[0] + 0.80, a)], 0.7, RED, close=False)
    poly(c, v, [legpt(0.955, T - a), legpt(0.06, T - a), (legpt(0.06, T - a)[0] + 0.25, legpt(0.06, T - a)[1])],
         0.7, GREEN, close=False)
    line(c, v, (0.10, T - a), (1.15, T - a), 0.7, (0.3, 0.3, 0.3))
    for s in LEGV:
        for o in (0.062, T - 0.062):
            dot(c, v, *legpt(s, o), col=BLUE)
    for x in [p for p in VX if p < 1.12]:
        for y in (0.062, T - 0.062):
            dot(c, v, x, y, col=BLUE)
    marke(c, v, 0.6, a, 0.75, -0.17, "Pos 7 außen (0,90 + 0,80)")
    marke(c, v, *legpt(0.7, T - a), 0.75, 0.75, "Pos 8 innen, Haken 25")
    marke(c, v, 0.9, T - a, 0.85, 0.45, "Pos 3/5 bis Außenkante")
    marke(c, v, *legpt(0.97, T / 2), -0.0, 1.10, "Pos 10 am Ende")

    text(c, 185, 128, "WANDENDE (Nord) – GRUNDRISS 1:10", 3.5, bold=True)
    v = View(200, 95, 10)
    poly(c, v, [(0, 0), (0.8, 0), (0.8, T), (0, T)], 0.5, fill=CONC)
    for y in (0.05, T - 0.05):
        line(c, v, (0, y), (0.755, y), 0.7, RED)
    poly(c, v, [(0.30, 0.062), (0.745, 0.062), (0.745, T - 0.062), (0.30, T - 0.062)], 0.6, (0.5, 0, 0.6), close=False)
    for x in (0.12, 0.27, 0.42, 0.57, 0.72):
        for y in (0.064, T - 0.064):
            dot(c, v, x, y, col=BLUE)
    poly(c, v, [(0.82, -0.05), (0.90, -0.05), (0.90, T + 0.05), (0.82, T + 0.05)], 0.25, GREY, CONC)
    vtext(c, v, 0.92, 0.1, "Garage, 2 cm Fuge (XPS)", anchor="l")
    vtext(c, v, 0.40, -0.07, "Pos 10 U-Bügel je Lage, Schenkel 45", anchor="l")

    notes(c, 320, 270, "Betondeckung", [
        "cnom = 45 mm allseits", "(Streusalz, XD1/XF2)", "Stab-Achsen ab Außenfläche:", "horizontal 50 mm",
        "vertikal 59 mm", "", "Mindest-Biegerollen:", "⌀8: 32 mm · ⌀10: 40 mm"])
    notes(c, 320, 215, "Farben", ["rot: horizontal", "blau: vertikal", "grün: Dübel / Haken", "violett: Steckbügel"])


def shape(c, x, y, f):
    style(c, 0.45, RED)
    k = f[0]
    if k == "g":
        c.line(x * mm, y * mm, (x + 30) * mm, y * mm)
        text(c, x + 15, y + 0.8, num(f[1]), 2.1, "c")
    elif k == "U":
        p = c.beginPath()
        p.moveTo(x * mm, (y + 3) * mm)
        for q in [(x + 22, y + 3), (x + 22, y - 0.5), (x, y - 0.5)]:
            p.lineTo(q[0] * mm, q[1] * mm)
        c.drawPath(p)
        text(c, x + 11, y + 0.5, f"2 × {num(f[1])} + {num(f[2])}", 2.0, "c")
    elif k == "L":
        c.line(x * mm, y * mm, (x + 20) * mm, y * mm)
        c.line((x + 20) * mm, y * mm, (x + 24) * mm, (y + 3.5) * mm)
        text(c, x + 10, y + 0.8, num(f[1]), 2.1, "c")
        text(c, x + 25, y + 0.5, f"{num(f[2])} / {f[3]}", 2.0)
    else:
        c.arc(x * mm, (y - 1) * mm, (x + 4) * mm, (y + 3) * mm, 90, 180)
        c.line((x + 2) * mm, (y - 1) * mm, (x + 18) * mm, (y - 1) * mm)
        c.arc((x + 16) * mm, (y - 1) * mm, (x + 20) * mm, (y + 3) * mm, 270, 180)
        text(c, x + 10, y + 0.3, num(f[1]), 2.0, "c")


def sheet_liste(c):
    frame(c, "BEW-03", "Biegeliste / Stahlliste B550B", "ohne")
    text(c, 25, 283, "BIEGELISTE (Außenmaße in m)", 3.5, bold=True)
    widths = [13, 70, 12, 14, 18, 20, 18, 50]
    rows = [["Pos", "Bezeichnung", "⌀", "Stk", "L einzel", "L gesamt", "kg", "Biegeform"]]
    for pos, d, n, l, form, t in BARS:
        rows.append([pos, t, d, n, num(l), num(n * l), f"{kg(d, n, l):.1f}".replace(".", ","), ""])
    rh, y0 = 8.0, 278
    table(c, 25, y0, widths, rows, rh=rh, size=2.4)
    for i, b in enumerate(BARS, start=1):
        shape(c, 25 + sum(widths[:-1]) + 4, y0 - (i + 1) * rh + 3, b[4])

    by_d = {}
    for _, d, n, l, _, _ in BARS:
        by_d[d] = by_d.get(d, 0) + n * l
    summ = [["⌀", "lfm", "kg/m", "kg"]]
    for d, m in sorted(by_d.items()):
        summ.append([d, num(m), f"{d * d * 0.006165:.3f}".replace(".", ","), f"{m * d * d * 0.006165:.0f}"])
    summ.append(["Σ", "", "", f"{TOTAL:.0f}"])
    text(c, 262, 283, "SUMMEN", 3.5, bold=True)
    table(c, 262, 278, [20, 35, 30, 30], summ, rh=6, size=2.6)
    notes(c, 262, 245, "Bestellung", [
        f"Netto {TOTAL:.0f} kg, mit Verschnitt ca. {math.ceil(TOTAL * 1.08 / 10) * 10:.0f} kg",
        "Pos 1–10 fertig geschnitten und gebogen bestellen",
        "Pos 11 als Stabstahl 0,80 m (bei 50 cm Bohrtiefe: 1,10 m)",
        "Bindedraht 5 kg",
        "Abstandhalter 45 mm: ca. 330 St (linien- oder punktförmig)",
        "",
        "Je Position gebündelt und beschriftet anliefern lassen.",
        "Erst bestellen, wenn Statik geprüft, Naturmaße",
        "genommen und Fundamentschurf erledigt sind."], step=4.6)


def main(path):
    c = canvas.Canvas(path, pagesize=(W, H))
    c.setTitle("Schalungs- und Bewehrungspläne Mauer 2 (Vorabzug)")
    for sheet in (sheet_schalplan, sheet_einsatz, sheet_details, sheet_bew_ansicht, sheet_bew_details, sheet_liste):
        sheet(c)
        c.showPage()
    c.save()
    print(f"{path}: Stahl {TOTAL:.0f} kg, XI={XI:.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Mauer2_Schalung_Bewehrung_A3.pdf")
