"""Fit checks on the actual triangulated print parts, in station coordinates."""
from hashlib import sha256
import json
from itertools import combinations

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

from working_mechanism import records


def solid(mesh):
    if not mesh.is_volume or mesh.body_count != 1 or abs(mesh.bounds[0, 2]) > .001:
        raise ValueError("Expected a single solid touching the bed")
    result = Manifold(Mesh(np.asarray(mesh.vertices, dtype=np.float32),
                           np.asarray(mesh.faces, dtype=np.uint32)))
    if result.is_empty():
        raise ValueError(result.status())
    return result


def rod(x, y, low, high, radius):
    return Manifold.cylinder(high-low, radius, circular_segments=80).translate((x, y, low))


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


def verify(folder, data):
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
        offset = [piece["x"]+235*(piece["plate"]-1), piece["y"], 0]
        index = next(i for i,b in enumerate(bodies) if np.allclose(b.bounds, mesh.bounds+offset, atol=.001))
        body = bodies.pop(index)
        if not body.is_volume or not np.isclose(body.volume,mesh.volume,rtol=1e-6):
            raise ValueError(f"Invalid layout for {role}")
    if bodies:
        raise ValueError("Unexpected objects on print bed")

    face = data["wheel_depth"]-data["retainer_depth"]
    station = data["station"]
    thickness = data["wheel_depth"]
    seat = 9.5 + data["axial_play"]/2
    parts = dict(back=meshes["back"], front=meshes["front"].rotate((180,0,0)).translate((0,0,12)),
                 insert=meshes["insert"], dial=meshes["dial"].translate((0,0,seat)),
                 wheel=meshes["wheel"].rotate((180,0,0)).translate((0,station,face)),
                 retainer=meshes["retainer"].translate((0,0,-data["retainer_depth"])),
                 bearing=rod(0,0,2.5,9.5,32.5)-rod(0,0,2,10,25))
    latch=meshes["latch"].rotate((180,0,0)).translate((0,22.75,data["kick_top"]))
    latch=diagonal(latch)
    parts["latch"]=latch
    parts["wheel"]=diagonal(parts["wheel"])
    for a,b in combinations(parts,2):
        clear(a+" / "+b,parts[a],parts[b])

    def hexagon(x,y,z,h,flats,phase=30):
        return Manifold.cylinder(h,flats/np.sqrt(3),circular_segments=6).rotate(
            (0,0,phase)).translate((x,y,z))

    rotor = parts["insert"] + parts["dial"] + parts["retainer"]
    for x,y in cross:
        clear("M6 shank",rotor,rod(x,y,-22,45,3))
        clear("M6 against wheel",parts["wheel"],rod(x,y,-10,6,3))
        if tilt:
            clear("M6 head access",rotor,rod(x,y,4,42,5.6))
            clear("tool through kick",latch,rod(x,y,4,42,5.6))
        else:
            nut=hexagon(x,y,.5,5,10,0 if y==0 else 30)
            clear("captured pan nut",rotor,nut)
            clear("pan nut and wheel",parts["wheel"],nut)
            clear("pan nut and kick",latch,nut)
            clear("nut loading",parts["insert"],hexagon(x,y,-1,6.5,10,0 if y==0 else 30))
    for x,y in ((pitch,pitch),(pitch,-pitch),(-pitch,-pitch)):
        clear("M3 accessory hole",rotor+latch,rod(x,y,-10,16,1.6))
    periphery=0
    for i in range(-6,7):
        for j in range(-6,7):
            x,y=i*pitch/2,j*pitch/2
            if np.hypot(x,y)<39: continue
            wall=rod(x,y,3.3,4,4.2)-rod(x,y,3.2,4.1,3.4)
            if (wall-parts["back"]).volume()<.001 and ((parts["back"]+parts["front"])^rod(x,y,0,12,3.05)).volume()<.001:
                periphery+=1
    if periphery<4:
        raise ValueError("Missing exterior M6 holes")
    under = face-data["wheel_depth"]+data["head_seat"]
    end = under+data["drive_length"]
    travel=1.6
    nut_z=data["nut_z"]
    roof = data["kick_top"]-end
    lid = diagonal(rod(0,station,data["kick_top"]-.7,data["kick_top"]-.01,2))
    if (lid-latch).volume()>.001:
        raise ValueError("Missing roof over the kick bolt")
    if (not np.isclose(face-parts["wheel"].bounding_box()[2],thickness)
            or end-(nut_z+travel)<3.2 or nut_z+3.2+travel>12 or end>12 or roof<1 or data["kick_top"]+travel>=data["pad_top"]):
        raise ValueError("Wheel thickness, thread engagement or closed kick clearance")
    for name in parts:
        clear("thumb bolt "+name,parts[name],diagonal(rod(0,station,under,end,2)))
    clear("open head pocket",parts["wheel"],diagonal(hexagon(0,station,under-7,7,7)))
    if not np.isclose(parts["wheel"].bounding_box()[2],-data["retainer_depth"]):
        raise ValueError("Wheel projects past rear of hub")
    # Check the full round wheel envelope, its retaining flange and the thumb notch.
    clear("wheel sweep",rotor,diagonal(rod(0,station,face-thickness,face,data["wheel_radius"])))
    clear("flange sweep",rotor,diagonal(rod(0,station,face-1.2,face,data["flange_radius"])))
    if (parts["wheel"].translate((0,0,-1)) ^ parts["retainer"]).volume()<2:
        raise ValueError("Wheel flange can slip through the retainer")
    clear("thumb access",parts["retainer"],diagonal(rod(0,station+9,-4.4,0,5)))
    # Exclude the 0.02 mm through-cut allowance on the 3.2 mm stem seat.
    wall=diagonal(rod(0,station,face+.5,3.17,4.8)-rod(0,station,face,3.3,2.4))
    if (wall-rotor).volume()>.001:
        raise ValueError("Missing wheel thrust surface")
    for x,y in ((10.4,10.4),(-10.4,-10.4),(10.4,-10.4)):
        clear("retainer nut",parts["retainer"],hexagon(x,y,.75-data["retainer_depth"],2.4,5.5))
        screw = rod(x,y,-4.35,11.65,1.5)
        for name in ("retainer","insert","dial","latch","wheel"):
            clear("hub screw "+name,parts[name],screw)
    for offset in range(21):
        clear("kick nut loading",latch,diagonal(hexagon(0,station+offset,nut_z,3.2,7)))
    for height in np.linspace(0,travel,12):
        kick = latch.translate((0,0,float(height)))
        clear("nut in hub",rotor,diagonal(hexagon(0,station,nut_z+float(height),3.2,7)))
        for name in ("front","dial","insert"):
            clear("kick stroke "+name,parts[name],kick)
    guide=diagonal(rod(0,data["guide_radius"]+1,3.6,11.9,.8))
    if (guide-latch).volume()>.001:
        raise ValueError("Missing stem key")
    step=data["index_degrees"]
    count=round(360/step)
    if count*step!=360:
        raise ValueError("Cannot divide circle evenly")
    fixed = parts["front"]
    mid = data["detent_radius"]
    r = data["socket_r"]
    if mid-r<33.8 or not np.isclose(fixed.bounding_box()[5],12):
        raise ValueError("Socket too close to bearing or incorrect housing height")
    # Measure each hemisphere at two depths, the web under it and the full
    # thickness lands on each side. Verify a continuous lip beyond the race.
    shallow=rod(0,mid,11.85,12.01,r-.05)
    bottom=rod(0,mid,12-r+.05,11.9,.2)
    floor=rod(0,mid,9.6,12-r-.03,1)
    land=rod(0,mid,9.6,11.99,1).rotate((0,0,step/2))
    lip=rod(0,0,9.6,11.99,mid-r-.05)-rod(0,0,9.59,12,32.7)
    if (lip-fixed).volume()>.001:
        raise ValueError("Interrupted bearing lip")
    for i in range(count):
        clear("hemisphere",fixed,(shallow+bottom).rotate((0,0,i*step)))
        if ((floor+land).rotate((0,0,i*step))-fixed).volume()>.001:
            raise ValueError(f"Missing socket floor or land at {i}")
        aligned = latch.rotate((0,0,i*step))
        clear(f"index {i}",aligned,fixed)
        between = latch.rotate((0,0,(i+.5)*step))
        if (between ^ fixed).volume()<10:
            raise ValueError(f"Missed land at {i}")
        clear("unlocked",between.translate((0,0,travel)),fixed)
    radius=max(np.linalg.norm(latch.to_mesh().vert_properties[:,:2],axis=1))
    if tilt:
        recessed_base=data["base_depth"]-data["ledge"]
        if radius+recessed_base >= data["axis_z"] or station+data["wheel_radius"] >= data["axis_z"]-data["base_depth"]:
            raise ValueError("Tilt sweep clashes with base")
        for s in ([1] if single else [-1,1]):
            axis = 0 if single else s*(data["height"]*pitch/2-6)
            origin=(axis-s*6,0,data["axis_z"])
            for name in ("back","front","latch","wheel","retainer"):
                body = parts[name].rotate((0,0,180-angle)).rotate((90,0,90*s)) if name in ("latch","wheel") else parts[name].rotate((90,0,90*s))
                clear("upright step "+name,meshes["base"],body.translate(origin))
            for y in (-data["foot"],data["foot"]):
                x = axis
                tip = 6.5+data["anchor_length"]
                tool = rod(x,y,-1,6.5,5.3)+rod(x,y,6.5,tip,3)
                clear("base socket",meshes["base"],tool)
                if not data["base_depth"]+9 < tip < data["base_depth"]+10.5:
                    raise ValueError("Need an exposed bolt tip within the window")
                for name in ("back","front"):
                    wall = parts[name].rotate((90,0,90*s)).translate(origin)
                    clear("upright anchor",wall,tool)
                    for offset in (0,3,6,9,12):
                        clear("side loading",wall,hexagon(x,y+np.sign(y)*offset,data["base_depth"]+4,5,10,0))
        seat_z=data.get("mount_seat",2.5)
        cap_gap=5.0
        for x,y in (cross[1:3] if single else cross):
            clear("base mounting",meshes["base"],rod(x,y,-2,15,3)+rod(x,y,seat_z,15,5.6))
            if single:
                for name in ("front","back"):
                    upright=parts[name].rotate((90,0,90)).translate(origin)
                    clear("single mount access",upright,rod(x,y,seat_z,35,5.5))
                # Check the moving kick against the seated socket caps.
                for i in range(count):
                    moved=latch.rotate((0,0,i*step)).rotate((90,0,90)).translate(origin)
                    cap=rod(x,y,seat_z,seat_z+6,5)
                    clear("single cap clearance",moved,cap)
                    cap_gap=min(cap_gap,moved.min_gap(cap,1))
        if single and cap_gap<.5:
            raise ValueError("Insufficient clearance at single mount head")
    checks = dict(wheel_mm=thickness, rear_projection_mm=round(thickness-face,3), drive_nuts=1,
                  wheel_projection_past_hub_mm=round(thickness-face-data["retainer_depth"],3),
                  released_nut_top_mm=round(nut_z+3.2+travel,3), bolt_tip_mm=round(end,3),
                  locked_bolt_recess_mm=round(roof,3), kick_travel_checked_mm=travel,
                  detent_pitch_degrees=step, pocket_radius_mm=r, dome_radius_mm=data["ball_r"],
                  bearing_to_track_mm=round(mid-r-32.5,3), floor_over_seat_mm=round(12-r-seat,3),
                  pieces=len(data["pieces"]), watertight=True, indexed_positions=count,
                  blocked_midpoints=count, released_midpoints=count, access_diameter_mm=11.2,
                  exterior_m6=periphery, hub_m6=len(cross), hub_m3=3, drive_angle=angle,
                  archive_revisions=history(folder) if data.get("document_oobb_development") else 0)
    if tilt:
        checks.update(uprights=1 if single else 2, axis_height_mm=data["axis_z"], exposed_thread_mm=tip-(data["base_depth"]+9),
                      radial_clearance_to_base_mm=round(data["axis_z"]-recessed_base-float(radius),2))
        if single:
            checks.update(minimum_mounted_head_gap_mm=round(cap_gap,3))
    (folder/"checks.json").write_text(json.dumps(checks,indent=2)+"\n")
    print(folder.name,checks)


def main(**kwargs):
    for folder,data in records(**kwargs):
        verify(folder,data)


if __name__=="__main__":
    main()



