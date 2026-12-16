"""Run with FreeCAD's Python environment or from its Python console."""
from pathlib import Path
import FreeCAD as App, Part, Mesh
V, R = App.Vector, App.Rotation
X,Y,Z = V(1,0,0),V(0,1,0),V(0,0,1)
out = Path(__file__).resolve().parent
root = out.parent
parts = out/'Parts'
parts.mkdir(exist_ok=True)
library = {}
def save(doc, path):
    doc.recompute()
    doc.saveAs(str(path.with_suffix('.FCStd')))
    App.closeDocument(doc.Name)

for f in sorted((root/'CNC Plate Step Files').glob('*.stp')):
    shape = Part.read(str(f))
    assert shape.isValid() and len(shape.Solids)==1
    library[f.stem] = shape
    d = App.newDocument('Component')
    d.addObject('Part::Feature',f.stem).Shape = shape
    save(d,parts/f.stem)
for f in (root/'3d_prints').glob('*.stl'):
    d = App.newDocument('Print')
    d.addObject('Mesh::Feature',f.stem).Mesh = Mesh.Mesh(str(f))
    save(d,parts/f.stem)

d = App.newDocument('CNC')
signs = (-1,1)
def group(name):
    global assembly
    assembly = d.addObject('App::DocumentObjectGroup',name)
def add(name,shape,source='Reconstructed'):
    obj = d.addObject('Part::Feature',name)
    obj.Shape = shape
    obj.addProperty('App::PropertyString','Source','Design')
    obj.Source = source
    assembly.addObject(obj)
    return obj

def plate(name,p,rot=R()):
    s = library[name].copy()
    s.Placement = App.Placement(V(*p),rot).multiply(s.Placement)
    add(name,s,name+'.stp')

def box(name,p,a,b,c):
    add(name,Part.makeBox(a,b,c,V(*p)-V(a,b,c)*0.5))

def shaft(name,p,axis,length,r,bore=0):
    start = V(*p)-axis*(length/2)
    s = Part.makeCylinder(r,length,start,axis)
    if bore:
        s = s.cut(Part.makeCylinder(bore,length,start,axis))
    add(name,s)

def tube(name,a,b,w=32):
    delta = V(*b)-V(*a)
    length = delta.Length
    outer = Part.makeBox(w,w,length,V(-w/2,-w/2,0))
    core = Part.makeBox(w-4,w-4,length+2,V(2-w/2,2-w/2,-1))
    s = outer.cut(core)
    s.Placement = App.Placement(V(*a),R(Z,delta))
    if name.endswith('Brace'):
        # Trim the hollow section flush with the post and frame faces.
        s = s.common(Part.makeBox(1548 if name=='EndBrace' else 2000,
                                  1936 if name=='LongBrace' else 2200,800,
                                  V(-774 if name=='EndBrace' else -1000,
                                    -968 if name=='LongBrace' else -1100,0)))
    add(name,s)

group('Table')
for i in signs:
    x = i*790
    tube('LongFrame',(x,-968,816),(x,968,816))
    tube('EndFrame',(-774,i*984,816),(774,i*984,816))
    for j in signs:
        y = j*984
        tube('Leg',(x,y,0),(x,y,932))
        tube('LongBrace',(x,j*968,400),(x,j*321,800))
        tube('EndBrace',(i*774,y,400),(i*246,y,800))

# Y is the long axis. The drawing shows the bridge near the rear.
bridge = 540
for i in signs:
    group('LeftRail' if i<0 else 'RightRail')
    x = i*790
    screw = i*843.2102
    tube('Rail',(x,-1000,948),(x,1000,948))
    shaft('LeadScrew',(screw,0,948),Y,2000,4)
    plate('Motor_Plate',(screw,1003,948),R(Y,-90*i))
    box('Motor',(screw,1041,948),56,76,56)
    shaft('Coupler',(screw,979,948),Y,30,10,4)
    plate('BB_Metal_Holder',(x,-1003,948),R(Y,-90*i))
    plate('BB_Plastic_Holder',(screw,-1003,948),R(Z,180))
    shaft('Bearing',(screw,-1009.5,948),Y,7,11,4)
    group('LeftTruck' if i<0 else 'RightTruck')
    for j in signs:
        z = 948+27*j
        for k in signs:
            u = x+k*27
            tube('RollerArm',(u,bridge-120,z),(u,bridge+120,z),16)
            shaft('Roller',(u,bridge+100*j,948),Z,7,11,4)
            shaft('Axle',(u,bridge+100*j,948),Z,80,4)
        shaft('TopBottomRoller',(x,bridge+80*j,z),X,7,11,4)
        shaft('Pin',(x,bridge+80*j,z),X,70,4)
    plate('CNC_SideARM_ConPlate',(x+38*i,bridge,948),R(Z,90)*R(X,90*i))
    shaft('DriveNut',(screw,bridge,948),Y,32,8,4)
    box('NutMount',(i*833,bridge,948),4,32,24)
    box("PostBase",(x,bridge+32,975),38,32,16)
    tube('BridgePost',(x,bridge+32,983),(x,bridge+32,1120))

group('Bridge')
for z in (999,1103):
    tube('CrossRail',(-825,bridge,z),(825,bridge,z))
lead = 1103+53.2102
shaft('LeadScrew',(0,bridge,lead),X,1650,4)
plate('Motor_Plate',(828,bridge,lead),R(Z,-90)*R(Y,180))
box('Motor',(866,bridge,lead),76,56,56)
shaft('Coupler',(805,bridge,lead),X,30,10,4)
plate('BB_Metal_Holder',(-828,bridge,1103),R(Z,-90)*R(Y,180))
plate('BB_Plastic_Holder',(-828,bridge,lead),R(Z,90))
shaft('Bearing',(-834.5,bridge,lead),X,7,11,4)

group('Carriage')
cx = -110
plate('CNC_Cutter_Plate',(cx,bridge-38,1051))
for j in signs:
    z = 1051+81*j
    for k in signs:
        y = bridge+k*27
        tube('CarriageArm',(cx-120,y,z),(cx+120,y,z),16)
        shaft('Roller',(cx+70*k,bridge,z),Y,7,13,4)
        shaft('Bolt',(cx+70*k,bridge,z),Y,90,4)
        shaft('SideRoller',(cx+100*j,y,1051+52*j),Z,7,11,4)
        shaft('Axle',(cx+100*j,y,1051+52*j),Z,60,4)
plate('Rotor_Arm_Connector_Plate',(cx,bridge,1140),R(X,90))
shaft('DriveNut',(cx,bridge,lead),X,40,8,4)
box('NutSupport',(cx,bridge,1145.1),40,20,4.2)
# Drill the reconstructed hollow arms at the axle centrelines.
for arm in d.Objects:
    if arm.Name.startswith(('RollerArm','CarriageArm')):
        for pin in d.Objects:
            if pin.Name.startswith(('Axle','Pin','Bolt')) and arm.Shape.BoundBox.intersect(pin.Shape.BoundBox):
                arm.Shape = arm.Shape.cut(pin.Shape)
d.recompute()
shapes = [o.Shape for o in d.Objects if o.TypeId=='Part::Feature']
assert all(s.isValid() and len(s.Solids)==1 for s in shapes)
compound = Part.makeCompound(shapes)
compound.exportStep(str(out/'CNC_Machine.step'))
save(d,out/'CNC_Machine')
for path in out.rglob('*.FCStd'):
    doc = App.openDocument(str(path))
    for obj in doc.Objects:
        if obj.TypeId=='Part::Feature':
            assert obj.Shape.isValid() and obj.Shape.Volume>0
        if hasattr(obj,'Mesh'):
            assert obj.Mesh.CountFacets>0
    App.closeDocument(doc.Name)
check = Part.read(str(out/'CNC_Machine.step'))
assert len(check.Solids)==len(shapes) and check.isValid()
print('Verified',len(shapes),check.BoundBox)
