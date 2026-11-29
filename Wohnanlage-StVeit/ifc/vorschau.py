#!/usr/bin/env python3
"""Erzeugt vorschau.png aus wohnhaus.ifc: 3D-Ansicht (SW, mit Nebengebaeuden) + Schnitt-Grundrisse EG, OG1, PH (Schnitthoehe OKFF + 1,2 m)."""
import os, multiprocessing
import numpy as np, ifcopenshell, ifcopenshell.geom as geom
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
D = os.path.dirname(os.path.abspath(__file__))
f = ifcopenshell.open(os.path.join(D, 'wohnhaus.ifc'))
st = geom.settings(); st.set('use-world-coords', True)
COL = {'IfcWall': '#d9d2c3', 'IfcSlab': '#9a9a9a', 'IfcWindow': '#3399ff', 'IfcDoor': '#8b4a1a', 'IfcCovering': '#c8b48a', 'IfcRailing': '#444444',
       'IfcFurniture': '#d98c3b', 'IfcStairFlight': '#b0b0b0', 'IfcStair': '#b0b0b0', 'IfcColumn': '#555555', 'IfcBuildingElementProxy': '#7a7a7a', 'IfcTransportElement': '#cc3333'}
inc = [e for c in COL for e in f.by_type(c) if e.Representation]
meshes = []
it = geom.iterator(st, f, multiprocessing.cpu_count(), include=inc)
if it.initialize():
    while True:
        sh = it.get(); el = f.by_id(sh.id)
        v = np.array(sh.geometry.verts).reshape(-1, 3) - np.array([12.0, 8.0, 0.0]); t = np.array(sh.geometry.faces).reshape(-1, 3)
        meshes.append((el.is_a(), v, t))
        if not it.next(): break
fig = plt.figure(figsize=(14, 12))
fig.suptitle('Wohnanlage St. Veit an der Glan – IFC-Vorschau (wohnhaus.ifc, aus raumliste.json v2)\n3D von Südwest: Wände beige, Decken/Platten grau, Beläge/Aufbauten sand, Fenster blau, Türen braun, Möbel orange', fontsize=11)
ax = fig.add_axes([0.0, 0.28, 1.0, 0.66], projection='3d')
for cls, v, t in meshes:
    if cls == 'IfcCovering' and v[:, 2].max() < 0.5 and v[:, 2].min() > -0.2 and False: continue
    ax.add_collection3d(Poly3DCollection(v[t], facecolor=COL[cls], edgecolor='#b8b0a0', linewidth=.15, alpha=1))
ax.set_xlim(-1, 38); ax.set_ylim(-3, 24); ax.set_zlim(-1.5, 11); ax.set_box_aspect((39, 27, 11.5)); ax.view_init(26, -55); ax.set_axis_off()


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
    plan(fig.add_axes([0.03 + i * 0.325, 0.04, 0.31, 0.22]), z, f'{tt} – Schnitt bei OKFF + 1,2 m')
fig.savefig(os.path.join(D, 'vorschau.png'), dpi=100)
print('vorschau.png geschrieben')
