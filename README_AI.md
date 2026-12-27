# 6810 pan and tilt build notes

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/README.md) · [Part notes](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/README_AI.md) · [Edit inputs](config/part_details/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/working.yaml) · [Resolved record](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/working.yaml) · [Populated record](parts_source/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/working.yaml)

Full ID `oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth`

Input | Value
---|---
`mechanism` | `tilt`
`length` | `9`
`width` | `11`
`height` | `5`
`parameters.index_degrees` | `10`
`parameters.squeeze` | `0.2`
`parameters.fit` | `0.0`
`parameters.axial_play` | `0.0`
`parameters.development_note` | `Relieve the rear housing and inner hub joints by one print layer so the fasteners clamp both bearing rings.`
`parameters.follower_depth` | `15`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = [
    '3dpr.scad',
    'part_1/3dpr.scad',
    'part_2/3dpr.scad',
    'part_3/3dpr.scad',
    'part_4/3dpr.scad',
    'part_5/3dpr.scad',
    'part_6/3dpr.scad',
    'part_7/3dpr.scad',
    'part_8/3dpr.scad',
    'part_9/3dpr.scad',
    'part_10/3dpr.scad',
    'part_11/3dpr.scad',
    'part_12/3dpr.scad',
]
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

After editing the definition, run this in the project Python environment. A selected build can also refresh shared outputs.

~~~python
from action_make_all import main
main(filter='oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth')
~~~

**Check the result** — Check the hub, 6810 seats and stop positions in checks.json where supplied. Dry-fit the lock and verify travel at both limits. The illustrated frame has a 165 mm opening and an 82.5 mm pivot height. Allow for the full sweep of the mounted object.

[Layout SCAD](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/3dpr.scad) · [Layout STL](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/3dpr.stl) · [Printer project](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/working.3mf) · [Plate assignments](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/plates.yaml) · [Fit checks](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/checks.json) · [Assembly PDF](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/assembly/assembly_instructions.pdf) · [First of 12 indexed pieces](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/part_1/)

## Rebuild the documentation

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/iphone11.blend).
<!-- workshop:end -->

Edit [one definition per design](config/part_details/). The [populate stage](working_populate.py) reads the catalogue order, mechanism parameters and plate positions. [The shared recipe](working_oomp_populate.py) resolves the geometry and checks the permanent print numbers. [Materialization](working_oomp.py) writes one full OOMP identity per assembly.

From the root run `python action_make_all.py` to rebuild CAD, standalone prints, sliced projects, fit checks, renders, illustrated guides, navigation and READMEs. The [build guide](BUILD_GUIDE.md) lists the required software and dependencies. Preserve the 12-step offset sequence, two handed saddles, two independent locks and the optional phone mounting checks.

For documentation-only changes run `python action_generate_readmes.py` with both the existing PDFs and their page previews present. Use the full build for changed geometry. Run `python -m pytest -q tests` and `python action_check_viewers.py` with Playwright Chromium installed. Repeat the browser check with `--live` after deploying.

## Per-design build notes

- [Pan · 7 × 5](parts/oobb_part_holder_bearing_pan_6810_bearing_size_7_width_5_height_12_depth/README_AI.md) · 105 × 75 mm plate with a centred bearing
- [Twin tilt · 5 × 5 × 7](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_105_depth/README_AI.md) · 75 mm opening · 52.5 mm pivot height
- [Twin tilt · 7 × 5 × 7](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_105_depth/README_AI.md) · 105 mm opening · 52.5 mm pivot height
- [Twin tilt · 11 × 5 × 7](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_105_depth/README_AI.md) · 165 mm opening · 52.5 mm pivot height
- [Single tilt · 5 × 5 × 7](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_105_depth/README_AI.md) · Two feet, one locking upright · 52.5 mm pivot height
- [Pan · 9 × 5](parts/oobb_part_holder_bearing_pan_6810_bearing_size_9_width_5_height_12_depth/README_AI.md) · 135 × 75 mm plate with a centred bearing
- [Twin tilt · 5 × 5 × 9](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_5_width_5_height_135_depth/README_AI.md) · 75 mm opening · 82.5 mm pivot height
- [Twin tilt · 7 × 5 × 9](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_7_width_5_height_135_depth/README_AI.md) · 105 mm opening · 82.5 mm pivot height
- [Twin tilt · 11 × 5 × 9](parts/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/README_AI.md) · 165 mm opening · 82.5 mm pivot height
- [Single tilt · 5 × 5 × 9](parts/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/README_AI.md) · Two feet, one locking upright · 82.5 mm pivot height
- [Pan · 5 × 5](parts/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_5_height_12_depth/README_AI.md) · 75 × 75 mm · four M6 corner holes
- [Pan · 5 × 6](parts/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth/README_AI.md) · 75 × 90 mm · one extra row at one end
- [Pan · 5 × 6 for 2020 extrusion](parts/oobb_part_holder_bearing_pan_6810_bearing_size_5_width_6_height_12_depth_2020_extrusion/README_AI.md) · 75 × 90 mm · rail centre 48 mm from the bearing axis
- [90° T · two 5 × 5 locks](parts/oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth/README_AI.md) · Two 6810 bearings · independent 10° stops · centred upright
- [90° offset · two 5 × 5 locks](parts/oobb_part_holder_bearing_bend_t_90_degree_6810_bearing_size_5_width_5_height_12_depth_offset_30_mm/README_AI.md) · 30 mm forward · full turn for a flat attachment
