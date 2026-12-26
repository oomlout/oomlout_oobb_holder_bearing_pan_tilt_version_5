"""Render the canonical cumulative assembly steps with their actual material layers."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib

from working_mechanism import ROOT, export_stl, records
from working_printed_pieces import render_jobs


def meshes(folder, data, **kwargs):
    cache = Path(kwargs.get("cache", ROOT/"build/book_layers"))
    cache.mkdir(exist_ok=True, parents=True)
    tilt = data["oobb_type"] == "tilt"
    colors = {"teal":"#00B1B7", "steel":"#B5BEC6", "black":"#17191B", "yellow":"#FEC601"}
    changes = dict(teal=(1,3,9), steel=(2,3,4,6,7,8,9) if tilt else (2,3,4,5,6,7,8),
                   black=(4,5,6,8), yellow=(7,))
    if data.get("bend"):
        changes["steel"]=(2,3,4,6,7,8,9)
    if data.get("bend_offset"):
        # Both stations move into their final poses on the last sheet.
        changes=dict(teal=(1,3,9,11),steel=(2,3,5,6,7,8,9,10,11,12),
                     black=(4,5,6,8,9,11),yellow=(7,9,11))
    layers = {}
    jobs = []
    todo = []
    raw = folder/"assembly/render/raw"

    def mesh(text):
        source = cache/(hashlib.sha256(text.encode()).hexdigest()+".scad")
        if not source.with_suffix(".stl").is_file():
            source.write_text(text, encoding="utf8")
            todo.append(source)
        return str(source.with_suffix(".stl"))

    for i in range(1, len(data["steps"])+1):
        text = (folder/f"step_{i:02}.scad").read_text(encoding="utf8")
        if text.count('layer = "";') != 1 or not text.rstrip().endswith(f"model(t={i});"):
            raise ValueError(f"Unexpected layer or stage in {folder} step {i}")
        for color, stages in changes.items():
            if i in stages:
                path = mesh(text.replace('layer = "";', f'layer = "{colors[color]}";'))
                layers[color] = [path, color, [0,0,0], [0,0,0]]
        rear = i in (4,7) or (tilt and i == 5)
        eye = ([-1.9 if rear else 1.9, -1.35, 1.1] if tilt else
               [1.2, -1.5, 2.8])
        objects = list(layers.values())
        if data.get("bend_offset"):
            if i<=8:
                eye=[.5,-1,2.6]
                if i in (4,5,7):
                    # Turn both hubs towards the softboxes to show the black
                    # spacer and yellow clip clearly against the dimpled face.
                    objects=[[path,color,xyz,[180,0,0]] for path,color,xyz,_ in objects]
            elif i<=10:
                eye=[1.1,-1.65,2.45]
            else:
                eye=[1.5,-2.5,1.1] if i==11 else [-1.45,2.5,1.35]
        elif data.get("bend"):
            eye=[1.6,-2,1.25] if rear or i>=7 else [-1.6,2,-1.1]
        elif not tilt and not rear:
            objects = [[path, color, xyz, [180,0,0]] for path, color, xyz, _ in objects]
        jobs.append(dict(target=str(raw/f"step_{i:02}.png"), objects=objects, eye=eye))
    jobs.append(dict(target=str(raw/"book_cover.png"), objects=list(layers.values()),
                     eye=[1.75,-2,1.4] if tilt or data.get("bend") else [-1.3,1.55,1.9]))
    hardware = dict(bearing="difference(){pin(0,0,0,7,32.5,160);pin(0,0,-1,9,25,160);}",
                    nut3="nut(0,0,0,3);", nut6="nut(0,0,0,6);",
                    screw12="countersunk(12);", screw16="countersunk(16);", screw20="countersunk(20);",
                    bolt25="hex_bolt(0,0,0,25);")
    if data.get("bend"):
        hardware["bolt30"]="hex_bolt(0,0,0,30);"
        if not data.get("bend_offset"):
            hardware["bolt40"]="hex_bolt(0,0,0,40);"
    if data.get("single"):
        hardware["bolt55"] = "hex_bolt(0,0,0,55);"
    for old_role in ("bolt22","screw25"):
        (raw/f"part_{old_role}.png").unlink(missing_ok=True)
    for role, shape in hardware.items():
        path = mesh(text.rsplit("model(t=", 1)[0] + shape)
        direction = -1 if role.startswith("bolt") else 1
        jobs.append(dict(target=str(raw/f"part_{role}.png"), eye=[1.5,-1.65,direction*1.25],
                         objects=[[path,"steel",[0,0,0],[0,0,0]]]))
    with ThreadPoolExecutor(max_workers=kwargs.get("book_workers", 3)) as pool:
        list(pool.map(export_stl, todo))
    render_jobs(jobs, **kwargs)


if __name__ == "__main__":
    for directory, details in records():
        print(directory.name, flush=True)
        meshes(directory, details)
