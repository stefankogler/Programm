import math, io, contextlib, collections, sys
import ifcopenshell, ifcopenshell.api as api
D='/home/user/Programm/Wohnanlage-StVeit/'
# Raumdaten aus gen2.py (nur Definitionsteil, ohne Schreibzugriffe)
src=open(D+'gen2.py').read().split('# ---------- SVG Grundriss')[0]
ns={}
with contextlib.redirect_stdout(io.StringIO()): exec(src,ns)
FL,BW,BD,PHS=ns['FL'],ns['BW'],ns['BD'],ns['PHS']
bx0,by0=ns['bx0'],ns['by0']
H=3.0; DK=0.28; WA=0.38; WH=H-DK
T_BP=0.40   # Bodenplatte (wandtypen.md)
sys.path.insert(0,D); import grundrisse_tueren as GT   # Tuerliste (aus gen2.py-Raumdaten)
ELEV={'EG':0.0,'OG1':3.0,'PH':6.0}
WHG={'Whg 1':'Wohnung 1','Whg 2':'Wohnung 2','Whg 3':'Wohnung 3','Whg 4':'Wohnung 4','Penthouse':'Penthouse'}
T_KERN,T_TRAG,T_INN=0.25,0.20,0.115   # Kern-/Trennwand, tragende Innenwand, nichttragende Innenwand (wandtypen.md)
def wall_t(fk,ax,c,a,b):
    if ax=='v' and c in (11.0,15.0): return T_KERN,True
    if ax=='h' and c in (3.5,6.5) and a>=11-1e-6 and b<=15+1e-6: return T_KERN,True   # Kern-Querwaende
    if fk=='PH':
        if ax=='v' and abs(c-7.5)<1e-6: return T_TRAG,True
        if ax=='h' and abs(c-9.0)<1e-6 and a>=15-1e-6: return T_TRAG,True   # Wandscheibe y=9
    else:
        if ax=='v' and (abs(c-7.5)<1e-6 or abs(c-18.5)<1e-6): return T_TRAG,True
        if ax=='h' and abs(c-7.5)<1e-6: return T_TRAG,True
    return T_INN,False

f=ifcopenshell.file(schema='IFC4')
run=lambda n,**k: api.run(n,f,**k)
proj=run('root.create_entity',ifc_class='IfcProject',name='Wohnanlage St. Veit an der Glan')
run('unit.assign_unit',length={'is_metric':True,'raw':'METRE'},area={'is_metric':True,'raw':'SQUARE_METRE'},volume={'is_metric':True,'raw':'CUBIC_METRE'})
ctx=run('context.add_context',context_type='Model')
body=run('context.add_context',context_type='Model',context_identifier='Body',target_view='MODEL_VIEW',parent=ctx)
site=run('root.create_entity',ifc_class='IfcSite',name='Grundstück St. Veit an der Glan')
bld=run('root.create_entity',ifc_class='IfcBuilding',name='Mehrparteienhaus')
run('aggregate.assign_object',products=[site],relating_object=proj)
run('aggregate.assign_object',products=[bld],relating_object=site)
def P(x,y,z,rel=None,ang=0.0):
    ax=f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((x,y,z)),f.createIfcDirection((0.,0.,1.)),f.createIfcDirection((math.cos(ang),math.sin(ang),0.)))
    return f.createIfcLocalPlacement(rel,ax)
site.ObjectPlacement=P(0,0,0)
bld.ObjectPlacement=P(bx0,by0,0,site.ObjectPlacement)
st={}
for k,e in ELEV.items():
    s=run('root.create_entity',ifc_class='IfcBuildingStorey',name={'EG':'EG','OG1':'OG1','PH':'PH'}[k])
    s.Elevation=e; s.LongName={'EG':'Erdgeschoss','OG1':'1. Obergeschoss','PH':'Penthouse'}[k]
    s.ObjectPlacement=P(0,0,e,bld.ObjectPlacement)
    run('aggregate.assign_object',products=[s],relating_object=bld); st[k]=s

def rep(length,thick,height):
    prof=f.createIfcRectangleProfileDef('AREA',None,f.createIfcAxis2Placement2D(f.createIfcCartesianPoint((0.,0.)),None),length,thick)
    sol=f.createIfcExtrudedAreaSolid(prof,f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0.,0.,0.)),None,None),f.createIfcDirection((0.,0.,1.)),height)
    return f.createIfcProductDefinitionShape(None,None,[f.createIfcShapeRepresentation(body,'Body','SweptSolid',[sol])])
def make(cls,name,storey,cx,cy,z0,length,thick,height,ang=0.0,container=True,**kw):
    pt=kw.pop('PredefinedType',None)
    e=run('root.create_entity',ifc_class=cls,name=name,predefined_type=pt)
    for k,v in kw.items(): setattr(e,k,v)
    e.ObjectPlacement=P(cx,cy,z0,storey.ObjectPlacement,ang)
    e.Representation=rep(length,thick,height)
    if container: run('spatial.assign_container',products=[e],relating_structure=storey)
    return e
def pset(e,name,props): run('pset.edit_pset',pset=run('pset.add_pset',product=e,name=name),properties=props)

walls=collections.defaultdict(list)   # (storey)-> list of (wall, axis, line, a0,a1)
cnt=collections.Counter()
zones={}
def zone(n):
    if n not in zones:
        z=run('root.create_entity',ifc_class='IfcZone',name=n); zones[n]=(z,[])
    return zones[n]
def add_zone(n,e): zone(n)[1].append(e)

def sp_name(n): return n.split(': ')[-1]
for fk,R in FL.items():
    S=st[fk]; ys=PHS if fk=='PH' else 0.0; e=ELEV[fk]
    # ---- Decken / Dach
    if fk=='EG':
        d=make('IfcSlab','Bodenplatte EG',S,BW/2,BD/2,-T_BP,BW,BD,T_BP,PredefinedType='BASESLAB')
    else:
        d=make('IfcSlab',f'Geschossdecke über {"EG" if fk=="OG1" else "OG1"}',S,BW/2,BD/2,-DK,BW,BD,DK,PredefinedType='FLOOR')
    pset(d,'Pset_SlabCommon',{'IsExternal':False,'LoadBearing':True})
    if fk=='PH':
        d=make('IfcSlab','Dach',S,BW/2,(ys+BD)/2,WH,BW,BD-ys,DK,PredefinedType='ROOF')
        pset(d,'Pset_SlabCommon',{'IsExternal':True,'LoadBearing':True})
    # ---- Außenwände
    ext={}
    def ew(nm,cx,cy,L,ang):
        w=make('IfcWall',nm,S,cx,cy,0,L,WA,WH,ang,PredefinedType='SOLIDWALL')
        pset(w,'Pset_WallCommon',{'IsExternal':True,'LoadBearing':True,'Reference':'Außenwand 38 cm'})
        return w
    ext['S']=ew(f'Außenwand Süd {fk}',BW/2,ys+WA/2,BW,0.0)
    ext['N']=ew(f'Außenwand Nord {fk}',BW/2,BD-WA/2,BW,0.0)
    L=BD-ys-2*WA
    ext['W']=ew(f'Außenwand West {fk}',WA/2,(ys+BD)/2,L,math.pi/2)
    ext['E']=ew(f'Außenwand Ost {fk}',BW-WA/2,(ys+BD)/2,L,math.pi/2)
    # fix W/E length: place between south and north wall
    # ---- Innenwände aus Raumkanten
    lines=collections.defaultdict(list)   # (axis,coord)->[(a,b)]
    for n,x0,y0,x1,y1,w in R:
        for (ax,c,a,b) in (('h',y0,x0,x1),('h',y1,x0,x1),('v',x0,y0,y1),('v',x1,y0,y1)):
            outer=(ax=='h' and (abs(c-ys)<1e-6 or abs(c-BD)<1e-6)) or (ax=='v' and (abs(c)<1e-6 or abs(c-BW)<1e-6))
            if not outer: lines[(ax,round(c,4))].append((a,b))
    for (ax,c),segs in sorted(lines.items()):
        pts=sorted({round(v,4) for s in segs for v in s})
        cov=[(p,q) for p,q in zip(pts,pts[1:]) if any(s[0]<=p+1e-6 and s[1]>=q-1e-6 for s in segs)]
        merged=[]
        for p,q in cov:
            if merged and abs(merged[-1][1]-p)<1e-6: merged[-1][1]=q
            else: merged.append([p,q])
        lo_b,hi_b=(ys,BD) if ax=='h' else (0.0,BW)
        lo_b2,hi_b2=(0.0,BW) if ax=='h' else (ys,BD)
        for a,b in merged:
            t,trag=wall_t(fk,ax,c,a,b)
            a2 = lo_b2+WA if abs(a-lo_b2)<1e-6 else a-t/2
            b2 = hi_b2-WA if abs(b-hi_b2)<1e-6 else b+t/2
            L=b2-a2; m=(a2+b2)/2
            if ax=='h': cx,cy,ang=m,c,0.0
            else: cx,cy,ang=c,m,math.pi/2
            w=make('IfcWall',('Kern-/Wohnungstrennwand' if t==T_KERN else 'Tragende Innenwand' if trag else 'Innenwand')+f' {fk}',S,cx,cy,0,L,t,WH,ang,PredefinedType='SOLIDWALL' if trag else 'PARTITIONING')
            pset(w,'Pset_WallCommon',{'IsExternal':False,'LoadBearing':trag,'Reference':f'Innenwand {t*100:g} cm'.replace('.',',')})
            walls[fk].append((w,ax,c,a2,b2,t))
    # ---- Räume
    for n,x0,y0,x1,y1,w in R:
        wn=WHG.get(w)
        nm=(f'{wn}: {sp_name(n)}' if wn else sp_name(n))
        sp=make('IfcSpace',nm,S,(x0+x1)/2,(y0+y1)/2,0,x1-x0,y1-y0,WH,container=False,PredefinedType='INTERNAL')
        sp.LongName=sp_name(n)
        run('aggregate.assign_object',products=[sp],relating_object=S)
        area=round((x1-x0)*(y1-y0),3)
        pset(sp,'Pset_SpaceCommon',{'Reference':nm,'IsExternal':False})
        q=run('pbo.add_qto' if False else 'pset.add_qto',product=sp,name='Qto_SpaceBaseQuantities')
        run('pset.edit_qto',qto=q,properties={'NetFloorArea':area,'Height':WH})
        pset(sp,'Pset_Wohnanlage',{'Wohnung':wn or 'Allgemein (Kern)','Geschoss':fk})
        add_zone(wn or 'Allgemein (Kern)',sp)
        # ---- Fenster
        if w=='core': continue
        edges=[]
        if abs(y0-ys)<1e-6: edges.append(('S',x0,x1))
        if abs(y1-BD)<1e-6: edges.append(('N',x0,x1))
        if abs(x0)<1e-6: edges.append(('W',y0,y1))
        if abs(x1-BW)<1e-6: edges.append(('E',y0,y1))
        for side,a,b in edges:
            A=(b-a)-1.6; nn=max(1,math.ceil(A/2.6)); ww=(A-(nn-1)*0.3)/nn
            door=(side=='S' and 'Küche' in n)
            sill,hh=(0.0,2.2) if door else (0.9,1.5)
            for i in range(nn):
                pos=a+0.8+ww/2+i*(ww+0.3)
                if side=='S': cx,cy,ang,wall,mm=pos,ys+WA/2,0.0,ext['S'],'Süd'
                elif side=='N': cx,cy,ang,wall,mm=pos,BD-WA/2,0.0,ext['N'],'Nord'
                elif side=='W': cx,cy,ang,wall,mm=WA/2,pos,math.pi/2,ext['W'],'West'
                else: cx,cy,ang,wall,mm=BW-WA/2,pos,math.pi/2,ext['E'],'Ost'
                op=make('IfcOpeningElement','Öffnung Fenster',S,cx,cy,sill,ww,WA+0.1,hh,ang,container=False,PredefinedType='OPENING')
                run('feature.add_feature',feature=op,element=wall)
                win=make('IfcWindow',('Fenstertür ' if door else 'Fenster ')+f'{mm} {wn or ""} {sp_name(n)}'.strip(),S,cx,cy,sill,ww,0.1,hh,ang,
                         OverallHeight=hh,OverallWidth=ww,PredefinedType='WINDOW')
                run('feature.add_filling',opening=op,element=win)
                pset(win,'Pset_WindowCommon',{'IsExternal':True,'Reference':'Fenstertür 2,20 m' if door else 'Fenster BRH 0,90 m'})
                pset(win,'Pset_Wohnanlage',{'Wohnung':wn,'Geschoss':fk})
                add_zone(wn,win)
    # ---- Türen (Wohnungseingang + Innentüren) aus grundrisse_tueren.py, jeweils mit Öffnung in der Wand
    for dd in GT.TUEREN[fk]:
        ax,c,p,wd=dd['achse'],dd['c'],dd['p'],dd['breite']
        cand=[(w,a2,b2,tt) for w,ax2,cc,a2,b2,tt in walls[fk] if ax2==('h' if ax=='h' else 'v') and abs(cc-c)<1e-6 and a2<=p-wd/2+1e-6 and b2>=p+wd/2-1e-6]
        assert cand,(fk,dd)
        wall,_,_,t=cand[0]
        if ax=='h': cx,cy,ang=p,c,0.0
        else: cx,cy,ang=c,p,math.pi/2
        eing=dd['eingang']
        wn=WHG[dd['wohnung']]
        nm=(dd['name']+f' {wn}') if eing else f"Innentür {dd['nach']} {wn}"
        op=make('IfcOpeningElement','Öffnung '+nm,S,cx,cy,0,wd,t+0.1,2.1,ang,container=False,PredefinedType='OPENING')
        run('feature.add_feature',feature=op,element=wall)
        # Aufschlag: Drehsinn (Blick von der Aufschlagseite auf die Tür: Band links/rechts) + Textangabe
        sx,sy=dd['aufschlag']; sgn=(sy if ax=='h' else sx)
        along=(1.0 if dd['band']=='hi' else -1.0)   # Band am groesseren (+) oder kleineren (-) Wandende
        # Betrachter steht auf der Seite, auf die die Tuer aufschlaegt (blickt auf die Tuer): rechts = -sgn*Achsenrichtung(+)
        hinge_right = (along*sgn<0) if ax=='h' else (along*sgn>0)
        dr=make('IfcDoor',nm,S,cx,cy,0,wd,0.06,2.1,ang,OverallHeight=2.1,OverallWidth=wd,PredefinedType='DOOR',
                OperationType='SINGLE_SWING_RIGHT' if hinge_right else 'SINGLE_SWING_LEFT')
        run('feature.add_filling',opening=op,element=dr)
        rd=('Wohnungseingangstür' if eing else 'Innentür')+f' {wd:.2f} x 2,10 m'.replace('.',',')
        pset(dr,'Pset_DoorCommon',{'IsExternal':False,'Reference':rd,'FireExit':bool(eing)})
        rich={(0,1):'nach Norden',(0,-1):'nach Süden',(1,0):'nach Osten',(-1,0):'nach Westen'}[(int(sx),int(sy))]
        bandtxt=('Band am '+('östlichen' if along>0 else 'westlichen') if ax=='h' else 'Band am '+('nördlichen' if along>0 else 'südlichen'))+' Ende'
        pset(dr,'Pset_Wohnanlage',{'Wohnung':wn,'Geschoss':fk,'Aufschlag':f'öffnet {rich} in {dd["nach"]}, {bandtxt}','von_Raum':dd['von'],'nach_Raum':dd['nach']})
        add_zone(wn,dr)
for n,(z,els) in zones.items():
    run('group.assign_group',products=els,group=z)
import os
os.makedirs(D+'ifc',exist_ok=True)
f.write(D+'ifc/wohnhaus.ifc')
print('ok')
