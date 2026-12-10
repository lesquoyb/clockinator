"""Four underside fasteners in the original enclosure outline."""
from itertools import combinations
from pathlib import Path
import math
import sys
import zipfile

if sys.platform == 'win32':
    sys.path.append('C:/Program Files/FreeCAD 1.1/lib')
import FreeCAD as App
import MeshPart
import Part

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'case-v3/output'
SOURCE = ROOT / 'case-v3/design-inputs'
REAR = -119.8239922077922
V = App.Vector

def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1-x0, y1-y0, z1-z0, V(x0,y0,z0))

def cylinder(radius, start, end):
    direction = end-start
    return Part.makeCylinder(radius, direction.Length, start, direction)

def union(*shapes):
    return shapes[0].multiFuse(list(shapes[1:])).removeSplitter() if len(shapes)>1 else shapes[0]

def hex_prism(center, axis, flat, length, across=V(1,0,0)):
    other = axis.cross(across)
    other.normalize()
    radius = flat/math.sqrt(3)
    points = [center+across*(radius*math.cos(math.radians(30+i*60)))+
              other*(radius*math.sin(math.radians(30+i*60))) for i in range(6)]
    return Part.Face(Part.makePolygon(points+[points[0]])).extrude(axis*length)

def shifted(shape, y):
    result = shape.copy()
    result.translate(V(0,y,0))
    return result

def overlap(a,b):
    if not a.BoundBox.intersect(b.BoundBox):
        return 0.0
    return a.common(b).Volume

def assert_clear(name, a,b,tolerance=.005):
    volume=overlap(a,b)
    assert volume < tolerance, (name, volume, str(a.common(b).BoundBox))
    return volume

def mesh_export(name, shape, flip=False):
    printable=shape.copy()
    printable.rotate(V(0,0,0),V(1,0,0),-90 if flip else 90)
    bb=printable.BoundBox
    printable.translate(V(-(bb.XMin+bb.XMax)/2,-(bb.YMin+bb.YMax)/2,-bb.ZMin))
    mesh=MeshPart.meshFromShape(Shape=printable,LinearDeflection=.01,
                               AngularDeflection=.12,Relative=False)
    # OCCT's spline control-point bounds can exceed the physical surface.
    # Place the tessellated mesh itself on the bed, not the loose BRep bounds.
    bounds=mesh.BoundBox
    mesh.translate(-(bounds.XMin+bounds.XMax)/2,-(bounds.YMin+bounds.YMax)/2,-bounds.ZMin)
    mesh.write(str(OUT/(name+'.stl')))
    return {'volume_mm3':shape.Volume,'facets':mesh.CountFacets,'solids':len(shape.Solids)}


def vertical_bore(x, z, radius, lo, hi):
    return cylinder(radius,V(x,lo,z),V(x,hi,z))


def close_old_lid_bore(lid, x, z):
    # Extend an intact section of the neighbouring roof across the original
    # counterbore, following both the plane and its tangent front fillet.
    plane = Part.makePlane(12, 12, V(59,18,z-6), V(1,0,0), V(0,1,0))
    section = lid.common(plane)
    assert section.Faces
    roof = section.extrude(V(-120,0,0))
    plug = vertical_bore(x,z,3.35,19.8,25).common(roof)
    assert plug.Volume > 60
    return union(lid,plug)


def plate_console(sign, z0, z1):
    """Quarter-round haunch running from the plate shelf into the sidewall."""
    radius=15.6
    def point(x,y):
        return V(sign*x,y,z0)
    tip=point(47,0)
    root=point(62.6,-radius)
    middle=point(47+radius/math.sqrt(2),-radius+radius/math.sqrt(2))
    corners=[root,point(63.15,-radius),point(63.15,2.7),point(60.35,2.7),
             point(60.35,4.42201948051948),point(47,4.42201948051948),tip]
    profile=[Part.Arc(tip,middle,root).toShape()]
    profile.extend(Part.makeLine(a,b) for a,b in zip(corners,corners[1:]))
    return Part.Face(Part.Wire(profile)).extrude(V(0,0,z1-z0))


def build():
    OUT.mkdir(exist_ok=True)
    shell = Part.read(str(SOURCE/'shell-blank.step')).Solids[0]
    light,stop,snooze,plate,lid = Part.read(str(SOURCE/'button-and-lid-blanks.step')).Solids
    original_lid = lid.copy()
    hardware = {}
    tools = {}
    covers = {}
    keeper_checks = []
    floor = -42.58416753246753
    # A rib hanging from each corner of the lid ends in a flat nut seat.
    # Load the nut from inside the detached lid before fitting the keeper.
    for sign in (-1,1):
        def rib_box(a,b,lo,hi,z0,z1):
            xl,xr=sorted((sign*a,sign*b))
            return box(xl,xr,lo,hi,z0,z1)
        for end,z,half,top in [('rear',-113.7,3.0,20.8),('front',-29,6,32)]:
            name=end+('-left' if sign<0 else '-right')
            x=sign*58.2
            post=rib_box(54.15,56.35,floor+8,top,z-half,z+half)
            post=union(post,rib_box(54.15,62.1,floor+21.0,top,z-half,z-half+2))
            foot=rib_box(54.15,62.25,floor+8,floor+12,z-half,z+half)
            # A continuous pad under both fasteners. Its top sits 0.25 mm
            # below the lowest point of the keeper nut and screw.
            bearing_y=floor+5.35
            support=rib_box(53.7,62.45,floor+2.1,bearing_y,z-3.8,z+7.7)
            uprights=[edge for edge in support.Edges if edge.BoundBox.YLength>3]
            support=support.makeFillet(1.5,uprights)
            # Flat lands on the lid foot bear on the pad around the primary
            # screw. The secondary nut hangs clear above the same flat pad.
            foot=union(foot,rib_box(54.15,62.25,bearing_y,floor+8.1,z-3.5,z-1.95),
                       rib_box(54.15,56.15,bearing_y,floor+8.1,z-3.5,z+1.45),
                       rib_box(60.25,62.25,bearing_y,floor+8.1,z-3.5,z+1.45))
            shaft=vertical_bore(x,z,1.75,floor-1,floor+13)
            head=vertical_bore(x,z,3.2,floor-1,floor+3.2)
            # The rear lower edge has an exterior fillet; keep the added
            # pedestal above the original outside surface at this location.
            # A second ordinary screw holds an opaque keeper and acts as a
            # steel rotation stop beside one flat of the closure nut.
            stop_z=z+4.36
            seat=floor+12
            region=rib_box(54.15,62.45,seat-4,seat,z-3.6,stop_z+3.4)
            foot=union(foot,region)
            stop_hole=vertical_bore(x,stop_z,1.59,seat-8,seat+8)
            # Fit the keeper screw from the open side of the detached lid.
            # Recess its head above the contact plane with the lower shell.
            head_seat = seat - 3.25
            keeper_head_bore = vertical_bore(x,stop_z,3.15,bearing_y-1,head_seat)
            nut_base = seat + 5.6
            wrench_slot = rib_box(54.85,70,nut_base-.15,head_seat+12+.3,stop_z-4.65,stop_z+4.65)
            for relief in (keeper_head_bore, wrench_slot):
                assert_clear('stock lid skin/'+name,original_lid,relief)
            foot=foot.cut(stop_hole).cut(keeper_head_bore)
            post=post.cut(vertical_bore(x,z,3.38,seat,seat+5.7)).cut(wrench_slot)
            if end == 'rear':
                pin_path = rib_box(53.45,54.85,bearing_y-.1,seat+.2,-108.40,-105.32)
                assert_clear('stock lid skin/rear pin '+name,original_lid,pin_path)
                foot=foot.cut(pin_path)
            lid=union(lid,post,foot).cut(shaft)
            shell=union(shell,support).cut(shaft).cut(head)
            # Enforce an uninterrupted bearing surface around the secondary
            # screw and a full annulus around the through-hole on each pad.
            secondary_land=vertical_bore(x,stop_z,3.30,bearing_y-.4,bearing_y).cut(shaft)
            ring=vertical_bore(x,z,3.05,bearing_y-.4,bearing_y).cut(shaft)
            for land in (secondary_land,ring):
                assert land.cut(shell).Volume < .001, name
            # One planar parting face next to the rib with 0.2 mm sliding
            # clearance. A cut with the rib itself produced a 0.04 mm crescent.
            outer=rib_box(56.55,62.3,seat,seat+5.6,z-3.7,stop_z+3.3)
            # Keep a solid roof above the screw tip. Open round cavity faces the foot.
            cover=outer.cut(vertical_bore(x,z,3.34,seat-.1,seat+3.6)).cut(stop_hole)
            covers['keeper-'+name]=cover.removeSplitter()
            keeper_screw = union(vertical_bore(x,stop_z,1.5,head_seat,head_seat+12),
                                 vertical_bore(x,stop_z,2.75,head_seat-3,head_seat))
            keeper_nut = hex_prism(V(x,nut_base,stop_z),V(0,1,0),5.5,2.4,across=V(0,0,1)).cut(
                vertical_bore(x,stop_z,1.5,nut_base-.1,nut_base+2.5))
            hardware['keeper-screw-'+name]=keeper_screw
            hardware['keeper-nut-'+name]=keeper_nut
            shaft_path = vertical_bore(x,stop_z,1.50,head_seat-20,head_seat+12)
            head_path = vertical_bore(x,stop_z,2.75,head_seat-20,head_seat)
            driver_path = vertical_bore(x,stop_z,2.5,head_seat-60,head_seat-3)
            wrench_path = union(
                rib_box(55,85,nut_base+.1,nut_base+2.1,stop_z-4.50,stop_z-2.77),
                rib_box(55,85,nut_base+.1,nut_base+2.1,stop_z+2.77,stop_z+4.50),
                rib_box(62,85,nut_base+.1,nut_base+2.1,stop_z-2.77,stop_z+2.77),
            )
            keeper_checks.append((name, sign, cover, keeper_nut,
                                  (shaft_path, head_path, driver_path, wrench_path)))
            hardware['closure-screw-'+name]=union(vertical_bore(x,z,2.75,floor+.2,floor+3.2),
                                                  vertical_bore(x,z,1.5,floor+3.2,floor+15.2))
            hardware['closure-nut-'+name]=hex_prism(V(x,floor+12,z),V(0,1,0),5.5,2.4,across=V(0,0,1)).cut(
                vertical_bore(x,z,1.5,floor+11.9,floor+14.5))
            tools['screwdriver-'+name]=vertical_bore(x,z,2.9,floor-28,floor+.19)

    # Clear the two lower snooze-guide corners along the drop-on assembly path.
    for z0,z1 in ((-103.05,-102.42),(-76.60,-75.95)):
        lid=lid.cut(box(51.45,53.55,8.7,9.3,z0,z1))

    # Keep the original diagonal as locators. The other diagonal has extra
    # clearance so printed hole spacing can vary. Taper all four tips.
    for x in (-53,53):
        for z in (-106.7,-72.3):
            bounds=sorted((48.5*(1 if x>0 else -1),63*(1 if x>0 else -1)))
            shell=union(shell,box(*bounds,-4,4.42,z-3.7,z+3.7))
            lid=close_old_lid_bore(lid,x,z)
            radius=1.48 if (x<0)==(z<-90) else 1.30
            stem=vertical_bore(x,z,radius,4.40,7.90)
            tip=Part.makeCone(radius,radius-.40,.60,V(x,7.90,z),V(0,1,0))
            shell=union(shell,stem,tip)

    # Rear keepers pass the switch plate and its ledge when the lid is lifted.
    for sign in (-1,1):
        lo,hi=sorted((sign*53.9,sign*62.5))
        plate=plate.cut(box(lo,hi,-4.1,16,-116.95,-105.76))
        # Trim only the interior ledge, up to its root. Stopping 0.1 mm
        # short of the wall left a sheet along the previous notch.
        ledge_lo,ledge_hi=sorted((sign*53.9,sign*62.6))
        shell=shell.cut(box(ledge_lo,ledge_hi,-4.001,4.421,-110.401,-105.76))
    # Bear directly on the underside of the plate web, alongside its two edge
    # ribs. Keep the rear gussets forward of the keeper removal envelope.
    consoles=[]
    plate_web_y=8.82201948051948-1.2
    for sign in (-1,1):
        x0,x1=sorted((sign*47,sign*59.5))
        for z0,z1 in [(-104.6,-95.6),(-83.4,-74.4)]:
            pad=box(x0,x1,4.4,plate_web_y,z0,z1)
            footprint=box(x0,x1,plate_web_y,plate_web_y+.1,z0,z1)
            assert footprint.cut(plate).Volume<.001
            console=union(plate_console(sign,z0,z1),pad)
            consoles.append(console)
            shell=union(shell,console)
    esp=Part.read(str(ROOT/'case/esp32_Wroom_30pins_C-Type.STEP'))
    esp.rotate(V(),V(0,1,1),180)
    esp.translate(V(-36,-14.5,REAR+29.3))
    amp=Part.read(str(ROOT/'case-v3/MAX98357A_3W_I2S_AMP v27.step'))
    amp.rotate(V(),V(0,1,0),-90)
    amp.translate(V(46.7,-16.6,-78))
    speaker=box(-16,54,-35,-5,REAR+2.4,REAR+17.4)
    for console in consoles:
        for reference in (esp,amp,speaker):
            assert_clear('console/electronique',console,reference)
    # Round the old square recesses at their original bearing depths.
    floor=-42.58416753246753
    for x in (-47.6,-24.4):
        for z in (REAR+5.8,REAR+52.8):
            shell=shell.cut(vertical_bore(x,z,5,floor-1,floor+3.2))
    for z in (-84.5,-71.5):
        shell=shell.cut(vertical_bore(54.2,z,3.8,floor-1,floor+1.8))
    parts={'shell':shell.removeSplitter(),'lid':lid.removeSplitter(),'switch-plate':plate.removeSplitter(),
           'key-light':light,'key-stop':stop,'key-snooze':snooze}
    parts.update(covers)
    for name,shape in parts.items():
        assert shape.isValid() and len(shape.Solids)==1,name
    # Lift through the full pin engagement with the lid off.
    for lift in (0,.6,2,4.2,8):
        assert_clear('pose de la platine',shifted(plate,lift),shell)
    for (a,p),(b,q) in combinations((parts|hardware).items(),2):
        assert_clear(a+'/'+b,p,q)
    for name,sign,cover,nut,access in keeper_checks:
        closure_nut = hardware['closure-nut-'+name]
        checked_parts = (parts['lid'],cover,closure_nut)
        for label,path in zip(('shaft','head','driver','wrench'),access):
            for part in checked_parts:
                assert_clear(name+'/'+label+' path',path,part)
        # Slide all three loose pieces from the side before introducing the screw.
        for shift in range(0,61):
            for label,obj,obstacles in (
                ('closure nut',closure_nut,(parts['lid'],)),
                ('keeper',cover,(parts['lid'],closure_nut)),
                ('keeper nut',nut,(parts['lid'],cover,closure_nut)),
            ):
                moving = obj.copy()
                moving.translate(V(sign*shift/4,0,0))
                for part in obstacles:
                    assert_clear(name+'/'+label+' insertion',moving,part)
    print('Keeper assembly paths checked',flush=True)
    for name,tool in tools.items():
        for part,shape in parts.items():
            assert_clear(name+'/'+part,tool,shape)
    for key in (light,stop,snooze):
        for step in range(17):
            for part in [lid,plate,*hardware.values()]:
                assert_clear('key travel',shifted(key,-step/5),part)
    screen=Part.read(str(ROOT/'case/WeAct-EpaperModule-3.7 Board 3D.step'))
    screen.rotate(V(),V(1,0,0),150)
    s=3**.5/2
    screen.translate(V(-266.839,s*177.362-.5*4.7,-.5*177.362-s*4.7))
    for name,shape in hardware.items():
        assert_clear(name+'/ecran',shape,screen)
    cap = Part.makeCompound([parts['lid'], *covers.values(), *[
        shape for name,shape in hardware.items() if not name.startswith('closure-screw-')
    ]])
    obstacles = {'shell':shell, 'switch plate':plate, 'screen':screen,
                 'keys':Part.makeCompound([light,stop,snooze])}
    for step in range(161):
        lift = step / 2
        moving = shifted(cap,lift)
        for name,shape in obstacles.items():
            assert_clear(f'cap descent at {lift} mm / {name}',moving,shape)
    for name,screw in hardware.items():
        if name.startswith('closure-screw-'):
            for step in range(61):
                moving = shifted(screw,-step/4)
                for obstacle in (cap,shell):
                    assert_clear(f'underside insertion / {name}',moving,obstacle)
    print('Vertical cap assembly and underside screws checked', flush=True)
    doc=App.newDocument('ClockinatorV3')
    def features(shapes):
        objects=[]
        for name,shape in shapes.items():
            obj=doc.addObject('Part::Feature','PartBody')
            obj.Label=name
            obj.Shape=shape
            objects.append(obj)
        return objects
    printed=features(parts)
    reference=features(hardware)
    display=features({'WeAct-display':screen})
    doc.recompute()
    Part.export(printed,str(OUT/'clockinator-v3-parts.step'))
    Part.export(printed+reference+display,str(OUT/'clockinator-v3-assembly.step'))
    assert len(Part.read(str(OUT/'clockinator-v3-assembly.step')).Solids)==len(printed+reference)+len(screen.Solids)
    # Make a slicer-ready archive and retain meshes in assembly coordinates for review.
    stls=OUT
    with zipfile.ZipFile(OUT/'clockinator-v3-print-files.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for name,shape in parts.items():
            mesh_export(name,shape,name.startswith('key-'))
            archive.write(stls/(name+'.stl'),name+'.stl')
    visual=OUT/'visual'
    visual.mkdir(exist_ok=True)
    for obj in printed+reference+display:
        MeshPart.meshFromShape(Shape=obj.Shape,LinearDeflection=.035,AngularDeflection=.15).write(str(visual/(obj.Label+'.stl')))
    print('Enclosure exported',flush=True)


if __name__=='__main__':build()
