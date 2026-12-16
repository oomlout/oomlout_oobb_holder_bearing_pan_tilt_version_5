"""Stage the same coloured geometry as the archived SCAD assemblies."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import shutil
import subprocess

from working_mechanism import ROOT, export_stl, records, write


def render(folder, data, **kwargs):
    blender = kwargs.get("blender") or os.getenv("BLENDER_EXE") or shutil.which("blender")
    selected = kwargs.get("render_views")
    studio = ROOT / "build" / ("single" if data.get("single") else data["oobb_type"])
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
    if data.get("single"):
        views["both_faces"] = "both_faces"
    with ThreadPoolExecutor(max_workers=3) as pool:
        tasks = []
        for view, stem in views.items():
            if selected and view not in selected:
                continue
            jobs[view] = {}
            scene = (folder/(stem + ".scad")).read_text(encoding="utf-8")
            for material, colour in (("teal","#00B1B7"), ("black","#17191B"), ("yellow","#FEC601"), ("steel","#B5BEC6")):
                if view == "hub_rear" and material == "teal":
                    continue
                if view == "hub_front" and material not in ("black", "steel"):
                    continue
                source = write(studio, view+"_"+material, scene.replace('layer = "";',f'layer = "{colour}";'))
                tasks.append(pool.submit(export_stl,source))
                jobs[view][material] = str(source.with_suffix(".stl"))
        for job in tasks:
            job.result()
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


def main(**kwargs):
    for folder,data in records(**kwargs):
        render(folder,data,**kwargs)


if __name__ == "__main__":
    main()

