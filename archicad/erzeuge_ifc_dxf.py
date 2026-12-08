"""Erzeugt aus der Geometrie von erzeuge_grundriss_pdf.py eine IFC4-Datei (Wände, Räume, Fenster)
und eine DXF-Datei (Wandpolygone, Räume, Fenster) als Bestandsgrundlage für ArchiCAD."""
import ifcopenshell, ifcopenshell.api, ezdxf
from shapely.ops import unary_union
src=open('erzeuge_grundriss_pdf.py').read().split('fig=plt.figure')[0]
exec(src)                                    # liefert R, walls (shapely, cm), S
for v in R.values(): v['g']=v['g'].buffer(0.5,join_style=2).buffer(-0.5,join_style=2)
rooms_union=unary_union([v['g'] for v in R.values()])
wall_geo=walls.difference(rooms_union)       # reine Wandflächen
wall_polys=[g for g in (wall_geo.geoms if hasattr(wall_geo,'geoms') else [wall_geo]) if g.area>50]
WH=3.0                                       # Wandhöhe m (Dachgeschoss, vereinfacht)

# ---------- IFC ----------
f=ifcopenshell.api.run("project.create_file",version="IFC4")
proj=ifcopenshell.api.run("root.create_entity",f,ifc_class="IfcProject",name="Wohnung Top 31 Bestand")
ifcopenshell.api.run("unit.assign_unit",f,units=[ifcopenshell.api.run("unit.add_si_unit",f,unit_type="LENGTHUNIT"),ifcopenshell.api.run("unit.add_si_unit",f,unit_type="AREAUNIT"),ifcopenshell.api.run("unit.add_si_unit",f,unit_type="VOLUMEUNIT")])  # Meter
ctx=ifcopenshell.api.run("context.add_context",f,context_type="Model")
body=ifcopenshell.api.run("context.add_context",f,context_type="Model",context_identifier="Body",target_view="MODEL_VIEW",parent=ctx)
site=ifcopenshell.api.run("root.create_entity",f,ifc_class="IfcSite",name="Wien")
bld=ifcopenshell.api.run("root.create_entity",f,ifc_class="IfcBuilding",name="Haus")
sto=ifcopenshell.api.run("root.create_entity",f,ifc_class="IfcBuildingStorey",name="Dachgeschoss")
ifcopenshell.api.run("aggregate.assign_object",f,products=[site],relating_object=proj)
ifcopenshell.api.run("aggregate.assign_object",f,products=[bld],relating_object=site)
ifcopenshell.api.run("aggregate.assign_object",f,products=[sto],relating_object=bld)
def pt(x,y): return f.createIfcCartesianPoint((x/100.0,y/100.0))
def loop(coords): 
    c=list(coords); return f.createIfcPolyline([pt(*p) for p in c])
def extrude(poly,h,z=0.0):
    outer=loop(poly.exterior.coords)
    if poly.interiors:
        prof=f.createIfcArbitraryProfileDefWithVoids("AREA",None,outer,[loop(i.coords) for i in poly.interiors])
    else: prof=f.createIfcArbitraryClosedProfileDef("AREA",None,outer)
    pos=f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0.,0.,z)))
    solid=f.createIfcExtrudedAreaSolid(prof,pos,f.createIfcDirection((0.,0.,1.)),h)
    return f.createIfcShapeRepresentation(body,"Body","SweptSolid",[solid])
def place(prod,rep):
    ifcopenshell.api.run("geometry.assign_representation",f,product=prod,representation=rep)
    ifcopenshell.api.run("geometry.edit_object_placement",f,product=prod)
    ifcopenshell.api.run("spatial.assign_container",f,products=[prod],relating_structure=sto)
for i,g in enumerate(wall_polys,1):
    w=ifcopenshell.api.run("root.create_entity",f,ifc_class="IfcWall",name=f"Wand {i}")
    place(w,extrude(g,WH))
for k,v in R.items():
    sp=ifcopenshell.api.run("root.create_entity",f,ifc_class="IfcSpace",name=k)
    sp.LongName=k+(f" ({v['a']:.2f} m², RH {v['h']} cm)" if v['a'] else "")
    ifcopenshell.api.run("geometry.assign_representation",f,product=sp,representation=extrude(v['g'],(v['h'] or 260)/100.0))
    ifcopenshell.api.run("geometry.edit_object_placement",f,product=sp)
    ifcopenshell.api.run("aggregate.assign_object",f,products=[sp],relating_object=sto)
    # Bodenplatte
    sl=ifcopenshell.api.run("root.create_entity",f,ifc_class="IfcSlab",name="Boden "+k,predefined_type="FLOOR")
    place(sl,extrude(v['g'],-0.02))
n=0
for k,v in R.items():
    for (x0,y0,x1,y1) in v['win']:
        n+=1; cx,cy=(x0+x1)/2/S,-y0/S
        from shapely.geometry import box
        wb=box(cx-55,cy-7,cx+55,cy+7)
        win=ifcopenshell.api.run("root.create_entity",f,ifc_class="IfcWindow",name=f"Fenster {n}")
        win.OverallWidth=1.10; win.OverallHeight=1.78
        place(win,extrude(wb,1.78,0.85))
f.write("Bestand_Top_31.ifc")

# ---------- DXF ----------
doc=ezdxf.new('R2010'); doc.header['$INSUNITS']=5; m=doc.modelspace()
for n_,c in [('Waende',7),('Raeume',3),('Fenster',5),('Text',2)]: doc.layers.add(n_,color=c)
def addp(g,layer):
    m.add_lwpolyline(list(g.exterior.coords),close=True,dxfattribs={'layer':layer})
    for i in g.interiors: m.add_lwpolyline(list(i.coords),close=True,dxfattribs={'layer':layer})
for g in wall_polys: addp(g,'Waende')
for k,v in R.items():
    gs=[v['g']] if v['g'].geom_type=='Polygon' else list(v['g'].geoms)
    for g in gs: addp(g,'Raeume')
    p=v['g'].representative_point()
    m.add_text(k+(f" {v['a']:.2f}m2" if v['a'] else ""),height=10,dxfattribs={'layer':'Text','insert':(p.x-40,p.y)})
    for (x0,y0,x1,y1) in v['win']:
        m.add_line((x0/S,-y0/S),(x1/S,-y1/S),dxfattribs={'layer':'Fenster'})
doc.saveas("Bestand_Top_31.dxf")
print(len(wall_polys),"Wandflaechen")
