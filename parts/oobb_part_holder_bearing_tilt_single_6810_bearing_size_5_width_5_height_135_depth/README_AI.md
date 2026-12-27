# Single tilt · 5 × 5 × 9

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth`

Input | Value
---|---
`mechanism` | `tilt_single`
`length` | `9`
`width` | `5`
`height` | `5`
`parameters.index_degrees` | `10`
`parameters.squeeze` | `0.2`
`parameters.fit` | `0.0`
`parameters.axial_play` | `0.0`
`parameters.development_note` | `Relieve the rear housing and inner hub joints by one print layer so the fasteners clamp both bearing rings.`
`parameters.single_anchor_length` | `55`
`parameters.single_tab_seat` | `6`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth"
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
main(filter='oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth')
~~~

**Check the result** — Check the hub, 6810 seats and stop positions in checks.json where supplied. Dry-fit the lock and verify travel at both limits.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Fit checks](checks.json) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 9 indexed pieces](part_1/)
<!-- workshop:end -->

Two feet, one locking upright · 82.5 mm pivot height

[Editable definition](../../config/part_details/oobb_part_holder_bearing_tilt_single_6810_bearing_size_5_width_5_height_135_depth/working.yaml) · [Resolved geometry](working.yaml) · [Clearance checks](checks.json) · [Build instructions](../../README_AI.md)

Keep the nut foot and bolt foot separate. Fit the nuts on the yellow side before inserting the two M6 × 55 bolts.

The 10° index uses a 1.1 mm release travel. The nominal split is 0.2 mm. Confirm the bearing fit on a print.

The [plate index](plates.yaml) covers 1 plate and 9 printed pieces. Keep these piece numbers independent of plate order. The [guide](assembly/assembly_manifest.json) has 9 steps. See the [hardware inventory](assembly/parts.csv).

| Piece | Function | Plate | First step |
| --- | --- | ---: | ---: |
| [P1](part_1/) | Indexed rear housing | 1 | 1 |
| [P2](part_2/) | Smooth outer half | 1 | 3 |
| [P3](part_3/) | Bearing insert | 1 | 5 |
| [P4](part_4/) | Front cover | 1 | 6 |
| [P5](part_5/) | Black spacer | 1 | 4 |
| [P6](part_6/) | Black thumbwheel | 1 | 8 |
| [P7](part_7/) | Yellow kick | 1 | 7 |
| [P8](part_8/) | Nut-side foot | 1 | 9 |
| [P9](part_9/) | Wheel-side foot | 1 | 9 |
