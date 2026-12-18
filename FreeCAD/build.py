"""Run with FreeCAD's Python environment or from its Python console."""
from pathlib import Path
from math import sin, pi
import FreeCAD as App, Part, Mesh
V, R = App.Vector, App.Rotation
X,Y,Z = V(1,0,0),V(0,1,0),V(0,0,1)
out = Path(__file__).resolve().parent
root = out.parent
parts = out/'Parts'
parts.mkdir(exist_ok=True)
library = {}
def save(doc, path):
    if path.name in ('Control_Cabinet','CNC_Machine','Cable_Boom','Slat_Bed','Torch_Mount','Z_Torch_Slide','Carriage_Bearings','Boom_Articulation'):
        for obj in doc.Objects:
            if obj.TypeId in ("Part::Feature","App::Part","App::DocumentObjectGroup"):
                obj.Visibility = True
        if path.name == 'Control_Cabinet':
            for obj in doc.MetalCabinet.Group:
                if obj.Name.startswith(('DoorHinge','CabinetDoor','DoorLatch','LatchLever')):
                    obj.Visibility = False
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

# One continuous plate covers both 16 mm arms from end to end.
thickness = 3
def slot(x,y,length):
    # Rounded 12 x 9 opening with 3 mm between arc centres.
    web = Part.makeBox(3,9,length,V(x-1.5,y-4.5,0))
    for dx in (-1.5,1.5):
        web = web.fuse(Part.makeCylinder(4.5,length,V(x+dx,y,0)))
    return web.removeSplitter()

bearing_plate = Part.makeBox(72,240,thickness)
for y in (40,200):
    bearing_plate = bearing_plate.cut(Part.makeBox(12,26,5,V(30,y-13,-1)))
for y in (20,220):
    for x in (9,63):
        bearing_plate = bearing_plate.cut(slot(x,y,5).translated(V(0,0,-1)))
d = App.newDocument('Component')
d.addObject('Part::Feature','Bearing_Plate').Shape = bearing_plate
save(d,parts/'Bearing_Plate')
bearing_plate.exportStep(str(parts/'Bearing_Plate.stp'))
exported = Part.read(str(parts/'Bearing_Plate.stp'))
assert exported.isValid() and abs(exported.Volume-bearing_plate.Volume)<1e-5

# Local X runs down the side face after rotation about Y.
side_plate = Part.makeBox(70,240,thickness)
for y in (20,220):
    side_plate = side_plate.cut(Part.makeBox(12,26,5,V(29,y-13,-1)))
for x in (8,62):
    for y in (40,200):
        side_plate = side_plate.cut(slot(x,y,5).translated(V(0,0,-1)))
d = App.newDocument('Component')
d.addObject('Part::Feature','Side_Bearing_Plate').Shape = side_plate
save(d,parts/'Side_Bearing_Plate')
side_plate.exportStep(str(parts/'Side_Bearing_Plate.stp'))
exported = Part.read(str(parts/'Side_Bearing_Plate.stp'))
assert exported.isValid() and abs(exported.Volume-side_plate.Volume)<1e-5

def integrated_mount(motor):
    # The imported top retains its pilot and fastener pattern. Replace the
    # old tube-end screw holes below it with a solid neck to the truck.
    name = 'Motor_Plate' if motor else 'BB_Metal_Holder'
    width = 56 if motor else 32
    rot = R(Z,-90)*R(Y,180)
    top = library[name].copy()
    origin = V(3,120,142.2102) if motor else V(0,120,89)
    top.Placement = App.Placement(origin,rot).multiply(top.Placement)
    top = top.common(Part.makeBox(3,240,100,V(0,0,107)))
    neck = Part.makeBox(3,width,37,V(0,120-width/2,70))
    base = side_plate.copy()
    base.Placement = App.Placement(V(0,0,70),R(Y,90))
    shape = base.fuse(neck).fuse(top).removeSplitter()
    assert shape.isValid() and len(shape.Solids)==1 and shape.BoundBox.ZMax>150
    return shape

mounts = {}
for direction, name in [(-1,'Bearing_Support_Side_Plate'),(1,'Stepper_Side_Plate')]:
    shape = integrated_mount(direction==1)
    mounts[direction] = (name,shape)
    doc = App.newDocument('Component')
    doc.addObject('Part::Feature',name).Shape = shape
    save(doc,parts/name)
    shape.exportStep(str(parts/(name+'.stp')))
    check = Part.read(str(parts/(name+'.stp')))
    assert check.isValid() and abs(check.Volume-shape.Volume)<1e-4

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

def threaded_bolt():
    # M8 x 1.25, simplified helical thread on the nut end.
    blank = Part.makeCylinder(4,20,V(0,0,80))
    blank.rotate(V(),V(0,0,1),75)
    path = Part.makeHelix(1.25,22.5,3.32)
    points = [V(r,0,z) for r,z in [(4.1,-.52),(3.32,-.035),(3.32,.035),(4.1,.52),(4.1,-.52)]]
    cutter = path.makePipeShell([Part.makePolygon(points)],True,True)
    cutter.translate(V(0,0,78.75))
    return blank.toNurbs().cut(cutter,0.0001).fuse(Part.makeCylinder(4,80))

bolt = threaded_bolt()
assert 4800 < bolt.Volume < 5000 and bolt.isValid()

def horizontal_axle(x,y,z,direction):
    axis = X*direction
    centre = V(x,y,z)
    def hexagon(offset,length):
        end = centre + axis*offset
        points = [end+R(X,a).multVec(Y*7.50555) for a in range(0,360,60)]
        return Part.Face(Part.makePolygon(points+[points[0]])).extrude(axis*length)

    screw = bolt.copy()
    screw.Placement = App.Placement(centre-axis*44.6,R(Z,axis))
    add('HorizontalBolt',screw.fuse(hexagon(-49.9,5.3)),'M8 x 100, pitch 1.25 mm')
    nut = hexagon(44.6,6.5).cut(Part.makeCylinder(4.1,8,centre+axis*44,axis))
    add('HorizontalNut',nut,'M8, simplified bore')
    for side in signs:
        shaft('HorizontalWasher',centre+axis*(43.8*side),X,1.6,8,4.2)
        shaft('HorizontalSpacer',centre+axis*(11.25*side),X,15.5,5.5,4.1)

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
            # Simplified M8 through screw and nut, without thread detail.
            y = bridge+100*j
            shaft('AxleScrew',(u,y,941),Z,90,4)
            shaft('ScrewHead',(u,y,990),Z,8,6.5)
            vertices = [V(u,y,903.5)+R(Z,a).multVec(V(7.5,0,0)) for a in range(0,360,60)]
            nut = Part.Face(Part.makePolygon(vertices+[vertices[0]])).extrude(Z*6.5)
            add('AxleNut',nut.cut(Part.makeCylinder(4,8,V(u,y,902),Z)))
        shaft('TopBottomRoller',(x,bridge+80*j,z),X,7,11,4)
        horizontal_axle(x,bridge+80*j,z,i)
        for k in signs:
            box('SideBacking',(x+37.5*k,bridge,z),5,240,16)
    # The slots continue through both tube walls and the side backing strips.
    for arm in list(assembly.Group):
        if not arm.Name.startswith(('RollerArm','SideBacking')):
            continue
        c = arm.Shape.BoundBox.Center
        for end in signs:
            horizontal = slot(0,0,100)
            horizontal.Placement = App.Placement(V(x-50,bridge+80*end,c.z),R(Y,90))
            arm.Shape = arm.Shape.cut(horizontal)
            if arm.Name.startswith('RollerArm'):
                arm.Shape = arm.Shape.cut(slot(c.x,bridge+100*end,100).translated(Z*898))
    for face, offset in [('Left',-43), ('Right',40)]:
        if offset*i > 0:
            name, mount = mounts[i]
            add(name,mount.translated(V(x+offset,bridge-120,913)),name+'.stp')
        else:
            placed = side_plate.copy()
            placed.Placement = App.Placement(V(x+offset,bridge-120,983),R(Y,90))
            add(face+'SideBearingPlate',placed,'Side_Bearing_Plate.stp, 3 mm steel')
    shaft('DriveNut',(screw,bridge,948),Y,32,8,4)
    box('NutMount',(i*834.1051,bridge,948),2.2102,32,24)
    for level, z in [('Upper',983), ('Lower',913-thickness)]:
        placed = bearing_plate.copy()
        placed.translate(V(x-36,bridge-120,z))
        add(level+'BearingPlate',placed,'Bearing_Plate.stp, 3 mm steel')

group('Bridge')
# 32 mm cross rails seat against the outside faces of the two plates.
centre = 948
pitch = 35 + thickness + 16
upper = centre + pitch
for level in signs:
    z = centre+level*pitch
    tube('CrossRail',(-828,bridge,z),(828,bridge,z))
    rail = assembly.Group[-1]
    rail.Source = 'Welded to both horizontal bearing plates, weld beads omitted'
    prefix = 'UpperBearingPlate' if level > 0 else 'LowerBearingPlate'
    for truck in (d.LeftTruck,d.RightTruck):
        seat, = [part for part in truck.Group if part.Name.startswith(prefix)]
        assert rail.Shape.distToShape(seat.Shape)[0] < 1e-6

lead = upper+53.2102
shaft('LeadScrew',(0,bridge,lead),X,1660,4)
box('Motor',(871,bridge,lead),76,56,56)
shaft('Coupler',(810,bridge,lead),X,30,10,4)
plate('BB_Plastic_Holder',(-833,bridge,lead),R(Z,90))
shaft('Bearing',(-839.5,bridge,lead),X,7,11,4)

# Axles use a smooth bearing seat with M8 threaded ends.
def threaded_section(length,step):
    blank = Part.makeCylinder(4,length)
    blank.rotate(V(),Z,75)
    path = Part.makeHelix(step,length+2*step,3.32)
    points = [V(r,0,z*step) for r,z in [(4.1,-.416),(3.32,-.028),(3.32,.028),(4.1,.416),(4.1,-.416)]]
    tool = path.makePipeShell([Part.makePolygon(points)],True,True)
    tool.translate(-Z*step)
    result = blank.toNurbs().cut(tool,0.0001)
    assert len(result.Solids)==1 and result.isValid() and 43 < result.Volume/length < 46
    return result

end_thread = threaded_section(12.5,1.25)
def stud(length):
    middle = Part.makeCylinder(4,length-25,Z*12.5)
    result = middle.fuse(end_thread).fuse(end_thread.translated(Z*(length-12.5)))
    assert len(result.Solids)==1 and result.isValid()
    return result

studs = {length:stud(length) for length in (100,65)}
def axle(origin,axis,length):
    rod = studs[length].copy()
    rod.Placement = App.Placement(origin,R(Z,axis))
    add('CarriageStud',rod,'M8 x %d, 1.25 mm pitch at both ends'%length)

def axle_nut(p,axis):
    corners = [p+R(axis,a).multVec(X*7.50555) for a in range(0,360,60)]
    nut = Part.Face(Part.makePolygon(corners+[corners[0]])).extrude(axis*6.5)
    add('CarriageNut',nut.cut(Part.makeCylinder(4.1,8,p-axis,axis)))

group('Carriage')
cx = -110
plate('CNC_Cutter_Plate',(cx,bridge-38,centre))
for j in signs:
    z = centre+(pitch+27)*j
    for k in signs:
        y = bridge+k*27
        tube('CarriageArm',(cx-120,y,z),(cx+120,y,z),16)
        arm = assembly.Group[-1]
        for x in (cx-70,cx+70):
            arm.Shape = arm.Shape.cut(Part.makeCylinder(4.25,18,V(x,y-9,z),Y))
        arm.Shape = arm.Shape.cut(Part.makeCylinder(4.25,18,V(cx+100*j,y,z-9)))
        # Two front-to-back axles on each rail.
        p = V(cx+70*k,bridge,z)
        shaft('CarriageRoller',p,Y,7,11,4)
        axle(p-Y*55,Y,100)
        for side in signs:
            shaft('InnerRaceSpacer',p+Y*side*11.25,Y,15.5,5.5,4.1)
        shaft('ZBackSpacer',p-Y*38.5,Y,1,7,4.2)
        for offset in (-44.8,35.8):
            shaft('CarriageWasher',p+Y*offset,Y,1.6,8,4.2)
        axle_nut(p-Y*52.1,Y)
        axle_nut(p+Y*36.6,Y)
        # Side rollers are staggered between the upper and lower rails.
        p = V(cx+100*j,y,z)
        inward = -Z*j
        axle(p-inward*20,inward,65)
        shaft('CarriageSideRoller',p+inward*27,Z,7,11,4)
        shaft('InnerRaceSpacer',p+inward*15.75,Z,15.5,5.5,4.1)
        for offset in (-8.8,31.3):
            shaft('CarriageWasher',p+inward*offset,Z,1.6,8,4.2)
        axle_nut(p-inward*16.1,inward)
        axle_nut(p+inward*32.1,inward)
plate('Rotor_Arm_Connector_Plate',(cx,bridge,upper+35),R(X,90))
# Four slotted connector seats over the upper arms. The 3 mm space
# between the tubes and rail must stay clear of nuts and bolt ends.
for arm in list(d.Carriage.Group):
    if not arm.Name.startswith('CarriageArm'):
        continue
    c = arm.Shape.BoundBox.Center
    if c.z<centre:
        continue
    for side in signs:
        seat = V(cx+50*side,c.y,c.z+8)
        arm.Shape = arm.Shape.cut(Part.makeCylinder(3.3,4,seat-3*Z,Z))
        insert = Part.makeBox(22,11.5,11.5,seat-V(11,5.75,13.5))
        add('ArmInsert',insert.cut(Part.makeCylinder(3,14,seat-14*Z,Z)),
            'Tapped M6, nominal thread envelope. Insert before installing axles.')
        shaft('LinkWasher',seat+3.8*Z,Z,1.6,8,3.2)
        shaft('LinkScrew',seat-3.4*Z,Z,16,3)
        head = Part.makeCylinder(5,6,seat+4.6*Z,Z)
        hexagon = [seat+7.6*Z+R(Z,a).multVec(X*(5/3**.5)) for a in range(0,360,60)]
        recess = Part.Face(Part.makePolygon(hexagon+[hexagon[0]])).extrude(4*Z)
        add('LinkSocket',head.cut(recess))
for part in d.Carriage.Group:
    if part.Name.startswith(('ArmInsert','LinkWasher','LinkScrew','LinkSocket')):
        for obj in d.Objects:
            if obj.TypeId=='Part::Feature' and obj!=part and obj.Shape.BoundBox.intersect(part.Shape.BoundBox):
                assert obj.Shape.common(part.Shape).Volume<1e-5,(part.Name,obj.Name)
shaft('DriveNut',(cx,bridge,lead),X,40,8,4)
box('NutSupport',(cx,bridge,upper+41.6051),40,20,7.2102)

# Photo-based Z stage. The back plate shares the four front carriage studs.
group('ZFixed')
guide_offset = 90
guide_radius = 4
guide_length = 400
back_bottom = 800
back_height = 600
back_top = back_bottom + back_height
guide_bottom = back_bottom - 40
support_bottom = max(back_bottom,guide_bottom)
support_top = min(back_top,guide_bottom+guide_length)
mount_width, mount_height = 40, 35
stage_y = bridge-74
slide_height = 948
back = Part.makeBox(260,5,back_height,V(cx-130,bridge-44,back_bottom))
for i in signs:
    for j in signs:
        back = back.cut(Part.makeCylinder(4.5,7,V(cx+70*i,bridge-45,centre+81*j),Y))
add('ZBackPlate',back)
for i in signs:
    x = cx+i*guide_offset
    shaft('ZGuideRod',(x,stage_y,guide_bottom+guide_length/2),Z,guide_length,guide_radius)
    for base in (support_bottom,support_top-mount_height):
        support = Part.makeBox(mount_width,42,mount_height,
                               V(x-mount_width/2,stage_y-12,base))
        bore = Part.makeCylinder(guide_radius,mount_height+2,V(x,stage_y,base-1))
        add('ZGuideSupport',support.cut(bore))
# The screw follows the rod span. Each segment contains 10 complete turns.
screw_length = 400
screw_bottom = guide_bottom
screw_top = screw_bottom+screw_length
section = threaded_section(20,2)
screw = section.fuse([section.translated(Z*20*i) for i in range(1,screw_length//20)],.0001)
assert abs(screw.optimalBoundingBox().ZLength-screw_length)<.001
add('ZLeadScrew',screw.translated(V(cx,stage_y,screw_bottom)),'Ø8, 2 mm pitch, 400 mm long')
for z in (support_bottom+20,support_top-20):
    block = Part.makeBox(42,44,12,V(cx-21,stage_y-14,z-6))
    add('ZScrewSupport',block.cut(Part.makeCylinder(11,14,V(cx,stage_y,z-7))))
    shaft('ZSupportBearing',(cx,stage_y,z),Z,12,11,4.1)
shaft('ZCoupling',(cx,stage_y,screw_top),Z,24,10,4.1)
shaft('ZMotorShaft',(cx,stage_y,screw_top+15),Z,30,2.5)
mount = Part.makeBox(52,56,4,V(cx-26,stage_y-26,screw_top+26))
add('ZMotorBracket',mount.cut(Part.makeCylinder(12,6,V(cx,stage_y,screw_top+25))))
# Extend the side flanges down to the plate alongside the upper screw support.
for i in signs:
    foot = min(back_top-40,screw_top-40)
    flange = Part.makeBox(4,48,50,V(cx+i*24-2,stage_y-18,screw_top+30))
    rib = Part.makeBox(4,42,screw_top+26-foot,V(cx+i*24-2,stage_y-12,foot))
    add('ZMotorFlange',flange)
    add('ZMotorRib',rib)
box('ZStepper',(cx,stage_y,screw_top+54),42,42,48)

group('ZMoving')
face_y = stage_y-16
front = Part.makeBox(230,5,240,V(cx-115,face_y-5,slide_height-120))
for side in signs:
    x = cx+side*guide_offset
    for row in signs:
        z = slide_height+row*50
        block = Part.makeBox(34,32,36,V(x-17,face_y,z-18))
        block = block.cut(Part.makeCylinder(9.5,38,V(x,stage_y,z-19)))
        shaft('ZLinearBearing',(x,stage_y,z),Z,36,9.5,guide_radius)
        for dx in (-12,12):
            for dz in (-11,11):
                p = V(x+dx,face_y-5,z+dz)
                hole = Part.makeCylinder(2.1,14,p-Y,Y)
                front = front.cut(hole)
                block = block.cut(hole)
                shaft('ZBlockScrew',p+Y*6,Y,12,2)
                shaft('ZSocketHead',p-Y*2,Y,4,3.5)
        add('ZSliderBlock',block)
nut = Part.makeBox(32,32,26,V(cx-16,face_y,slide_height-13))
for x in (cx-10,cx+10):
    for z in (slide_height-8,slide_height+8):
        p = V(x,face_y-5,z)
        drill = Part.makeCylinder(2.1,14,p-Y,Y)
        front = front.cut(drill)
        nut = nut.cut(drill)
        shaft('ZNutScrew',p+Y*6,Y,12,2)
        shaft('ZSocketHead',p-Y*2,Y,4,3.5)
# Removable split holder, handle along +X. Measured grip diameter.
group('TorchMount')
grip_diameter = 21.0
grip_radius = grip_diameter/2
liner = 2
assert 20 <= grip_diameter <= 30
plate_y = face_y-5
bolt_z = slide_height-90
mount_z = bolt_z-24  # Reach the recessed slats with the same slide holes.
jaw_x = cx+46
grip_y = plate_y-48
origin = V(jaw_x,grip_y,mount_z)
# Integral mounting flange and rear jaw. Leave a 2 mm split.
base = Part.makeBox(56,10,84,V(jaw_x-28,plate_y-10,mount_z-30))
base = base.fuse(Part.makeBox(18,37,60,origin+V(-9,1,-30))).removeSplitter()
cap = Part.makeBox(18,21,60,origin+V(-9,-22,-30))
bore = Part.makeCylinder(grip_radius+liner,20,origin-10*X,X)
base,cap = base.cut(bore),cap.cut(bore)
def holder_hex(name,p,height,flat,inside):
    pts = [p+R(Y,a).multVec(X*(flat/3**.5)) for a in range(0,360,60)]
    solid = Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(Y*height)
    if inside:
        solid = solid.cut(Part.makeCylinder(inside,height+2,p-Y,Y))
    add(name,solid)
for side in signs:
    p = V(jaw_x+side*17,plate_y,bolt_z)
    # 7.6 x 23.6 mm slots in the flange, round holes in the slide.
    slot_cut = Part.makeBox(7.6,12,16,p+V(-3.8,-11,-8))
    for end in signs:
        slot_cut = slot_cut.fuse(Part.makeCylinder(3.8,12,p-11*Y+end*8*Z,Y))
    base = base.cut(slot_cut)
    front = front.cut(Part.makeCylinder(3.3,7,p-Y,Y))
    shaft('HolderWasher',p-10.8*Y,Y,1.6,7,3.2)
    shaft('HolderBoltM6',p+.9*Y,Y,25,3)
    holder_hex('HolderHead',p-15.6*Y,4,10,0)
    holder_hex('HolderNut',p+5*Y,5,10,3.1)
    # M5 x 35, nominal tapped holes shown at major diameter.
    q = origin+side*23*Z
    cap = cap.cut(Part.makeCylinder(2.75,24,q-23*Y,Y))
    base = base.cut(Part.makeCylinder(2.5,16,q,Y))
    shaft('ClampScrewM5',q-4.5*Y,Y,35,2.5)
    head = Part.makeCylinder(4.25,5,q-27*Y,Y)
    pts = [q-28*Y+R(Y,a).multVec(X*(4/3**.5)) for a in range(0,360,60)]
    add('ClampSocket',head.cut(Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(4*Y)))
    pad = bore.cut(Part.makeCylinder(grip_radius,22,origin-11*X,X))
    pad = pad.common(Part.makeBox(18,20,40,origin+V(-9,1 if side>0 else -21,-20)))
    add('GripLiner',pad)
add('HolderBase',base)
add('HolderCap',cap)
# Separate illustrative torch for fitting review. No trigger actuation.
group('TorchReference')
shaft('TorchGrip',(cx+90,grip_y,mount_z),X,120,grip_radius)
shaft('TorchHead',(cx,grip_y,mount_z-7),Z,42,14)
add('TorchNeck',Part.makeCylinder(8,20,V(cx+10,grip_y,mount_z),X).cut(d.TorchHead.Shape))
add('TorchCup',Part.makeCone(10,14,26,V(cx,grip_y,mount_z-54)))
shaft('TorchTip',(cx,grip_y,mount_z-57),Z,6,4)
box('TorchSwitch',(cx+112,grip_y,mount_z+grip_radius+4),28,12,8)
box('TorchLever',(cx+90,grip_y,mount_z+grip_radius+10),64,10,4)
shaft('TorchBoot',(cx+162,grip_y,mount_z),X,24,11)
assembly = d.ZMoving
add('ZTorchPlate',front)
add('ZTravelNut',nut.cut(Part.makeCylinder(4.1,28,V(cx,stage_y,slide_height-14))))

# Export independently inspectable subassemblies with the machine placements.
def save_detail(name,groups):
    doc = App.newDocument(name)
    for source in groups:
        folder = doc.addObject('App::DocumentObjectGroup',source.Name)
        for obj in source.Group:
            copy = doc.addObject('Part::Feature',obj.Name)
            copy.Shape = obj.Shape
            folder.addObject(copy)
    save(doc,parts/name)

save_detail('Carriage_Bearings',[d.Carriage])
for obj in d.TorchMount.Group+d.TorchReference.Group:
    for other in d.Objects:
        if other.TypeId=='Part::Feature' and other!=obj and obj.Shape.BoundBox.intersect(other.Shape.BoundBox):
            assert obj.Shape.common(other.Shape).Volume<1e-5,(obj.Name,other.Name)
save_detail('Z_Torch_Slide',[d.ZFixed,d.ZMoving,d.TorchMount,d.TorchReference])
save_detail('Torch_Mount',[d.TorchMount,d.TorchReference])
for filename,shape in [('Torch_Mount_Base',base),('Torch_Mount_Cap',cap),('Z_Torch_Plate',front)]:
    path = str(parts/(filename+'.stp'))
    shape.exportStep(path)
    restored = Part.read(path)
    assert restored.isValid() and abs(restored.Volume-shape.Volume)<.001

for plate_obj in d.Objects:
    if 'BearingPlate' in plate_obj.Name or plate_obj.Name.startswith(('AxleScrew','AxleNut','ScrewHead','Horizontal','SideBacking','Stepper_Side','Bearing_Support','CrossRail')):
        for part in d.Objects:
            if part.TypeId == "Part::Feature" and part.Name != plate_obj.Name and plate_obj.Shape.BoundBox.intersect(part.Shape.BoundBox):
                assert plate_obj.Shape.common(part.Shape).Volume < 1e-6, (plate_obj.Name,part.Name)
# Rear face is +Y. Flat bars bear on the rear frame and diagonal brace.
group('MetalCabinet')
bar = Part.makeBox(40,6,482)
for z in (30,370):
    bar = bar.cut(Part.makeCylinder(4.5,8,V(20,-1,z),Y))
bar.exportStep(str(parts/'Cabinet_Mount_Bar.stp'))
bar_check = Part.read(str(parts/'Cabinet_Mount_Bar.stp'))
assert bar_check.isValid() and abs(bar_check.Volume-bar.Volume)<1e-5

body = Part.makeBox(300,198,400,V(-806,1006,350))
body = body.cut(Part.makeBox(296,197,396,V(-804,1008,352)))
for x in (-766,-546):
    add('CabinetMountBar',bar.translated(V(x-20,1000,350)),'Cabinet_Mount_Bar.stp')
    for z in (380,720):
        body = body.cut(Part.makeCylinder(4.5,4,V(x,1005,z),Y))
        # Simplified M8 x 20 mounting hardware with heads inside the cabinet.
        shaft('MountBolt',(x,998,z),Y,20,4)
        shaft('MountHead',(x,1012,z),Y,8,6.5)
        vertices = [V(x,1000,z)+R(Y,a).multVec(X*7.50555) for a in range(0,360,60)]
        nut = Part.Face(Part.makePolygon(vertices+[vertices[0]])).extrude(-Y*6.5)
        add('MountNut',nut.cut(Part.makeCylinder(4.1,8,V(x,993,z),Y)))
# Estimated bottom cable entry visible in the photo.
body = body.cut(Part.makeBox(200,60,4,V(-756,1076,349)))
add('CabinetBody',body,'2 mm sheet metal')
box('CabinetDoor',(-656,1205,550),298,2,398)
shaft('DoorLatch',(-770,1211,550),Y,10,13)
box('LatchLever',(-770,1218,535),10,4,40)
# Each hinge has a fixed lower leaf and a moving upper leaf.
for z in (415,685):
    for moving in (False,True):
        base = z if moving else z-20
        leaf = (Part.makeBox(26,3,20,V(-527,1206,base)) if moving else
                Part.makeBox(5,23,20,V(-506,1186,base)))
        knuckle = Part.makeCylinder(5,20,V(-501,1209,base))
        add('DoorHinge' if moving else 'BodyHinge',leaf.fuse(knuckle).removeSplitter())
for obj in assembly.Group:
    for other in d.Objects:
        if other.TypeId == 'Part::Feature' and obj.Name != other.Name and obj.Shape.BoundBox.intersect(other.Shape.BoundBox):
            assert obj.Shape.common(other.Shape).Volume < 1e-6, (obj.Name,other.Name)
# Approximate component layout from the open cabinet photo.
# Positive X appears on the left when looking into the rear door.
group('CabinetInterior')
box('PanelBackplate',(-656,1021,550),260,2,360)
for x in (-776,-536):
    for z in (390,710):
        shaft('PanelSpacer',(x,1014,z),Y,12,5)
# TB6600 reference envelope mounted edge-on, terminals facing the door.
for x in (-583,-630,-677,-724):
    box('DriverFoot',(x,1024,672),36,4,96)
    box('TB6600Driver',(x,1052.5,672),36,53,88)
    box('DriverTerminal',(x+11,1086,672),12,14,80)
    for j in range(12):
        shaft('DriverContact',(x+11,1093.5,639+6*j),Y,1,2)
# Four vertical supply envelopes. Reuse each perforation pattern.
def vent_cover(width,round_holes):
    cover = Part.makeBox(width,1,158,V(-width/2,0,0))
    holes = []
    for row in range(15):
        for col in range(3+int(round_holes)):
            c = V(10*(col-1)-5*int(round_holes),-1,9+10*row)
            if round_holes:
                hole = Part.makeCylinder(3.4,3,c,Y)
            else:
                pts = [c+R(Y,a).multVec(Z*4.6) for a in range(0,360,60)]
                hole = Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(Y*3)
            holes.append(hole)
    return cover.cut(holes)
for width,centres in [(36,(-582,-634,-686)),(42,(-747,))]:
    grille = vent_cover(width,width==42)
    for x in centres:
        # Solid internal volume set back from the vent openings.
        box('SupplyCore',(x,1069,526),width-2,94,158)
        for side in signs:
            box('SupplyWall',(x+side*(width-1)/2,1070.5,526),1,97,158)
        add('SupplyGrille',grille.translated(V(x,1119,447)),'Photo estimate, ratings unknown')
        box('SupplyTerminal',(x,1070,611),width-4,96,12)
# Inside left wall as viewed from the rear. Two 12-way connector strips with a 6 mm gap at the centre.
for base in (424,550):
    box('TerminalStrip12Way',(-518,1080,base+60),20,20,120)
    for j in range(12):
        for y in (1075,1085):
            shaft('TerminalScrew',(-529,y,base+5+10*j),-X,2,3)
# G-code controller. Four populated sockets assumed for the layout.
box('ControllerMount',(-666,1025,407),86,6,62)
box('ArduinoUno',(-666,1029,407),68.6,2,53.4)
for z in (386,428):
    box('ShieldHeader',(-666,1036,z),62,12,4)
box('CNCShieldV3_0',(-666,1043,407),68.6,2,53.4)
# Reference A4988 footprint, two socket rows, IC and trimmer.
for x in (-690,-674,-658,-642):
    for side in signs:
        box('CarrierSocket',(x+side*6.35,1048,413),2.54,8,20.32)
    box('A4988Carrier',(x,1052.8,413),15.24,1.6,20.32)
    box('DriverIC',(x,1054.35,415),5,1.5,5)
    shaft('CurrentTrimmer',(x,1055,407),Y,2.8,2)
    box('MotorHeader',(x,1048,398),10.16,8,2.54)
box('ControllerTerminal',(-636,1050,390),7,12,12)
for obj in assembly.Group:
    for other in d.MetalCabinet.Group+assembly.Group:
        if obj!=other and obj.Shape.BoundBox.intersect(other.Shape.BoundBox):
            assert obj.Shape.common(other.Shape).Volume < 1e-6,(obj.Name,other.Name)
save_detail('Control_Cabinet',[d.MetalCabinet,d.CabinetInterior])
# Rear-right plasma shelf. The long edge runs along the rear frame. Controls face -X.
group('PlasmaMount')
deck_width,deck_depth,deck_thickness = 360,520,4
deck_x,deck_y,deck_z = 806-deck_depth/2,1032,350
# Rotate the existing plate and cutter together about the vertical axis.
# Local +Y points out of the control panel and maps to machine -X.
turn = App.Placement(V(deck_x+deck_depth/2,deck_y+deck_width/2,0),R(Z,90))
deck = Part.makeBox(deck_width,deck_depth,deck_thickness)
for side in signs:
    x = deck_width/2 + side*(deck_width/2-58)
    for y in (100,deck_depth-100):
        slot_tool = Part.makeBox(10,40,deck_thickness+2,V(x-5,y-20,-1))
        for end in signs:
            slot_tool = slot_tool.fuse(Part.makeCylinder(5,deck_thickness+2,V(x,y+end*20,-1)))
        deck = deck.cut(slot_tool.removeSplitter())
deck.exportStep(str(parts/'Plasma_Base_Plate.stp'))
plate_check = Part.read(str(parts/'Plasma_Base_Plate.stp'))
assert plate_check.isValid() and abs(plate_check.Volume-deck.Volume)<1e-4
part_doc = App.newDocument('PlasmaBase')
part_doc.addObject('Part::Feature','Plasma_Base_Plate').Shape = deck
save(part_doc,parts/'Plasma_Base_Plate')
mounted_deck = deck.copy()
mounted_deck.Placement = turn.multiply(App.Placement(V(-deck_width/2,0,deck_z-deck_thickness),R()))
add('PlasmaBasePlate',mounted_deck,
    'Plasma_Base_Plate.stp')
for side in signs:
    x = deck_x + side*(deck_depth/2-16)
    tube('ShelfUpright',(x,1016,130),(x,1016,832))
    tube('ShelfArm',(x,deck_y,deck_z-deck_thickness-16),
         (x,deck_y+deck_width,deck_z-deck_thickness-16))
    corner = V(x-3,deck_y,deck_z-deck_thickness-32)
    outline = [corner,corner+Y*(deck_width-100),corner-Z*170,corner]
    add('ShelfGusset',Part.Face(Part.makePolygon(outline)).extrude(X*6),'6 mm steel')

# Photo-based fit model only. Dimensions exclude leads, fittings and handle.
group('CUT40CT')
case_w,case_d,case_h = 200,420,280
front_y = deck_depth-30
rear_y = front_y-case_d
base_z = deck_z+12
mid_y = (front_y+rear_y)/2
case = Part.makeBox(case_w,case_d-12,case_h,V(-case_w/2,rear_y,base_z))
case = case.makeFillet(8,[e for e in case.Edges if e.Length==case_d-12])
add('CutterCase',case,'MAC AFRIC CUT 40CT, illustrative enclosure')
panel = Part.makeBox(case_w,12,case_h,V(-case_w/2,front_y-12,base_z))
add('CutterPanel',panel.makeFillet(8,[e for e in panel.Edges if e.Length==12]))
for side in signs:
    for y in (rear_y+25,front_y-25):
        box('CutterFoot',(side*(case_w/2-25),y,deck_z+6),32,38,12)
    shaft('CutterDial',(side*46,front_y+9,base_z+203),Y,18,17)
    shaft('CutterIndicator',(side*13,front_y+2,base_z+243),Y,4,5)
    shaft('CutterSocket',(side*56,front_y+14,base_z+28),Y,28,18)
    for row in range(8):
        box('CutterGrille',(side*44,front_y+2,base_z+67+10*row),68,4,4)
    for row in range(12):
        box('CutterLouvre',(side*(case_w/2+1),front_y-120,base_z+55+10*row),2,90,4)
    box('CutterHandleEnd',(0,mid_y+side*68,base_z+case_h+17),26,16,34)
box('CutterHandle',(0,mid_y,base_z+case_h+42),26,152,16)
shaft('CutterTriggerSocket',(0,front_y+5,base_z+28),Y,10,10,7)
for component in d.CUT40CT.Group:
    component.Placement = turn.multiply(component.Placement)
for obj in d.PlasmaMount.Group+d.CUT40CT.Group:
    for other in d.Objects:
        if other.TypeId=='Part::Feature' and other!=obj and obj.Shape.BoundBox.intersect(other.Shape.BoundBox):
            assert obj.Shape.common(other.Shape).Volume < 1e-5, (obj.Name,other.Name)
save_detail('Plasma_Mount',[d.PlasmaMount,d.CUT40CT])

# Measured link envelope is 60 mm wide by 60 mm long. The overlapping
# ends make the assumed pivot pitch shorter than the overall length.
group('LeftDragChain')
chain_x = -915
chain_z = 800
link_pitch = 36
bend_links = 8
radius = link_pitch/(2*sin(pi/(2*bend_links)))
fixed_y = 936
moving_y = bridge+36
straight_links = 50
lower_count = (straight_links*link_pitch+fixed_y-moving_y)/(2*link_pitch)
assert lower_count.is_integer() and 0 < lower_count < straight_links
lower_count = int(lower_count)
upper_z = chain_z+2*radius

link_width = 60
link_length = 60
clear_width = 50
wall = (link_width-clear_width)/2
ear_width = wall/2
ear_radius = (link_length-link_pitch)/2
half_pitch = link_pitch/2
web_length = link_pitch-2*ear_radius-2

def link_shape():
    # The full-width web stops 1 mm short of the neighbouring pivot disc.
    def crossbar(z):
        return Part.makeBox(clear_width,web_length,5,V(-clear_width/2,-web_length/2,z))
    shape = crossbar(-17.5)
    for side in signs:
        inside = side*clear_width/2
        cheek = Part.makeBox(wall,web_length,35,
                             V(min(inside,inside+side*wall),-web_length/2,-17.5))
        for end in signs:
            x = inside + (side*ear_width if end>0 else 0)
            ear = Part.makeBox(ear_width,half_pitch,2*ear_radius,
                               V(min(x,x+side*ear_width),min(0,end*half_pitch),-ear_radius))
            pivot = V(x,end*half_pitch,0)
            ear = ear.fuse(Part.makeCylinder(ear_radius,ear_width,pivot,X*side))
            cheek = cheek.fuse(ear).cut(Part.makeCylinder(3,ear_width,pivot,X*side))
        shape = shape.fuse(cheek)
    return shape.fuse(crossbar(12.5)).removeSplitter()

def chain_pivots(point):
    for side in signs:
        shaft('ChainPivot',point+X*(side*(clear_width+wall)/2),X,wall,3)

link = link_shape()
assert link.isValid() and len(link.Solids)==1
link.exportStep(str(parts/'Drag_Chain_Link.stp'))
link_check = Part.read(str(parts/'Drag_Chain_Link.stp'))
assert link_check.isValid() and abs(link_check.Volume-link.Volume)<1e-5
assert abs(link_check.BoundBox.XLength-link_width)<1e-5
assert abs(link_check.BoundBox.YLength-link_length)<1e-5
point = V(chain_x,fixed_y,chain_z)
angles = ([180]*lower_count +
          [180-(j+.5)*180/bend_links for j in range(bend_links)] +
          [0]*(straight_links-lower_count))
for angle in angles:
    rotation = R(X,angle)
    step = rotation.multVec(Y*link_pitch)
    placed = link.copy()
    placed.Placement = App.Placement(point+step*.5,rotation)
    add('ChainLink',placed,'Drag_Chain_Link.stp')
    chain_pivots(point)
    point = point+step
assert (point-V(chain_x,moving_y,upper_z)).Length < 1e-6
chain_pivots(point)

def chain_mount_holes(shape,y,z):
    # Paired transverse clearance holes, shared by shoe and support.
    for side in signs:
        centre = V(chain_x+side*17.5,y+21,z-25)
        shape = shape.cut(Part.makeCylinder(2.75,16,centre))
    return shape

# Full-length channel and four L supports on the outside of the left frame.
channel = Part.makeBox(82,2000,3,V(chain_x-41,-1000,779.5))
for dx in (-41,38):
    channel = channel.fuse(Part.makeBox(3,2000,20,V(chain_x+dx,-1000,782.5)))
add('ChainChannel',chain_mount_holes(channel.removeSplitter(),fixed_y,chain_z))
for y in (-900,-300,300,900):
    bracket = Part.makeBox(150,40,5,V(-956,y-20,774.5))
    bracket = bracket.fuse(Part.makeBox(5,40,52.5,V(-811,y-20,779.5)))
    add('ChainSupport',bracket.removeSplitter())

# End shoes mate with the free half of each link cheek. The moving shelf
# crosses above the lead screw and attaches to the left bearing support.
for moving in (False,True):
    y,z = (moving_y,upper_z) if moving else (fixed_y,chain_z)
    shoe = Part.makeBox(link_width,25,5,V(chain_x-link_width/2,y+11,z-17.5))
    for side in signs:
        x = chain_x+side*(clear_width/2 + (0 if moving else ear_width))
        pin = V(x,y,z)
        lug = Part.makeBox(ear_width,25,18,V(min(x,x+side*ear_width),y,z-9))
        lug = lug.fuse(Part.makeCylinder(9,ear_width,pin,X*side))
        lug = lug.fuse(Part.makeBox(ear_width,12,4,V(min(x,x+side*ear_width),y+13,z-13)))
        shoe = shoe.fuse(lug.cut(Part.makeCylinder(3,ear_width,pin,X*side)))
    shoe = chain_mount_holes(shoe.removeSplitter(),y,z)
    name = 'ChainMovingShoe' if moving else 'ChainFixedShoe'
    add(name,shoe)
    filename = 'Chain_Moving_Shoe.stp' if moving else 'Chain_Fixed_Shoe.stp'
    shoe.translated(V(-chain_x,-y,17.5-z)).exportStep(str(parts/filename))
shelf = Part.makeBox(115,19,4,V(-948,moving_y+11,upper_z-21.5))
shelf = shelf.fuse(Part.makeBox(4,19,15,V(-837,moving_y+11,upper_z-17.5)))
add('ChainGantryBracket',chain_mount_holes(shelf.removeSplitter(),moving_y,upper_z))
# Check all chain interfaces, including the return bend, in the displayed pose.
checked = [o for o in d.Objects if o.TypeId=='Part::Feature' and o not in assembly.Group]
for obj in assembly.Group:
    for other in checked:
        if obj.Shape.BoundBox.intersect(other.Shape.BoundBox):
            assert obj.Shape.common(other.Shape).Volume < 1e-5, (obj.Name,other.Name)
    checked.append(obj)

# Rear-right service boom. Model one common lead/hose envelope, in mm.
group('ServiceBoom')
mast = V(786,1212,0)
arm_z = 3100
tube('BoomMast',mast+350*Z,mast+3168*Z,40)
for height in (520,760):
    tube('BoomStandOff',(786,1032,height),(786,1192,height))
# Vertical pivots, mounted upright at the mast and inverted at the elbow.
from math import acos, atan2, cos, sin, pi
first_span,second_span = 900,850
tip = V(100,1268,0)
tip = tip*(120/tip.Length)
reach = tip-mast
azimuth = atan2(reach.y,reach.x)+acos((reach.Length**2+first_span**2-second_span**2)/(2*first_span*reach.Length))
first_dir = V(cos(azimuth),sin(azimuth),0)
elbow = mast+first_span*first_dir
second_dir = (tip-elbow)/second_span
assert abs(second_dir.Length-1)<1e-8
upper_z = 3236
# Assign each component to the rigid link that carries it.
fixed_link,inner_link,outer_link = [],[],[]
def pivot(at,axis,carrier,moving):
    begin = len(d.ServiceBoom.Group)
    shaft('PivotPad',at-5*axis,axis,10,45)
    shaft('PivotShoulder',at+5*axis,axis,10,14)
    shaft('PivotSpindle',at+58*axis,axis,96,10)
    shaft('PivotThread',at+117*axis,axis,22,10)
    shaft('RaceSpacer',at+58*axis,axis,72,14,10.1)
    shaft('PivotWasher',at+108*axis,axis,4,14,10.2)
    p = at+110*axis
    corners = [p+R(axis,a).multVec(X*(30/3**.5)) for a in range(0,360,60)]
    nut = Part.Face(Part.makePolygon(corners+[corners[0]])).extrude(axis*16)
    add('PivotLocknut',nut.cut(Part.makeCylinder(10.1,18,p-axis,axis)),'M20 retainer, thread simplified')
    carrier.extend(d.ServiceBoom.Group[begin:])
    begin = len(d.ServiceBoom.Group)
    body = Part.makeCylinder(30,96,at+10*axis,axis).cut(Part.makeCylinder(18,100,at+8*axis,axis))
    for station in (16,100):
        body = body.cut(Part.makeCylinder(21,12,at+(station-6)*axis,axis))
        shaft('PivotBearing',at+station*axis,axis,12,21,10)
    add('PivotHousing',body,'60 OD, 36 through, 42 x 12 bearing seats each end')
    moving.extend(d.ServiceBoom.Group[begin:])

pivot(mast+3178*Z,Z,fixed_link,inner_link)
pivot(elbow+3158*Z,-Z,inner_link,outer_link)
# Cope the root of each tube to its rotating barrel.
def boom_link(name,centre,vector,length,link):
    blank = Part.makeBox(length,40,40,V(0,-20,-20)).cut(Part.makeBox(length+2,36,36,V(-1,-18,-18)))
    blank.Placement = App.Placement(centre,R(Z,atan2(vector.y,vector.x)*180/pi))
    add(name,blank)
    item = d.ServiceBoom.Group[-1]
    item.Shape = item.Shape.cut(Part.makeCylinder(30,60,centre-30*Z,Z))
    link.append(item)

boom_link('InnerBoom',mast+upper_z*Z,first_dir,first_span+20,inner_link)
tube('ElbowRiser',elbow+3168*Z,elbow+3216*Z,40)
riser = d.ServiceBoom.Group[-1]
riser.Shape = riser.Shape.rotated(elbow,Z,azimuth*180/pi)
inner_link.append(riser)
boom_link('OuterBoom',elbow+arm_z*Z,second_dir,second_span+50,outer_link)
# Short feed for a 5 m sleeved lead. A suspended roller changes height
# as the lead slides over it. The balancer is a purchased assembly.
from math import sin, atan2, cos, hypot, pi
lead_length = 5000
radius = 120
inlet = V(100,1268,1250)
direction = V(-100,-1268,0)
run = direction.Length-2*radius
direction.normalize()
normal = Z.cross(direction)
# Shop parts use local hole axes, with smooth nominal bolt shanks.
def lead_hex(name,p,axis,flat,length,bore=0):
    u = (X if abs(axis.x)<.8 else Z).cross(axis)
    u.normalize()
    pts = [p+R(axis,a).multVec(u*flat/3**.5) for a in range(0,360,60)]
    hexagon = Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(axis*length)
    if bore:
        hexagon = hexagon.cut(Part.makeCylinder(bore,length+2,p-axis,axis))
    add(name,hexagon)
def through_bolt(p,axis,size,length,stack):
    flat = {6:10,8:13,10:17,16:24}[size]
    shaft('GuideBoltM'+str(size),p+axis*length/2,axis,length,size/2)
    lead_hex('GuideHead',p,-axis,flat,size*.65)
    lead_hex('GuideNut',p+axis*stack,axis,flat,size*.8,size/2+.1)

def split_guide(p):
    # Two identical halves with relieved entries. Split along the bore.
    stock = Part.makeBox(72,48,22,p-V(36,24,11))
    stock = stock.cut(Part.makeCylinder(16,24,p-Z*12,Z))
    stock = stock.makeFillet(5,[e for e in stock.Edges if abs(e.Length-32*pi)<.01])
    for sign in signs:
        c = p+X*(sign*27)-24*Y
        stock = stock.cut(Part.makeCylinder(3.3,50,c-Y,Y))
        through_bolt(c,Y,6,55,48)
    for dy in (-24,0):
        add('SplitFairlead',stock.common(Part.makeBox(74,24,24,p+V(-37,dy,-12))),
            'Polished split guide, Ø32 through, R5 entries')
tube('FeedRail',(60,1212,1200),(766,1212,1200),25)
split_guide(V(100,1268,1200))
box('FeedWeb',(100,1234.25,1200),20,19.5,20)
# The return guide sits above the handle exit, on a welded Z arm.
guide_z = 1390
exit_x = 174+radius
tube('LeadArm',(cx+78,bridge-54,1365),(cx+exit_x+10,bridge-54,1365),20)
tube('LeadReturn',(cx+exit_x,grip_y+24,1365),(cx+exit_x,bridge-64,1365),20)
split_guide(V(cx+exit_x,grip_y,1365))
def lead_geometry(x,y,h):
    # Circular shoulders and common tangent from rear eye to roller.
    slope = atan2(h-inlet.z,run)
    q = V(x+exit_x,y-143,0)
    w = q.Length
    v = h-90-guide_z
    assert v>2*radius
    lo,hi = 0,pi/2
    for _ in range(40):
        angle = (lo+hi)/2
        if (w-2*radius)*cos(angle)+2*radius > v*sin(angle):
            lo = angle
        else:
            hi = angle
    if w==0:
        angle = 0
    straight = hypot(w-2*radius*(1-cos(angle)),v-2*radius*sin(angle))
    length = (68+radius*pi/2+inlet.z-510+radius*pi+hypot(run,h-inlet.z)
              +90+2*radius*angle+straight)
    return length,slope,angle,straight

def roller_height(x,y,z):
    tail = guide_z-z-radius+radius*pi/2
    low,high = guide_z+331,arm_z-350
    for _ in range(40):
        h = (low+high)/2
        if lead_geometry(x,y,h)[0]+tail < lead_length:
            low = h
        else:
            high = h
    assert abs(lead_geometry(x,y,h)[0]+tail-lead_length)<.001
    return h

for x,y in [(-exit_x,143)]+[(i,j) for i in (-806,806) for j in (-1000,1000)]:
    for z in (810,936):
        print('Roller height',x,y,z,roller_height(x,y,z))
height = roller_height(cx,bridge,mount_z)
_,slope,angle,straight = lead_geometry(cx,bridge,height)
hub = -direction*radius+Z*height
# Flanged sheave. A toroidal cut leaves a 108 mm root radius.
def wheel_point(t,r):
    return hub+normal*t+Z*r
section = [wheel_point(t,r) for t,r in [(-19.5,10.1),(-19.5,130),(-14,130),(-14,122),(14,122),(14,130),(19.5,130),(19.5,10.1),(-19.5,10.1)]]
edges = [Part.Arc(a,wheel_point(0,108),b).toShape() if i==3 else Part.makeLine(a,b)
         for i,(a,b) in enumerate(zip(section,section[1:]))]
wheel = Part.Face(Part.Wire(edges)).revolve(hub,normal,360)
for a in range(0,360,60):
    wheel = wheel.cut(Part.makeCylinder(24,42,hub+R(normal,a).multVec(68*Z)-21*normal,normal))
add('LeadSheave',wheel,'Machined sheave, Ø260 x 39, R14 channel')
shaft('SheaveBush',hub,normal,40,10,8.1)
pin = hub+154*Z
for sign in signs:
    shaft('SheaveSpacer',hub+sign*24*normal,normal,8,13,8.2)
    cheek = Part.makeBox(6,40,194)
    cheek = cheek.makeFillet(8,[e for e in cheek.Edges if abs(e.Length-6)<.01])
    cheek.Placement = App.Placement(hub+(sign*31-3)*normal+20*direction-20*Z,R(X,normal))
    for centre,r in [(hub,8.2),(pin,5.3)]:
        cheek = cheek.cut(Part.makeCylinder(r,80,centre-40*normal,normal))
    add('SheaveCheek',cheek)
    shaft('EyeSpacer',pin+sign*17*normal,normal,22,9,5.3)
through_bolt(hub-34*normal,normal,16,85,68)
through_bolt(pin-34*normal,normal,10,80,68)
shaft('CordEye',pin,normal,12,13,5.3)
ferrule = Part.makeCylinder(5,22,pin,Z).cut(Part.makeCylinder(13,20,pin-10*normal,normal))
add('CordFerrule',ferrule)
# Bolt-on purchased spring reel. Interface is provisional pending selection.
top = V(hub.x,hub.y,arm_z-30)
reel_start = len(d.ServiceBoom.Group)
plate = Part.makeBox(160,110,10,top+V(-80,-55,0))
foot = Part.makeBox(146,100,6,top+V(-73,-50,-6))
for i in signs:
    for j in signs:
        p = top+V(i*62,j*38,0)
        hole = Part.makeCylinder(4.5,20,p-Z*8,Z)
        plate,foot = plate.cut(hole),foot.cut(hole)
        through_bolt(p-Z*6,Z,8,25,16)
add('ReelPlate',plate)
add('ReelFoot',foot)
add('SpringReel',Part.makeCylinder(55,58,top-59*Z-29*Y,Y).cut(foot))
for sign in signs:
    shaft('ReelCover',top-Z*59+31*sign*Y,Y,4,50)
    shaft('ReelHub',top-Z*59+36*sign*Y,Y,6,14)
cord_start = top-Z*126
add('ReelOutlet',Part.makeCylinder(8,25,cord_start,Z).cut(d.SpringReel.Shape))
shaft('ReelCord',(cord_start+pin+22*Z)/2,Z,cord_start.z-pin.z-22,2)
# Orient the foot bolt rows clear of the radial tube.
for component in d.ServiceBoom.Group[reel_start:]:
    component.Shape = component.Shape.rotated(top,Z,atan2(-second_dir.y,-second_dir.x)*180/pi)
    outer_link.append(component)
# The suspended block follows the moving tip in the rigid motion study.
outer_link.extend(d.ServiceBoom.Group[d.ServiceBoom.Group.index(d.LeadSheave):reel_start])
group('TorchLeadRoute')
def jacket(edges):
    path = Part.Wire(edges)
    e = edges[0]
    section = Part.Wire([Part.makeCircle(12,e.valueAt(e.FirstParameter),e.tangentAt(e.FirstParameter))])
    return path.makePipeShell([section],True,True)

edges = []
point = V(288,1268,390)
def line(end):
    global point
    edges.append(Part.makeLine(point,end))
    point = end
def bend(u,v):
    global point
    end = point+120*(u+v)
    mid = point+120*(v+(u-v)/2**.5)
    edges.append(Part.Arc(point,mid,end).toShape())
    point = end
line(V(220,1268,390))
bend(-X,Z)
line(inlet)
def arc(centre,start_dir,end_dir):
    mid = start_dir+end_dir
    mid.normalize()
    global point
    point = centre+radius*end_dir
    edges.append(Part.Arc(centre+radius*start_dir,centre+radius*mid,point).toShape())
radial = Z*cos(slope)-direction*sin(slope)
arc(inlet+direction*radius,-direction,radial)
line(hub+radius*radial)
arc(hub,radial,direction)
add('TorchLeadFeed',jacket(edges),'24 mm sleeved lead, 5 m including torch end')
feed_length = sum(e.Length for e in edges)
edges = []
line(point-Z*90)
outward = V(cx+exit_x,grip_y,0)
if outward.Length:
    outward.normalize()
    turn = outward*cos(angle)+Z*sin(angle)
    arc(point+radius*outward,-outward,-turn)
    line(point+straight*(outward*sin(angle)-Z*cos(angle)))
    arc(point-radius*turn,turn,outward)
else:
    line(point-straight*Z)
assert (point-V(cx+exit_x,grip_y,guide_z)).Length<.001
line(V(cx+exit_x,grip_y,mount_z+radius))
bend(-Z,-X)
assert (point-V(cx+174,grip_y,mount_z)).Length<.001
add('TorchLeadDrop',jacket(edges),'Continuous sleeve through carriage guide to torch boot')
assert abs(feed_length+sum(e.Length for e in edges)-lead_length)<.001
# External ribbed transition over the stock boot. Keep factory terminations.
boot_end = V(cx+174,grip_y,mount_z)
boot = Part.makeCone(14,15,24,boot_end-X*24,X)
for step in (5,10,15,20):
    boot = boot.cut(Part.makeTorus(14.5,1.3,boot_end-X*step,X))
add('BootCuff',boot.cut(Part.makeCylinder(11,26,boot_end-25*X,X)),
    'Reference rubber strain relief, measure the supplied boot')
for item in d.ServiceBoom.Group+d.TorchLeadRoute.Group:
    assert item.Shape.isValid() and len(item.Shape.Solids)==1,item.Name
    for other in d.Objects:
        if other.TypeId=='Part::Feature' and other!=item and item.Shape.BoundBox.intersect(other.Shape.BoundBox):
            assert item.Shape.common(other.Shape).Volume < 1e-4,(item.Name,other.Name)
save_detail('Cable_Boom',[d.ServiceBoom,d.TorchLeadRoute,d.TorchReference])
# A separate rigid motion study keeps the flexible route out of the link tree.
study = App.newDocument('Boom_Articulation')
def rigid_link(parent,name,centre,relative,objects):
    link = parent.addObject('App::Part',name) if parent==study else parent.newObject('App::Part',name)
    link.Placement = App.Placement(relative,R())
    for part in objects:
        copy = link.newObject('Part::Feature',part.Name)
        copy.Shape = part.Shape.translated(-centre)
    return link
mount = rigid_link(study,'FixedMast',V(),V(),fixed_link+[d.BoomMast,d.BoomStandOff,d.BoomStandOff001]+d.ServiceBoom.Group[d.ServiceBoom.Group.index(d.FeedRail):d.ServiceBoom.Group.index(d.LeadArm)])
shoulder = rigid_link(study,'Shoulder',mast,mast,inner_link)
joint = rigid_link(shoulder,'Elbow',elbow,elbow-mast,outer_link)
for part in (shoulder,joint):
    part.addProperty('App::PropertyAngle','Swing','Motion','Angle relative to the illustrated pose')
    part.Swing = 0
    part.setExpression('Placement.Rotation.Angle','Swing')
study.recompute()
save(study,parts/'Boom_Articulation')
for key in ('SplitFairlead','LeadSheave','SheaveCheek','ReelPlate','PivotHousing','PivotPad','RaceSpacer','PivotWasher','InnerBoom','OuterBoom',
            'SheaveBush','SheaveSpacer','EyeSpacer'):
    piece = d.getObject(key).Shape.copy()
    if key in ('LeadSheave','SheaveBush','SheaveSpacer','EyeSpacer','SheaveCheek'):
        piece.rotate(V(),Z,-atan2(normal.y,normal.x)*180/pi)
    if key in ('InnerBoom','OuterBoom','ReelPlate'):
        u = first_dir if key=='InnerBoom' else second_dir
        piece.rotate(V(),Z,-atan2(u.y,u.x)*180/pi)
    piece.translate(-piece.BoundBox.Center)
    filename = str(parts/(key+'.stp'))
    piece.exportStep(filename)
    restored = Part.read(filename)
    assert restored.isValid() and abs(restored.Volume-piece.Volume)<.01,key

# One-piece turned shaft, shown in sections in the pivot stack.
turned = Part.makeCylinder(14,10).fuse(Part.makeCylinder(10,118,Z*10)).removeSplitter()
for key,piece in [('PivotShaft',turned),('ArmInsert',d.ArmInsert.Shape.copy())]:
    piece.translate(-piece.BoundBox.Center)
    filename = str(parts/(key+'.stp'))
    piece.exportStep(filename)
    restored = Part.read(filename)
    assert restored.isValid() and abs(restored.Volume-piece.Volume)<.01

# Lift-out slats span X. The three combs sit on cross tubes suspended
# from the inside faces of the long frame members.
group('SlatBedFrame')
bed_top = 740
stations = range(-950,951,50)
for y in (-900,0,900):
    tube('BedCrossTube',(-768,y,630),(768,y,630),40)
    for side in signs:
        box('BedHanger',(771*side,y,721),6,60,222)
for side in signs:
    box('BedEndFence',(754*side,0,685),4,1920,70)
comb = Part.makeBox(6,1920,60,V(-3,-960,650))
slots = [Part.makeBox(8,4,21,V(-4,y-2,bed_top-50)) for y in stations]
comb = comb.cut(slots)
for x in (-725,0,725):
    add('BedComb',comb.translated(V(x,0,0)),'Bed_Comb.stp')
group('BedSlats')
# 45 degree flanks give a 90 degree included angle at every tip.
tooth_pitch = 30
rise = tooth_pitch/2
profile = [V(-750,-1.5,bed_top-50)]
for i in range(101):
    profile.append(V(-750+i*rise,-1.5,bed_top if i%2 else bed_top-rise))
profile.extend([V(750,-1.5,bed_top-50),profile[0]])
# Closed 1:1 side profile in millimetres, without kerf compensation.
outline = [(0,'SECTION'),(2,'HEADER'),(9,'$ACADVER'),(1,'AC1015'),
           (9,'$INSUNITS'),(70,4),(0,'ENDSEC'),(0,'SECTION'),(2,'ENTITIES'),
           (0,'LWPOLYLINE'),(100,'AcDbEntity'),(8,0),(100,'AcDbPolyline'),
           (90,len(profile)-1),(70,1)]
for pt in profile[:-1]:
    outline.extend([(10,pt.x+750),(20,pt.z-bed_top+50)])
outline.extend([(0,'ENDSEC'),(0,'EOF')])
(parts/'Bed_Slat.dxf').write_text(''.join(f'{k}\n{v}\n' for k,v in outline))
slat = Part.Face(Part.makePolygon(profile)).extrude(Y*3)
assert abs(slat.Volume-1500*3*(50-rise/2))<1e-5
for y in stations:
    add('BedSlat',slat.translated(V(0,y,0)),'Bed_Slat.stp')
bed_items = d.SlatBedFrame.Group+d.BedSlats.Group
for obj in bed_items:
    for other in d.Objects:
        if other.TypeId=='Part::Feature' and other!=obj and obj.Shape.BoundBox.intersect(other.Shape.BoundBox):
            assert obj.Shape.common(other.Shape).Volume<1e-5,(obj.Name,other.Name)
for filename,member in [('Bed_Comb',comb),('Bed_Slat',slat)]:
    path = str(parts/(filename+'.stp'))
    member.exportStep(path)
    check_member = Part.read(path)
    assert check_member.isValid() and abs(check_member.Volume-member.Volume)<.001
save_detail('Slat_Bed',[d.SlatBedFrame,d.BedSlats])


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
