"""Publish the pan, all three twin widths and the single tilt as selectable parts."""
import json
import math
import sys
from zipfile import ZipFile

import trimesh

from working_mechanism import ROOT, records

sys.path.insert(0, str(ROOT / "components/print_profiles"))
from print_projects import publish_print_projects, slice_print_projects
from project_summary import SummaryPlate


def template(**kwargs):
    walls = kwargs.get("walls", 4)
    plate_count = kwargs.get("plate_count", 6)
    source = ROOT / "source_file/print_profiles/default.3mf"
    target = source.with_name("pan_tilt.3mf")
    with ZipFile(source) as src, ZipFile(target, "w") as dst:
        for member in src.infolist():
            payload = src.read(member)
            if member.filename == "Metadata/project_settings.config":
                settings = json.loads(payload)
                settings["wipe_tower_x"] = ["196"] * plate_count
                settings["wipe_tower_y"] = ["16"] * plate_count
                settings["enable_support"] = "0"
                settings["wall_loops"] = str(walls)
                payload = json.dumps(settings,indent=4).encode()
            dst.writestr(member,payload)
    return target


def main(**kwargs):
    slice_profiles = kwargs.get("slice_profiles", True)
    # The solid lock wings use the front right of the compact single bed.
    single_tower_x = kwargs.get("single_tower_x", 44)
    # The rim of the lock extends over the old tower position on the tall twin bed.
    twin_tower_y = kwargs.get("twin_tower_y", 8)
    plates = []
    for folder,data in records(**kwargs):
        single = data.get("single", False)
        name = ("90 degree offset" if data.get("bend_offset") else "90 degree T" if data.get("bend") else "2020 pan" if data.get("rail_row") else "Single tilt" if single else "Pan" if data["oobb_type"]=="pan"
                else f'Twin tilt {data["width"]} units')
        for number in sorted({p["plate"] for p in data["pieces"]}):
            bodies = []
            slots = []
            for p in data["pieces"]:
                if p["plate"] != number:
                    continue
                mesh = trimesh.load_mesh(folder/f'3dpr_{p["role"]}.stl')
                if p["rotation"]:
                    mesh.apply_transform(trimesh.transformations.rotation_matrix(math.radians(p["rotation"]), [0,0,1]))
                mesh.apply_translation((p["x"],p["y"],0))
                label = " ".join([p["side"],p["role"]]).strip().title()
                bodies.append((label,mesh))
                slots.append(p["slot"])
            source = folder/("3dpr.stl" if data["oobb_type"]=="pan" or single else f"3dpr_plate_{number}.stl")
            size = f"{data['width']}x{data['height']}" if data["oobb_type"]=="pan" else f"{data['plate_width']}x5"
            plates.append(SummaryPlate(
                part_id=folder.name, name=f"OOBB 6810 {name} - {size} - {number}",
                pieces=bodies, filaments=slots, keep_layout=True,
                wipe_tower_x=single_tower_x if single and data["plate_width"]==7 else None,
                wipe_tower_y=twin_tower_y if number==2 and data["plate_width"]==9 else None,
                source_stls=[source.relative_to(ROOT).as_posix()],
                notes=("Print both plates. Each contains a 5 x 5 lock and a saddle." if data.get("bend") else
                       "Use the offset end row for 20 x 20 extrusion." if data.get("rail_row") else
                       "Single upright option. Use instead of the two twin plates." if single else
                       f'{data["clear_width_mm"]} mm opening. Print both plates of this width.' if name.startswith("Twin") else
                       "Choose a matching tilt or use the pan alone.")))
    indexes = publish_print_projects(repo_root=ROOT, title="OOBB 6810 pan and tilt", plates=plates,
                                     template=template(plate_count=len(plates), **kwargs),full_catalogue=not kwargs.get("filter"))
    if slice_profiles:
        slice_print_projects(indexes)


if __name__=="__main__":
    main()


