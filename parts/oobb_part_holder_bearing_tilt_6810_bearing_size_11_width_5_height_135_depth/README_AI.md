# Twin tilt · 11 × 5 × 9

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/working.yaml) · [Project workflow](../../README_AI.md)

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

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Fit checks](checks.json) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 12 indexed pieces](part_1/)
<!-- workshop:end -->

165 mm opening · 82.5 mm pivot height

[Editable definition](../../config/part_details/oobb_part_holder_bearing_tilt_6810_bearing_size_11_width_5_height_135_depth/working.yaml) · [Resolved geometry](working.yaml) · [Clearance checks](checks.json) · [Build instructions](../../README_AI.md)

The left hub is free and the right hub locks. Keep 165 mm between rotating faces. The 15 mm follower gives the base a length of 175.7 mm. The [phone sweep](iphone11_checks.json) puts a corner bolt 0.485 mm above the base plane at 290°. Recheck after changing the mounting geometry.

The 10° index uses a 1.1 mm release travel. The nominal split is 0.2 mm. Confirm the bearing fit on a print.

The [plate index](plates.yaml) covers 2 plates and 12 printed pieces. Keep these piece numbers independent of plate order. The [guide](assembly/assembly_manifest.json) has 9 steps. See the [hardware inventory](assembly/parts.csv).

| Piece | Function | Plate | First step |
| --- | --- | ---: | ---: |
| [P1](part_1/) | Free inner frame | 1 | 1 |
| [P2](part_2/) | Follower outer half | 1 | 3 |
| [P3](part_3/) | Indexed rear housing | 1 | 1 |
| [P4](part_4/) | Smooth outer half | 1 | 3 |
| [P5](part_5/) | Crossed base | 2 | 9 |
| [P6](part_6/) | Free inner hub | 2 | 5 |
| [P7](part_7/) | Free outer hub | 2 | 6 |
| [P8](part_8/) | Black spacer | 2 | 4 |
| [P9](part_9/) | Bearing insert | 2 | 5 |
| [P10](part_10/) | Front cover | 2 | 6 |
| [P11](part_11/) | Yellow kick | 2 | 7 |
| [P12](part_12/) | Black thumbwheel | 2 | 8 |
