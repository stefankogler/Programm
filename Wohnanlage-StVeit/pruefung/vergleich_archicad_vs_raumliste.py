"""Vergleicht ein aus Archicad exportiertes IFC mit entwurf_final/raumliste.json.
Aufruf: python vergleich_archicad_vs_raumliste.py <archicad_export.ifc>
Zaehlt je Geschoss Waende, Tueren, Fenster, Spaces und meldet Abweichungen."""
import sys, json, os, collections
import ifcopenshell
from ifcopenshell.util.element import get_container, get_aggregate
here=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(here,'..','entwurf_final','raumliste.json')))
soll={g:dict(IfcWall=len(d[g]['waende']),IfcDoor=len(d[g]['tueren']),IfcWindow=len(d[g]['fenster']),IfcSpace=len(d[g]['raeume'])) for g in ('EG','OG1','PH')}
f=ifcopenshell.open(sys.argv[1])
ist=collections.defaultdict(lambda: collections.Counter())
for t in ('IfcWall','IfcWallStandardCase','IfcDoor','IfcWindow','IfcSpace'):
    for e in f.by_type(t):
        c=get_container(e) or get_aggregate(e)
        n=(getattr(c,'Name',None) or '?')
        ist[n]['IfcWall' if t.startswith('IfcWall') else t]+=1
print('Geschosse im IFC:',list(ist))
ok=True
for g,s in soll.items():
    # Geschossname im Archicad-Export kann abweichen: einfache Zuordnung ueber Teilstring
    key=next((k for k in ist if g.lower() in k.lower().replace('.','').replace(' ','')),None)
    if key is None: print('FEHLT Geschoss',g); ok=False; continue
    for t,n in s.items():
        m=ist[key][t]; flag='OK ' if m==n else 'ABW'
        if m!=n: ok=False
        print(f'{flag} {g:4s} {t:10s} soll {n:3d} ist {m:3d}')
print('ALLES STIMMT' if ok else 'ABWEICHUNGEN gefunden')
