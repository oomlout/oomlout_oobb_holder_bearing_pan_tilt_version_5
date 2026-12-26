"""Fit checks on the actual triangulated print parts, in station coordinates."""
from hashlib import sha256
import json
import re
import tempfile
from pathlib import Path
from itertools import combinations

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh, CrossSection

from working_mechanism import base_grid, records, library, write, export_stl


def solid(mesh):
    if not mesh.is_volume or mesh.body_count != 1 or abs(mesh.bounds[0, 2]) > .001:
        raise ValueError("Expected a single solid touching the bed")
    result = Manifold(Mesh(np.asarray(mesh.vertices, dtype=np.float32),
                           np.asarray(mesh.faces, dtype=np.uint32)))
    if result.is_empty():
        raise ValueError(result.status())
    return result


def rod(x, y, low, high, radius, segments=80):
    return Manifold.cylinder(high-low, radius, circular_segments=segments).translate((x, y, low))


def clear(name, first, second, tolerance=.001):
    overlap = (first ^ second).volume()
    if abs(overlap) > tolerance:
        raise ValueError(f"{name} interference of {overlap:.5f} mm^3")


def history(folder):
    directory = folder / "history"
    index = json.loads((directory/"development.json").read_bytes())
    for key, item in index.items():
        n = key.split("_")[-1]
        for view, record in (("3dpr",item), ("assembled",item["assembly"]), ("exploded",item["exploded"])):
            path = directory/view/f"{view}_{n}"
            if sha256(path.read_bytes()).hexdigest() != record["sha256"]:
                raise ValueError(f"Snapshot changed: {path}")
    return len(index)


def hub_fasteners(assembly):
    lengths = [float(n) for n in re.findall(r"\bcountersunk\(([\d.]+)\)", assembly)]
    if not lengths or max(lengths)>25:
        raise ValueError("M3 countersunk screws must be 25 mm or shorter")
    if set(lengths) != {12,16,20}:
        raise ValueError("Check the housing, spacer and guide screw sizes")


def verify(folder, data):
    hub_fasteners((folder/"assembly.scad").read_text(encoding="utf8"))
    tilt = data["oobb_type"] == "tilt"
    single = data.get("single",False)
    pitch = data["pitch"]
    angle = data["drive_angle"]
    def diagonal(solid):
        return solid.rotate((0,0,angle))
    cross = ((0,0),(-pitch,0),(pitch,0),(0,-pitch),(0,pitch))
    layout = trimesh.load_mesh(folder / "3dpr.stl")
    bodies = list(layout.split(only_watertight=False, repair=False))
    meshes = {}
    for piece in data["pieces"]:
        role = piece["role"]
        mesh = trimesh.load_mesh(folder/f"3dpr_{role}.stl")
        meshes[role] = solid(mesh)
        if piece["rotation"]:
            mesh.apply_transform(trimesh.transformations.rotation_matrix(np.radians(piece["rotation"]), [0,0,1]))
        offset = [piece["x"]+235*(piece["plate"]-1), piece["y"], 0]
        index = next(i for i,b in enumerate(bodies) if np.allclose(b.bounds, mesh.bounds+offset, atol=.001))
        body = bodies.pop(index)
        if not body.is_volume or not np.isclose(body.volume,mesh.volume,rtol=1e-6):
            raise ValueError(f"Invalid layout for {role}")
    if bodies:
        raise ValueError("Unexpected objects on print bed")

    face = 9.5 + data["axial_play"]/2
    mount=12-data["pad_top"]
    kick_back=-data["pocket_floor"]-data["kick_depth"]
    station = data["station"]
    thickness = data["wheel_depth"]
    seat = face
    face = 12
    parts = dict(back=meshes["back"], front=meshes["front"].rotate((180,0,0)).translate((0,0,12)),
                 insert=meshes["insert"], dial=meshes["dial"].translate((0,0,seat)),
                 wheel=meshes["wheel"].rotate((180,0,0)).translate((0,station,face+thickness)),
                 retainer=meshes["retainer"].rotate((180,0,0)),
                 bearing=rod(0,0,2.5,9.5,32.5,160)-rod(0,0,2,10,25,160))
    latch=meshes["latch"].translate((0,16.5,kick_back))
    latch=diagonal(latch)
    parts["latch"]=latch
    parts["wheel"]=diagonal(parts["wheel"])
    # Compact 5 x 6 prints have the long axis along Y. Check the frame in
    # the same local coordinates as the other housing outlines.
    if data["plate_width"]==6:
        for key in ("front","back"):
            parts[key]=parts[key].rotate((0,0,-90))
    def check_split(first, second):
        gap=second.bounding_box()[2]-first.bounding_box()[5]
        if not np.isclose(gap,data["squeeze"],atol=.001):
            raise ValueError(f"Bearing split measures {gap} mm")
    check_split(parts["back"],parts["front"])
    check_split(parts["insert"],parts["dial"])
    for a,b in combinations(parts,2):
        clear(a+" / "+b,parts[a],parts[b])

    def hexagon(x,y,z,h,flats,phase=30):
        return Manifold.cylinder(h,flats/np.sqrt(3),circular_segments=6).rotate(
            (0,0,phase)).translate((x,y,z))

    rotor = parts["insert"] + parts["dial"] + parts["retainer"]
    floor_z=12-data["recess_depth"]
    access=data["clearance_radius"]
    tip_z=mount-data["mount_seat"]+data["mount_length"]
    if not floor_z+5 <= tip_z <= 12:
        raise ValueError("Pan bolts must thread through a whole nut and stay below the wheel")
    for x,y in cross:
        clear("M6 shank",rotor,rod(x,y,-22,45,3.2))
        clear("M6 head access before wheel",rotor,rod(x,y,floor_z,42,access-.02))
        # Check the complete flat shoulder and the old hex region below it.
        shoulder=rod(x,y,.02,floor_z,5.35)-rod(x,y,0,floor_z+.1,3.32)
        if (shoulder-rotor).volume()>.001:
            raise ValueError(f"Stepped or missing M6 seat at {x}, {y}")
        nut=hexagon(x,y,floor_z,5,10,0 if y==0 else 30)
        clear("nut loading",rotor,hexagon(x,y,floor_z,14,10,0 if y==0 else 30))
        clear("nut below wheel",parts["wheel"],nut)
        clear("pan nut and kick",latch,nut)
        clear("seated hex head",parts["wheel"],hexagon(x,y,floor_z,4,10))
        shank=rod(x,y,mount-data["mount_seat"],tip_z,3)
        for body in (rotor,latch,parts["wheel"]):
            clear("seated base bolt",body,shank)
    half=pitch/2
    midpoints=((half,0),(-half,0),(0,half),(0,-half))
    accessory=((pitch,pitch),(pitch,-pitch),(-pitch,-pitch))+midpoints
    for x,y in accessory:
        tool=rod(x,y,mount-1,12,1.6)
        for name in ("wheel","latch","insert","dial","retainer"):
            clear(f"M3 accessory {x},{y} through {name}",parts[name],tool)
        if not tilt:
            for nx,ny in cross:
                clear("M3 past pan nuts",tool,hexagon(nx,ny,floor_z,5,10,0 if ny==0 else 30))
        # Each bore needs a continuous annular seat, not just free space.
        ring=rod(x,y,6,7,2.35)-rod(x,y,5.9,7.1,1.9)
        if (ring-rotor).volume()>.001 and (x,y) not in midpoints:
            raise ValueError("M3 seat missing")
        if (x,y) in midpoints:
            if (ring.translate((0,0,-5))-rotor).volume()>.001:
                raise ValueError("M3 channel floor missing")
    low=-data["axis_z"]
    high=low+data["plate_width"]*pitch
    # Same four corners as the 12 mm 6810 holder, measured from each end.
    # Check real screw heads and nut flats on alternating faces.
    def frame_fasteners(body):
        for x,side in ((low+4,-1),(high-4,1)):
            for y in (-22.5,22.5):
                front=side*y>0
                nut=hexagon(x,y,.6 if front else 9,2.4,5.5,30 if front and abs(x)>40 else 0)
                sink=Manifold.cylinder(1.5,1.5,3,circular_segments=40)
                sink=sink.rotate((0,0 if front else 180,0)).translate((x,y,10.5 if front else 1.5))
                clear("diagonal frame fastener",body,nut+sink+rod(x,y,0,12,1.5))
                wall=rod(x,y,4,5,2.3)-rod(x,y,3.9,5.1,1.9)
                if (wall-body).volume()>.001:
                    raise ValueError(f"Missing M3 frame seat at {x},{y}")

    def check_extension(frame):
        for i in (range(-10,-6) if tilt else (-8,-7,7,8)):
            for j in range(-4,5):
                x,y=i*pitch/2,j*pitch/2
                # The frame screw replaces the outermost M3 at this height.
                if abs(y)==22.5 and min(x-low,high-x)==pitch/2:
                    continue
                r=1.8 if i%2 or j%2 else 3.25
                clear(f"Extended row {x},{y}",frame,rod(x,y,0,12,r-.1))
                ring=rod(x,y,4,5,r+.45)-rod(x,y,3.9,5.1,r+.1)
                if (ring-frame).volume()>.001:
                    raise ValueError(f"Oversized extension hole at {x}, {y}")
    frame=parts["back"]+parts["front"]
    frame_fasteners(frame)
    extended=data["plate_width"]>7
    if extended:
        check_extension(frame)
    # Slicing a triangulated wall returns both original corners and
    # points along the chords of the 50- or 160-sided seat.
    for half,z,expected,facets in (("back",4,32.5+data["outer_play"],160),("front",8,32.7,50)):
        loops=parts[half].slice(z).to_polygons()
        pocket, = [poly for poly in loops if 60<np.ptp(poly[:,0])<70]
        radii=np.linalg.norm(pocket,axis=1)
        if not np.isclose(radii.max(),expected,atol=.0001) or radii.min()<expected*np.cos(np.pi/facets)-.0001:
            raise ValueError(f"Wrong 6810 seat on {half}")
    bounds=frame.bounding_box()
    if not np.allclose([bounds[0],bounds[3]], [low,high]):
        raise ValueError("Housing not aligned with bearing centre")
    periphery=0
    for i in range(int(np.ceil(low/pitch)),int(np.floor(high/pitch))+1):
        for j in range(-2,3):
            x,y=(-data["rail_row"] if data.get("rail_row") and i==-3 else i*pitch),j*pitch
            if np.hypot(x,y)<39: continue
            wall=rod(x,y,3.3,4,4.2)-rod(x,y,3.2,4.1,3.4)
            if (wall-parts["back"]).volume()<.001 and (frame^rod(x,y,0,12,3.05)).volume()<.001:
                periphery+=1
    if not tilt and data["plate_width"]>=7:
        # All full-pitch exterior bores take M6. The rows 2.5 pitches off
        # centre must accept an M3 and still have material at 2 mm radius.
        frame=parts["back"]+parts["front"]
        for x in (-2.5*pitch,2.5*pitch):
            for row in (-2,-1.5,-1,1,1.5,2):
                y=row*pitch
                clear("pan half-pitch M3",frame,rod(x,y,0,12,1.7))
                sleeve=rod(x,y,.01,11.99,2.15)-rod(x,y,0,12,1.9)
                if data["squeeze"]:
                    sleeve-=rod(x,y,6-data["squeeze"],6,2.2)
                if (sleeve-frame).volume()>.001:
                    raise ValueError(f"Oversized pan half-pitch bore at {x}, {y}")
    if periphery!={5:4,6:9,7:14,9:24}[data["plate_width"]]:
        raise ValueError("Missing exterior M6 holes")
    head=data["head_height"]
    under=kick_back+head
    end=under+data["drive_length"]
    travel=data["travel"]
    nut_z=face+thickness-data["nut_seat"]
    roof=face+thickness-end
    engagement=min(5,end-travel-nut_z)
    if (not np.isclose(parts["wheel"].bounding_box()[5]-face,thickness)
            or engagement<3.5 or roof<.5 or data["nut_seat"]<5):
        raise ValueError("M6 wheel thickness, thread engagement or tip clearance")
    for name in parts:
        clear("thumb bolt "+name,parts[name],diagonal(rod(0,station,under,end,3)))
    clear("open nut pocket",parts["wheel"],diagonal(hexagon(0,station,nut_z,7,10)))
    if (parts["wheel"] ^ diagonal(hexagon(0,station,nut_z,5,10,0))).volume()<.05:
        raise ValueError("Nut can spin inside thumbwheel")
    # Probe the void and the solid immediately after each printed step.
    if not data["overhang"]:
        raise ValueError("Nut overhangs are disabled")

    def check_bridge(name,body,x,y,seat,r):
        for dx,dy,limit in ((r+.55,0,.2),(r-.2,r-.2,.4)):
            test=rod(x+dx,y+dy,seat+.02,seat+limit-.02,.08)
            clear("bridge slot "+name,body,test)
            web=rod(x+dx,y+dy,seat+limit+.02,seat+limit+.15,.08)
            if (web-body).volume()>.00001:
                raise ValueError("Missing bridge on "+name)

    check_bridge("latch",meshes["latch"],0,station-16.5,head,3.25)
    check_bridge("wheel",meshes["wheel"],0,0,data["nut_seat"],3.25)
    projection=parts["wheel"].bounding_box()[5]-12
    if not 6<projection<=10 or not np.isclose(latch.bounding_box()[2],kick_back):
        raise ValueError("Wrong drive face or insufficient grip")
    grip=data["grip_radius"]
    sweep=diagonal(rod(0,station,face,face+thickness,data["wheel_radius"])+
                   rod(0,station,face+data["shoulder"],face+thickness,grip))
    for name in ("insert","retainer","dial","front","bearing","latch"):
        clear("wheel sweep "+name,parts[name],sweep)
    reach=float(max(np.linalg.norm(parts["wheel"].to_mesh().vert_properties[:,:2],axis=1)))
    if not 33.5<reach<35 or not np.isclose(reach,station+grip,atol=.05):
        raise ValueError("Grip must extend just past the 65 mm bearing")
    top_clearance=kick_back-travel-mount
    if top_clearance<.09 or travel<data["ball_h"] or not np.isclose(parts["retainer"].bounding_box()[2],mount):
        raise ValueError("Insufficient setback from the black mounting plane")
    flat=rod(0,0,mount-3,mount,50)
    # The entire yellow quadrant must release as a rigid part.
    with tempfile.TemporaryDirectory() as work:
        path=write(Path(work),"released",library(data)+"translate([0,-16.5,-kick_back+travel]) latch(travel);")
        released=diagonal(solid(trimesh.load_mesh(export_stl(path))).translate((0,16.5,kick_back-travel)))
    clear("full plate with released lock",flat,released)
    for key in ("back","retainer","insert"):
        clear("released lock / "+key,released,parts[key])
    clear("spacer face",flat,rotor)
    wall=diagonal(rod(0,station,5,12,5.9)-rod(0,station,4.9,12.1,3.4))
    # The clamping split interrupts the hub below the continuous wheel face.
    if data["squeeze"]:
        wall-=rod(0,0,seat-data["squeeze"],seat,30)
    if (wall-rotor).volume()>.001:
        raise ValueError("Missing wheel thrust surface")
    for x,y in ((10.4,10.4),(-10.4,-10.4),(10.4,-10.4)):
        on_post = x*y>0
        owner = latch if on_post else parts["retainer"]
        nut_low=kick_back+.2 if on_post else .75-data["retainer_depth"]
        phase=30+angle if on_post else 30
        length=20 if on_post else 16
        tip=11.65-length
        if not mount<tip<=nut_low:
            raise ValueError("Hub screw must clear both faces and engage the full M3 nut")
        clear("M3 hex insertion",owner,hexagon(x,y,mount-1,nut_low+3.4-mount,5.5,phase))
        if on_post:
            nut=hexagon(x,y,nut_low,2.4,5.5,phase)
            for body in (flat,parts["retainer"],released):
                clear("fixed M3 guide nut",body,nut)
            post_face=nut_low+2.4
            post=rod(x,y,post_face,-.02,2.7)-rod(x,y,post_face-.01,0,1.85)
            if (post-parts["retainer"]).volume()>.001:
                raise ValueError("Missing M3 post under nut")
        else:
            check_bridge("M3 spacer",parts["retainer"],x,y,nut_low+2.4,1.8)
        turned=hexagon(x,y,nut_low,2.4,5.5,phase-30)
        if (turned ^ owner).volume()<.01:
            raise ValueError("M3 nut can turn in its seat")
        cone=Manifold.cylinder(1.5,1.5,3,circular_segments=64).translate((x,y,10.15))
        screw=rod(x,y,tip,11.65,1.5)+cone
        for name in ("retainer","insert","dial","latch","wheel"):
            clear("hub screw "+name,parts[name],screw)
        clear("sliding guide around screw",released,screw)
    # The underside is a continuous 3 mm web, without a printed key.
    key_start = under + data["clip_web"]
    guide_start = key_start + data["floor_gap"]
    nut_height = data["key_nut_height"]
    depth = key_start+nut_height+.5
    web = diagonal(rod(0,station,under+.42,key_start,6)-rod(0,station,under,key_start+.1,3.4))
    if (web-latch).volume()>.001 or not np.isclose(key_start,-data["pocket_floor"]):
        raise ValueError("Interrupted yellow web below bolt head")
    clear("no printed key",latch,diagonal(rod(0,station,key_start,depth,8)))
    # Measure the full-depth wings on the exported part. Keep the concave
    # outline intact when testing pocket clearance around the mounting holes.
    if (released-latch.translate((0,0,-travel))).volume()>.01:
        raise ValueError("The lock must lift as a single rigid body")
    section=latch.slice(kick_back+4.5)
    quadrant=CrossSection.circle(data["hub_radius"],256) ^ CrossSection.square([32,32]).rotate(90)
    coverage=(section ^ quadrant).area()/quadrant.area()
    if coverage<.60:
        raise ValueError("Too little of the mounting quadrant is supported by the lock")
    outline=section.offset(min(data["shoe_clearance"],data["post_clearance"])-.03).extrude(guide_start-mount).translate((0,0,mount))
    clear("full clip recess",outline,parts["retainer"])
    for side in (-1,1):
        wing=diagonal(rod(side*19.5,10,kick_back,key_start,3))
        if (wing-latch).volume()>.001:
            raise ValueError("Lock wing is not full depth around the M6 hole")
    for x,y in cross+accessory:
        if x==y and abs(x)==pitch:
            # Only the two outer M3 holes pass through the moving wings.
            clear("M3 corner through lock",latch,rod(x,y,mount,0,1.98))
            land=rod(x,y,kick_back,key_start,3.3)-rod(x,y,mount,0,2.04)
            if (land-latch).volume()>.001:
                raise ValueError("Missing yellow rim at M3 corner")
            continue
        bore_r=3.25 if (x,y) in cross else 1.8
        rim=data["hole_land"]-.03 if (x,y) in cross else 1.4
        land=rod(x,y,mount,0,bore_r+rim)-rod(x,y,mount-.1,.1,bore_r+.02)
        if (land-parts["retainer"]).volume()>.001:
            raise ValueError(f"Missing OOBB mounting land at {x}, {y}")
    skirt=diagonal(rod(0,station,guide_start,0,7.6)-rod(0,station,guide_start-.1,.1,6.2))
    if (skirt-parts["retainer"]).volume()>.001:
        raise ValueError("Missing shoulder around the nut guide")
    clear("guide nut loading",rotor,diagonal(hexagon(0,station,mount-6,depth-mount+6,10.2)))
    check_bridge("guide",meshes["insert"].rotate((0,0,-angle)),0,station,depth,3.25)
    load=diagonal(hexagon(0,station,mount-6,under-mount+6,10,30))
    for body in (latch,rotor):
        clear("M6 top loading",body,load)
    for height in np.linspace(0,travel,12):
        kick = latch.translate((0,0,-float(height)))
        head_z=kick_back-float(height)
        key=diagonal(hexagon(0,station,head_z,head,10,30))
        # Include up to 1/6 turn of thread clocking to line up the two hexes.
        z=key_start-float(height)
        moving_nut=diagonal(hexagon(0,station,z,nut_height+1/6,10))
        clear("nut under clip",kick,moving_nut)
        clear("nut through guide",rotor,moving_nut)
        turned_nut=diagonal(hexagon(0,station,z,nut_height,10,0))
        for name in ("insert","retainer"):
            if (parts[name] ^ turned_nut).volume()<.1:
                raise ValueError("No hex keying in "+name)
        clear("M6 key in hub",rotor,key)
        clear("M6 key in shoe",kick,key)
        if (kick ^ diagonal(hexagon(0,station,head_z,head,10,0))).volume()<.5:
            raise ValueError("M6 head can turn in the yellow pocket")
        for name in ("back","retainer","insert"):
            clear("kick stroke "+name,parts[name],kick)
    # Continuous stock on both sides of the bolt, including the old guide slots.
    for side in (-1,1):
        sidewall=diagonal(rod(side*6.1,station,kick_back+.05,under-.05,.45))
        if (sidewall-latch).volume()>.0001:
            raise ValueError("Open side in reinforced clip")
    # Both assembled and released states need to clear a flat payload.
    clear("released head to payload",flat,diagonal(hexagon(0,station,kick_back-travel,head,10)))
    step=data["index_degrees"]
    count=round(360/step)
    if count*step!=360:
        raise ValueError("Cannot divide circle evenly")
    fixed = parts["back"]
    mid = data["detent_radius"]
    r = data["socket_r"]
    if not np.isclose(fixed.bounding_box()[2],0):
        raise ValueError("Socket too close to bearing or incorrect housing height")
    # Check the actual curved pocket, its backing wall and the land
    # between neighbouring stops. The nearest bearing point is a corner.
    depth=data["socket_h"]
    R=data["socket_curve"]
    probe_depth=.08
    rr=np.sqrt(R**2-(R-depth+probe_depth)**2)
    shallow=rod(0,mid,-.01,probe_depth,rr-.05)
    bottom=rod(0,mid,.01,depth-.04,.14)
    floor=rod(0,mid,depth+.03,depth+.5,.45)
    land=rod(0,mid,.01,2.4,.28).rotate((0,0,step/2))
    for i in range(count):
        clear("socket cap",fixed,(shallow+bottom).rotate((0,0,i*step)))
        if ((floor+land).rotate((0,0,i*step))-fixed).volume()>.001:
            raise ValueError(f"Missing socket floor or land at {i}")
        aligned = latch.rotate((0,0,i*step))
        clear(f"index {i}",aligned,fixed)
        between = latch.rotate((0,0,(i+.5)*step))
        if (between ^ fixed).volume()<.25:
            raise ValueError(f"Missed land at {i}")
        clear("unlocked",released.rotate((0,0,(i+.5)*step)),fixed)
    radius=max(np.linalg.norm(latch.to_mesh().vert_properties[:,:2],axis=1))
    if tilt:
        if single:
            meshes["base"]=meshes["nut_foot"]+meshes["bolt_foot"]
            combined=trimesh.load_mesh(folder/"3dpr_base.stl")
            if len(combined.split())!=2 or not np.isclose(combined.volume,meshes["base"].volume()):
                raise ValueError("Single tilt requires two separately printable feet")
        recessed_base=data["base_depth"]
        grid=base_grid(data)
        for x,y,size in grid:
            clear("base grid hole",meshes["base"],rod(x,y,-1,15,size/2+.05))
            # M3 must have an uninterrupted wall through the whole plate.
            # M6 mounting screws may sit in the recessed head channels.
            top=data["base_depth"]-.01 if size==3 else .75
            ring=rod(x,y,.01,top,size/2+1)-rod(x,y,0,top+.01,size/2+.35)
            if (ring-meshes["base"]).volume()>.001:
                raise ValueError(f"Base hole missing wall at {x}, {y}")
        if radius+recessed_base >= data["axis_z"]:
            raise ValueError("Tilt sweep clashes with base")
        # Stand the horizontal housing on its flat end. The rotor
        # may turn independently and starts in the same position as the pan.
        for name in ("back","front"):
            parts[name]=parts[name].rotate((0,0,90))
        if not single:
            # Reconstruct both halves, using the actual print orientation.
            lip=data["follower_lip"]
            plain={}
            for role in ("plain_back","plain_front","plain_inner","plain_outer"):
                shape=meshes[role]
                if role=="plain_inner":
                    shape=shape.translate((0,0,-lip))
                if role in ("plain_front","plain_outer"):
                    shape=shape.rotate((180,0,0)).translate((0,0,12+(lip if role=="plain_outer" else 0)))
                if role in ("plain_front","plain_back"):
                    shape=shape.rotate((0,0,90))
                plain[role]=shape
            for a,b in combinations(plain,2):
                clear("plain "+a+b,plain[a],plain[b])
            frame=plain["plain_back"]+plain["plain_front"]
            frame_fasteners(frame.rotate((0,0,-90)))
            if (folder/"3dpr_front.stl").read_bytes()!=(folder/"3dpr_plain_front.stl").read_bytes():
                raise ValueError("The two smooth outer frame halves must be interchangeable")
            if extended:
                check_extension(frame.rotate((0,0,-90)))
            hub=plain["plain_inner"]+plain["plain_outer"]
            if not np.allclose(hub.bounding_box()[2::3],[-lip,12+lip],atol=.001):
                raise ValueError("The free hub must project equally on both sides")
            if not np.isclose(12+2*lip,data["follower_depth"]):
                raise ValueError("Incorrect free hub depth")
            clear("standard bearing OD",frame,parts["bearing"])
            # The catalogue hub has 50 facets. Test the true circular bore,
            # since a 160-sided inscribed bore clips some of its vertices.
            check_split(plain["plain_inner"],plain["plain_outer"])
            check_split(plain["plain_back"],plain["plain_front"])
            for z in (2.51,5.99-data["squeeze"],6.01,9.49):
                radius_at_seat = max(np.linalg.norm(poly,axis=1).max()
                                     for poly in hub.slice(z).to_polygons())
                if not np.isclose(radius_at_seat,25,atol=.0001):
                    raise ValueError("Incorrect standard 6810 insert diameter")
            clear("free hub sweep",frame,rod(0,0,0,12,28.35))
            for x in (-pitch,0,pitch):
                for y in (-pitch,0,pitch):
                    clear("standard hub M6",hub,rod(x,y,-1-lip,13+lip,3.15))
            for x,y,sign in ((-7.5,7.5,1),(7.5,-7.5,-1)):
                nut=hexagon(x,y,.6 if sign>0 else 9,2.4,5.5,0)
                clear("plain joining nut",hub,nut)
                clear("plain M3 shank",hub,rod(x,y,0,12,1.5))
                sink=Manifold.cylinder(1.5,1.5,3,circular_segments=40).translate((0,0,4.5))
                clear("hub head access",hub,rod(x,y,12,12+lip,3.5) if sign>0 else rod(x,y,-lip,0,3.5))
                clear("plain M3 head",hub,sink.rotate((0,0 if sign>0 else 180,0)).translate((x,y,6)))
        for s in ([1] if single else [-1,1]):
            axis = 0 if single else s*(data["outside_width_mm"]/2-6)
            origin=(axis-s*6,0,data["axis_z"])
            upright_parts = plain if s<0 else parts
            for name,shape in upright_parts.items():
                body = shape.rotate((90,0,90*s))
                clear("upright step "+name,meshes["base"],body.translate(origin))
            # Conservative swept cylinders include the entire wheel and the
            # released clamp at every angle, including the feet.
            def to_base(shape):
                return shape.rotate((90,0,90*s)).translate(origin)
            envelopes = [rod(0,0,0,12,28.35)] if s<0 else [
                rod(0,0,kick_back-travel,0,float(radius)),rod(0,0,12,face+thickness,station+grip)]
            for envelope in envelopes:
                clear("base vs moving envelope",meshes["base"],to_base(envelope))
            head_x=data["width"]*pitch/2 if single else 6
            tip=data["anchor_length"]-head_x-6-data["tab_seat"]-5
            halves = ("plain_back","plain_front") if s<0 else ("back","front")
            upright_frame=upright_parts[halves[0]]+upright_parts[halves[1]]
            # The full 12 mm plate sits between two planes. Neither the
            # base nor a foot may project into the old key volume.
            strip=Manifold.cube((12,75,12)).translate((axis-6,-37.5,0))
            clear("flush base end",meshes["base"],strip)
            edge=Manifold.cube((12,16,3)).translate((axis-6,-8,0))
            if data["squeeze"]:
                split_low=axis-data["squeeze"] if s>0 else axis
                edge-=Manifold.cube((data["squeeze"],16,3)).translate((split_low,-8,0))
            if (edge-to_base(upright_frame)).volume()>.001:
                raise ValueError("Notch remains in the upright")
            for lateral in (-30,-15,0,15,30):
                clear("standard bottom row",upright_frame,rod(lateral,low+data["anchor_z"],-1,13,3.15))
            for lateral in (-7.5,7.5):
                clear("standard M3 near foot",upright_frame,rod(lateral,low+data["anchor_z"],-1,13,1.7))
            if not .25<=tip<=1.5:
                raise ValueError("Incorrect thread projection at foot")
            for y in (-data["foot"],data["foot"]):
                h=data["anchor_z"]
                def from_side(shape):
                    return shape.rotate((0,90*s,0)).translate((axis,y,h))
                shank=from_side(rod(0,0,head_x-data["anchor_length"],head_x,3))
                anchor_head=from_side(rod(0,0,head_x,head_x+30,5.8))
                inner=-6-data["tab_seat"]
                nut=from_side(hexagon(0,0,inner-5,5,10))
                # A probe spanning the entire window must exit both faces.
                span=data["height"]*pitch
                near=data["foot"]-6.15
                probe=Manifold.cube((6.18,span/2-near,data["base_depth"]+2))
                probe=probe.translate((inner-6.19,near if y>0 else -span/2,-1))
                clear("through nut slot",meshes["base"],probe.rotate((0,0,0 if s>0 else 180)).translate((axis,0,0)))
                for rise in range(14):
                    clear("base nut insertion",meshes["base"],nut.translate((0,np.sign(y)*rise,0)))
                for item in (meshes["base"],*(to_base(upright_parts[n]) for n in halves)):
                    for piece in (shank,anchor_head,nut):
                        clear("side attachment",item,piece)
                hub_y=h-data["axis_z"]
                for half_body in (() if s<0 else halves):
                    clear("M3 above M6",parts[half_body],rod(y,hub_y+pitch/2,-1,13,1.5))
                if np.hypot(y,hub_y)<=radius+6:
                    raise ValueError("Anchor too close to the moving clamp")
        if not single:
            # Measure the assembled payload clearance from the actual printing meshes.
            base_bounds=meshes["base"].bounding_box()
            base_length=base_bounds[3]-base_bounds[0]
            gap=base_length + parts["retainer"].bounding_box()[2] + plain["plain_inner"].bounding_box()[2]
            if not np.isclose(gap,data["width"]*pitch,atol=.001) or not np.isclose(base_length,data["base_length_mm"]):
                raise ValueError("Wrong clear opening between hub faces")
        seat_z=data["mount_seat"]
        cap_gap=20.0
        for x,y in (cross[1:3] if single else cross):
            clear("base mounting",meshes["base"],rod(x,y,-2,15,3)+rod(x,y,seat_z,15,5.8))
            if single:
                for name in ("front","back"):
                    upright=parts[name].rotate((90,0,90)).translate(origin)
                    clear("single mount access",upright,rod(x,y,seat_z,35,5.8))
                # Check the moving kick against the seated hex heads.
                for i in range(count):
                    moved=latch.rotate((0,0,i*step)).rotate((90,0,90)).translate(origin)
                    cap=hexagon(x,y,seat_z,4,10)
                    clear("single hex head clearance",moved,cap)
                    cap_gap=min(cap_gap,moved.min_gap(cap,20))
        if single and cap_gap<.5:
            raise ValueError("Insufficient clearance at single mount head")
    checks = dict(assembly_head="M6 hex",extension_m6=10 if extended else 0,extension_m3=26 if extended else 0,
                  steel_head_key=True,solid_clip_sides=True,shoe_clearance_mm=data["shoe_clearance"],
                  flush_head_mm=round(kick_back-latch.bounding_box()[2],3),
                  wheel_shoulder_mm=data["shoulder"],clip_thickness_mm=data["kick_depth"],
                  standard_frame_screws=4,frame_screw_end_inset_mm=4,frame_screw_spacing_mm=45,
                  smooth_bearing_pocket_diameter_mm=65.4,
                  bearing_pocket_diameter_mm=round(65+2*data["outer_play"],3),
                  insert_diameter_mm=round(50-2*data["fit"],3),
                  bearing_axial_mm=round(7+data["axial_play"],3),split_gap_mm=data["squeeze"],
                  guide_posts=2,guide_screw_mm=20,guide_screw_tip_clearance_mm=round(11.65-20-mount,3),
                  lock_quadrant_fraction=round(coverage,3),m6_land_mm=data["hole_land"],post_clearance_mm=data["post_clearance"],
                  guide_flat_clearance_mm=round((5.91425+data["guide_clearance"])*np.cos(np.pi/6)-5,3),
                  spacer_screw_mm=16,spacer_m3_hex_seats=1,spacer_m3_bridge_steps_mm=[.2,.2],drive_bolt_mm=data["drive_length"], drive_nut="M6", nut_in_wheel=True, overhang=True,
                  locked_clamp_height_mm=round(-kick_back,2), released_engagement_mm=round(engagement,2),
                  wheel_mm=thickness, grip_diameter_mm=2*grip, grip_past_bearing_mm=round(reach-32.5,2),
                  mounting_face_mm=round(-mount,2), released_clamp_setback_mm=round(top_clearance,2), rear_projection_mm=round(travel-kick_back,3), drive_nuts=2,
                  key_nut="M6",key_nut_overlap_released_mm=round(nut_height-travel-data["floor_gap"],2),
                  yellow_web_mm=data["clip_web"],recess_depth_mm=round(guide_start-mount,2),
                  head_depth_mm=head,locks=1,free_holders=int(tilt and not single),
                  wheel_projection_past_hub_mm=round(projection,3),
                  wheel_nut_start_mm=round(nut_z,3), bolt_tip_mm=round(end,3),
                  locked_bolt_recess_mm=round(roof,3), kick_travel_checked_mm=travel,
                  loose_dome_clearance_mm=round(travel-data["ball_h"],3),
                  socket_depth_mm=depth,bump_height_mm=data["ball_h"],
                  socket_sphere_radius_mm=R,bump_sphere_radius_mm=data["ball_curve"],
                  detent_pitch_degrees=step, pocket_radius_mm=r, dome_radius_mm=data["ball_r"],
                  bearing_to_track_mm=round(float(np.hypot(mid-32.5-data["outer_play"],12-seat+R-depth)-R),3),
                  floor_over_seat_mm=round(12-depth-seat,3),
                  pieces=len(data["pieces"]), watertight=True, indexed_positions=count,
                  blocked_midpoints=count, released_midpoints=count, access_diameter_mm=2*access,
                  cross_recess_mm=data["recess_depth"],flat_m6_seats=len(cross),
                  mount_screw_mm=data["mount_length"],mount_thread_mm=round(tip_z-floor_z,2),
                  exterior_m6=periphery, hub_m6=len(cross), hub_m3=len(accessory), midpoint_m3=len(midpoints), drive_angle=angle,
                  archive_revisions=history(folder) if data.get("document_oobb_development") else 0)
    if data.get("bend"):
        # Check the stationary connection against conservative full-turn solids
        # on both axes. Neither angle depends on the other.
        rise=data["bend_rise"]
        offset=data.get("bend_offset",0)
        for role in ("back","front","retainer","dial","insert","wheel","latch"):
            a,b=meshes[role],meshes["upper_"+role]
            if (a-b).volume()+(b-a).volume()>.001:
                raise ValueError("Unequal bearing parts "+role)
        saddle=meshes["saddle"].translate((15,0,-37.5)).rotate((0,-90,0))
        # Mount both printed meshes using rotations only. The centred profile
        # can turn end for end. Offset profiles require a handed print pair.
        left=meshes["upper_saddle"].translate((15,0,-37.5)).rotate((0,-90,0)).rotate((0,0,180))
        reflected=saddle.mirror((1,0,0))
        if (reflected-left).volume()+(left-reflected).volume()>.001:
            raise ValueError("Saddles cannot be assembled with both short lips forward")
        saddles=saddle+left
        def vertical(body):
            return body.rotate((-90,0,0)).translate((0,-6-offset,rise))
        bottom=frame.rotate((180,0,0))
        upright=vertical(frame)
        clear("T horizontal leg",bottom,saddles)
        clear("T vertical leg",upright,saddles)
        clear("T bearings",bottom,upright)
        moving=rod(0,0,mount,0,float(radius)+.01,256)+rod(0,0,12,12+thickness,float(reach)+.01,256)
        lower=moving.rotate((180,0,0))
        upper=vertical(moving)
        clear("independent full turns",upper,lower)
        clear("T lower sweep",lower,saddles+upright)
        clear("T upper sweep",upper,saddles+bottom)
        fixed_joint=bottom+saddles+upright
        for x in (-30,30):
            for y in (-30,30):
                bolt=rod(x,y,-17,13,3)+rod(x,y,13,17,5.8)+rod(x,y,-17,-12,5.8)
                clear("T vertical M6",bolt,bottom+saddles+lower+upper)
                fixed_joint+=bolt
            if offset:
                # Each keyed head presents a flat to the rotating upper clip.
                phase=30+45*np.sign(x)
                bolt=rod(x,30,0,30,3)+hexagon(x,30,-4,4,10,phase)+rod(x,30,25,30,5.8)
                clear("M6 head insertion",vertical(hexagon(x,30,-9,9,10,phase)),saddles)
                if (vertical(hexagon(x,30,-4,4,10,phase+30)) ^ saddles).volume()<.1:
                    raise ValueError("Unkeyed offset bolt head")
            else:
                bolt=rod(x,30,-11.5,28.5,3)+rod(x,30,-15.5,-11.5,5.8)+rod(x,30,23.5,28.5,5.8)
            clear("T horizontal M6",vertical(bolt),upright+saddles+lower+upper)
            fixed_joint+=vertical(bolt)
        if offset:
            # A plane separates any flat attachment from the entire joint at
            # every angle. Also sweep a solid enclosing the example plate.
            plane=-offset-6+mount
            clearance=min(obj.bounding_box()[1] for obj in (fixed_joint,lower))-plane
            if clearance<2:
                raise ValueError("Attachment does not clear the lower joint")
            sweep=rod(0,0,mount-6,mount,86,256)
            clear("3 x 11 plate full turn",vertical(sweep),fixed_joint+lower)
            clear("plate against both lock states",sweep,rotor+latch+released)
            for x in (-pitch,pitch):
                tip=mount-4+25
                if not floor_z+5<=tip<=12:
                    raise ValueError("Payload bolt engagement")
                fixing=rod(x,0,mount-4,tip,3)+hexagon(x,0,floor_z,5,10,0)
                clear("attachment with wheel installed",fixing,rotor+parts["wheel"]+latch+released)
            checks.update(handed_saddles=True,upper_offset_mm=offset,payload_sweep_degrees=360,
                          payload_to_joint_mm=round(clearance,3),
                          payload_to_base_edge_mm=round(-plane-37.5,3),
                          released_lock_to_payload_mm=round(kick_back-travel-mount,3))
        checks.update(locks=2,axis_angle_degrees=90,upper_axis_height_mm=rise,
                      independent_positions=count**2,saddles=2,standard_pan_sets=2)
    if data.get("rail_row"):
        row=data["rail_row"]
        # The farthest mesh vertex bounds every intermediate angle, including
        # rotation between index stops. Use a solid rail, ignoring slot relief.
        clearance=row-10-max(radius,reach)
        if clearance<1:
            raise ValueError("2020 extrusion intrudes on the rotating lock")
        rail=Manifold.cube((20,140,20)).translate((-row-10,-70,-20))
        for moving in (latch,released):
            clear("rail at closest approach",moving.rotate((0,0,45)),rail)
        for j in range(-4,5):
            if abs(j)==3: continue  # housing fastener
            clear("2020 row",frame,rod(-row,j*pitch/2,-1,13,1.7 if j%2 else 3.2))
        checks.update(rail_row_mm=row,rail_sweep_clearance_mm=round(float(clearance),3),
                      rail_sweep_degrees=360)
    if tilt:
        checks.update(through_nut_slots=2 if single else 4,flat_joint=True,base_m3=sum(k==3 for _,_,k in grid),base_m6=sum(k==6 for _,_,k in grid),
                      anchor_spacing_mm=2*data["foot"],base_pieces=2 if single else 1, uprights=1 if single else 2, axis_height_mm=data["axis_z"], exposed_thread_mm=round(tip,2), anchor_entry="side", anchor_height_mm=data["anchor_z"],
                      radial_clearance_to_base_mm=round(data["axis_z"]-recessed_base-float(radius),2))
        if single:
            checks.update(minimum_mounted_head_gap_mm=round(cap_gap,3))
        else:
            checks.update(follower_depth_mm=round(hub.bounding_box()[5]-hub.bounding_box()[2],3),
                          follower_projection_mm=round(-hub.bounding_box()[2],3),
                          clear_width_mm=round(gap,3),base_length_mm=round(base_length,3),
                          outside_width_mm=round(base_length+24,3))
    (folder/"checks.json").write_text(json.dumps(checks,indent=2)+"\n")
    print(folder.name,checks)


def main(**kwargs):
    pan = next(records(filter="bearing_pan_"))[0]
    for folder,data in records(**kwargs):
        if data.get("bend"):
            standard=next(f for f,d in records() if d["oobb_type"]=="pan" and d["plate_width"]==5)
            for role in ("front","back","retainer","insert","dial","wheel","latch"):
                name=f"3dpr_{role}.stl"
                if (standard/name).read_bytes()!=(folder/name).read_bytes():
                    raise ValueError(f"Not the standard 5 × 5 {role}")
        if data["oobb_type"]=="tilt":
            for role in ("back","front","insert","dial","retainer","latch","wheel"):
                if data["plate_width"]>7 and role in ("back","front"):
                    continue  # Tall frames have an offset bearing.
                filename = f"3dpr_{role}.stl"
                if (pan/filename).read_bytes() != (folder/filename).read_bytes():
                    a=solid(trimesh.load_mesh(pan/filename))
                    b=solid(trimesh.load_mesh(folder/filename))
                    if (a-b).volume()+(b-a).volume()>.001:
                        raise ValueError("Tilt uses a different pan component: "+role)
        verify(folder,data)


if __name__=="__main__":
    main()



