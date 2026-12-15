"""One pan bed, two tilt beds. Keep all physical copies separately selectable."""
import json
import sys
from zipfile import ZipFile

import trimesh

from working_mechanism import ROOT, records

sys.path.insert(0, str(ROOT / "components/print_profiles"))
from print_projects import publish_print_projects, slice_print_projects
from project_summary import SummaryPlate


def template(**kwargs):
    walls = kwargs.get("walls", 4)
    source = ROOT / "source_file/print_profiles/default.3mf"
    target = source.with_name("pan_tilt.3mf")
    with ZipFile(source) as src, ZipFile(target, "w") as dst:
        for member in src.infolist():
            payload = src.read(member)
            if member.filename == "Metadata/project_settings.config":
                settings = json.loads(payload)
                settings["wipe_tower_x"] = ["196"] * 4
                settings["wipe_tower_y"] = ["16"] * 4
                settings["enable_support"] = "0"
                settings["wall_loops"] = str(walls)
                payload = json.dumps(settings,indent=4).encode()
            dst.writestr(member,payload)
    return target


def main(**kwargs):
    slice_profiles = kwargs.get("slice_profiles", True)
    plates = []
    for folder,data in records(**kwargs):
        single = data.get("single", False)
        name = "Single tilt" if single else data["oobb_type"].title()
        for number in sorted({p["plate"] for p in data["pieces"]}):
            bodies = []
            slots = []
            for p in data["pieces"]:
                if p["plate"] != number:
                    continue
                mesh = trimesh.load_mesh(folder/f'3dpr_{p["role"]}.stl')
                mesh.apply_translation((p["x"],p["y"],0))
                label = " ".join([p["side"],p["role"]]).strip().title()
                bodies.append((label,mesh))
                slots.append(p["slot"])
            source = folder/("3dpr.stl" if name=="Pan" or single else f"3dpr_plate_{number}.stl")
            plates.append(SummaryPlate(
                part_id=folder.name, name=f"OOBB 6810 {name} - {number}",
                pieces=bodies, filaments=slots, keep_layout=True,
                source_stls=[source.relative_to(ROOT).as_posix()],
                notes=("Single upright option. Use instead of the two twin plates." if single else
                       "Twin upright option. Print both twin plates." if name=="Tilt" else
                       "Common pan. Choose either tilt option.")))
    indexes = publish_print_projects(repo_root=ROOT, title="OOBB 6810 pan and tilt", plates=plates,
                                     template=template(**kwargs),full_catalogue=not kwargs.get("filter"))
    if slice_profiles:
        slice_print_projects(indexes)


if __name__=="__main__":
    main()


