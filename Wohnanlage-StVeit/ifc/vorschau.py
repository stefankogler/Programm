#!/usr/bin/env python3
"""Erzeugt vorschau.png aus wohnhaus.ifc (3D-Ansicht SW + Schnittgrundrisse EG/PH mit Tueren)."""
import os, multiprocessing
import numpy as np, ifcopenshell, ifcopenshell.geom as geom
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
D = os.path.dirname(os.path.abspath(__file__))
f = ifcopenshell.open(os.path.join(D, 'wohnhaus.ifc'))
st = geom.settings(); st.set('use-world-coords', True)
COL = {'IfcWall': '#d9d2c3', 'IfcSlab': '#999999', 'IfcWindow': '#3399ff', 'IfcDoor': '#8b4a1a'}
meshes = []
it = geom.iterator(st, f, multiprocessing.cpu_count(), include=[e for c in COL for e in f.by_type(c)])
if it.initialize():
    while True:
        sh = it.get(); el = f.by_id(sh.id)
        v = np.array(sh.geometry.verts).reshape(-1, 3) - np.array([12.0, 8.0, 0.0]); t = np.array(sh.geometry.faces).reshape(-1, 3)
        meshes.append((el.is_a(), v, t))
        if not it.next(): break
fig = plt.figure(figsize=(13.55, 10.48))
fig.suptitle('Wohnanlage St. Veit – IFC-Vorschau\n\nAnsicht von Südwest (Wände beige, Decken grau, Fenster blau, Türen braun)', fontsize=11)
ax = fig.add_axes([0.0, 0.33, 1.0, 0.58], projection='3d')
for cls, v, t in meshes:
    ax.add_collection3d(Poly3DCollection(v[t], facecolor=COL[cls], edgecolor='#b8b0a0', linewidth=.2, alpha=1))
ax.set_xlim(-1, 27); ax.set_ylim(-1, 14); ax.set_zlim(-0.5, 9.5); ax.set_box_aspect((28, 15, 10)); ax.view_init(28, -55); ax.set_axis_off()
def slab(ax2, z, title):
    for cls, v, t in meshes:
        segs = []
        for tri in v[t]:
            zs = tri[:, 2]
            if zs.min() < z < zs.max():
                pts = []
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    za, zb = zs[a], zs[b]
                    if (za - z) * (zb - z) < 0:
                        k = (z - za) / (zb - za); pts.append(tri[a] + k * (tri[b] - tri[a]))
                if len(pts) == 2: segs.append(((pts[0][0], pts[1][0]), (pts[0][1], pts[1][1])))
        for xs, ys in segs: ax2.plot(xs, ys, color=COL[cls] if cls != 'IfcWall' else '#b8a888', lw=.8 if cls == 'IfcWall' else 1.2)
    ax2.set_aspect('equal'); ax2.set_xlim(-1, 27); ax2.set_ylim(-1, 14); ax2.set_title(title)
slab(fig.add_axes([0.05, 0.05, 0.43, 0.27]), 1.2, 'EG – Grundriss (Schnitt bei 1,2 m, mit Türen)')
slab(fig.add_axes([0.55, 0.05, 0.43, 0.27]), 7.2, 'Penthouse – Grundriss (Schnitt bei 7,2 m, mit Türen)')
fig.savefig(os.path.join(D, 'vorschau.png'), dpi=100)
