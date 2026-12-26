from contextlib import chdir
import json
from pathlib import Path
import re

import pytest
import yaml

from working_mechanism import records
from working_oomp_populate import mechanisms
from working_populate import ROOT, definitions, main
from working_printed_pieces import digest


def test_population_matches_release(tmp_path):
    with chdir(tmp_path):
        main()
    sources = sorted((tmp_path / "parts_source").glob("*/working.yaml"))
    assert len(sources) == len(definitions()) == 15
    for path in sources:
        actual = yaml.safe_load(path.read_bytes())
        baseline = yaml.safe_load((ROOT / path.relative_to(tmp_path)).read_bytes())
        assert actual == baseline
        part = ROOT / "parts" / path.parent.name
        assert actual["oobb_details"] == yaml.safe_load((part / "working.yaml").read_bytes())["oobb_details"]
        for link in re.findall(r'\]\(([^)]+)\)', (part / "README_AI.md").read_text(encoding="utf8")):
            assert (part / link).exists(), link


def test_offset_is_editable_without_changing_print_ids(tmp_path):
    design, = [d for d in definitions() if d["parameters"].get("bend_offset")]
    folder = tmp_path / design["id"]
    folder.mkdir()
    path = folder / "working.yaml"
    design["parameters"]["offset_rise"] += 1
    path.write_text(yaml.safe_dump(design), encoding="utf8")
    recipe, = mechanisms(definitions=tmp_path)
    assert recipe["bend_rise"] == design["parameters"]["offset_rise"]
    assert len(recipe["steps"]) == 12
    assert recipe["bend_offset"] == 30
    first, second = design["pieces"][:2]
    first["index"], second["index"] = second["index"], first["index"]
    path.write_text(yaml.safe_dump(design), encoding="utf8")
    with pytest.raises(ValueError, match="permanent printed indexes"):
        mechanisms(definitions=tmp_path)


def test_saved_projects_and_phone_examples():
    designs = list(records())
    for folder in [ROOT / "output/main"] + [f for f, _ in designs]:
        data = yaml.safe_load((folder / "plates.yaml").read_bytes())
        reports = {row["file"]: row for row in data["slice_validation"]}
        count = 0
        for project in data["files"]:
            report = reports[project["file"]]
            assert digest(folder / project["file"]) == project["sha256"] == report["sha256"]
            for plate, result in zip(project["plates"], report["plates"], strict=True):
                assert result["plate"] == plate["plate"]
                assert result["objects"] == len(plate["objects"])
                assert [digest(ROOT / name) for name in plate["source_stls"]] == plate["source_sha256"]
                assert result["gcode_bytes"] > 0 and not result["warnings"]
                count += 1
        assert data["total_plates"] == count
        if folder.name == "main":
            assert count == 23
    for folder, data in designs:
        if data.get("clear_width_mm") == 165:
            phone = json.loads((folder / "iphone11_checks.json").read_bytes())
            assert phone["closest_stop_degrees"] == 290
            assert phone["swept_base_clearance_mm"] == {7: -29.515, 9: .485}[data["plate_width"]]
