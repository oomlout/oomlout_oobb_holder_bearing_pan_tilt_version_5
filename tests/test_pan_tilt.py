"""Regression checks for the published three-module kit."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import tempfile

import yaml

from working_mechanism import ROOT, layout, library, records
from working_validate import history


def test_current_modules_and_archives():
    designs = list(records())
    assert [d["oobb_type"] for _,d in designs] == ["pan","tilt","tilt"]
    for folder, data in designs:
        assert data["document_oobb_development"]
        assert 360/data["index_degrees"] == 36
        tilt = data["oobb_type"] == "tilt"
        single = data.get("single",False)
        assert len(data["pieces"]) == (9 if single else 12 if tilt else 7)
        if tilt:
            assert (folder/"stacked.scad").is_file()
            assert (folder/"step_10.scad").read_bytes()==(folder/"stacked.scad").read_bytes()
        assert len(list(folder.glob("step_*.scad"))) == (10 if tilt else 8)
        assert (folder/"3dpr.scad").read_text() == library(data)+layout(data["pieces"])+"\n"
        for piece in data["pieces"]:
            if piece["role"] in ("wheel","latch","retainer"):
                assert piece["slot"] == (3 if piece["role"]=="latch" else 1)
        assert "cap" not in {piece["role"] for piece in data["pieces"]}
        assert not list(folder.glob("3dpr_cap.*"))
        assert data["wheel_depth"] == 9.6
        latest = history(folder)
        for view,current in (("3dpr","3dpr"),("assembled","assembly"),("exploded","exploded")):
            archived = folder/"history"/view/f"{view}_{latest}.scad"
            assert archived.read_text() == (folder/f"{current}.scad").read_text()


def test_all_scad_sources_evaluate():
    def compile_source(path):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp)/"model.csg"
            subprocess.run(["openscad","--hardwarnings","-o",str(dest),str(path)],check=True)
            assert dest.stat().st_size > 100
    with ThreadPoolExecutor(max_workers=3) as pool:
        for folder,_ in records():
            list(pool.map(compile_source,folder.rglob("*.scad")))


def test_complete_project_counts():
    data = yaml.safe_load((ROOT/"output/main/plates.yaml").read_bytes())
    assert [p["printed_pieces"] for p in data["files"][0]["plates"]] == [7,5,7,9]


def test_low_profile_lock_and_feet():
    for folder, data in records():
        fit = json.loads((folder/"checks.json").read_bytes())
        assert fit["indexed_positions"] == fit["blocked_midpoints"] == fit["released_midpoints"] == 36
        assert fit["locked_bolt_recess_mm"] >= 0.6
        assert fit["nut_in_wheel"] and fit["drive_nut"] == "M6"
        assert fit["overhang"] and data["overhang"]
        assert fit["released_engagement_mm"] >= 3
        assert fit["grip_diameter_mm"] == 32.8
        assert fit["grip_past_bearing_mm"] == 1.8
        assert fit["locked_clamp_height_mm"] == 8
        assert fit["flush_head_mm"] == 0
        assert fit["steel_head_key"] and fit["solid_clip_sides"]
        assert fit["wheel_shoulder_mm"] == 0.8
        assert fit["clip_thickness_mm"] == 7
        assert fit["bearing_pocket_diameter_mm"] == 65.2
        assert fit["insert_diameter_mm"] == 50 and fit["bearing_axial_mm"] == 7
        assert data["nut_seat"] == 5.6
        assert fit["mounting_face_mm"] == 9.2
        assert fit["released_clamp_setback_mm"] == 0.1
        assert fit["loose_dome_clearance_mm"] == 0.05
        assert fit["kick_travel_checked_mm"] == 1.1
        assert data["drive_length"] == 25
        assert fit["drive_nuts"] == 2
        assert fit["locks"] == 1
        assert fit["free_holders"] == int(data["oobb_type"]=="tilt" and not data.get("single"))
        assert fit["yellow_web_mm"] == 3 and fit["head_depth_mm"] == 4
        assert fit["recess_depth_mm"] == 8.4
        assert fit["key_nut"] == "M6" and fit["key_nut_overlap_released_mm"] == 3.7
        assert fit["drive_angle"] == 45
        assert (fit["hub_m6"],fit["hub_m3"]) == (5,7)
        assert fit["midpoint_m3"] == 4
        assert fit["spacer_m3_hex_seats"] == 3
        assert fit["spacer_m3_bridge_steps_mm"] == [.2,.2]
        assert fit["exterior_m6"] == 14
        assert fit["flat_m6_seats"] == 5 and fit["cross_recess_mm"] == 5.6
        assert fit["access_diameter_mm"] == 12.8
        assert fit["mount_screw_mm"] == 25 and fit["mount_thread_mm"] >= 5
        assert fit["bearing_to_track_mm"] >= 1.3
        assert fit["floor_over_seat_mm"] > 1
        assert (fit["pocket_radius_mm"],fit["socket_depth_mm"],fit["socket_sphere_radius_mm"]) == (2.5,1.25,3.125)
        assert (fit["dome_radius_mm"],fit["bump_height_mm"],fit["bump_sphere_radius_mm"]) == (2.1,1.05,2.625)
        assert fit["wheel_projection_past_hub_mm"] == 9.6
        assert fit["wheel_nut_start_mm"] < fit["bolt_tip_mm"] < 12 + data["wheel_depth"]
        assert fit["detent_pitch_degrees"] == 10
        assert fit["rear_projection_mm"] == 9.1
        if data["oobb_type"] == "tilt":
            assert (data["width"],data["height"],data["depth"]) == (5,5 if data.get("single") else 7,105)
            assert fit["uprights"] == (1 if data.get("single") else 2)
            assert data["anchor_length"] == (55 if data.get("single") else 25)
            assert fit["flat_joint"] and fit["anchor_spacing_mm"] == 60
            assert fit["base_pieces"] == (2 if data.get("single") else 1)
            assert fit["through_nut_slots"] == (2 if data.get("single") else 4)
            assert (fit["base_m3"],fit["base_m6"]) == ((24,14) if data.get("single") else (38,21))
            assert fit["anchor_entry"] == "side"
            assert fit["anchor_height_mm"] == 7.5 < data["base_depth"]
            assert fit["axis_height_mm"] == 52.5
            assert fit["exposed_thread_mm"] > 0
            assert fit["radial_clearance_to_base_mm"] >= 0.5
            if data.get("single"):
                assert fit["minimum_mounted_head_gap_mm"] >= 0.5
        else:
            assert (folder/"lock_section.scad").is_file()


def test_one_pan_lock_per_tilt_and_standard_free_side():
    from collections import Counter
    (pan, station), *tilts = records()
    components = Counter(piece["role"] for piece in station["pieces"])
    assert len(components) == 7
    for folder,data in tilts:
        locking_side = "" if data.get("single") else "right"
        assert Counter(p["role"] for p in data["pieces"]
                       if p["role"] not in ("base","nut_foot","bolt_foot") and p["side"]==locking_side) == components
        if not data.get("single"):
            assert sorted(p["role"] for p in data["pieces"] if p["side"]=="left") == [
                "plain_back","plain_front","plain_inner","plain_outer"]
        for role in components:
            import trimesh
            name = f"3dpr_{role}.stl"
            assert trimesh.load_mesh(pan/name).identifier_hash == trimesh.load_mesh(folder/name).identifier_hash


def test_frame_screws_leave_material_between_mounting_holes():
    import trimesh
    from manifold3d import Manifold
    from working_validate import solid

    # Check a continuous 0.7 mm web at each side of both bottom M3 fasteners.
    folder, _ = next(records())
    back = solid(trimesh.load_mesh(folder/"3dpr_back.stl"))
    front = solid(trimesh.load_mesh(folder/"3dpr_front.stl"))
    frame = back + front.rotate((180,0,0)).translate((0,0,12))
    for y in (-30,30):
        for x in (-41.35,-33.65):
            web = Manifold.cube((.7,1,11.98)).translate((x-.35,y-.5,.01))
            assert (web-frame).volume() < .001

def test_black_spacer_in_print_projects():
    from zipfile import ZipFile
    from xml.etree import ElementTree as ET
    for folder,_ in [*records(),(ROOT/"output/main",None)]:
        with ZipFile(folder/"working.3mf") as project:
            colours=json.loads(project.read("Metadata/project_settings.config"))["filament_colour"]
            config=ET.fromstring(project.read("Metadata/model_settings.config"))
            spacers=[]
            for item in config.findall("object"):
                info={node.get("key"):node.get("value") for node in item.findall("metadata")}
                if info.get("name","").endswith("Retainer"):
                    spacers.append(colours[int(info["extruder"])-1])
            assert spacers == ["#000000"]*(3 if folder.name=="main" else 1)
