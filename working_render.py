"""Stage the same coloured geometry as the archived SCAD assemblies."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import shutil
import subprocess

from PIL import Image

from working_mechanism import ROOT, export_stl, records, write


def render(folder, data, **kwargs):
    blender = kwargs.get("blender") or os.getenv("BLENDER_EXE") or shutil.which("blender")
    selected = kwargs.get("render_views")
    turn_frames = kwargs.get("turn_frames", 90)
    studio = ROOT / "build" / folder.name
    studio.mkdir(parents=True, exist_ok=True)
    jobs = {}
    views = {"assembled":"assembly", "exploded":"exploded"}
    if data["oobb_type"] == "pan":
        views["drive_exploded"] = "drive_exploded"
        views["lock_section"] = "lock_section"
        views["track_detail"] = "track_detail"
        views["hub_rear"] = "hub_rear"
        views["hub_front"] = "hub_front"
    if data["oobb_type"] == "tilt":
        views["stacked"] = "stacked"
        if not selected or "base" in selected:
            jobs["base"] = {"teal": str(folder/"3dpr_base.stl")}
    if data.get("bend"):
        views["lock_section"]="lock_section"
    if data.get("bend_offset"):
        views["payload"]="payload"
    if data.get("rail_row"):
        views["extrusion"]="extrusion"
    if data.get("single"):
        views["both_faces"] = "both_faces"
    colours=(("teal","#00B1B7"), ("black","#17191B"), ("yellow","#FEC601"), ("steel","#B5BEC6"))
    with ThreadPoolExecutor(max_workers=3) as pool:
        tasks = []
        for view, stem in views.items():
            if selected and view not in selected and not (view == "stacked" and "pan_mount" in selected):
                continue
            jobs[view] = {}
            scene = (folder/(stem + ".scad")).read_text(encoding="utf-8")
            for material, colour in colours:
                if view == "hub_rear" and material == "teal":
                    continue
                if view == "hub_front" and material not in ("black", "steel"):
                    continue
                source = write(studio, view+"_"+material, scene.replace('layer = "";',f'layer = "{colour}";'))
                tasks.append(pool.submit(export_stl,source))
                jobs[view][material] = str(source.with_suffix(".stl"))
        if data.get("bend_offset") and (not selected or "rotation" in selected):
            # Step 3 contains the stationary housing, bearing and frame screws.
            # Import the released hub and attached plate as a rigid second group.
            fixed=(folder/"assembly.scad").read_text(encoding="utf-8")
            fixed=fixed.replace("unit(t,gap,upper_angle,", "unit(3,gap,upper_angle,")
            moving=(folder/"payload.scad").read_text(encoding="utf-8")
            moving=moving.replace("model();", """translate([0,-6-bend_offset,bend_rise])
    rotate([-90,0,0]) rotate(upper_angle) drive(9,0,travel);""")
            groups=dict(pivot=[0,-6-data["bend_offset"],data["bend_rise"]],frames=turn_frames)
            for prefix,body in (("fixed",fixed),("moving",moving)):
                for colour,code in colours:
                    key=prefix+"_"+colour
                    path=write(studio,key,body.replace('layer = "";',f'layer = "{code}";'))
                    tasks.append(pool.submit(export_stl,path))
                    groups[key]=str(path.with_suffix(".stl"))
            jobs["rotation"]=groups
        for job in tasks:
            job.result()
    if "stacked" in jobs and (not selected or "pan_mount" in selected):
        jobs["pan_mount"] = jobs["stacked"]
        if selected and "stacked" not in selected:
            del jobs["stacked"]
    if not jobs:
        return
    config = studio/("base.json" if set(jobs)=={"base"} else "views.json")
    config.write_text(json.dumps(jobs))
    log = studio/("base.log" if set(jobs)=={"base"} else "blender.log")
    with log.open("w") as out:
        result = subprocess.run([blender,"--background","--factory-startup","--python-exit-code","1",
                                 "--python",str(ROOT/"components/pan_tilt_views.py"),"--",str(config),str(folder)],
                                stdout=out,stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(log.read_text(errors="replace")[-1200:])
    if "rotation" in jobs:
        frames=[]
        for index in range(turn_frames):
            with Image.open(studio/f"turn_{index:03}.png") as frame:
                frames.append(frame.convert("RGB"))
        frames[0].save(folder/"rotation.webp",save_all=True,append_images=frames[1:],
                       duration=round(6000/turn_frames),loop=0,quality=86)


def main(**kwargs):
    for folder,data in records(**kwargs):
        render(folder,data,**kwargs)


if __name__ == "__main__":
    main()

