#!/usr/bin/env python3
"""Erzeugt vorschau.png aus wohnhaus.ifc (v3): 3D-Ansicht (SW, mit Gelaende und Nebengebaeuden), Laengsschnitt y-z bei x = 5,0 (geneigte Terrassen-/Balkonplatten, Gelaende, Sockel) und Schnitt-Grundrisse EG, OG1, PH (Schnitthoehe OKFF + 1,2 m)."""
import os, multiprocessing
import numpy as np, ifcopenshell, ifcopenshell.geom as geom
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
D = os.path.dirname(os.path.abspath(__file__))
f = ifcopenshell.open(os.path.join(D, 'wohnhaus.ifc'))
st = geom.settings(); st.set('use-world-coords', True)
COL = {'IfcWall': '#d9d2c3', 'IfcSlab': '#9a9a9a', 'IfcWindow': '#3399ff', 'IfcDoor': '#8b4a1a', 'IfcCovering': '#c8b48a', 'IfcRailing': '#444444',
       'IfcFurniture': '#d98c3b', 'IfcStairFlight': '#b0b0b0', 'IfcStair': '#b0b0b0', 'IfcColumn': '#555555', 'IfcBuildingElementProxy': '#7a7a7a', 'IfcTransportElement': '#cc3333', 'IfcSite': '#a9c48a'}
inc = [e for c in COL for e in f.by_type(c) if e.Representation]
meshes = []
it = geom.iterator(st, f, multiprocessing.cpu_count(), include=inc)
if it.initialize():
    while True:
        sh = it.get(); el = f.by_id(sh.id)
        v = np.array(sh.geometry.verts).reshape(-1, 3) - np.array([12.0, 8.0, 0.0]); t = np.array(sh.geometry.faces).reshape(-1, 3)
        meshes.append((el.is_a(), v, t))
        if not it.next(): break
fig = plt.figure(figsize=(14, 15))
fig.suptitle('Wohnanlage St. Veit an der Glan – IFC-Vorschau (wohnhaus.ifc, aus raumliste.json v3)\n3D von Südwest: Wände beige, Decken/Platten grau, Beläge/Aufbauten sand, Gelände grün (2 % von der Fassade weg), Fenster blau, Türen braun, Möbel orange', fontsize=11)
ax = fig.add_axes([0.0, 0.50, 1.0, 0.46], projection='3d'); ax.computed_zorder = False
allp, allc = [], []
for cls, v, t in meshes:
    tri = v[t]
    if cls == 'IfcSite':                                       # Gelaendenetz auf den Ausschnitt begrenzen (aeusserer Ring weglassen), zuerst zeichnen
        keep = ~((tri[:, :, 0] < -4.01).any(1) | (tri[:, :, 1] < -4.01).any(1) | (tri[:, :, 1] > 28.01).any(1))
        ax.add_collection3d(Poly3DCollection(tri[keep], facecolor=COL[cls], edgecolor='#8fa878', linewidth=.15, alpha=1, zorder=0))
    else:
        allp.append(tri); allc += [COL[cls]] * len(tri)
ax.add_collection3d(Poly3DCollection(np.concatenate(allp), facecolor=allc, edgecolor='#b8b0a0', linewidth=.15, alpha=1, zorder=1))
ax.set_xlim(-5, 38); ax.set_ylim(-5, 28); ax.set_zlim(-1.5, 11); ax.set_box_aspect((43, 33, 11.5), zoom=1.25); ax.view_init(26, -55); ax.set_axis_off()


def schnitt(ax2, xc, title):
    """Laengsschnitt y-z bei x = xc: Schnittlinien aller Dreiecke (Waende, Platten, Belaege, Gelaende), ohne Moebel/Tueren/Fenster."""
    for cls, v, t in meshes:
        if cls in ('IfcFurniture', 'IfcDoor', 'IfcWindow', 'IfcStair', 'IfcStairFlight', 'IfcColumn', 'IfcTransportElement'): continue
        tri = v[t]; xs = tri[:, :, 0]; m = (xs.min(1) < xc) & (xs.max(1) > xc)
        for tr in tri[m]:
            pts = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                xa, xb = tr[a, 0], tr[b, 0]
                if (xa - xc) * (xb - xc) < 0:
                    k = (xc - xa) / (xb - xa); q = tr[a] + k * (tr[b] - tr[a]); pts.append((q[1], q[2]))
            if len(pts) == 2:
                ax2.plot((pts[0][0], pts[1][0]), (pts[0][1], pts[1][1]), color={'IfcWall': '#222222', 'IfcSlab': '#555555', 'IfcSite': '#4f8a2e', 'IfcCovering': '#b8943f', 'IfcRailing': '#444444'}.get(cls, '#888'), lw=.9)
    ax2.set_aspect('equal'); ax2.set_xlim(-6, 14); ax2.set_ylim(-1.2, 10.8); ax2.set_title(title, fontsize=9); ax2.tick_params(labelsize=7); ax2.grid(True, lw=.2)
    for zz, lb in ((0.0, '±0,00'), (3.1, '+3,10'), (6.2, '+6,20'), (-0.3, 'Gelände −0,30')): ax2.axhline(zz, color='#cc3333', lw=.4, ls=':'); ax2.text(13.9, zz + .05, lb, fontsize=6, ha='right', color='#cc3333')


schnitt(fig.add_axes([0.12, 0.235, 0.76, 0.26]), 5.0, 'Schnitt y–z bei x = 5,0 (Süden links): Terrassen-Rohdecke PH und Balkon-Kragplatte 2 % nach Süden geneigt (Dicke konstant), Belag eben, Gelände −0,30 mit 2 % Gefälle, Sockel')


def plan(ax2, z, title):
    for cls, v, t in meshes:
        if cls in ('IfcSlab', 'IfcCovering', 'IfcBuildingElementProxy', 'IfcRailing', 'IfcStair', 'IfcStairFlight') and cls != 'IfcStairFlight': continue
        tri = v[t]; zs = tri[:, :, 2]
        m = (zs.min(1) < z) & (zs.max(1) > z)
        for tr in tri[m]:
            pts = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                za, zb = tr[a, 2], tr[b, 2]
                if (za - z) * (zb - z) < 0:
                    k = (z - za) / (zb - za); pts.append(tr[a] + k * (tr[b] - tr[a]))
            if len(pts) == 2:
                ax2.plot((pts[0][0], pts[1][0]), (pts[0][1], pts[1][1]), color={'IfcWall': '#222222', 'IfcWindow': '#3399ff', 'IfcDoor': '#8b4a1a', 'IfcFurniture': '#d98c3b'}.get(cls, '#666'),
                         lw=.9 if cls == 'IfcWall' else 1.2)
    ax2.set_aspect('equal'); ax2.set_xlim(-1, 27); ax2.set_ylim(-3, 14); ax2.set_title(title, fontsize=9)
    ax2.tick_params(labelsize=7)


for i, (nm, z, tt) in enumerate((('EG', 1.2, 'EG (OKFF ±0,00)'), ('OG1', 4.3, 'OG1 (OKFF +3,10)'), ('PH', 7.4, 'Penthouse (OKFF +6,20)'))):
    plan(fig.add_axes([0.03 + i * 0.325, 0.035, 0.31, 0.16]), z, f'{tt} – Schnitt bei OKFF + 1,2 m')
fig.savefig(os.path.join(D, 'vorschau.png'), dpi=100)
print('vorschau.png geschrieben')
