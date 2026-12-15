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
        assert len(data["pieces"]) == (8 if single else 15 if tilt else 7)
        if tilt:
            assert (folder/"stacked.scad").is_file()
            assert (folder/"step_10.scad").read_bytes()==(folder/"stacked.scad").read_bytes()
        assert len(list(folder.glob("step_*.scad"))) == (10 if tilt else 8)
        assert (folder/"3dpr.scad").read_text() == library(data)+layout(data["pieces"])+"\n"
        for piece in data["pieces"]:
            if piece["role"] in ("wheel","latch"):
                assert piece["slot"] == (3 if piece["role"]=="latch" else 1)
        assert "cap" not in {piece["role"] for piece in data["pieces"]}
        assert not list(folder.glob("3dpr_cap.*"))
        assert data["wheel_depth"] == 6.2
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
    assert [p["printed_pieces"] for p in data["files"][0]["plates"]] == [7,6,9,8]


def test_low_profile_lock_and_feet():
    for folder, data in records():
        fit = json.loads((folder/"checks.json").read_bytes())
        assert fit["indexed_positions"] == fit["blocked_midpoints"] == fit["released_midpoints"] == 36
        assert fit["locked_bolt_recess_mm"] >= 1
        assert data["drive_length"] == 12
        assert fit["drive_nuts"] == 1
        assert fit["drive_angle"] == 45
        assert (fit["hub_m6"],fit["hub_m3"]) == (5,3)
        assert fit["exterior_m6"] >= (22 if data["oobb_type"] == "pan" else 4)
        assert fit["bearing_to_track_mm"] >= 1.3
        assert fit["floor_over_seat_mm"] > 1
        assert fit["pocket_radius_mm"] > fit["dome_radius_mm"]
        assert fit["wheel_projection_past_hub_mm"] == 0
        assert fit["released_nut_top_mm"] < fit["bolt_tip_mm"] <= 12
        assert fit["detent_pitch_degrees"] == 10
        assert data["kick_top"] + fit["kick_travel_checked_mm"] < data["pad_top"]
        if data["oobb_type"] == "tilt":
            assert (data["width"],data["height"],data["depth"]) == (5,5 if data.get("single") else 7,90)
            assert fit["uprights"] == (1 if data.get("single") else 2)
            assert data["anchor_length"] == 12
            assert fit["axis_height_mm"] == 45
            assert fit["exposed_thread_mm"] > 0
            assert fit["radial_clearance_to_base_mm"] >= 0.5
            if data.get("single"):
                assert fit["minimum_mounted_head_gap_mm"] >= 0.5
        else:
            assert (folder/"lock_section.scad").is_file()

