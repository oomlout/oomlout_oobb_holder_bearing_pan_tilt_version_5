"""Build the iPhone 11 example from the same solids as the wide tilt."""
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import json
import os
from pathlib import Path
import shutil
import subprocess

from working_mechanism import ROOT, records, export_stl, write

ASSETS = ROOT/"source_file/iphone11"
LAYERS = ("#00B1B7","#17191B","#FEC601","#B5BEC6","case","buttons","rear_nuts",
          "phone","adapters","corner_bolts","hub_bolts","shims")


def studio_path(data):
    return ROOT/"build"/f"phone_{data['depth']}"


def example_source(folder, data, **kwargs):
    angle = kwargs.get("phone_angle",50 if data["plate_width"]>7 else 30)
    stack = (folder/"stacked.scad").read_text(encoding="utf8")
    stack = stack.replace("tilt_angle = 0;",f"tilt_angle = {angle};")
    pan = next(records(filter="bearing_pan_"))[1]
    extra = data["pad_top"] - 12 - data["follower_lip"]
    setup = f'''
asset_dir = "../../source_file/iphone11";
payload_x = {-extra/2:.3f};
axis_height = {pan["pad_top"]+data["axis_z"]:.3f};
follower_depth = {data["follower_depth"]};
grip_length = {data["pad_top"]-data["recess_depth"]:.3f};
'''
    return stack + setup + (ASSETS/"payload.scad").read_text(encoding="utf8")


def prepare(folder, data, **kwargs):
    workers=kwargs.get("phone_workers",3)
    studio = studio_path(data)
    studio.mkdir(parents=True,exist_ok=True)
    scene = example_source(folder,data,**kwargs)
    write(folder,"iphone11",scene)
    outputs = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        jobs=[]
        for layer in LAYERS:
            path = write(studio,layer.lstrip("#"), scene.replace('layer = "";',f'layer = "{layer}";'))
            jobs.append(pool.submit(export_stl,path))
            outputs[layer]=str(path.with_suffix(".stl"))
        for job in jobs:
            job.result()
    (studio/"pieces.json").write_text(json.dumps(outputs,indent=2))
    return outputs


def check_fit(folder, data, **kwargs):
    """Check the illustrated pose against the actual assembly meshes."""
    angle=kwargs.get("phone_angle",50 if data["plate_width"]>7 else 30)
    import numpy as np
    import trimesh
    from manifold3d import Manifold, Mesh
    from working_validate import clear
    axis_height = data["pad_top"] + data["axis_z"]
    sweep_radius = 0
    stops = np.arange(0,360,data["index_degrees"])
    offsets = np.radians(stops-angle)
    heights = np.full(len(stops),np.inf)
    studio = studio_path(data)
    solids={}
    for name,path in json.loads((studio/"pieces.json").read_text()).items():
        mesh=trimesh.load_mesh(path)
        if not name.startswith("#"):
            # Every payload triangle stays inside the cylinder containing
            # its vertices, even between indexed positions.
            _, y, z = mesh.vertices.T
            relative_z = z-axis_height
            radius = float(np.hypot(y,relative_z).max())
            if radius>sweep_radius:
                sweep_radius, limiting_part = radius, name
            for index,a in enumerate(offsets):
                dz = y*np.sin(a)+relative_z*np.cos(a)
                heights[index] = min(heights[index],dz.min())
        body=Manifold(Mesh(np.asarray(mesh.vertices,dtype="f"),np.asarray(mesh.faces,dtype="I")))
        if body.is_empty():
            raise ValueError(f"{name} has invalid geometry: {body.status()}")
        solids[name]=body
    for first,second in combinations(solids,2):
        if first.startswith("#") and second.startswith("#"):
            continue  # These are checked separately in working_validate.
        other = solids[second]
        if (first,second)==("case","adapters"):
            # Broad mating faces round independently in the float32 STLs.
            # Separate by two hundredths of a micron along the screen normal.
            a = np.deg2rad(angle)
            other = other.translate((0,-2e-5*np.sin(a),2e-5*np.cos(a)))
        clear(first+" / "+second, solids[first],other)
    left,_,_,right,_,_=solids["case"].bounding_box()
    shim=(data["clear_width_mm"]-(right-left))/2
    clearance=solids["corner_bolts"].min_gap(solids["#00B1B7"],10)
    if abs(shim-.5)>.001 or clearance<1:
        raise ValueError("Check the phone width, shim thickness and lower bolt tips")
    margin = data["axis_z"] - data["base_depth"] - sweep_radius
    if data["plate_width"] > 7 and margin <= 0:
        raise ValueError(f"Payload sweep reaches the base plane by {-margin:.3f} mm")
    at_stops = data["axis_z"] - data["base_depth"] + heights
    # Side fasteners can sit above the base plane. The M6 head and
    # nut both fit inside a circle of radius 10/sqrt(3) about the shank.
    anchor_gap = np.hypot(data["foot"],data["axis_z"]-data["anchor_z"])-10/np.sqrt(3)-sweep_radius
    if data["plate_width"]>7 and anchor_gap<=0:
        raise ValueError("Phone sweep reaches side hardware")
    report=dict(follower_lip_mm=data["follower_lip"],case_to_free_frame_mm=round(shim+data["follower_lip"],3),
                sweep_limit=limiting_part, swept_anchor_margin_mm=round(float(anchor_gap),3),
                closest_stop_degrees=int(stops[at_stops.argmin()]),minimum_indexed_base_clearance_mm=round(float(at_stops.min()),3),
                swept_base_clearance_mm=round(margin,3),angle_degrees=angle,case_width_mm=round(right-left,3),
                shim_per_side_mm=round(shim,3),corner_bolt_gap_mm=round(clearance,3),
                clear_width_mm=data["clear_width_mm"],payload_interference=False)
    (folder/"iphone11_checks.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)


def render_example(folder, data, **kwargs):
    blender = kwargs.get("blender") or os.getenv("BLENDER_EXE") or shutil.which("blender")
    angle = kwargs.get("phone_angle",50 if data["plate_width"]>7 else 30)
    preview = kwargs.get("preview",False)
    samples = kwargs.get("phone_samples", 6 if preview else 32)
    studio = studio_path(data)
    output = studio if preview else folder
    config = dict(parts=json.loads((studio/"pieces.json").read_text()), output=str(output),
                  samples=samples, preview=preview, angle=angle, x=-(data["pad_top"]-12-data["follower_lip"])/2,
                  z=next(records(filter="bearing_pan_"))[1]["pad_top"]+data["axis_z"])
    job = studio/"render.json"
    job.write_text(json.dumps(config,indent=2))
    log=studio/"blender.log"
    with log.open("w") as out:
        result=subprocess.run([blender,"--background","--factory-startup","--python-exit-code","1",
                               "--python",str(ROOT/"components/phone_view.py"),"--",str(job)],
                              stdout=out,stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(log.read_text(errors="replace")[-1600:])


def main(**kwargs):
    rebuild=kwargs.get("rebuild",True)
    draw=kwargs.get("draw",True)
    for folder,data in records(**kwargs):
        if data.get("clear_width_mm")!=165:
            continue
        if rebuild:
            prepare(folder,data,**kwargs)
        check_fit(folder,data,**kwargs)
        if draw:
            render_example(folder,data,**kwargs)


if __name__=="__main__":
    main()
