"""Regression checks for the published pan and tilt kit."""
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
    assert [d["oobb_type"] for _,d in designs] == ["pan","tilt","tilt","tilt","tilt"]*2
    assert [d["plate_width"] for _,d in designs]==[7]*5+[9]*5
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
    assert [p["printed_pieces"] for v in data["files"] for p in v["plates"]] == [7,5,7,5,7,5,7,9,7,4,8,4,8,4,8,9]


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
        assert fit["smooth_bearing_pocket_diameter_mm"] == 65.4
        assert (fit["standard_frame_screws"], fit["frame_screw_end_inset_mm"], fit["frame_screw_spacing_mm"]) == (4,4,45)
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
        long_frame = data["plate_width"]==9
        assert fit["exterior_m6"] == (24 if long_frame else 14)
        assert (fit["extension_m6"],fit["extension_m3"]) == ((10,26) if long_frame else (0,0))
        assert fit["assembly_head"]=="M6 hex"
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
            assert (data["height"],data["depth"]) == (5,data["plate_width"]*15)
            if not data.get("single"):
                assert fit["clear_width_mm"] == data["width"] * data["pitch"]
                assert fit["follower_depth_mm"]==15 and fit["follower_projection_mm"]==1.5
                assert fit["base_length_mm"] == fit["clear_width_mm"] + fit["mounting_face_mm"] + fit["follower_projection_mm"]
                assert fit["outside_width_mm"] == fit["base_length_mm"] + 24
            assert fit["uprights"] == (1 if data.get("single") else 2)
            assert data["anchor_length"] == (55 if data.get("single") else 25)
            assert fit["flat_joint"] and fit["anchor_spacing_mm"] == 60
            assert fit["base_pieces"] == (2 if data.get("single") else 1)
            assert fit["through_nut_slots"] == (2 if data.get("single") else 4)
            assert (fit["base_m3"],fit["base_m6"]) == ((24,14) if data.get("single") else {5:(34,21),7:(60,31),11:(112,51)}[data["width"]])
            assert fit["anchor_entry"] == "side"
            assert fit["anchor_height_mm"] == 7.5 < data["base_depth"]
            assert fit["axis_height_mm"] == data["depth"]-52.5
            assert fit["exposed_thread_mm"] > 0
            assert fit["radial_clearance_to_base_mm"] >= 0.5
            if data.get("single"):
                assert fit["minimum_mounted_head_gap_mm"] >= 0.5
        else:
            assert data["axis_z"]==data["width"]*7.5
            assert (folder/"lock_section.scad").is_file()


def test_one_pan_lock_per_tilt_and_standard_free_side():
    from collections import Counter
    (pan, station), *tilts = records()
    components = Counter(piece["role"] for piece in station["pieces"])
    assert len(components) == 7
    for folder,data in tilts:
        if data["oobb_type"]=="pan":
            pan=folder
            continue
        stack=(folder/"stacked.scad").read_text()
        assert stack.count(f'plate_width = {data["plate_width"]};')==2
        assert "hex_bolt(0,0,0," in stack and "module socket(" not in stack
        locking_side = "" if data.get("single") else "right"
        assert Counter(p["role"] for p in data["pieces"]
                       if p["role"] not in ("base","nut_foot","bolt_foot") and p["side"]==locking_side) == components
        if not data.get("single"):
            assert sorted(p["role"] for p in data["pieces"] if p["side"]=="left") == [
                "plain_back","plain_front","plain_inner","plain_outer"]
        for role in components:
            if data["plate_width"]==9 and role in ("back","front"):
                continue
            import trimesh
            name = f"3dpr_{role}.stl"
            assert trimesh.load_mesh(pan/name).identifier_hash == trimesh.load_mesh(folder/name).identifier_hash


def test_stock_smooth_halves_and_diagonal_fasteners():
    import trimesh
    from working_validate import solid, rod, clear

    # The centred long pan and bottom-extended tilt have distinct outlines.
    shapes = {}
    for folder,data in records():
        front = (folder/"3dpr_front.stl").read_bytes()
        if data.get("clear_width_mm"):
            assert front == (folder/"3dpr_plain_front.stl").read_bytes()
        key = (data["plate_width"],data["axis_z"])
        if key in shapes:
            assert front == shapes[key]
            continue
        shapes[key] = front
        smooth = solid(trimesh.load_mesh(folder/"3dpr_front.stl")).rotate((180,0,0)).translate((0,0,12))
        dots = solid(trimesh.load_mesh(folder/"3dpr_back.stl"))
        left = -data["axis_z"]+4
        right = data["plate_width"]*15-data["axis_z"]-4
        for x,y,top in ((right,22.5,True),(left,-22.5,True),(left,22.5,False),(right,-22.5,False)):
            # Both the conical opening and the opposing nut pocket admit
            # the nut-sized probe at the surface. Only the nut side does at depth.
            frame = smooth+dots
            clear("M3 shank",frame,rod(x,y,0,12,1.7))
            for z,hex_side in ((2.5,top),(9.5,not top)):
                overlap = (frame ^ rod(x,y,z-.1,z+.1,2.6)).volume()
                assert (overlap < .001) == hex_side
        for x,y in ((37.5,0),(-37.5,0),(30,22.5),(-22.5,-30)):
            clear("standard inner M3",smooth,rod(x,y,6,12,1.7))
            assert (dots ^ rod(x,y,2,5,1.7)).volume()>20
    assert set(shapes)=={(7,52.5),(9,67.5),(9,82.5)}


def test_black_spacer_in_print_projects():
    from zipfile import ZipFile
    from xml.etree import ElementTree as ET
    def check(path, count):
        with ZipFile(path) as project:
            colours=json.loads(project.read("Metadata/project_settings.config"))["filament_colour"]
            config=ET.fromstring(project.read("Metadata/model_settings.config"))
            spacers=[]
            for item in config.findall("object"):
                info={node.get("key"):node.get("value") for node in item.findall("metadata")}
                if info.get("name","").endswith("Retainer"):
                    spacers.append(colours[int(info["extruder"])-1])
            assert spacers == ["#000000"]*count
    for folder,_ in records():
        check(folder/"working.3mf",1)
    main=ROOT/"output/main"
    for volume in yaml.safe_load((main/"plates.yaml").read_bytes())["files"]:
        check(main/volume["file"],len({p["part_id"] for p in volume["plates"]}))

def test_clear_widths_and_phone_assembly():
    from working_phone import example_source
    for length in (7,9):
        twins={d["width"]:(folder,d) for folder,d in records() if d.get("clear_width_mm") and d["plate_width"]==length}
        assert sorted(twins) == [5,7,11]
        short=twins[5][0]
        wide,data=twins[11]
        for width,(folder,d) in twins.items():
            assert f"_{width}_width_5_height_{length*15}_depth" in folder.name
            assert d["clear_width_mm"]==width*15
        for name in ("front","back","plain_front","plain_back","plain_inner","plain_outer"):
            path=f"3dpr_{name}.stl"
            assert (short/path).read_bytes()==(twins[7][0]/path).read_bytes()==(wide/path).read_bytes()
        scene=(wide/"iphone11.scad").read_text()
        assert scene==example_source(wide,data).rstrip()+"\n"
        assert "m6_hex_bolt" in scene and "m6_cap(" not in scene
        report=json.loads((wide/"iphone11_checks.json").read_bytes())
        assert report["case_width_mm"]+2*report["shim_per_side_mm"]==165
        assert report["corner_bolt_gap_mm"]>=1 and not report["payload_interference"]
        assert report["case_to_free_frame_mm"]==2 and report["follower_lip_mm"]==1.5
        assert "payload_x = -3.850;" in scene and "follower_depth = 15;" in scene
        assert report["angle_degrees"]==(50 if length==9 else 30)
        if length==9:
            assert report["swept_base_clearance_mm"]>0 and report["swept_anchor_margin_mm"]>0
            assert report["minimum_indexed_base_clearance_mm"]>=report["swept_base_clearance_mm"]
            assert report["closest_stop_degrees"]%10==0
